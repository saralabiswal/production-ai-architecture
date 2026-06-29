# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates legal review support. A production system needs stronger controls around source access, privilege, playbook governance, clause extraction, legal review, audit, retention, and confidentiality.

Reference code sketch: [production_reference.py](production_reference.py)

## Governance

- Treat model output as review support, not legal advice.
- Require counsel approval for final decisions.
- Version playbooks, prompts, models, and clause schemas.
- Track jurisdiction and contract-type applicability.

## Extraction and Review

- Preserve clause offsets, page numbers, source evidence, and confidence.
- Check missing required clauses.
- Route high-risk or low-confidence findings to counsel.
- Capture reviewer outcomes and corrections.

## Security

- Enforce matter, tenant, group, and classification access.
- Protect privileged and confidential content.
- Minimize raw legal text in audit.
- Apply retention and legal hold policies.

## Observability

- Track review volume, risk finding rates, playbook version performance, reviewer override rate, and queue age.
