# LLM-powered Fraud Detection Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Fraud Detection lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/llm-fraud-detection/code-calling-sequence.md) for the numbered runtime flow
- [LlmFraudDetectionService.evaluate()](app/service.py) as the main code path
- [test_llm_fraud_detection.py](tests/test_llm_fraud_detection.py) as executable proof of behavior

## Mental Model

LLM-powered fraud detection is not “ask an LLM if this is fraud.”

The system should compute deterministic signals, send structured evidence to a model reviewer, require structured model output, apply policy thresholds and hard rules, create analyst cases, and audit the final decision. The LLM helps summarize and reason over evidence; policy owns financial side effects.

Main idea:

```text
Transaction event
  -> idempotency check
  -> transaction validation
  -> deterministic fraud signals
  -> LLM-style structured assessment
  -> fraud decision policy
  -> analyst case if needed
  -> hold or decline side effects
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_llm_fraud_detection.py](tests/test_llm_fraud_detection.py) | Executable fraud scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Account, transaction, signal, assessment, decision, case, response, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/signals.py](app/signals.py) | Deterministic fraud signals | You want grounded evidence. |
| [app/llm_review.py](app/llm_review.py) | LLM-style reviewer boundary | You want the model replacement point. |
| [app/policy.py](app/policy.py) | Validation and decision policy | You want thresholds and hard rules. |
| [app/cases.py](app/cases.py) | Analyst case queue and hold store | You want side effects. |
| [app/audit.py](app/audit.py) | Terminal audit trail | You want decision evidence. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `AccountContext(...)` in tests | Builds account baseline behavior. | Fraud detection needs account history. |
| 02 | `TransactionEvent(...)` | Builds transaction evidence and idempotency key. | The event is the unit of fraud decisioning. |
| 03 | `evaluate()` | Main method; read top to bottom. | This is the executable architecture flow. |
| 04 | `evaluate_event()` | Blocks invalid transactions. | Bad transaction data should not create cases. |
| 05 | `extract()` | Creates deterministic signals. | Signals ground the model review. |
| 06 | `assess()` | Produces structured LLM-style assessment. | The model boundary is replaceable. |
| 07 | `decide()` | Converts evidence into approve/challenge/hold/decline. | Policy owns financial side effects. |
| 08 | `_case()` | Builds analyst review evidence. | Humans need compact, traceable evidence. |
| 09 | `hold()` and `decline()` | Applies side effects for risky actions. | Side effects happen only after policy. |
| 10 | `audit.write()` | Records terminal decision evidence. | Fraud workflows need auditability. |

## Main Method

Read [LlmFraudDetectionService.evaluate()](app/service.py) in one sitting.

It has five control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Validation gate**: malformed transactions stop early.
3. **Policy decision gate**: the LLM assessment is evidence, not authority.
4. **Side-effect gate**: case, hold, and decline side effects are explicit.
5. **Audit gate**: every terminal result is recorded.

## Ollama Guidance

For this lab, do not run Ollama. The deterministic reviewer is the right default because the repo is meant for learning and tests should be stable.

If you later want a provider-integration lab, replace `DeterministicLlmFraudReviewer.assess()` with an adapter that returns the same `LlmFraudAssessment` shape. That adapter can call Ollama locally, an AI gateway, AWS Bedrock, OCI Generative AI, or another governed provider.

## Learning Exercises

1. Add velocity signals for many transactions in a short window.
2. Add model-output schema validation for the LLM assessment.
3. Add analyst resolution outcomes.
4. Add feature flags for threshold tuning.
5. Add an Ollama adapter behind the same `assess()` boundary as an optional exercise.
