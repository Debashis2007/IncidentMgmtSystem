"""
Pydantic schemas for API requests/responses
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum


# Enums
class AlertSeverityEnum(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class AlertStatusEnum(str, Enum):
    NEW = "NEW"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    SUPPRESSED = "SUPPRESSED"


class IncidentSeverityEnum(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class IncidentStatusEnum(str, Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


# Alert Schemas
class AlertCreate(BaseModel):
    """Schema for creating an alert"""
    source: str
    source_id: str
    title: str
    description: Optional[str] = None
    severity: AlertSeverityEnum
    category: Optional[str] = None
    affected_service: Optional[List[str]] = None
    affected_component: Optional[str] = None
    tags: Optional[List[str]] = None
    metrics: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    remediation_hints: Optional[List[str]] = None


class AlertUpdate(BaseModel):
    """Schema for updating an alert"""
    status: Optional[AlertStatusEnum] = None
    severity: Optional[AlertSeverityEnum] = None
    description: Optional[str] = None


class AlertResponse(BaseModel):
    """Schema for alert response"""
    id: UUID
    source: str
    title: str
    description: Optional[str]
    severity: AlertSeverityEnum
    status: AlertStatusEnum
    category: Optional[str]
    affected_service: Optional[List[str]]
    tags: Optional[List[str]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Incident Schemas
class IncidentCreate(BaseModel):
    """Schema for creating an incident"""
    title: str
    description: Optional[str] = None
    severity: IncidentSeverityEnum
    category: Optional[str] = None
    affected_services: Optional[List[str]] = None


class IncidentUpdate(BaseModel):
    """Schema for updating an incident"""
    status: Optional[IncidentStatusEnum] = None
    severity: Optional[IncidentSeverityEnum] = None
    assigned_to: Optional[str] = None
    description: Optional[str] = None
    root_cause: Optional[str] = None


class IncidentEventResponse(BaseModel):
    """Schema for incident event response"""
    id: UUID
    event_type: str
    message: str
    actor: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class IncidentRecommendationResponse(BaseModel):
    """Schema for incident recommendation response"""
    id: UUID
    priority: str
    recommendation: str
    description: Optional[str]
    estimated_time: Optional[str]
    risk_level: Optional[str]
    status: str
    
    class Config:
        from_attributes = True


class IncidentAnalysisResponse(BaseModel):
    """Schema for incident analysis response"""
    id: UUID
    analysis_type: str
    model_used: str
    confidence_score: Optional[float]
    response_json: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True


class IncidentResponse(BaseModel):
    """Schema for incident response"""
    id: UUID
    title: str
    description: Optional[str]
    severity: IncidentSeverityEnum
    status: IncidentStatusEnum
    category: Optional[str]
    affected_services: Optional[List[str]]
    root_cause: Optional[str]
    assigned_to: Optional[str]
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    alert_count: Optional[int] = None

    class Config:
        from_attributes = True


class IncidentDetailResponse(IncidentResponse):
    """Detailed incident response with related data"""
    alerts: Optional[List[AlertResponse]] = None
    events: Optional[List[IncidentEventResponse]] = None
    analyses: Optional[List[IncidentAnalysisResponse]] = None
    recommendations: Optional[List[IncidentRecommendationResponse]] = None


# Analysis Request/Response
class AnalysisRequest(BaseModel):
    """Request to trigger analysis on an incident"""
    analysis_type: str  # classification, root_cause, recommendation


class AnalysisResponse(BaseModel):
    """Response from analysis request"""
    analysis_id: UUID
    analysis_type: str
    status: str  # processing, completed, failed
    confidence_score: Optional[float]
    results: Optional[Dict[str, Any]]


# Correlation Request/Response
class AlertCorrelationRequest(BaseModel):
    """Request to correlate alerts into incidents"""
    alert_ids: List[UUID]
    create_incident: bool = True


class AlertCorrelationResponse(BaseModel):
    """Response from alert correlation"""
    incident_id: Optional[UUID]
    correlated_alerts: List[UUID]
    message: str


# Health and Status
class HealthResponse(BaseModel):
    """System health check response"""
    status: str  # healthy, degraded, unhealthy
    version: str
    timestamp: datetime
    components: Dict[str, str]


class StatsResponse(BaseModel):
    """System statistics response"""
    total_incidents: int
    open_incidents: int
    total_alerts: int
    avg_mttr_minutes: Optional[float]
    incident_stats: Dict[str, Any]


# Pagination
class PaginatedResponse(BaseModel):
    """Generic paginated response"""
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


# Error Response
class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    message: str
    status_code: int
    timestamp: datetime
