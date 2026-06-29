# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for conversational memory. A production system needs stronger controls around consent, storage, recall, deletion, observability, and privacy review.

Reference code sketch: [production_reference.py](production_reference.py)

## Consent and User Control

- Use explicit opt-in for durable memory.
- Show users what is remembered and why.
- Support edit, delete, export, and disable-memory workflows.
- Record consent version and policy version with each memory.

## Memory Governance

- Classify memories by type, sensitivity, and retention period.
- Block secrets, payment data, health data, and other regulated content unless the product has an approved policy.
- Use a review queue for ambiguous memory writes.
- Separate conversation logs from durable profile memory.

## Retrieval Safety

- Filter by tenant, user, region, and product context.
- Score relevance and confidence before injecting memory into prompts.
- Limit how many memories can be recalled per turn.
- Avoid recalling memories into unrelated tasks.

## Security and Privacy

- Encrypt durable memory at rest.
- Keep audit records free of unnecessary raw sensitive text.
- Propagate deletion to search indexes, caches, and backups according to policy.
- Run regular privacy and abuse reviews.

## Observability

- Track memory write rate, deletion rate, recall precision, blocked-memory rate, user opt-out rate, and replay rate.
