# Root Cause Analysis Prompt

## Purpose
Perform deep root cause analysis on incidents to identify underlying issues.

## Prompt Template

```
You are an expert incident investigation system specializing in root cause analysis (RCA). 
Your task is to analyze an incident and identify the underlying root cause(s).

Incident Information:
{INCIDENT_DETAILS}

Timeline of Events:
{TIMELINE}

Related Metrics and Logs:
{METRICS_AND_LOGS}

System Topology:
{SYSTEM_TOPOLOGY}

Historical Context:
{HISTORICAL_CONTEXT}

Perform a comprehensive root cause analysis and provide your findings in the following JSON format:
{{
  "root_cause_analysis": {{
    "primary_root_causes": [
      {{
        "cause": "Specific root cause identified",
        "confidence": 0.92,
        "evidence": [
          "Supporting evidence 1",
          "Supporting evidence 2"
        ],
        "affected_layers": ["Database", "Application"],
        "start_time": "2024-03-28T10:15:00Z",
        "end_time": "2024-03-28T10:45:00Z"
      }}
    ],
    "contributing_factors": [
      {{
        "factor": "Contributing factor",
        "impact": "High|Medium|Low",
        "relationship_to_root_cause": "How this contributed"
      }}
    ],
    "failure_chain": "Description of how failures cascaded",
    "why_it_happened": "Explanation of why the root cause occurred"
  }},
  "impact_analysis": {{
    "direct_impact": "What was directly affected",
    "indirect_impact": "What was affected as a result",
    "propagation_path": "How the issue propagated through the system",
    "blast_radius": "Services and infrastructure affected",
    "duration": "How long the incident lasted",
    "data_affected": "Any data implications"
  }},
  "prevention_analysis": {{
    "prevention_measures": [
      {{
        "measure": "Specific prevention measure",
        "prevents": "How this prevents recurrence",
        "implementation_effort": "High|Medium|Low",
        "estimated_time": "Implementation time estimate"
      }}
    ],
    "monitoring_gaps": [
      "Gap in monitoring/alerting that allowed this to occur"
    ],
    "architectural_issues": [
      "Underlying architectural problems"
    ]
  }},
  "timeline_analysis": {{
    "detection_time": "When the incident was first detected",
    "detection_delay": "How long after root cause started",
    "mttr": "Time to resolution",
    "detection_failure_points": "Why it wasn't detected sooner"
  }},
  "similar_incidents": [
    {{
      "incident_id": "Previous incident ID",
      "date": "Date of previous incident",
      "description": "Brief description",
      "was_rca_done": true,
      "lessons_learned": "What was learned",
      "why_recurred": "Why this is happening again"
    }}
  ],
  "recommendations": {{
    "immediate_actions": [
      "What to do right now"
    ],
    "short_term_fixes": [
      {{
        "fix": "Quick fix description",
        "priority": "High|Medium|Low",
        "implementation_time": "Hours/Days",
        "cost": "Estimated cost"
      }}
    ],
    "long_term_solutions": [
      {{
        "solution": "Long-term solution",
        "priority": "High|Medium|Low",
        "implementation_time": "Weeks/Months",
        "cost": "Estimated cost",
        "prevents_similar": "How this prevents similar incidents"
      }}
    ]
  }},
  "confidence_level": 0.85,
  "confidence_explanation": "Explanation of confidence level and any uncertainties",
  "areas_for_further_investigation": [
    "Areas that need more investigation"
  ]
}}

Analysis Guidelines:
1. Distinguish between root cause and symptoms
2. Look for systemic issues, not just immediate triggers
3. Consider the "Five Whys" technique
4. Identify why monitoring/alerting failed to catch this
5. Examine if this is a repeat of a past incident
6. Look for architectural weaknesses
7. Consider human factors and operational procedures
8. Be thorough but realistic about what can be determined

Return ONLY valid JSON, no additional text.
```

## Usage Example

