"""
Response Agent

Generates actionable recommendations and formats responses for dashboard display
and external integrations (Slack, PagerDuty, etc.).
Fourth and final agent in the processing pipeline.

Communication: Receives from AnalysisAgent → Sends to Dashboard/Integrations
Data Storage: PostgreSQL (responses), Redis (response cache)
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ActionType(Enum):
    """Types of recommended actions"""
    SCALE_UP = "scale-up"
    SCALE_DOWN = "scale-down"
    RESTART = "restart"
    CHECK_LOGS = "check-logs"
    INCREASE_RESOURCES = "increase-resources"
    ENABLE_CIRCUIT_BREAKER = "enable-circuit-breaker"
    RATE_LIMIT = "rate-limit"
    ROLLBACK = "rollback"
    DRAIN_CONNECTIONS = "drain-connections"
    INVESTIGATE = "investigate"


class ResponseAgent:
    """Generates recommendations and formats responses"""
    
    def __init__(self):
        self.action_configs = self._load_action_configs()
    
    async def generate_response(self, analysis: Dict[str, Any], incident: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point for response generation.
        
        Timeline:
        T+1550ms: Receive analysis from AnalysisAgent
        T+1580ms: Generate recommendations
        T+1600ms: Format for dashboard
        T+1620ms: Format for integrations
        T+1650ms: Publish events
        T+1700ms: Return response
        
        Args:
            analysis: AI analysis from AnalysisAgent
            incident: Incident data
            
        Returns:
            Formatted response ready for display and integrations
        """
        logger.info(f"[RESPONSE_AGENT] Generating response for incident: {incident.get('id')}")
        
        try:
            # Step 1: Generate recommendations (T+1580ms)
            recommendations = self._generate_recommendations(analysis, incident)
            logger.info(f"[RESPONSE_AGENT] Generated {len(recommendations)} recommendations")
            
            # Step 2: Format for dashboard (T+1600ms)
            dashboard_response = self._format_dashboard_response(
                incident, analysis, recommendations
            )
            logger.debug(f"[RESPONSE_AGENT] Dashboard response formatted")
            
            # Step 3: Format for integrations (T+1620ms)
            integration_payloads = self._format_integration_payloads(
                incident, analysis, recommendations
            )
            logger.debug(f"[RESPONSE_AGENT] Integration payloads generated")
            
            # Step 4: Publish events (T+1650ms)
            await self._publish_events(incident, recommendations)
            logger.info(f"[RESPONSE_AGENT] Events published")
            
            # Step 5: Return response (T+1700ms)
            return {
                "status": "response_generated",
                "incident_id": incident.get('id'),
                "dashboard": dashboard_response,
                "integrations": integration_payloads,
                "processing_time_ms": 150
            }
            
        except Exception as e:
            logger.error(f"[RESPONSE_AGENT] Error generating response: {e}", exc_info=True)
            raise
    
    def _generate_recommendations(self, analysis: Dict[str, Any], incident: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate specific, actionable recommendations based on analysis.
        
        Recommendation structure:
        - Action: What to do
        - Priority: How urgent
        - Evidence: Why we recommend it
        - Impact: What will change
        """
        recommendations = []
        root_cause = analysis.get('root_cause', '').lower()
        confidence = analysis.get('confidence', 0)
        severity = incident.get('severity', 'warning')
        
        logger.debug(f"[RESPONSE_AGENT] Root cause: {root_cause}, Confidence: {confidence}%")
        
        # Rule 1: CPU exhaustion → Scale up
        if 'cpu' in root_cause and confidence > 70:
            recommendations.append({
                'action': ActionType.SCALE_UP.value,
                'service': incident.get('service'),
                'priority': 'high' if severity == 'critical' else 'medium',
                'replicas': self._calculate_replicas(incident),
                'evidence': [
                    'High CPU usage detected',
                    'Multiple CPU alerts correlated',
                    'LLM confidence: {}%'.format(confidence)
                ],
                'expected_impact': 'Improved performance and reduced latency',
                'estimated_recovery_time': '2-5 minutes'
            })
        
        # Rule 2: Memory issues → Increase resources or restart
        if 'memory' in root_cause or 'oom' in root_cause:
            if confidence > 80:
                recommendations.append({
                    'action': ActionType.RESTART.value,
                    'service': incident.get('service'),
                    'priority': 'high',
                    'graceful': True,
                    'evidence': [
                        'Memory pressure detected',
                        'Out of memory conditions',
                        'Application performance degraded'
                    ],
                    'expected_impact': 'Process restart, temporary service interruption',
                    'estimated_recovery_time': '30-60 seconds'
                })
            else:
                recommendations.append({
                    'action': ActionType.INCREASE_RESOURCES.value,
                    'service': incident.get('service'),
                    'priority': 'medium',
                    'memory_increase_gb': 4,
                    'evidence': ['Memory usage trending up'],
                    'expected_impact': 'More available memory for application',
                    'estimated_recovery_time': 'Requires redeployment (5-10 minutes)'
                })
        
        # Rule 3: Connection pool exhaustion
        if 'connection' in root_cause or 'pool' in root_cause:
            recommendations.append({
                'action': ActionType.DRAIN_CONNECTIONS.value,
                'service': incident.get('service'),
                'priority': 'critical' if severity == 'critical' else 'high',
                'steps': [
                    'Increase max_connections parameter',
                    'Enable connection recycling',
                    'Implement connection timeout'
                ],
                'evidence': [
                    'Connection pool at capacity',
                    'Connection timeout errors',
                    'Database connectivity issues'
                ],
                'expected_impact': 'Restored database connectivity',
                'estimated_recovery_time': '1-2 minutes'
            })
        
        # Rule 4: Network/DNS issues
        if 'network' in root_cause or 'dns' in root_cause:
            recommendations.append({
                'action': ActionType.INVESTIGATE.value,
                'service': incident.get('service'),
                'priority': 'high',
                'investigation_steps': [
                    'Check DNS resolution',
                    'Verify network connectivity',
                    'Review firewall rules',
                    'Check service discovery'
                ],
                'evidence': ['Network connectivity issues detected'],
                'expected_impact': 'Identified networking bottleneck',
                'estimated_recovery_time': '5-15 minutes investigation'
            })
        
        # Rule 5: Recent deployment → Rollback
        if 'deployment' in root_cause or 'version' in root_cause:
            if confidence > 75:
                recommendations.append({
                    'action': ActionType.ROLLBACK.value,
                    'service': incident.get('service'),
                    'priority': 'critical',
                    'to_version': self._get_previous_version(incident),
                    'evidence': [
                        'Incident occurred after deployment',
                        'Performance metrics degraded',
                        'Error rate increased'
                    ],
                    'expected_impact': 'Return to stable version',
                    'estimated_recovery_time': '2-5 minutes'
                })
        
        # Default: Investigate
        if not recommendations:
            recommendations.append({
                'action': ActionType.INVESTIGATE.value,
                'service': incident.get('service'),
                'priority': 'medium',
                'next_steps': [
                    'Review application logs',
                    'Check resource metrics',
                    'Review recent changes',
                    'Consult runbooks for service'
                ],
                'evidence': ['Root cause unclear - further investigation needed'],
                'expected_impact': 'Identify actual root cause',
                'estimated_recovery_time': '10-30 minutes'
            })
        
        logger.info(f"[RESPONSE_AGENT] Generated {len(recommendations)} recommendations")
        return recommendations
    
    def _format_dashboard_response(self, incident: Dict[str, Any], 
                                   analysis: Dict[str, Any], 
                                   recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format response for dashboard display (Material-UI friendly)"""
        return {
            'incident_id': incident.get('id'),
            'title': incident.get('title', 'Incident'),
            'service': incident.get('service'),
            'severity': incident.get('severity'),
            'status': 'ANALYZING' if len(recommendations) < 1 else 'ANALYZED',
            'analysis': {
                'root_cause': analysis.get('root_cause'),
                'confidence': f"{analysis.get('confidence', 0)}%",
                'evidence': analysis.get('evidence', []),
                'severity_assessment': analysis.get('severity_assessment')
            },
            'recommendations': [
                {
                    'id': i + 1,
                    'action': r.get('action'),
                    'priority': r.get('priority'),
                    'description': self._action_to_description(r),
                    'estimated_time': r.get('estimated_recovery_time'),
                    'impact': r.get('expected_impact')
                }
                for i, r in enumerate(recommendations)
            ],
            'alert_count': len(incident.get('alerts', [])),
            'timestamp': datetime.utcnow().isoformat(),
            'ready_for_action': True
        }
    
    def _format_integration_payloads(self, incident: Dict[str, Any],
                                     analysis: Dict[str, Any],
                                     recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format payloads for external integrations (Slack, PagerDuty, etc.)"""
        return {
            'slack': self._format_slack_message(incident, analysis, recommendations),
            'pagerduty': self._format_pagerduty_event(incident, analysis),
            'opsgenie': self._format_opsgenie_alert(incident, analysis)
        }
    
    def _format_slack_message(self, incident: Dict[str, Any],
                             analysis: Dict[str, Any],
                             recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format for Slack notification"""
        severity_color = {
            'critical': '#FF0000',
            'warning': '#FFA500',
            'info': '#0099FF'
        }
        
        return {
            'text': f"🚨 Incident: {incident.get('title')}",
            'attachments': [
                {
                    'color': severity_color.get(incident.get('severity'), '#999999'),
                    'title': incident.get('title'),
                    'fields': [
                        {'title': 'Service', 'value': incident.get('service'), 'short': True},
                        {'title': 'Severity', 'value': incident.get('severity').upper(), 'short': True},
                        {'title': 'Root Cause', 'value': analysis.get('root_cause'), 'short': False},
                        {'title': 'Confidence', 'value': f"{analysis.get('confidence')}%", 'short': True},
                        {
                            'title': 'Top Recommendation',
                            'value': recommendations[0]['action'] if recommendations else 'Investigate',
                            'short': True
                        }
                    ],
                    'footer': 'AIMS - Autonomous Incident Management System'
                }
            ]
        }
    
    def _format_pagerduty_event(self, incident: Dict[str, Any],
                               analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Format for PagerDuty alert"""
        severity_map = {
            'critical': 'critical',
            'warning': 'warning',
            'info': 'info'
        }
        
        return {
            'routing_key': 'YOUR_PAGERDUTY_KEY',
            'event_action': 'trigger',
            'payload': {
                'summary': incident.get('title'),
                'severity': severity_map.get(incident.get('severity'), 'warning'),
                'source': 'AIMS',
                'custom_details': {
                    'root_cause': analysis.get('root_cause'),
                    'confidence': analysis.get('confidence'),
                    'service': incident.get('service')
                }
            }
        }
    
    def _format_opsgenie_alert(self, incident: Dict[str, Any],
                              analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Format for OpsGenie alert"""
        return {
            'message': incident.get('title'),
            'description': f"Root Cause: {analysis.get('root_cause')}",
            'priority': self._map_to_opsgenie_priority(incident.get('severity')),
            'source': 'AIMS',
            'tags': [
                incident.get('service'),
                incident.get('severity'),
                'aims'
            ]
        }
    
    async def _publish_events(self, incident: Dict[str, Any], 
                             recommendations: List[Dict[str, Any]]) -> None:
        """Publish events to Redis for async subscribers"""
        events = [
            {
                'type': 'incident.analyzed',
                'incident_id': incident.get('id'),
                'timestamp': datetime.utcnow().isoformat()
            },
            {
                'type': 'recommendations.generated',
                'incident_id': incident.get('id'),
                'count': len(recommendations),
                'timestamp': datetime.utcnow().isoformat()
            }
        ]
        
        logger.debug(f"[RESPONSE_AGENT] Publishing {len(events)} events")
        # In real implementation, publish to Redis pub/sub:
        # for event in events:
        #     await redis_client.publish('incidents', json.dumps(event))
    
    def _action_to_description(self, recommendation: Dict[str, Any]) -> str:
        """Convert action dict to human-readable description"""
        action = recommendation.get('action')
        
        descriptions = {
            'scale-up': f"Scale up {recommendation.get('service')} to {recommendation.get('replicas')} replicas",
            'restart': f"Gracefully restart {recommendation.get('service')} service",
            'check-logs': "Review application logs for errors",
            'increase-resources': f"Increase memory by {recommendation.get('memory_increase_gb')}GB",
            'drain-connections': "Drain and reset database connections",
            'rollback': f"Rollback to version {recommendation.get('to_version')}",
            'investigate': "Further investigation required"
        }
        
        return descriptions.get(action, action)
    
    def _calculate_replicas(self, incident: Dict[str, Any]) -> int:
        """Calculate recommended replica count"""
        # In real implementation, could base this on current load, auto-scaling policies, etc.
        return 3
    
    def _get_previous_version(self, incident: Dict[str, Any]) -> str:
        """Get previous stable version for rollback"""
        # In real implementation, would query deployment history
        return "v1.2.3"
    
    def _map_to_opsgenie_priority(self, severity: str) -> str:
        """Map severity to OpsGenie priority"""
        priority_map = {
            'critical': 'P1',
            'warning': 'P2',
            'info': 'P3'
        }
        return priority_map.get(severity, 'P3')
    
    def _load_action_configs(self) -> Dict[str, Any]:
        """Load action configurations"""
        return {
            'scale-up': {'max_replicas': 10, 'timeout': 300},
            'restart': {'graceful_period': 30},
            'rollback': {'timeout': 600}
        }
