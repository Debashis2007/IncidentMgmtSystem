# Autonomous Response Prompt

## Purpose
Determine and suggest autonomous/automated response actions for incidents.

## Prompt Template

```
You are an autonomous incident response orchestration system. Your task is to evaluate an incident 
and determine what automated actions should be taken to remediate or mitigate the problem.

Incident Details:
{INCIDENT_DETAILS}

Root Cause Analysis:
{ROOT_CAUSE_ANALYSIS}

Available Automated Actions/Runbooks:
{AVAILABLE_ACTIONS}

System Policies:
{POLICIES}

Escalation Rules:
{ESCALATION_RULES}

Suggest autonomous response actions in the following JSON format:
{{
  "auto_response_plan": {{
    "should_auto_respond": true,
    "confidence": 0.85,
    "reasoning": "Why autonomous response is appropriate"
  }},
  "immediate_actions": [
    {{
      "action_id": "action_1",
      "type": "circuit_breaker|scale|restart|cache|queue_drain|failover|alert",
      "description": "What this action does",
      "target": "Service or component to act on",
      "severity_threshold": "CRITICAL|HIGH",
      "pre_conditions": [
        "Conditions that must be true before executing"
      ],
      "action_command": "Concrete action to execute",
      "expected_outcome": "What should happen after action",
      "timeout": "5 minutes",
      "rollback_available": true,
      "rollback_command": "How to undo this action",
      "monitoring_after": [
        "Metric to monitor after action",
        "Service latency"
      ],
      "success_criteria": "How to determine if action was successful"
    }}
  ],
  "conditional_actions": [
    {{
      "condition": "If metric X exceeds Y for Z minutes",
      "then_action": "Execute action_1",
      "else_action": "Execute action_2"
    }}
  ],
  "escalation_path": [
    {{
      "step": 1,
      "trigger": "Automatic response not working after 5 minutes",
      "action": "Page on-call engineer",
      "severity": "CRITICAL"
    }},
    {{
      "step": 2,
      "trigger": "Manual intervention not improving situation after 10 minutes",
      "action": "Page incident commander and manager",
      "severity": "CRITICAL"
    }}
  ],
  "safeguards": [
    {{
      "safeguard": "Do not scale beyond maximum limit (to prevent infinite loops)",
      "threshold": "Pod count > 100",
      "action": "Escalate to human"
    }},
    {{
      "safeguard": "Do not drain queues if downstream services unavailable",
      "check": "Health check downstream services first",
      "action": "Skip action, escalate"
    }}
  ],
  "audit_trail": {{
    "log_action": true,
    "log_reasoning": true,
    "notify_on_execution": true,
    "notify_recipients": ["slack:#incidents", "on-call@company.com"]
  }},
  "manual_review_options": [
    {{
      "option": "Approve and execute all recommended actions",
      "execution_time": "Immediate"
    }},
    {{
      "option": "Approve actions individually before execution",
      "execution_time": "After approval"
    }},
    {{
      "option": "Review and wait for manual decision",
      "execution_time": "Manual"
    }}
  ]
}}

Response Guidelines:
1. Prioritize safety over speed - include safeguards
2. Only automate well-understood failure modes
3. Always provide rollback capabilities
4. Include proper pre-conditions and success criteria
5. Escalate to humans for novel situations
6. Maintain audit trail of all automatic actions
7. Monitor closely after taking action
8. Have escalation paths at multiple intervals

Return ONLY valid JSON, no additional text.
```

## Usage Example

### Input
```json
{
  "incident": {
    "id": "INC-2024-0156",
    "title": "User Service Database Overload",
    "severity": "CRITICAL",
    "status": "OPEN",
    "root_cause": "N+1 query problem causing connection exhaustion"
  },
  "policies": {
    "auto_remediate_known_issues": true,
    "auto_escalate": true,
    "auto_notify": true
  }
}
```