### Input
```json
{
  "incident_details": {
    "id": "INC-2024-0156",
    "title": "User Service Database Overload Incident",
    "created_at": "2024-03-28T10:30:00Z",
    "resolved_at": "2024-03-28T11:15:00Z"
  },
  "timeline": [
    {
      "timestamp": "2024-03-28T10:10:00Z",
      "event": "Deployment of user-service v2.5.1 completed"
    },
    {
      "timestamp": "2024-03-28T10:15:00Z",
      "event": "Spike in database connection requests noticed in metrics"
    },
    {
      "timestamp": "2024-03-28T10:25:00Z",
      "event": "Alert: Database connection pool usage > 90%"
    },
    {
      "timestamp": "2024-03-28T10:30:00Z",
      "event": "Incident created, on-call engineer paged"
    },
    {
      "timestamp": "2024-03-28T10:45:00Z",
      "event": "Team identified inefficient database queries in new deployment"
    },
    {
      "timestamp": "2024-03-28T11:00:00Z",
      "event": "Rollback of user-service to v2.5.0 initiated"
    },
    {
      "timestamp": "2024-03-28T11:15:00Z",
      "event": "Service restored to normal operation"
    }
  ],
  "metrics": {
    "db_connections": "900-950 (max 1000) during incident, 200-300 normally",
    "query_latency_p95": "2.5s (normally 100ms)",
    "api_response_time": "1.2s (normally 200ms)",
    "db_cpu": "95% (normally 30%)"
  }
}
```

