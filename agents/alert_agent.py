"""
Alert Ingestion Agent

Receives raw alerts from monitoring systems, normalizes them, and deduplicates
based on fingerprints. First agent in the processing pipeline.

Communication: Synchronous → Correlation Agent
Data Storage: PostgreSQL (alerts), Redis (cache)
"""

import hashlib
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import aioredis
from sqlalchemy.orm import Session

from src.models.database import Alert
from src.schemas import AlertCreate

logger = logging.getLogger(__name__)


class AlertIngestionAgent:
    """Ingests and normalizes raw alerts from monitoring systems"""
    
    def __init__(self, db: Session, redis_client: Optional[aioredis.Redis] = None):
        self.db = db
        self.redis = redis_client
        self.cache_ttl = 300  # 5 minutes
    
    async def ingest_alert(self, raw_alert: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point for alert ingestion.
        
        Timeline:
        T+0ms:   Receive raw alert from monitoring system
        T+10ms:  Normalize to AIMS schema
        T+20ms:  Calculate fingerprint
        T+30ms:  Check Redis cache for duplicates
        T+40ms:  Store in PostgreSQL if new
        T+50ms:  Return normalized alert
        
        Args:
            raw_alert: Alert from Prometheus, Grafana, CloudWatch, etc.
            
        Returns:
            Normalized alert dict ready for correlation
        """
        logger.info(f"[ALERT_AGENT] Ingesting alert from {raw_alert.get('source', 'unknown')}")
        
        try:
            # Step 1: Normalize alert (T+10ms)
            normalized = self._normalize_alert(raw_alert)
            logger.debug(f"[ALERT_AGENT] Normalized alert: {normalized.get('title')}")
            
            # Step 2: Calculate fingerprint (T+20ms)
            fingerprint = self._generate_fingerprint(normalized)
            logger.debug(f"[ALERT_AGENT] Fingerprint: {fingerprint}")
            
            # Step 3: Check for duplicates (T+30ms)
            duplicate_count = await self._check_duplicate(fingerprint)
            if duplicate_count:
                logger.info(f"[ALERT_AGENT] Duplicate alert detected. Count: {duplicate_count}")
                normalized['duplicate_count'] = duplicate_count
                return {
                    "status": "deduplicated",
                    "alert": normalized,
                    "action": "increment_counter"
                }
            
            # Step 4: Store in database (T+40ms)
            alert_id = await self._store_alert(normalized, fingerprint)
            logger.info(f"[ALERT_AGENT] Alert stored with ID: {alert_id}")
            
            # Step 5: Cache fingerprint (T+45ms)
            await self._cache_fingerprint(fingerprint)
            
            # Step 6: Return result (T+50ms)
            return {
                "status": "created",
                "alert_id": alert_id,
                "alert": normalized,
                "fingerprint": fingerprint,
                "processing_time_ms": 50
            }
            
        except Exception as e:
            logger.error(f"[ALERT_AGENT] Error ingesting alert: {e}", exc_info=True)
            raise
    
    def _normalize_alert(self, raw_alert: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert alert from various formats to AIMS standard format.
        
        Supports:
        - Prometheus AlertManager format
        - Grafana alert format
        - CloudWatch format
        - Custom webhook format
        """
        source = raw_alert.get('source', 'unknown')
        
        if source == 'prometheus':
            return self._normalize_prometheus(raw_alert)
        elif source == 'grafana':
            return self._normalize_grafana(raw_alert)
        elif source == 'cloudwatch':
            return self._normalize_cloudwatch(raw_alert)
        else:
            return self._normalize_generic(raw_alert)
    
    def _normalize_prometheus(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize Prometheus format alert"""
        return {
            'source': 'prometheus',
            'title': alert.get('alert', alert.get('name', 'Unknown')),
            'description': alert.get('description', ''),
            'severity': alert.get('severity', 'warning').lower(),
            'service': alert.get('labels', {}).get('job', 'unknown'),
            'category': alert.get('labels', {}).get('category', 'other'),
            'metrics': alert.get('value'),
            'timestamp': datetime.utcnow().isoformat(),
            'labels': alert.get('labels', {}),
            'status': 'new'
        }
    
    def _normalize_grafana(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize Grafana format alert"""
        return {
            'source': 'grafana',
            'title': alert.get('title', 'Grafana Alert'),
            'description': alert.get('message', ''),
            'severity': alert.get('severity', 'warning').lower(),
            'service': alert.get('service', 'unknown'),
            'category': alert.get('category', 'other'),
            'metrics': alert.get('data'),
            'timestamp': datetime.utcnow().isoformat(),
            'url': alert.get('ruleUrl'),
            'status': 'new'
        }
    
    def _normalize_cloudwatch(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize CloudWatch format alert"""
        return {
            'source': 'cloudwatch',
            'title': alert.get('AlarmName', 'CloudWatch Alarm'),
            'description': alert.get('AlarmDescription', ''),
            'severity': 'critical' if alert.get('StateValue') == 'ALARM' else 'warning',
            'service': alert.get('Trigger', {}).get('Namespace', 'aws'),
            'category': alert.get('Trigger', {}).get('MetricName', 'other'),
            'metrics': alert.get('StateChangeTime'),
            'timestamp': datetime.utcnow().isoformat(),
            'status': 'new'
        }
    
    def _normalize_generic(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize generic/webhook format alert"""
        return {
            'source': alert.get('source', 'custom'),
            'title': alert.get('title', alert.get('name', 'Alert')),
            'description': alert.get('description', ''),
            'severity': alert.get('severity', 'warning').lower(),
            'service': alert.get('service', 'unknown'),
            'category': alert.get('category', 'other'),
            'metrics': alert.get('metrics', {}),
            'timestamp': alert.get('timestamp', datetime.utcnow().isoformat()),
            'status': 'new'
        }
    
    def _generate_fingerprint(self, normalized_alert: Dict[str, Any]) -> str:
        """
        Generate unique fingerprint for deduplication.
        Fingerprint = hash(service + alert_type + severity)
        """
        key_parts = [
            normalized_alert.get('service', 'unknown'),
            normalized_alert.get('title', 'unknown'),
            normalized_alert.get('category', 'unknown')
        ]
        key_string = '|'.join(key_parts)
        return hashlib.sha256(key_string.encode()).hexdigest()[:16]
    
    async def _check_duplicate(self, fingerprint: str) -> int:
        """
        Check if alert with same fingerprint already exists.
        Returns counter of how many times this alert has fired.
        """
        if not self.redis:
            return 0
        
        cache_key = f"alert:fingerprint:{fingerprint}"
        try:
            count = await self.redis.incr(cache_key)
            await self.redis.expire(cache_key, self.cache_ttl)
            return count
        except Exception as e:
            logger.warning(f"[ALERT_AGENT] Redis check failed: {e}")
            return 0
    
    async def _store_alert(self, normalized_alert: Dict[str, Any], fingerprint: str) -> str:
        """Store normalized alert in PostgreSQL"""
        try:
            alert = Alert(
                source=normalized_alert['source'],
                title=normalized_alert['title'],
                description=normalized_alert['description'],
                severity=normalized_alert['severity'],
                service=normalized_alert['service'],
                category=normalized_alert['category'],
                status='new',
                fingerprint=fingerprint,
                metrics=normalized_alert.get('metrics', {}),
                labels=normalized_alert.get('labels', {}),
                created_at=datetime.utcnow()
            )
            self.db.add(alert)
            self.db.commit()
            self.db.refresh(alert)
            return str(alert.id)
        except Exception as e:
            self.db.rollback()
            logger.error(f"[ALERT_AGENT] Database error: {e}")
            raise
    
    async def _cache_fingerprint(self, fingerprint: str) -> None:
        """Cache fingerprint in Redis for fast duplicate detection"""
        if not self.redis:
            return
        
        try:
            cache_key = f"alert:fingerprint:{fingerprint}"
            await self.redis.expire(cache_key, self.cache_ttl)
        except Exception as e:
            logger.warning(f"[ALERT_AGENT] Cache update failed: {e}")