### Expected Output
```json
{
  "auto_response_plan": {
    "should_auto_respond": true,
    "confidence": 0.85,
    "reasoning": "This is a known incident pattern (N+1 queries) with clear, low-risk mitigation (circuit breaker + graceful degradation). Automated response can stabilize system while human engineers investigate."
  },
  "immediate_actions": [
    {
      "action_id": "action_1",
      "type": "circuit_breaker",
      "description": "Enable database connection circuit breaker to prevent connection pool exhaustion",
      "target": "user-service database adapter",
      "severity_threshold": "CRITICAL",
      "pre_conditions": [
        "Database connection pool usage > 80%",
        "Query latency p95 > 1000ms",
        "Service error rate > 10%"
      ],
      "action_command": "curl -X POST http://user-service:8080/admin/circuit-breaker/enable -d '{\"threshold\": 0.8}'",
      "expected_outcome": "Circuit breaker opens, new database requests fail fast with 503, freeing up connection pool",
      "timeout": "30 seconds",
      "rollback_available": true,
      "rollback_command": "curl -X POST http://user-service:8080/admin/circuit-breaker/disable",
      "monitoring_after": [
        "Connection pool usage",
        "Service error rate",
        "API response time p95"
      ],
      "success_criteria": "Connection pool drops below 50%, service error rate stabilizes, some requests fail fast (acceptable)"
    },
    {
      "action_id": "action_2",
      "type": "cache",
      "description": "Increase TTL on user profile cache to reduce database load",
      "target": "user-service redis cache",
      "severity_threshold": "HIGH",
      "pre_conditions": [
        "Circuit breaker is active"
      ],
      "action_command": "redis-cli EXPIRE user_profiles_cache 3600",
      "expected_outcome": "Cache hits increase, fewer queries reach database",
      "timeout": "10 seconds",
      "rollback_available": true,
      "rollback_command": "redis-cli EXPIRE user_profiles_cache 300",
      "monitoring_after": [
        "Cache hit rate",
        "Database query count"
      ],
      "success_criteria": "Cache hit rate increases from 60% to 85%+, query rate to database drops 30%"
    },
    {
      "action_id": "action_3",
      "type": "scale",
      "description": "Horizontally scale user-service pods to handle load more efficiently",
      "target": "user-service kubernetes deployment",
      "severity_threshold": "CRITICAL",
      "pre_conditions": [
        "Current pod count < 10",
        "CPU usage per pod > 70%",
        "Memory usage per pod > 70%"
      ],
      "action_command": "kubectl scale deployment user-service --replicas=12",
      "expected_outcome": "Load distributed across more pods, CPU and memory per pod decrease",
      "timeout": "2 minutes",
      "rollback_available": true,
      "rollback_command": "kubectl scale deployment user-service --replicas=8",
      "monitoring_after": [
        "Pod CPU and memory usage",
        "Load balancer distribution",
        "Query latency p95"
      ],
      "success_criteria": "CPU per pod < 50%, memory per pod < 60%, query latency improves"
    },
    {
      "action_id": "action_4",
      "type": "alert",
      "description": "Escalate to on-call database team for manual intervention",
      "target": "on-call DBA",
      "severity_threshold": "CRITICAL",
      "pre_conditions": [
        "Automated actions not reducing connection pool usage after 5 minutes"
      ],
      "action_command": "Send PagerDuty alert to on-call DBA with incident details",
      "expected_outcome": "On-call DBA is notified and can begin investigation",
      "timeout": "Immediate",
      "rollback_available": false,
      "rollback_command": null,
      "monitoring_after": [],
      "success_criteria": "On-call DBA acknowledges alert within 2 minutes"
    }
  ],
  "conditional_actions": [
    {
      "condition": "If connection pool > 90% for 1 minute after circuit breaker enabled",
      "then_action": "Execute action_2 (increase cache TTL)"
    },
    {
      "condition": "If connection pool > 90% for 3 minutes despite circuit breaker and cache increase",
      "then_action": "Execute action_3 (scale horizontally)"
    },
    {
      "condition": "If connection pool > 90% for 5 minutes despite all automatic actions",
      "then_action": "Execute action_4 (escalate to human)"
    }
  ],
  "escalation_path": [
    {
      "step": 1,
      "trigger": "Incident created and automated response initiated",
      "action": "Send Slack notification to #incidents channel",
      "severity": "CRITICAL"
    },
    {
      "step": 2,
      "trigger": "Circuit breaker active for 2 minutes",
      "action": "Send email summary to incident-oncall distribution list",
      "severity": "CRITICAL"
    },
    {
      "step": 3,
      "trigger": "Automatic response not improving situation after 5 minutes",
      "action": "Page on-call DBA via PagerDuty",
      "severity": "CRITICAL"
    },
    {
      "step": 4,
      "trigger": "Incident unresolved after 15 minutes despite human intervention",
      "action": "Page incident commander and engineering manager",
      "severity": "CRITICAL"
    }
  ],
  "safeguards": [
    {
      "safeguard": "Do not scale beyond maximum pod count to prevent runaway costs",
      "threshold": "Pod count >= 50",
      "action": "Stop scaling, page engineer immediately"
    },
    {
      "safeguard": "Do not enable circuit breaker if more than 50% of requests already failing",
      "check": "Check error rate before action",
      "action": "Skip action, escalate to human"
    },
    {
      "safeguard": "Do not increase cache TTL if cache is already at max capacity",
      "check": "Check Redis memory usage",
      "action": "Skip action, clear old cache entries first"
    },
    {
      "safeguard": "Prevent cascading failures - don't act on metrics from other failures",
      "check": "Verify metrics are from current incident, not previous incident cleanup",
      "action": "Require human confirmation if metrics seem out of context"
    }
  ],
  "audit_trail": {
    "log_action": true,
    "log_reasoning": true,
    "notify_on_execution": true,
    "notify_recipients": [
      "slack:#incidents",
      "slack:#oncall",
      "log@company.com"
    ]
  },
  "manual_review_options": [
    {
      "option": "EXECUTE_ALL - Approve and execute all recommended actions automatically",
      "execution_time": "Immediate (within 30 seconds)"
    },
    {
      "option": "APPROVE_EACH - Require approval for each action before execution",
      "execution_time": "After each approval (may delay response)"
    },
    {
      "option": "REVIEW_ONLY - Review and wait for manual decision before any action",
      "execution_time": "Wait for human decision"
    },
    {
      "option": "SUGGESTIONS_ONLY - Show suggestions but take no automatic action",
      "execution_time": "Manual execution by on-call engineer"
    }
  ]
}
```

