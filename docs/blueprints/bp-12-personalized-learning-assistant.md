# BP-12 Design a Personalized Learning Assistant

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
| ID | BP-12 |
| Area | Agentic AI |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

A personalized learning assistant adapts explanations, hints, practice, and content recommendations to an individual learner's goals, mastery, preferences, and safety context.

The production challenge is not just answering questions. The system must verify consent, prevent academic-integrity abuse, assess the learner's current skill, recommend approved content, choose an adaptive next activity, generate grounded tutoring responses, update progress, and preserve audit evidence.

Core principle:

> The assistant should teach, not simply give answers. Personalization requires policy, assessment, content grounding, progress state, and evaluation.

## Problem Definition

The system must serve one learning request by assessing skill, selecting content, planning the next learning activity, generating a tutoring response, and updating progress.

The design must handle:

- learner identity and consent
- age and accessibility context
- academic-integrity policy
- skill taxonomy and mastery state
- diagnostic assessment
- curriculum-approved content
- adaptive planning
- tutor response generation
- progress updates
- educator and guardian oversight
- audit and replay

## Core Requirements

### Functional Requirements

- Accept a learning request with learner profile, topic, question, mode, and idempotency key.
- Check consent, supported mode, and academic-integrity policy before tutoring.
- Assess target skill and current level.
- Recommend approved learning resources.
- Build an adaptive plan such as review, guided practice, or short quiz.
- Compose a tutor response with answer, hints, practice prompt, and citations.
- Write a progress event after successful completion.
- Write audit events for completed and denied requests.
- Replay duplicate idempotency keys without duplicate progress or audit writes.

### Non-Functional Requirements

- Keep learning policy separate from the tutor model.
- Keep assessment, content recommendation, planning, and response generation separable.
- Use curriculum-approved content where required.
- Avoid storing unnecessary raw learner text.
- Support educator review and correction.
- Track learning outcomes, not only engagement.
- Support fairness and accessibility monitoring.

## Logical Architecture

[Logical architecture diagram](../diagrams/personalized-learning-assistant/logical.md)

```text
Learning request
  -> Learning assistant service
  -> Idempotency check
  -> Consent and integrity policy
  -> Diagnostic assessment
  -> Content recommendation
  -> Adaptive learning plan
  -> Tutor response
  -> Progress update
  -> Audit
  -> Stable learning response
```

## Technical Architecture

[Physical architecture diagram](../diagrams/personalized-learning-assistant/physical.md)

| Component | Responsibility |
| --- | --- |
| Student App | Sends topic, question, mode, and learner context |
| Learning Assistant API | Authenticates caller, validates request, starts trace |
| Consent Service | Verifies learner, guardian, and tenant permissions |
| Safety and Integrity Policy | Blocks unsupported modes and cheating requests |
| Mastery Store | Stores skill state, progress, and recent outcomes |
| Diagnostic Assessor | Detects target skill and current level |
| Content Catalog | Provides approved curriculum-aligned resources |
| Adaptive Planner | Selects review, practice, quiz, or extension |
| Tutor Model | Produces grounded response, hints, and practice prompt |
| Progress Store | Writes idempotent learning progress events |
| Audit Store | Records terminal evidence and versions |
| Teacher Dashboard | Reviews progress and interventions |

## Runtime Flow

[Runtime sequence diagram](../diagrams/personalized-learning-assistant/runtime-sequence.md)

1. Client submits learning request.
2. Service checks idempotency key.
3. Policy validates consent, mode, topic, and academic integrity.
4. Assessor detects target skill and learner level.
5. Catalog recommends matching learning resources.
6. Planner chooses next activity.
7. Tutor composer creates answer, hints, practice prompt, and citations.
8. Progress store writes an idempotent progress event.
9. Audit store records terminal evidence.
10. Service returns stable response.

## Data Model

### Learner Profile

```json
{
  "learner_id": "learner_1",
  "tenant_id": "school_demo",
  "age_group": "teen",
  "goals": ["math practice"],
  "mastered_skills": [],
  "struggling_skills": ["fractions"],
  "preferred_style": "guided",
  "consent_flags": ["learning_assist"]
}
```

### Learning Plan

```json
{
  "target_skill": "fractions",
  "next_activity": "reteach_with_hints",
  "resource_ids": ["fractions_intro"],
  "reason_codes": ["review_needed", "known_struggle"]
}
```

### Tutor Response

```json
{
  "answer": "Fractions represent equal parts of a whole.",
  "hints": ["Find the denominator.", "Use equal-sized parts."],
  "practice_prompt": "Try: 1/4 + 2/4. What stays the same?",
  "citations": ["fractions_intro"]
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Missing consent | Return `policy_denied` before assessment |
| Academic-integrity risk | Return `policy_denied` |
| Unsupported mode | Return `policy_denied` |
| No matching content | Use fallback content or route to review |
| Tutor model unavailable | Return safe practice prompt or retry later |
| Progress store failure | Retry idempotently and alert operations |
| Duplicate idempotency key | Return stored response without duplicate progress |

## Security, Privacy, and Policy

Production controls should include:

- learner and guardian consent
- tenant and classroom isolation
- academic-integrity guardrails
- age-appropriate content policy
- curriculum and content governance
- minimized raw learner logging
- educator review workflows
- accessibility and fairness monitoring

## Observability

Track:

- completed learning turns
- denial and review rates
- target skill distribution
- content recommendation quality
- hint usage
- practice completion
- mastery movement
- tutor safety validation failures
- progress write failures
- educator override rate

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-12-personalized-learning-assistant](../../examples/agent-workflow/labs/bp-12-personalized-learning-assistant/).

```text
examples/agent-workflow/labs/bp-12-personalized-learning-assistant/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    policy.py
    assessment.py
    catalog.py
    planner.py
    tutor.py
    progress.py
    audit.py
  tests/
    test_personalized_learning_assistant.py
```

Recommended code reading path:

1. `tests/test_personalized_learning_assistant.py`: read behavior expectations first.
2. `app/schemas.py`: understand learner, request, assessment, plan, and response contracts.
3. `app/service.py`: read `PersonalizedLearningAssistantService.handle()` from top to bottom.
4. `app/policy.py`: inspect consent and academic-integrity gates.
5. `app/assessment.py`, `app/catalog.py`, and `app/planner.py`: see personalization.
6. `app/tutor.py`: see response shaping.
7. `app/progress.py` and `app/audit.py`: see state and evidence.

## Related Material

- [Personalized Learning Assistant Lab](../../examples/agent-workflow/labs/bp-12-personalized-learning-assistant/)
- [Personalized Learning Assistant Diagram Package](../diagrams/personalized-learning-assistant/)
- [Agent Workflow Example](../../examples/agent-workflow/)
