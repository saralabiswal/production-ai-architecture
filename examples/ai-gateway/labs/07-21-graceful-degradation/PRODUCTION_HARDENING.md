# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates a graceful degradation ladder. A production system needs route-specific fallback policy, freshness controls, user-facing messaging, and operational metrics.

Reference code sketch: [production_reference.py](production_reference.py)

## Fallback Policy

- Define allowed fallback sources by route, tenant, risk level, and data sensitivity.
- Prefer smaller model or alternate provider when quality requirements allow.
- Use cached answers only when freshness requirements are compatible.
- Queue human review for high-risk or regulated workflows.

## User Experience

- Make degraded status visible to callers and users.
- Explain whether content came from cache, template, review queue, or smaller model.
- Avoid silently serving stale content.

## Safety

- Disable weak fallbacks for medical, legal, financial, safety, or compliance-critical tasks.
- Keep fallback templates bounded and policy-reviewed.
- Audit fallback reason codes and source.

## Observability

- Track model unavailable rate, fallback source mix, unavailable rate, review queue growth, stale response rate, and recovery time.
