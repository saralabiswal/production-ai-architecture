# Chapter 18: Medical, Legal, Financial, and Hiring Systems

A healthcare startup launches a symptom assistant. It says it is not a doctor. It also gives a user a confident diagnosis and a treatment suggestion. The disclaimer does not matter. The architecture allowed the model to produce a clinical decision without a clinician boundary.

In regulated systems, the model is not the decision-maker. It is an evidence supplier.

Medical, legal, financial, and hiring workflows differ by domain. Their architecture converges around the same rule: deterministic policy or human authority makes the final decision, and the model prepares bounded evidence.

## The Naive Approach

The naive design asks the model for the answer and adds a disclaimer.

Let us look at it.

Figure 18-1. The naive regulated workflow relies on model judgment.

```text
Sensitive request
        |
        v
Model prompt
        |
        v
Recommendation
        |
        v
User-facing decision
```

As shown in Figure 18-1:

1. The model receives sensitive context.
2. It produces a recommendation.
3. The application displays or acts on the recommendation.
4. Review and policy are optional.

This is not acceptable in regulated domains.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Model-owned final decision | Critical | The model recommends diagnosis, legal approval, fraud action, or hiring outcome | The organization cannot defend the decision under regulatory scrutiny |
| Missing consent or access gate | Critical | Sensitive data reaches processing before eligibility checks | Privacy and data-use obligations can be violated |
| No human authority boundary | Critical | Clinicians, counsel, analysts, or recruiters see decisions after the fact | Required human judgment is bypassed |
| Unclear evidence lineage | High | The system stores summaries but not source evidence | Appeals and audits cannot reconstruct the basis |
| Protected attribute leakage | High | Sensitive attributes enter scoring or review improperly | Fairness and discrimination risk increases |
| Weak override tracking | Medium | Human corrections are not captured | The system cannot improve or prove governance |

The naive design cannot be repaired with disclaimers. The decision boundary must change.

## Step 1: Separate Evidence Preparation from Decision Authority

Let us put the model in the right role.

Figure 18-2. The model prepares evidence; policy or humans decide.

```text
Request
   |
   v
Policy and access gate
   |
   v
Evidence preparation
   |
   v
Human or deterministic decision
```

As shown in Figure 18-2:

1. Consent, access, and request policy run first.
2. The model or extractor prepares structured evidence.
3. Domain policy applies hard rules and review requirements.
4. A clinician, counsel, analyst, or recruiter owns final authority when required.

Medical systems route diagnosis to clinicians. Legal systems prepare clause findings for counsel. Fraud systems compute signals and route cases. Resume systems score explicit criteria after redaction.

## Step 2: Add Domain-Specific Guardrails

Let us add controls that differ by domain.

Figure 18-3. Each regulated domain adds its own review boundary.

```text
Evidence packet
      |
      +--> medical: clinician review
      +--> legal: counsel review
      +--> financial: analyst review
      +--> hiring: recruiter review
```

As shown in Figure 18-3:

1. Medical workflows detect red flags and route to clinicians.
2. Legal workflows cite playbooks and require counsel review.
3. Financial workflows validate fields, risk, and analyst cases.
4. Hiring workflows redact protected attributes and score explicit criteria.

The common architecture is evidence plus authority. The domain defines the authority boundary.

## Production Runtime Flow

Let us walk through a regulated AI request.

1. The request enters with identity, tenant, role, consent, data class, and idempotency key.
2. Policy checks eligibility, allowed use, and prohibited claims.
3. The system extracts or retrieves evidence from approved sources.
4. Sensitive or protected attributes are removed when policy requires it.
5. The model prepares a structured summary, risk finding, or recommendation.
6. Deterministic guardrails check thresholds, red flags, required fields, and fairness constraints.
7. The workflow routes to approved, denied, no answer, needs review, clinician review, counsel review, analyst case, or recruiter review.
8. Audit records evidence IDs, model version, policy version, reason codes, reviewer state, and terminal status.

The system does not hide the decision boundary.

## Key Design Decision: Model Decision or Evidence Supplier

Option A: model as decision-maker

Pros:
- Fast user experience.
- Simple product flow.
- Appears intelligent in demos.

Cons:
- Final authority is opaque and unstable.
- Human review becomes after-the-fact cleanup.
- Compliance and appeal evidence is weak.
- Protected attributes and sensitive context can leak into decisions.

Option B: model as evidence supplier

Pros:
- Final authority is explicit.
- Evidence packets support review and appeal.
- Domain policy remains deterministic and versioned.
- Model improvements do not change authority boundaries.

Cons:
- Some workflows are slower.
- Review queues need staffing and operations.
- Product teams must design non-final response states.

For regulated AI, Option B is the architecture. The model can assist. It cannot own the decision.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Medical intake | 20 requests per second peak |
| Fraud review | 200 transactions per second peak |
| Legal review | 2,000 documents per day |
| Resume screening | 100,000 applications per week |
| Review route | 5 to 30 percent by domain |
| Audit retention | 7 years or domain policy |
| Human override tracking | 100 percent of reviewed cases |

The review percentage varies. The need for evidence does not.

## The Decision We Almost Got Wrong

The tempting decision was to block final decisions in the UI but let the model generate the recommendation internally.

It looked safe because a human still clicked approve. The failure appeared during audit. Reviewers were anchoring on model wording, and the system did not record which source evidence supported each recommendation.

The non-obvious problem was that human review requires structured evidence, not only a model summary.

We changed the design by making the model prepare cited evidence packets and requiring reviewers to approve reason-coded outcomes.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Consent and access gate, evidence packet,      |
|             prohibited-claim validation, domain review     |
|             state, reason codes, audit trail               |
| Defer this: Automated reviewer assignment and advanced     |
|             fairness dashboards                            |
| Skip this: Model-owned final decisions in regulated        |
|             workflows                                      |
| Risk accepted: More cases route to human review early      |
+------------------------------------------------------------+
```

The minimum viable version protects authority boundaries.

## Reference Code

Start with `examples/governance-moderation/labs/07-09-medical-diagnosis-assistant/app/service.py`. Then compare the fraud, legal document review, financial document processing, and resume screening lab services for the same evidence-supplier pattern.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-18`.

## Wrap Up

After this chapter, the system can:

- keep the model out of final authority roles
- prepare evidence packets for clinical, legal, financial, and hiring review
- enforce consent, access, redaction, and prohibited-claim policy
- audit decisions with evidence and reviewer state

It still cannot:

- design fairness monitoring, appeal workflows, and review queue operations deeply enough
- continuously assure model and policy behavior after deployment

Those are the jobs of the next two chapters.

Design principle:

In regulated AI, the model supplies evidence. The system or human authority makes the decision.
