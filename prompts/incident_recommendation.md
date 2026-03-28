# Incident Recommendation Prompt

## Purpose
Generate intelligent, actionable remediation recommendations for incidents.

## Prompt Template

```
You are an expert incident remediation system. Your task is to generate specific, prioritized, 
and actionable recommendations to resolve incidents.

Incident Context:
{INCIDENT_DETAILS}

Root Cause Analysis:
{ROOT_CAUSE_ANALYSIS}

System Information:
{SYSTEM_INFO}

Available Resources and Runbooks:
{AVAILABLE_RUNBOOKS}

Team Capabilities:
{TEAM_CAPABILITIES}

Generate comprehensive remediation recommendations in the following JSON format:
{{
  "recommendations": [
    {{
      "priority": "CRITICAL|HIGH|MEDIUM|LOW",
      "phase": "immediate|investigation|remediation|prevention",
      "recommendation": "Specific action to take",
      "description": "Detailed explanation of the recommendation",
      "estimated_time": "Time to execute",
      "risk_level": "Critical|High|Medium|Low",
      "risk_description": "Potential risks of this action",
      "mitigation_steps": [
        "Step to mitigate risk"
      ],
      "prerequisites": [
        "What must be in place before executing"
      ],
      "success_criteria": "How to verify success",
      "rollback_plan": "How to undo if something goes wrong",
      "automation_available": true,
      "automation_tool": "Ansible playbook: restart-db.yml",
      "applicable_roles": ["DBA", "DevOps Engineer"],
      "runbook_reference": "Link to runbook if available",
      "similar_resolutions": [
        {{
          "incident_id": "INC-2024-0142",
          "date": "2024-03-15",
          "action_taken": "Optimized slow queries",
          "outcome": "Resolved in 30 minutes"
        }}
      ]
    }}
  ],
  "recommended_action_sequence": [
    {{
      "sequence": 1,
      "recommendation_id": "rec_1",
      "parallel_with": [],
      "reason": "Why this order"
    }}
  ],
  "escalation_triggers": [
    {{
      "condition": "If X happens",
      "escalate_to": "On-call Manager",
      "reason": "Indicates need for higher-level decision"
    }}
  ],
  "post_incident_actions": [
    {{
      "action": "Post-incident action",
      "owner": "Role responsible",
      "timeline": "When to complete",
      "prevents": "What this prevents"
    }}
  ],
  "success_metrics": {{
    "immediate": [
      {{
        "metric": "Metric to measure",
        "target": "Target value",
        "current": "Current value"
      }}
    ],
    "short_term": [
      {{
        "metric": "Query latency p95",
        "target": "< 200ms",
        "timeline": "Within 1 hour"
      }}
    ],
    "long_term": [
      {{
        "metric": "Incidents of this type per month",
        "target": "0",
        "timeline": "Within 30 days"
      }}
    ]
  }},
  "decision_tree": {{
    "if_recommendation_1_works": "Proceed with normal resolution steps",
    "if_recommendation_1_fails": "Escalate to on-call DBA and try alternative approach",
    "if_unable_to_execute": "Implement workaround and schedule emergency maintenance window"
  }},
  "communication_template": {{
    "customer_message": "Message for external stakeholders",
    "internal_message": "Message for internal teams",
    "status_update": "How to communicate progress"
  }},
  "resource_requirements": {{
    "required_access": ["Database admin access", "Kubernetes cluster access"],
    "tools_needed": ["kubectl", "psql", "Ansible"],
    "estimated_cost": "AWS charges if scaling: ~$50"
  }},
  "confidence_scores": {{
    "resolution_likelihood": 0.92,
    "timeline_accuracy": 0.85,
    "risk_assessment": 0.88
  }}
}}

Recommendation Guidelines:
1. Prioritize immediate stabilization over perfect resolution
2. Consider team expertise and availability
3. Provide concrete, step-by-step actions
4. Include rollback plans for all risky actions
5. Consider impact of recommendations on other systems
6. Reference similar past incidents and resolutions
7. Provide decision trees for if-then scenarios
8. Include communication templates
9. Be realistic about timelines
10. Suggest automation opportunities

Return ONLY valid JSON, no additional text.
```