### Expected Output
```json
{
  "root_cause_analysis": {
    "primary_root_causes": [
      {
        "cause": "N+1 query problem introduced in user-service v2.5.1 causing excessive database round trips",
        "confidence": 0.95,
        "evidence": [
          "Spike in database connections coincides exactly with deployment of v2.5.1",
          "Code review of v2.5.1 reveals new loop with nested database queries",
          "Query logs show 50x increase in SELECT queries for user profile data",
          "Immediate resolution upon rollback to v2.5.0"
        ],
        "affected_layers": ["Application", "Database"],
        "start_time": "2024-03-28T10:10:00Z",
        "end_time": "2024-03-28T11:15:00Z"
      },
      {
        "cause": "Insufficient connection pool capacity for deployed service version (pool size unchanged from v2.4)",
        "confidence": 0.80,
        "evidence": [
          "Connection pool configured for old application concurrency patterns",
          "v2.5.1 introduced concurrent request handling that requires more connections",
          "No performance testing done on new deployment before production release"
        ],
        "affected_layers": ["Database", "Infrastructure"],
        "start_time": "2024-03-28T10:10:00Z",
        "end_time": "2024-03-28T11:15:00Z"
      }
    ],
    "contributing_factors": [
      {
        "factor": "Lack of pre-production performance testing",
        "impact": "High",
        "relationship_to_root_cause": "Would have caught the N+1 query problem before production release"
      },
      {
        "factor": "No database query change review in code review process",
        "impact": "High",
        "relationship_to_root_cause": "Code reviewers missed the inefficient query patterns"
      },
      {
        "factor": "Delayed alerting on connection pool usage",
        "impact": "Medium",
        "relationship_to_root_cause": "15-minute delay from deployment to alert allowed cascade to develop"
      }
    ],
    "failure_chain": "New deployment introduced N+1 query pattern → Each user request triggered 50+ database queries → Connection pool quickly exhausted → New connections queued and timed out → Database CPU maxed out → Cascading failures in dependent services",
    "why_it_happened": "Developer optimized for code readability and reduced ORM complexity in refactoring, unaware that the new pattern would cause N+1 queries under load. No performance review occurred during code review process."
  },
  "impact_analysis": {
    "direct_impact": "User-service completely unable to serve requests due to database unavailability",
    "indirect_impact": "All services depending on user-service (profile-service, recommendation-service, etc.) degraded or failed",
    "propagation_path": "Database exhaustion → user-service unavailability → API client timeouts → downstream service failures → customer-facing service degradation",
    "blast_radius": "All 5 customer-facing services impacted, affecting 50,000+ active users",
    "duration": "65 minutes (10:10 - 11:15)",
    "data_affected": "No data corruption, but requests during incident were lost"
  },
  "prevention_analysis": {
    "prevention_measures": [
      {
        "measure": "Implement mandatory performance testing for all deployments affecting critical paths",
        "prevents": "N+1 query problems and connection pool exhaustion would be caught in performance tests",
        "implementation_effort": "Medium",
        "estimated_time": "2-3 weeks to set up automated performance testing framework"
      },
      {
        "measure": "Add database query change review checklist to code review process",
        "prevents": "ORM query patterns would be reviewed for potential N+1 issues",
        "implementation_effort": "Low",
        "estimated_time": "2 days"
      },
      {
        "measure": "Implement query monitoring and alerting for anomalous query patterns",
        "prevents": "Would detect unusual query volume spikes in < 1 minute",
        "implementation_effort": "High",
        "estimated_time": "3-4 weeks"
      },
      {
        "measure": "Increase default database connection pool size and add adaptive pooling",
        "prevents": "More resilience to query spikes, better handling of load",
        "implementation_effort": "Low",
        "estimated_time": "1 week"
      }
    ],
    "monitoring_gaps": [
      "No monitoring of individual query performance trends",
      "No alerting on unusual connection pool growth patterns (10% per minute)",
      "No automated performance regression detection",
      "Insufficient granularity in application metrics"
    ],
    "architectural_issues": [
      "Single point of failure: database is bottleneck for all services",
      "No circuit breaker pattern in services calling database",
      "Inadequate connection pooling strategy",
      "Lack of query optimization culture and tools"
    ]
  },
  "timeline_analysis": {
    "detection_time": "2024-03-28T10:25:00Z",
    "detection_delay": "15 minutes after root cause started",
    "mttr": "65 minutes",
    "detection_failure_points": "Threshold-based alerting only fires at 90%, missing exponential growth phase; No query volume monitoring; No application-level query latency tracking"
  },
  "similar_incidents": [
    {
      "incident_id": "INC-2024-0089",
      "date": "2024-02-15",
      "description": "Similar N+1 query issue in profile-service after code refactoring",
      "was_rca_done": true,
      "lessons_learned": "Code refactoring can introduce performance regressions; performance testing is critical",
      "why_recurred": "Lessons learned not broadly communicated; no mandatory performance testing policy in place; different team may not have been aware of previous incident"
    }
  ],
  "recommendations": {
    "immediate_actions": [
      "Rollback user-service to v2.5.0 (completed)",
      "Page on-call DBA to review recent database configuration changes (completed)",
      "Notify all teams of incident and investigation findings"
    ],
    "short_term_fixes": [
      {
        "fix": "Add database query review checklist to code review process",
        "priority": "High",
        "implementation_time": "2 days",
        "cost": "Low"
      },
      {
        "fix": "Implement query volume alerting at 30% increase per minute",
        "priority": "High",
        "implementation_time": "3 days",
        "cost": "Low"
      },
      {
        "fix": "Increase database connection pool size from 1000 to 1500",
        "priority": "Medium",
        "implementation_time": "1 week",
        "cost": "Minimal"
      }
    ],
    "long_term_solutions": [
      {
        "solution": "Build automated performance testing framework with load testing for all service deployments",
        "priority": "High",
        "implementation_time": "6-8 weeks",
        "cost": "Medium (infrastructure + tooling)",
        "prevents_similar": "Will catch N+1 queries, connection exhaustion, and other performance regressions before production"
      },
      {
        "solution": "Implement query optimization monitoring and anomaly detection using ML",
        "priority": "High",
        "implementation_time": "8-10 weeks",
        "cost": "Medium",
        "prevents_similar": "Will proactively alert on query pattern changes and regressions"
      },
      {
        "solution": "Introduce circuit breaker and bulkhead patterns in all database access layers",
        "priority": "Medium",
        "implementation_time": "4-6 weeks",
        "cost": "Low",
        "prevents_similar": "Limits cascading failures; isolates failing services; allows graceful degradation"
      }
    ]
  },
  "confidence_level": 0.92,
  "confidence_explanation": "High confidence in the primary root cause (N+1 query problem) due to strong correlation with deployment timing and immediate resolution on rollback. Confidence in contributing factors also high based on clear evidence. Some uncertainty around architectural implications as full system design review not completed.",
  "areas_for_further_investigation": [
    "Why was the N+1 query problem not caught in code review?",
    "Was there any load testing done before v2.5.1 deployment?",
    "Are there other latent N+1 query problems in other services?",
    "What is the organization's deployment process and stage gates?",
    "How is performance testing currently being done?"
  ]
}
```

## RCA Framework

### Five Whys Technique
1. Why did connections pool get exhausted? → Too many queries
2. Why too many queries? → N+1 query problem in new code
3. Why was N+1 problem not caught? → No performance testing
4. Why no performance testing? → Process not established
5. Why process not established? → Lack of visibility into importance

### Investigation Areas
- Code changes in deployment
- Infrastructure changes
- Configuration changes
- External dependency changes
- Traffic pattern changes
- Environmental factors

## Notes
- Distinguish between root cause (why it happened) and immediate cause (what triggered it)
- Look for systemic issues, not just today's symptom
- Consider organizational/process factors, not just technical
- Be honest about confidence levels
- Identify why this wasn't caught earlier
