# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates a governed medical triage control flow. A production system needs stronger controls around clinical governance, consent, medical knowledge, model validation, clinician review, safety monitoring, privacy, audit, and regulatory compliance.

Reference code sketch: [production_reference.py](production_reference.py)

## Clinical Governance

- Define the system as clinical decision support, not autonomous diagnosis.
- Require clinician ownership for diagnosis and treatment decisions.
- Version clinical policies, guidance sources, prompts, models, and triage rules.
- Review all red-flag and escalation logic with qualified clinical leadership.

## Consent and Identity

- Verify patient identity, consent, guardian relationships, and delegated access.
- Keep tenant, patient, and care-team boundaries explicit.
- Fail closed when consent or eligibility cannot be verified.

## Safety Policy

- Route emergency red flags to urgent escalation.
- Route pediatric, high-severity, medication, pregnancy, chronic-condition, and abnormal-vital cases to clinician review.
- Block direct diagnosis or treatment-plan generation unless governed by approved clinical workflow.
- Preserve crisis and emergency escalation paths outside the model.

## Knowledge and Model Controls

- Use approved, versioned clinical guidance sources.
- Validate model outputs against prohibited claims such as definitive diagnosis or medication instructions.
- Store source citations and model/prompt versions with each response.
- Run offline evaluation with clinician-labeled cases before deployment.

## Review and Audit

- Create limited evidence packets for clinicians.
- Avoid unnecessary raw symptom logging.
- Record request ID, patient ID, policy version, signals, guidance source IDs, review packet ID, and trace ID.
- Track clinician overrides and outcome feedback.

## Privacy and Compliance

- Encrypt clinical data at rest and in transit.
- Apply retention, deletion, and access controls.
- Minimize data sent to model providers.
- Maintain audit trails for regulatory review.

## Observability

- Track emergency referral rate, clinician-review queue age, denial rate, signal distribution, model validation failures, audit failures, and clinician override rate.
- Alert on sudden changes in red-flag routing or review queue backlog.
