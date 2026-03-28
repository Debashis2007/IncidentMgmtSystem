"""
Notification service for sending alerts via multiple channels
"""
import logging
import asyncio
from typing import List, Dict, Any, Optional
from enum import Enum
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class NotificationChannel(str, Enum):
    """Notification channels"""
    EMAIL = "email"
    SLACK = "slack"
    WEBHOOK = "webhook"
    PAGERDUTY = "pagerduty"
    TEAMS = "teams"


class NotificationTemplate:
    """Template for notifications"""
    
    INCIDENT_CREATED = """
**Incident Created**
Title: {title}
Severity: {severity}
Status: {status}
Description: {description}
Affected Services: {affected_services}
Created: {created_at}
"""
    
    INCIDENT_UPDATED = """
**Incident Updated**
Title: {title}
Status: {status}
Latest Update: {updated_message}
Updated: {updated_at}
"""
    
    INCIDENT_RESOLVED = """
**Incident Resolved**
Title: {title}
Duration: {duration}
Root Cause: {root_cause}
Resolved: {resolved_at}
"""
    
    CRITICAL_ALERT = """
**CRITICAL ALERT**
Service: {service}
Alert: {alert_title}
Description: {description}
Timestamp: {timestamp}
"""


class NotificationProvider(ABC):
    """Abstract base class for notification providers"""
    
    @abstractmethod
    async def send(
        self,
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send notification"""
        pass


class EmailProvider(NotificationProvider):
    """Email notification provider"""
    
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
    
    async def send(
        self,
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send email notification"""
        try:
            logger.info(f"Sending email to {recipient}: {subject}")
            # Implementation would use aiosmtplib or similar
            # This is a placeholder
            return True
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False


class SlackProvider(NotificationProvider):
    """Slack notification provider"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.client = None
        try:
            from slack_sdk.web.async_client import AsyncWebClient
            self.client = AsyncWebClient(token=bot_token)
        except ImportError:
            logger.warning("Slack SDK not available")
    
    async def send(
        self,
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send Slack message"""
        try:
            if not self.client:
                logger.warning("Slack client not initialized")
                return False
            
            logger.info(f"Sending Slack message to {recipient}")
            
            # Format message as block format for better presentation
            blocks = [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": subject
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": body
                    }
                }
            ]
            
            # Add metadata fields if provided
            if metadata:
                fields = []
                for key, value in metadata.items():
                    fields.append({
                        "type": "mrkdwn",
                        "text": f"*{key}:*\n{value}"
                    })
                
                if fields:
                    blocks.append({
                        "type": "section",
                        "fields": fields
                    })
            
            response = await self.client.chat_postMessage(
                channel=recipient,
                blocks=blocks,
                text=subject  # Fallback text
            )
            return response.get("ok", False)
        
        except Exception as e:
            logger.error(f"Error sending Slack message: {e}")
            return False


class WebhookProvider(NotificationProvider):
    """Webhook notification provider"""
    
    def __init__(self):
        pass
    
    async def send(
        self,
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send webhook notification"""
        try:
            logger.info(f"Sending webhook to {recipient}")
            import aiohttp
            
            payload = {
                "subject": subject,
                "body": body,
                "metadata": metadata or {}
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(recipient, json=payload, timeout=10) as resp:
                    return resp.status == 200
        
        except Exception as e:
            logger.error(f"Error sending webhook: {e}")
            return False


class PagerDutyProvider(NotificationProvider):
    """PagerDuty notification provider"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    async def send(
        self,
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send PagerDuty alert"""
        try:
            logger.info(f"Sending PagerDuty alert for {subject}")
            # Implementation would use PagerDuty API
            # This is a placeholder
            return True
        except Exception as e:
            logger.error(f"Error sending PagerDuty alert: {e}")
            return False


class NotificationService:
    """Main notification service"""
    
    def __init__(self):
        self.providers: Dict[NotificationChannel, NotificationProvider] = {}
    
    def register_provider(self, channel: NotificationChannel, provider: NotificationProvider):
        """Register a notification provider"""
        self.providers[channel] = provider
        logger.info(f"Registered notification provider: {channel}")
    
    async def send(
        self,
        channel: NotificationChannel,
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send notification via specified channel"""
        if channel not in self.providers:
            logger.error(f"Notification provider not found: {channel}")
            return False
        
        provider = self.providers[channel]
        return await provider.send(recipient, subject, body, metadata)
    
    async def send_multi_channel(
        self,
        channels: List[NotificationChannel],
        recipient: str,
        subject: str,
        body: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[NotificationChannel, bool]:
        """Send notification via multiple channels"""
        results = {}
        
        tasks = []
        for channel in channels:
            task = self.send(channel, recipient, subject, body, metadata)
            tasks.append((channel, task))
        
        for channel, task in tasks:
            results[channel] = await task
        
        return results
    
    async def notify_incident_created(
        self,
        incident: Dict[str, Any],
        channels: List[NotificationChannel],
        recipients: Dict[NotificationChannel, str]
    ) -> Dict[NotificationChannel, bool]:
        """Notify about new incident"""
        subject = f"[{incident['severity']}] Incident Created: {incident['title']}"
        
        body = NotificationTemplate.INCIDENT_CREATED.format(
            title=incident['title'],
            severity=incident['severity'],
            status=incident['status'],
            description=incident.get('description', 'N/A'),
            affected_services=', '.join(incident.get('affected_services', [])),
            created_at=incident.get('created_at', 'N/A')
        )
        
        results = {}
        for channel in channels:
            if channel not in recipients:
                continue
            
            recipient = recipients[channel]
            result = await self.send(
                channel,
                recipient,
                subject,
                body,
                metadata={
                    "incident_id": str(incident.get('id', 'N/A')),
                    "severity": incident['severity'],
                    "status": incident['status']
                }
            )
            results[channel] = result
        
        return results
    
    async def notify_incident_updated(
        self,
        incident: Dict[str, Any],
        update_message: str,
        channels: List[NotificationChannel],
        recipients: Dict[NotificationChannel, str]
    ) -> Dict[NotificationChannel, bool]:
        """Notify about incident update"""
        subject = f"[UPDATE] {incident['title']}"
        
        body = NotificationTemplate.INCIDENT_UPDATED.format(
            title=incident['title'],
            status=incident['status'],
            updated_message=update_message,
            updated_at=incident.get('updated_at', 'N/A')
        )
        
        results = {}
        for channel in channels:
            if channel not in recipients:
                continue
            
            result = await self.send(channel, recipients[channel], subject, body)
            results[channel] = result
        
        return results
    
    async def notify_incident_resolved(
        self,
        incident: Dict[str, Any],
        channels: List[NotificationChannel],
        recipients: Dict[NotificationChannel, str]
    ) -> Dict[NotificationChannel, bool]:
        """Notify about incident resolution"""
        subject = f"[RESOLVED] {incident['title']}"
        
        body = NotificationTemplate.INCIDENT_RESOLVED.format(
            title=incident['title'],
            duration=incident.get('resolution_time_minutes', 'N/A'),
            root_cause=incident.get('root_cause', 'N/A'),
            resolved_at=incident.get('resolved_at', 'N/A')
        )
        
        results = {}
        for channel in channels:
            if channel not in recipients:
                continue
            
            result = await self.send(channel, recipients[channel], subject, body)
            results[channel] = result
        
        return results
