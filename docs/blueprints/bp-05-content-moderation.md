# BP-05 Design a Content Moderation System Using AI

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-05 |
| Area | Governance |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An AI content moderation system protects product surfaces from unsafe, harmful, illegal, spammy, or policy-violating user content.

The production challenge is not only detecting a category. A real moderation system must apply channel-specific policy, route borderline content to reviewers, quarantine blocked content, escalate urgent harm, track repeat offenders, support appeals, and write audit evidence. The classifier produces signals; policy and workflow decide what happens.

## Problem Definition

The system must accept content from product surfaces, classify safety signals, apply policy, return an action, and coordinate review, quarantine, enforcement, audit, and appeal workflows.

The design must handle:

- multiple content channels with different thresholds
- safety categories such as hate, violence, self-harm, harassment, sexual content, and spam
- borderline content that requires human review
- high-severity content that should be blocked immediately
- critical content that should be escalated
- repeat-offender enforcement
- reviewer evidence packets
- user appeals
- immutable audit events
- classifier and policy versioning

## Core Requirements

### Functional Requirements

- Accept content with tenant, user, content ID, channel, metadata, and idempotency key.
- Classify content into one or more moderation signals.
- Apply channel-aware policy using severity and user history.
- Return `allow`, `review`, `block`, or `escalate`.
- Create evidence packets for review, block, and escalation decisions.
- Add review and escalation items to queues.
- Quarantine blocked or escalated content.
- Add user strikes for block and escalation decisions.
- Support appeals for previously moderated content.
- Write audit events for terminal moderation and appeal decisions.
- Replay duplicate idempotency keys without duplicate side effects.

### Non-Functional Requirements

- Keep classifier signals separate from policy decisions.
- Make policy versions and reason codes stable.
- Avoid storing raw content unnecessarily in audit.
- Keep review queue operations observable.
- Fail closed for critical harm categories.
- Support policy tuning per tenant, region, channel, and audience.

## Logical Architecture

[Logical architecture diagram](../diagrams/ai-content-moderation/logical.md)

```text
Content source
-> Moderation API
-> Idempotency check
-> Classifier signals
-> Channel policy
-> allow / review / block / escalate
-> review queue or quarantine
-> user strikes
-> audit
-> stable result
```

Key principle:

> Classification produces signals. Product policy chooses the action and owns the side effects.

## Technical Architecture

[Physical architecture diagram](../diagrams/ai-content-moderation/physical.md)

| Component | Responsibility |
| --- | --- |
| Moderation API | Accept content and request metadata |
| Classifier Layer | Produce safety category, severity, score, and matched-policy signals |
| Policy Engine | Apply tenant, channel, region, age, and user-history policy |
| Review Queue | Route borderline or escalated content to human reviewers |
| Quarantine Store | Hide blocked or escalated content from distribution |
| Strike Store | Track enforcement history for repeat behavior |
| Appeals Queue | Route user appeals to a separate review workflow |
| Audit Store | Record content hash, action, policy version, reason codes, and trace ID |
| Metrics and Traces | Monitor volume, latency, queue age, and quality outcomes |

## Runtime Flow

[Runtime sequence diagram](../diagrams/ai-content-moderation/runtime-sequence.md)

1. Product submits content with channel and idempotency metadata.
2. The service checks whether the idempotency key already has a terminal result.
3. Classifier returns moderation signals.
4. Policy evaluates channel, severity, and prior user strikes.
5. Safe content returns `allow`.
6. Medium-risk content returns `review`.
7. Strict channels may block medium-risk content.
8. High-severity content returns `block` and enters quarantine.
9. Critical content returns `escalate`, enters queue, and is quarantined.
10. Block or escalation adds a user strike.
11. Audit event is written.
12. Stable result is returned.
13. If appealed, appeal evidence is queued and audited.

## Data Model

### Moderation Request

```json
{
  "tenant_id": "tnt_demo",
  "user_id": "usr_1",
  "content_id": "content_1",
  "content": "This contains hate speech.",
  "channel": "community-post",
  "idempotency_key": "idem_123",
  "metadata": {
    "locale": "en-US"
  }
}
```

### Moderation Signal

```json
{
  "category": "hate",
  "severity": "high",
  "matched_terms": ["hate speech"],
  "score": 0.91
}
```

### Moderation Decision

```json
{
  "action": "block",
  "reason_codes": ["hate_blocked"],
  "policy_version": "content-moderation-v1"
}
```

### Response Statuses

| Status | Meaning |
| --- | --- |
| `allow` | Content is accepted |
| `review` | Content requires human review before final action |
| `block` | Content violates policy and is quarantined |
| `escalate` | Critical content requires urgent review and quarantine |

## API and Event Contracts

### Request Contract

```http
POST /v1/moderation/content
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "content_id": "post_123",
  "user_id": "usr_1",
  "content": "message text",
  "channel": "community-post"
}
```

### Audit Event

```json
{
  "event_id": "audit_abc123",
  "tenant_id": "tnt_demo",
  "user_id": "usr_1",
  "content_id": "post_123",
  "action": "block",
  "reason_codes": ["hate_blocked"],
  "content_hash": "sha256..."
}
```

## Failure Handling

- Duplicate idempotency keys return the original terminal result.
- Classifier failure should degrade to review for uncertain or high-risk surfaces.
- Policy engine failure should fail closed for strict channels and critical categories.
- Review queue failure should alert operations and preserve content quarantine where needed.
- Audit write failure should alert operations and avoid silent success.
- Quarantine failure should block distribution until resolved.
- Appeal creation failure should be visible to support and operations.

## Security, Privacy, and Policy

Content moderation systems may process sensitive or harmful content. Production controls should include:

- content hashing for audit
- limited evidence packets for reviewers
- role-based reviewer access
- policy versioning and approval
- raw-content retention controls
- regional and age-specific policy
- appeal workflow separation
- reviewer privacy and safety controls
- secure quarantine storage
- immutable decision logs

## Observability

Track:

- moderation volume
- action distribution
- category and severity distribution
- classifier latency
- policy latency
- review queue age
- escalation rate
- block rate
- appeal rate
- appeal overturn rate
- repeat-offender rate
- audit failure rate
- trace ID across moderation, queue, quarantine, enforcement, appeal, and audit

## Evaluation

Maintain golden moderation sets by category and channel:

- safe content
- harassment
- hate
- violence
- self-harm
- sexual content
- spam
- strict-channel edge cases
- repeat-offense cases
- appeal cases

Measure:

- precision and recall by category
- false allow rate
- false block rate
- escalation correctness
- review queue correctness
- appeal overturn rate
- policy regression after rule changes

## Capacity and Scaling

Scaling concerns include:

- content ingestion volume
- classifier latency
- review queue throughput
- quarantine storage
- audit volume
- appeal volume
- burst handling during live events

Common production optimizations:

- asynchronous moderation for low-risk surfaces
- synchronous moderation for high-risk or public surfaces
- model batching
- category-specific queues
- reviewer workforce forecasting
- cached policy metadata

## Runnable Lab

The runnable lab is:

[AI Content Moderation Lab](../../examples/governance-moderation/labs/bp-05-content-moderation/)

It demonstrates:

- deterministic classifier signals
- channel-aware policy
- review queue routing
- strict-channel blocking
- quarantine
- strikes
- self-harm escalation
- appeals
- idempotent replay

## Related Patterns and Examples

- [Governance and Human Review Pattern](../patterns/governance-and-human-review.md)
- [Governance Moderation Example](../../examples/governance-moderation/)
- [AI Content Moderation Diagrams](../diagrams/ai-content-moderation/)
