# Personalized Learning Assistant Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Personalized Learning Assistant lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/personalized-learning-assistant/code-calling-sequence.md) for the numbered runtime flow
- [PersonalizedLearningAssistantService.handle()](app/service.py) as the main code path
- [test_personalized_learning_assistant.py](tests/test_personalized_learning_assistant.py) as executable proof of behavior

## Mental Model

A personalized learning assistant is a bounded teaching workflow.

It should not simply answer everything. It should check consent and academic-integrity policy, assess the learner's current skill, choose appropriate content, plan the next activity, tutor with hints and practice, record progress, and audit the decision.

Main idea:

```text
Learning request
  -> idempotency check
  -> consent and integrity policy
  -> diagnostic assessment
  -> content recommendation
  -> adaptive learning plan
  -> tutor response
  -> progress update
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_personalized_learning_assistant.py](tests/test_personalized_learning_assistant.py) | Executable learning scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Learner, request, assessment, plan, response, progress, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/policy.py](app/policy.py) | Consent, mode, and academic-integrity policy | You want the first safety gate. |
| [app/assessment.py](app/assessment.py) | Diagnostic skill assessment | You want personalization input. |
| [app/catalog.py](app/catalog.py) | Learning content catalog | You want resource selection. |
| [app/planner.py](app/planner.py) | Adaptive learning plan | You want next activity logic. |
| [app/tutor.py](app/tutor.py) | Tutor answer, hints, and practice prompt | You want response shaping. |
| [app/progress.py](app/progress.py) | Progress event store | You want learning state updates. |
| [app/audit.py](app/audit.py) | Terminal audit trail | You want evidence records. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `LearnerProfile(...)` in tests | Builds mastered skills, struggling skills, style, and consent. | Personalization starts with learner context. |
| 02 | `LearningRequest(...)` | Builds topic, question, mode, and idempotency key. | The request is the unit of tutoring. |
| 03 | `handle()` | Main method; read top to bottom. | This is the executable architecture flow. |
| 04 | `evaluate_request()` | Blocks missing consent, unsupported modes, and cheating. | Policy runs before tutoring. |
| 05 | `assess()` | Determines target skill and level. | Assessment drives personalization. |
| 06 | `recommend()` | Selects learning resources. | Content grounds the tutoring response. |
| 07 | `plan()` | Chooses review, guided practice, or quiz. | The plan is separate from answer text. |
| 08 | `compose()` | Creates answer, hints, and practice prompt. | The tutor response is grounded in selected content. |
| 09 | `progress.update()` | Records assigned practice or review. | Learning systems need progress state. |
| 10 | `audit.write()` | Records terminal evidence. | Personalized learning needs traceability. |

## Main Method

Read [PersonalizedLearningAssistantService.handle()](app/service.py) in one sitting.

It has four control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Policy gate**: missing consent, unsupported mode, and academic-integrity risks stop early.
3. **Personalization gate**: assessment, catalog, and planner produce a learning path.
4. **Audit gate**: every terminal response is recorded.

## Learning Exercises

1. Add spaced repetition scheduling.
2. Add mastery updates from quiz results.
3. Add parent/teacher review for younger learners.
4. Add a content quality rubric.
5. Add a model-backed tutor behind the same composer boundary.
