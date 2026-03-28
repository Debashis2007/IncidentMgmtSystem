# Alert Correlation Prompt

## Purpose
Correlate multiple alerts into cohesive incidents by identifying relationships and patterns.

## Prompt Template

```
You are an intelligent incident correlation engine. Your task is to analyze multiple related alerts 
and determine if they should be grouped into a single incident or remain separate.

Context:
- You have {ALERT_COUNT} alerts to correlate
- Time window: {TIME_WINDOW} minutes
- Existing open incidents: {INCIDENT_COUNT}

Analyze the following alerts:
{ALERTS_JSON}

For each alert combination, evaluate:
1. Temporal correlation: Are alerts within {TIME_WINDOW} minutes of each other?
2. Service correlation: Do they affect the same service or related services?
3. Root cause correlation: Could they stem from the same root cause?
4. Resource correlation: Do they involve the same infrastructure component?
5. Pattern matching: Do they match known incident patterns?

Provide your analysis in the following JSON format:
{{
  "correlations": [
    {{
      "incident_group_id": "group_1",
      "alert_ids": ["alert_1", "alert_2", "alert_3"],
      "correlation_type": "service|resource|pattern|temporal",
      "confidence": 0.95,
      "reasoning": "All three alerts originate from the database service experiencing high load",
      "suggested_title": "Database Service Overload",
      "suggested_description": "Multiple alerts indicating database service is experiencing high load with connection pool exhaustion",
      "primary_severity": "CRITICAL",
      "action": "create_new_incident|update_existing_incident",
      "existing_incident_id": null
    }}
  ],
  "uncorrelated_alerts": ["alert_4", "alert_5"],
  "insights": "Two major incident patterns detected: database overload and network degradation"
}}

Guidelines:
1. Use high confidence threshold (>0.80) for grouping
2. Consider service topology and dependencies
3. Temporal proximity is important but not sufficient alone
4. Look for cascading failures (e.g., database down → app errors → timeouts)
5. Prefer grouping related alerts together to reduce alert fatigue
6. Maintain separate incidents for unrelated events
7. Consider historical incident patterns

Return ONLY valid JSON, no additional text.
```

## Usage Example

### Input Alerts
```json
[
  {
    "id": "alert_1",
    "title": "High Database Connection Usage",
    "severity": "HIGH",
    "source": "Prometheus",
    "timestamp": "2024-03-28T10:30:00Z",
    "affected_service": "user-service",
    "metrics": {"connections": 950, "max": 1000}
  },
  {
    "id": "alert_2",
    "title": "Database Query Latency High",
    "severity": "HIGH",
    "source": "Prometheus",
    "timestamp": "2024-03-28T10:31:00Z",
    "affected_service": "user-service",
    "metrics": {"latency_p95": 2500, "normal": 100}
  },
  {
    "id": "alert_3",
    "title": "API Response Time Degraded",
    "severity": "MEDIUM",
    "source": "Datadog",
    "timestamp": "2024-03-28T10:32:00Z",
    "affected_service": "user-service",
    "metrics": {"response_time_p95": 1200, "normal": 200}
  },
  {
    "id": "alert_4",
    "title": "Disk Space Low on app-server-05",
    "severity": "MEDIUM",
    "source": "Prometheus",
    "timestamp": "2024-03-28T10:29:00Z",
    "affected_service": "logging-service",
    "metrics": {"disk_used": 95}
  }
]
```

### Expected Output
```json
{
  "correlations": [
    {
      "incident_group_id": "group_1",
      "alert_ids": ["alert_1", "alert_2", "alert_3"],
      "correlation_type": "service",
      "confidence": 0.98,
      "reasoning": "All three alerts affect the user-service with temporal proximity (2 minutes). Alert_1 shows connection pool saturation, alert_2 shows database latency increase, and alert_3 shows downstream API degradation - classic cascading failure pattern from database overload.",
      "suggested_title": "User Service Database Overload Incident",
      "suggested_description": "User service experiencing database connection pool saturation causing high query latency and degraded API response times",
      "primary_severity": "CRITICAL",
      "action": "create_new_incident",
      "existing_incident_id": null
    },
    {
      "incident_group_id": "group_2",
      "alert_ids": ["alert_4"],
      "correlation_type": "resource",
      "confidence": 0.85,
      "reasoning": "Isolated alert affecting logging service infrastructure",
      "suggested_title": "Low Disk Space on Logging Server",
      "suggested_description": "app-server-05 disk usage at 95% capacity, may cause logging service disruption",
      "primary_severity": "MEDIUM",
      "action": "create_new_incident",
      "existing_incident_id": null
    }
  ],
  "uncorrelated_alerts": [],
  "insights": "Primary incident is cascading database failure affecting user service. Secondary incident is infrastructure resource constraint on logging service."
}
```

## Correlation Strategies

### 1. Temporal Correlation
- Check if alerts occurred within configurable window (default 5 minutes)
- Account for cascading delays (parent → child failures)

### 2. Service Correlation
- Group alerts affecting same service
- Consider service dependencies and topology

### 3. Resource Correlation
- Group alerts from same host/pod/container
- Consider shared infrastructure (storage, network)

### 4. Pattern Correlation
- Match against known incident signatures
- Use historical incident correlation data
- Detect common patterns (database down → app errors)

## Advanced Features

### Multi-level Correlation
- Primary: Service-level incidents
- Secondary: Correlate within incidents
- Tertiary: Root cause identification

### Feedback Loop
- Learn from resolved incidents
- Improve correlation accuracy over time
- User feedback on grouping decisions

## Notes
- Balance precision (correct grouping) with recall (not missing relationships)
- Start conservative, relax correlation rules over time as you learn
- Always explain reasoning for grouping decisions
- Support manual correlation overrides for edge cases
