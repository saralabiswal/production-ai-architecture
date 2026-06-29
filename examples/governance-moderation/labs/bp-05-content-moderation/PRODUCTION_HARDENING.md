# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for AI content moderation. A production system needs stronger controls around classifier quality, policy versioning, reviewer operations, quarantine, appeals, audit, evaluation, and incident response.

Reference code sketch: [production_reference.py](production_reference.py)

## Classification

- Use provider guardrails, internal classifiers, and deterministic rules as separate signals.
- Calibrate thresholds per channel, language, region, and user cohort.
- Track classifier versions and confidence scores.
- Add specialized models for self-harm, child safety, hate, violence, sexual content, spam, fraud, and policy evasion.

## Policy

- Version moderation policy and preserve reason codes.
- Keep product policy outside model prompts.
- Support tenant, channel, region, age group, and legal requirements.
- Separate allow, review, block, escalate, quarantine, appeal, and enforcement actions.

## Review Operations

- Route queues by severity, language, policy area, and reviewer skill.
- Provide limited evidence packets, not full raw content by default.
- Track reviewer outcomes, disagreements, and service-level agreements.
- Support urgent escalation paths for self-harm or imminent harm.

## Quarantine and Enforcement

- Hide blocked or escalated content before downstream distribution.
- Apply user strikes, temporary suspensions, or permanent bans through separate enforcement policy.
- Avoid treating review-required content as a final strike until review resolves.
- Make enforcement reversible when appeals succeed.

## Appeals

- Store original decision context for appeal reviewers.
- Route appeals to a separate queue from first-pass moderation.
- Preserve appeal reason, reviewer outcome, and final enforcement update.
- Track appeal overturn rate as a model and policy quality signal.

## Audit and Compliance

- Write immutable audit events for content hash, action, reason codes, policy version, classifier version, reviewer outcome, and trace ID.
- Avoid unnecessary raw-content storage in logs.
- Support retention, deletion, legal hold, and regulator export requirements.
- Keep policy changes and model changes reviewable.

## Evaluation

- Maintain golden sets by category, language, channel, severity, and protected user group.
- Measure precision, recall, false blocks, false allows, escalation correctness, and appeal overturns.
- Review critical misses separately from normal classifier errors.
- Continuously sample allowed content for quality drift.

## Operations

- Monitor moderation volume, block rate, review rate, escalation rate, appeal rate, queue age, classifier latency, and audit failures.
- Alert on spikes in self-harm, violence, child safety, policy evasion, or reviewer backlog.
- Maintain runbooks for classifier rollback, policy rollback, queue overflow, and critical safety incident handling.
