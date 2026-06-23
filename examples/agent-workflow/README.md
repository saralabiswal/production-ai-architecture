# Agent Workflow Example

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

## Goal

This example implements a bounded agent workflow that demonstrates:

- planning
- tool execution
- policy checks
- checkpoints
- human review
- idempotency
- traceability

It is intentionally not a fully autonomous agent. The workflow keeps planning, policy, tool execution, checkpoints, and review gates explicit so the architecture is easy to inspect.

## Module Map

```text
app/
  service.py           planner and workflow orchestration
  schemas.py           request, plan, result, policy, checkpoint dataclasses
  policy.py            deterministic request and plan policy checks
  tools.py             local tool registry and deterministic tool executor
  checkpoint.py        in-memory checkpoint and idempotency store
  planners/
    aws_bedrock.py     optional AWS Bedrock planner adapter example
    oci_generative_ai.py optional OCI Generative AI planner adapter example
tests/
  test_agent_workflow.py
```

## Recommended Code Reading Path

1. `app/schemas.py`: understand the request, plan, checkpoint, and result objects.
2. `app/service.py`: read `AgentWorkflowService.run()` from top to bottom.
3. `app/policy.py`: inspect where requests and generated plans are stopped.
4. `app/tools.py`: see how tools are isolated behind a registry.
5. `app/checkpoint.py`: see how idempotency avoids duplicate side effects.
6. `app/planners/aws_bedrock.py` and `app/planners/oci_generative_ai.py`: compare optional cloud planner APIs.
7. `tests/test_agent_workflow.py`: connect the scenarios to executable tests.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Blueprint Labs

- [7.1 AI Coding Agent](labs/07-01-ai-coding-agent/)
- [7.2 Customer Support Chatbot](labs/07-02-customer-support-chatbot/)
- [7.4 Code Generation and Review](labs/07-04-code-generation-review/)
- [7.8 AI-powered Email Assistant](labs/07-08-email-assistant/)
- [7.12 Personalized Learning Assistant](labs/07-12-personalized-learning-assistant/)
- [7.13 Automated Code Migration](labs/07-13-automated-code-migration/)
- [7.15 Conversational AI Memory](labs/07-15-conversational-ai-memory/)
- [7.27 Multi-tenant Chatbot Platform](labs/07-27-multi-tenant-chatbot-platform/)
- [7.29 Priority Notification System](labs/07-29-priority-notification-system/)
- [7.30 Cloud Anomaly Detection](labs/07-30-cloud-anomaly-detection/)
- [7.34 Voice Assistant](labs/07-34-voice-assistant/)
- [7.35 Multi-agent Workflow System](labs/07-35-multi-agent-workflow-system/)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/agent-workflow/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

- Normal goal: planner creates a bounded plan and executes `search_knowledge` then `draft_response`.
- High-risk goal: workflow returns `waiting_review` before tool execution.
- Blocked goal: workflow returns `policy_denied` before planning.
- Disallowed tool: workflow denies the generated plan before execution.
- Repeated idempotency key: workflow returns the original result without executing tools again.

## Diagrams

- [Diagram Package](../../docs/diagrams/agent-workflow/)
- [HTML Diagram Viewer](../../docs/diagrams/agent-workflow/diagrams.html)

## Related Blueprints

- [7.1 AI coding agent](../../docs/blueprints/07-01-ai-coding-agent.md)
- [7.2 Customer support chatbot](../../docs/blueprints/07-02-customer-support-chatbot.md)
- [7.4 Code generation and review](../../docs/blueprints/07-04-code-generation-and-review.md)
- [7.8 Email assistant](../../docs/blueprints/07-08-email-assistant.md)
- [7.12 Personalized learning assistant](../../docs/blueprints/07-12-personalized-learning-assistant.md)
- [7.13 Automated code migration](../../docs/blueprints/07-13-automated-code-migration.md)
- [7.15 Conversational memory](../../docs/blueprints/07-15-conversational-ai-memory.md)
- [7.27 Multi-tenant chatbot platform](../../docs/blueprints/07-27-multi-tenant-chatbot-platform.md)
- [7.29 Priority notification system](../../docs/blueprints/07-29-priority-notification-system.md)
- [7.30 Cloud anomaly detection](../../docs/blueprints/07-30-cloud-anomaly-detection.md)
- [7.34 Voice assistant](../../docs/blueprints/07-34-voice-assistant.md)
- [7.35 Multi-agent workflow system](../../docs/blueprints/07-35-multi-agent-workflow-system.md)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
