# Incident Classification Prompt

## Purpose
Automatically classify incidents into categories and determine severity/impact levels.

## Prompt Template

```
You are an incident classification system. Your task is to analyze incident details and classify 
them into appropriate categories with severity and impact assessment.

Incident Details:
{INCIDENT_DETAILS}

Related Alerts:
{RELATED_ALERTS}

Historical Context:
- Similar incidents in past 30 days: {SIMILAR_COUNT}
- Most common causes: {COMMON_CAUSES}
- Average MTTR for this category: {AVG_MTTR}

Classify this incident by providing analysis in the following JSON format:
{{
  "classification": {{
    "primary_category": "Database|Network|Application|Infrastructure|Security|Cloud|Third-party|Unknown",
    "subcategory": "specific subcategory",
    "severity": "CRITICAL|HIGH|MEDIUM|LOW",
    "impact_level": "Full Service Down|Partial Degradation|Intermittent Issues|No User Impact",
    "affected_service_count": 2,
    "estimated_users_impacted": 10000,
    "business_impact": "High|Medium|Low|Unknown"
  }},
  "analysis": {{
    "root_cause_hypothesis": "Most likely root cause based on alert patterns",
    "contributing_factors": ["factor1", "factor2"],
    "similar_past_incidents": [
      {{
        "incident_id": "INC-2024-0145",
        "title": "Similar incident title",
        "resolution_time": "45 minutes",
        "resolution_method": "Restarted database service"
      }}
    ],
    "pattern_detected": "Known incident pattern or new pattern",
    "escalation_required": false,
    "escalation_reason": null
  }},
  "recommendations": {{
    "immediate_actions": [
      "Action to take immediately",
      "Check database connection pool status"
    ],
    "investigation_steps": [
      "Check application logs for errors",
      "Review database performance metrics"
    ],
    "possible_resolutions": [
      {{
        "action": "Restart database service",
        "likelihood": 0.8,
        "risk_level": "Low",
        "estimated_time": "5 minutes"
      }},
      {{
        "action": "Scale up database instance",
        "likelihood": 0.6,
        "risk_level": "Medium",
        "estimated_time": "15 minutes"
      }}
    ]
  }},
  "confidence_scores": {{
    "classification": 0.92,
    "severity": 0.88,
    "root_cause": 0.75
  }},
  "additional_context": "Any other relevant information"
}}

Classification Guidelines:
1. Be precise with category selection
2. Assess actual impact on users/services
3. Consider business criticality of affected services
4. Reference similar past incidents for context
5. Provide actionable recommendations
6. Flag if escalation is needed
7. Assign confidence scores honestly

Return ONLY valid JSON, no additional text.
```

## Usage Example

### Input
```json
{
  "incident_details": {
    "title": "User Service Database Overload Incident",
    "description": "User service experiencing database connection pool saturation causing high query latency and degraded API response times",
    "severity": "CRITICAL",
    "affected_services": ["user-service", "profile-service"],
    "created_at": "2024-03-28T10:30:00Z"
  },
  "related_alerts": [
    {
      "title": "High Database Connection Usage",
      "metrics": {"connections": 950, "max": 1000}
    },
    {
      "title": "Database Query Latency High",
      "metrics": {"latency_p95": 2500, "normal": 100}
    },
    {
      "title": "API Response Time Degraded",
      "metrics": {"response_time_p95": 1200, "normal": 200}
    }
  ],
  "similar_count": 3,
  "common_causes": ["High traffic spike", "Long-running queries", "Connection leak"]
}
```

### Expected Output
```json
{
  "classification": {
    "primary_category": "Database",
    "subcategory": "Connection Pool Exhaustion",
    "severity": "CRITICAL",
    "impact_level": "Full Service Down",
    "affected_service_count": 2,
    "estimated_users_impacted": 50000,
    "business_impact": "High"
  },
  "analysis": {
    "root_cause_hypothesis": "Database connection pool exhaustion due to increased traffic or slow query processing, causing cascading failures in dependent services",
    "contributing_factors": [
      "High volume of incoming requests",
      "Slow database queries causing connection holdups",
      "Possible memory leak in database driver"
    ],
    "similar_past_incidents": [
      {
        "incident_id": "INC-2024-0142",
        "title": "Database Connection Pool Exhaustion - March 15",
        "resolution_time": "32 minutes",
        "resolution_method": "Optimized slow queries and restarted connection pool"
      },
      {
        "incident_id": "INC-2024-0089",
        "title": "User Service DB Overload - February 28",
        "resolution_time": "48 minutes",
        "resolution_method": "Scaled database instance and updated query indexes"
      }
    ],
    "pattern_detected": "Known pattern: High traffic → Connection exhaustion → Cascading failures",
    "escalation_required": true,
    "escalation_reason": "Critical impact on core user-facing services affecting 50K+ users"
  },
  "recommendations": {
    "immediate_actions": [
      "Check database connection pool current state",
      "Review active queries for long-running processes",
      "Check for any recent deployments to user-service or database",
      "Monitor real-time traffic to database"
    ],
    "investigation_steps": [
      "Query PostgreSQL pg_stat_statements for slow queries",
      "Check application logs for connection timeout errors",
      "Review database query plans for recently slow queries",
      "Analyze traffic patterns for anomalies"
    ],
    "possible_resolutions": [
      {
        "action": "Kill long-running queries and increase connection timeout",
        "likelihood": 0.7,
        "risk_level": "Low",
        "estimated_time": "5 minutes"
      },
      {
        "action": "Restart database service (with read-only failover prepared)",
        "likelihood": 0.8,
        "risk_level": "Medium",
        "estimated_time": "10 minutes"
      },
      {
        "action": "Scale up database instance and optimize queries",
        "likelihood": 0.6,
        "risk_level": "High",
        "estimated_time": "30 minutes"
      },
      {
        "action": "Implement query caching or circuit breaker pattern",
        "likelihood": 0.9,
        "risk_level": "Medium",
        "estimated_time": "2 hours"
      }
    ]
  },
  "confidence_scores": {
    "classification": 0.95,
    "severity": 0.92,
    "root_cause": 0.82
  },
  "additional_context": "This is the 3rd similar incident in 2 weeks. Consider implementing automatic query optimization or connection pooling improvements in the database layer."
}
```

## Categories

### Database
- Connection pool exhaustion
- Query performance degradation
- Lock conflicts
- Storage issues
- Replication failures

### Network
- Connectivity issues
- DNS resolution failures
- Load balancer errors
- Network congestion
- VPN/Firewall issues

### Application
- Memory leaks
- Thread pool exhaustion
- Unhandled exceptions
- Deployment issues
- Configuration errors

### Infrastructure
- High CPU/Memory usage
- Disk space issues
- Host unavailability
- Container failures
- Service crashes

### Security
- DDoS attacks
- Unauthorized access attempts
- Certificate expiration
- Vulnerability exploitation
- Data exfiltration

### Cloud
- Cloud provider outages
- Quota exceeded
- IAM policy issues
- Service account issues
- Region failures

### Third-party
- External API failures
- SaaS service outages
- Vendor issues
- Integration failures

## Notes
- Update category mappings based on feedback
- Continuously improve confidence scores with feedback
- Use historical data to validate classifications
- Support manual classification overrides