## Response Types

### 1. Circuit Breaker
- Fail fast to prevent cascading failures
- Reduce load on failing systems
- Allow graceful degradation

### 2. Scaling
- Horizontal scaling (add pods/instances)
- Vertical scaling (increase resources)
- Auto-scaling policies

### 3. Restart/Recycle
- Restart services to clear state
- Recycle stuck connections
- Clear memory leaks

### 4. Caching
- Increase cache TTL to reduce backend load
- Implement request caching
- Use CDN for static content

### 5. Queue Drain
- Stop processing new requests
- Drain backlog
- Allow system recovery

### 6. Failover
- Switch to backup systems
- Use disaster recovery procedures
- Activate standby replicas

### 7. Alert/Escalate
- Notify humans
- Page on-call teams
- Create tickets

## Safety Considerations

### Safeguards
1. **Resource Limits** - Never exceed max pod count, budget limits
2. **Cascading Prevention** - Don't compound problems
3. **Health Checks** - Verify system health before and after actions
4. **Validation** - Confirm metrics are current and valid
5. **Rollback Plans** - Always have way to undo
6. **Dry Run** - Test actions in staging first

### Escalation Strategy
- Start with low-impact actions (circuit breaker, cache)
- Progress to higher-impact actions (scaling, restart)
- Escalate to humans for novel situations
- Multiple escalation points if automatic actions fail

## Notes
- Start conservative with automatic actions
- Learn from each incident to improve automation
- Always maintain option for human override
- Provide audit trail for all automatic actions
- Consider business impact of each action
- Test automation in staging environment first