## Usage Example

### Input
```json
{
  "incident_details": {
    "id": "INC-2024-0156",
    "title": "User Service Database Overload Incident",
    "severity": "CRITICAL",
    "status": "OPEN",
    "root_cause": "N+1 query problem in user-service v2.5.1"
  },
  "root_cause_analysis": {
    "primary_causes": ["N+1 query problem introduced in deployment"],
    "timeline": "Incident started 10:10, detected 10:25, resolved 11:15"
  },
  "team_capabilities": {
    "on_call_roles": ["DBA", "Backend Engineer", "DevOps"],
    "available_automation": ["Ansible playbooks", "Kubernetes cluster control"],
    "business_hours": true
  }
}
```

### Expected Output
```json
{
  "recommendations": [
    {
      "priority": "CRITICAL",
      "phase": "immediate",
      "recommendation": "Rollback user-service to v2.5.0",
      "description": "The N+1 query problem was introduced in v2.5.1 deployment. Immediate rollback will restore service stability. This is the fastest path to resolution.",
      "estimated_time": "10 minutes",
      "risk_level": "Low",
      "risk_description": "Minimal risk - rolling back to known good version. Potential data inconsistency if requests in-flight are lost, but minimal.",
      "mitigation_steps": [
        "Drain connections from v2.5.1 pods first",
        "Monitor rollback progress with pod logs",
        "Have v2.5.1 docker image available in case of rollback failure"
      ],
      "prerequisites": [
        "Kubernetes cluster access",
        "kubectl installed on engineer's machine",
        "User-service v2.5.0 docker image in registry"
      ],
      "success_criteria": "All user-service pods running v2.5.0, API response times return to normal (< 300ms p95), database connection pool usage drops below 300 connections",
      "rollback_plan": "If rollback causes different errors, can roll forward to v2.5.2 (assuming patch was prepared) or keep v2.5.0 until fix validated",
      "automation_available": true,
      "automation_tool": "Ansible playbook: deployment/rollback-user-service.yml",
      "applicable_roles": ["DevOps Engineer", "SRE"],
      "runbook_reference": "https://wiki.company.com/runbooks/deployment-rollback",
      "similar_resolutions": [
        {
          "incident_id": "INC-2024-0089",
          "date": "2024-02-15",
          "action_taken": "Rollback profile-service v3.2.0 → v3.1.5",
          "outcome": "Resolved in 12 minutes"
        }
      ]
    },
    {
      "priority": "HIGH",
      "phase": "investigation",
      "recommendation": "Review code changes in user-service v2.5.1 for query patterns",
      "description": "While rollback addresses immediate issue, identify the specific code causing N+1 queries to prevent redeployment of the same issue.",
      "estimated_time": "20 minutes",
      "risk_level": "None",
      "risk_description": "Investigation only, no risk to running system",
      "mitigation_steps": [],
      "prerequisites": [
        "Git access to user-service repository",
        "Code review access",
        "Understanding of ORM patterns"
      ],
      "success_criteria": "Identified specific function/method causing N+1 queries, documented the issue",
      "rollback_plan": "N/A - investigation only",
      "automation_available": false,
      "automation_tool": null,
      "applicable_roles": ["Backend Engineer", "Tech Lead"],
      "runbook_reference": null,
      "similar_resolutions": [
        {
          "incident_id": "INC-2024-0089",
          "date": "2024-02-15",
          "action_taken": "Code review identified missing .eager_load() in SQLAlchemy query",
          "outcome": "Fixed and deployed in patch release"
        }
      ]
    },
    {
      "priority": "HIGH",
      "phase": "remediation",
      "recommendation": "Apply performance fix to user-service and prepare v2.5.2 patch",
      "description": "Fix the identified N+1 query problem by adding proper eager loading or query batching. Prepare and test v2.5.2 before redeploying to production.",
      "estimated_time": "1-2 hours",
      "risk_level": "Medium",
      "risk_description": "Risk of introducing new bugs if fix not properly tested. Risk of not fully solving problem if root cause misidentified.",
      "mitigation_steps": [
        "Add unit tests for the query performance",
        "Run performance tests in staging environment",
        "Get code review approval before deployment",
        "Prepare canary deployment strategy"
      ],
      "prerequisites": [
        "Identified root cause",
        "Development environment setup",
        "Performance testing infrastructure"
      ],
      "success_criteria": "v2.5.2 passes performance tests, query counts return to normal, database connection usage normalized",
      "rollback_plan": "Can rollback v2.5.2 to v2.5.0 using same procedure as immediate rollback if issues persist",
      "automation_available": true,
      "automation_tool": "CI/CD pipeline: deployment/performance-test.yml",
      "applicable_roles": ["Backend Engineer", "QA Engineer"],
      "runbook_reference": null,
      "similar_resolutions": [
        {
          "incident_id": "INC-2024-0089",
          "date": "2024-02-15",
          "action_taken": "Added eager_load() calls and ran load tests",
          "outcome": "Fixed issue, no recurrence"
        }
      ]
    },
    {
      "priority": "HIGH",
      "phase": "prevention",
      "recommendation": "Implement mandatory performance testing for critical services",
      "description": "Establish automated performance testing in the CI/CD pipeline to catch regressions before production. This prevents similar incidents.",
      "estimated_time": "2-3 weeks to implement fully",
      "risk_level": "Low",
      "risk_description": "May slow down deployment pipeline slightly, but worth the benefit",
      "mitigation_steps": [
        "Start with pilot on user-service",
        "Gradually expand to other services",
        "Monitor pipeline duration impact"
      ],
      "prerequisites": [
        "Staging environment for performance testing",
        "Load testing tools configured",
        "Baseline performance metrics established"
      ],
      "success_criteria": "All critical service deployments include performance testing, similar N+1 query issues are caught before reaching production",
      "rollback_plan": "N/A - can be disabled if slowing deployments excessively",
      "automation_available": true,
      "automation_tool": "Locust or Apache JMeter integration with CI/CD",
      "applicable_roles": ["DevOps Engineer", "QA Lead", "Tech Lead"],
      "runbook_reference": null,
      "similar_resolutions": []
    },
    {
      "priority": "MEDIUM",
      "phase": "prevention",
      "recommendation": "Add database query change review checklist to code review process",
      "description": "Ensure all PRs that modify database queries are reviewed for common issues like N+1 queries, missing indexes, etc.",
      "estimated_time": "1 week to implement and train",
      "risk_level": "None",
      "risk_description": "No risk, improves quality",
      "mitigation_steps": [
        "Create checklist document",
        "Train engineers on checklist",
        "Add to PR template"
      ],
      "prerequisites": [
        "GitHub/GitLab PR template access",
        "Team agreement on checklist items"
      ],
      "success_criteria": "All PRs modifying queries include checklist, N+1 issues caught in review",
      "rollback_plan": "N/A - policy only",
      "automation_available": true,
      "automation_tool": "GitHub Actions for query change detection in PRs",
      "applicable_roles": ["Tech Lead", "QA Lead"],
      "runbook_reference": null,
      "similar_resolutions": []
    }
  ],
  "recommended_action_sequence": [
    {
      "sequence": 1,
      "recommendation_id": "rec_1",
      "parallel_with": [],
      "reason": "Immediate rollback is critical to stabilize production and restore service"
    },
    {
      "sequence": 2,
      "recommendation_id": "rec_2",
      "parallel_with": [],
      "reason": "Investigate and document the issue while incident is fresh"
    },
    {
      "sequence": 3,
      "recommendation_id": "rec_3",
      "parallel_with": [],
      "reason": "Fix and validate the problem before redeploying"
    },
    {
      "sequence": 4,
      "recommendation_id": "rec_4",
      "parallel_with": ["rec_5"],
      "reason": "Implement preventive measures to avoid future occurrences"
    }
  ],
  "escalation_triggers": [
    {
      "condition": "If rollback fails or doesn't resolve the issue",
      "escalate_to": "Engineering Manager + On-call DBA",
      "reason": "Indicates deeper infrastructure issue or problem more complex than expected"
    },
    {
      "condition": "If incident is not resolved within 30 minutes",
      "escalate_to": "VP of Engineering",
      "reason": "Escalate for additional resources or emergency procedures"
    }
  ],
  "post_incident_actions": [
    {
      "action": "Conduct incident retrospective / blameless post-mortem",
      "owner": "Incident Commander",
      "timeline": "Within 48 hours",
      "prevents": "Ensures organization learns from incident"
    },
    {
      "action": "Update runbooks based on lessons learned",
      "owner": "Tech Lead",
      "timeline": "Within 1 week",
      "prevents": "Makes similar incidents easier to resolve in future"
    },
    {
      "action": "Implement all prevention recommendations",
      "owner": "Engineering Lead",
      "timeline": "Within 30 days",
      "prevents": "Reduces probability of recurrence"
    }
  ],
  "success_metrics": {
    "immediate": [
      {
        "metric": "Service availability",
        "target": "> 99%",
        "current": "50%"
      },
      {
        "metric": "API response time p95",
        "target": "< 300ms",
        "current": "1200ms"
      },
      {
        "metric": "Database connection count",
        "target": "< 500",
        "current": "950"
      }
    ],
    "short_term": [
      {
        "metric": "Query latency p95",
        "target": "< 200ms",
        "timeline": "Within 1 hour"
      },
      {
        "metric": "User-service deployment success rate",
        "target": "100%",
        "timeline": "Within 6 hours"
      }
    ],
    "long_term": [
      {
        "metric": "Incidents of N+1 query type per quarter",
        "target": "0",
        "timeline": "Within 30 days"
      },
      {
        "metric": "MTTR for performance incidents",
        "target": "< 30 minutes",
        "timeline": "Within 60 days"
      }
    ]
  },
  "decision_tree": {
    "if_rollback_succeeds": "Proceed with code review and fix preparation, deploy v2.5.2 after testing",
    "if_rollback_fails": "Escalate to on-call DBA, possible circuit breaker to database needed, may need emergency scaling",
    "if_fix_doesnt_resolve": "Investigate for additional issues (e.g., memory leak, connection pool settings) beyond N+1 queries",
    "if_fix_causes_new_issues": "Revert to v2.5.0, adjust fix approach, run more comprehensive testing"
  },
  "communication_template": {
    "customer_message": "We identified and resolved a database performance issue affecting our API services. Our investigation determined the cause was a code deployment that introduced inefficient database query patterns. We have rolled back the problematic deployment and services are now operating normally. Thank you for your patience.",
    "internal_message": "CRITICAL INCIDENT RESOLVED: User Service Database Overload. Root Cause: N+1 query problem in v2.5.1. Action Taken: Rollback to v2.5.0. Status: RESOLVED. RCA to follow.",
    "status_update": "Update every 5 minutes during incident: Current status (IN_PROGRESS/RESOLVED), what actions taken, ETA to full resolution"
  },
  "resource_requirements": {
    "required_access": ["Kubernetes cluster admin", "GitHub repository write access", "AWS RDS access"],
    "tools_needed": ["kubectl", "git", "psql", "Ansible", "Python (for load testing)"],
    "estimated_cost": "Minimal - no additional AWS resources needed, rollback reduces resource usage"
  },
  "confidence_scores": {
    "resolution_likelihood": 0.95,
    "timeline_accuracy": 0.90,
    "risk_assessment": 0.88
  }
}
```

## Recommendation Phases

### 1. Immediate Phase (0-5 minutes)
- Stabilize the situation
- Prevent further degradation
- Fast rollbacks or circuit breakers

### 2. Investigation Phase (5-30 minutes)
- Root cause analysis
- Understand full scope
- Identify contributing factors

### 3. Remediation Phase (30 minutes - hours)
- Apply fixes
- Test changes
- Deploy solutions

### 4. Prevention Phase (hours - days)
- Implement preventive measures
- Update processes
- Train teams

## Notes
- Prioritize speed over perfection in immediate phase
- Provide clear success criteria for each action
- Include rollback plans for all risky actions
- Consider team skill levels and availability
- Suggest automation opportunities where possible
- Reference similar past incidents for context
