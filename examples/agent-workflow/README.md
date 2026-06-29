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

- [BP-01 AI Coding Agent](labs/bp-01-ai-coding-agent/)
- [BP-02 Customer Support Chatbot](labs/bp-02-customer-support-chatbot/)
- [BP-04 Code Generation and Review](labs/bp-04-code-generation-and-review/)
- [BP-08 AI-powered Email Assistant](labs/bp-08-email-assistant/)
- [BP-12 Personalized Learning Assistant](labs/bp-12-personalized-learning-assistant/)
- [BP-13 Automated Code Migration](labs/bp-13-automated-code-migration/)
- [BP-15 Conversational AI Memory](labs/bp-15-conversational-ai-memory/)
- [BP-27 Multi-tenant Chatbot Platform](labs/bp-27-multi-tenant-chatbot-platform/)
- [BP-29 Priority Notification System](labs/bp-29-priority-notification-system/)
- [BP-30 Cloud Anomaly Detection](labs/bp-30-cloud-anomaly-detection/)
- [BP-34 Voice Assistant](labs/bp-34-voice-assistant/)
- [BP-35 Multi-agent Workflow System](labs/bp-35-multi-agent-workflow-system/)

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

- [BP-01 AI coding agent](../../docs/blueprints/bp-01-ai-coding-agent.md)
- [BP-02 Customer support chatbot](../../docs/blueprints/bp-02-customer-support-chatbot.md)
- [BP-04 Code generation and review](../../docs/blueprints/bp-04-code-generation-and-review.md)
- [BP-08 Email assistant](../../docs/blueprints/bp-08-email-assistant.md)
- [BP-12 Personalized learning assistant](../../docs/blueprints/bp-12-personalized-learning-assistant.md)
- [BP-13 Automated code migration](../../docs/blueprints/bp-13-automated-code-migration.md)
- [BP-15 Conversational memory](../../docs/blueprints/bp-15-conversational-ai-memory.md)
- [BP-27 Multi-tenant chatbot platform](../../docs/blueprints/bp-27-multi-tenant-chatbot-platform.md)
- [BP-29 Priority notification system](../../docs/blueprints/bp-29-priority-notification-system.md)
- [BP-30 Cloud anomaly detection](../../docs/blueprints/bp-30-cloud-anomaly-detection.md)
- [BP-34 Voice assistant](../../docs/blueprints/bp-34-voice-assistant.md)
- [BP-35 Multi-agent workflow system](../../docs/blueprints/bp-35-multi-agent-workflow-system.md)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
