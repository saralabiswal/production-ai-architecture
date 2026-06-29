# ID Conventions

This repository uses stable, typed IDs so book chapters, architecture
blueprints, reference implementations, patterns, and code walkthroughs do not
collide.

| Prefix | Scope | Example | Filesystem Form |
| --- | --- | --- | --- |
| `CH` | Book chapters | `CH-01` | `book/chapters/01-ai-systems-are-distributed-systems.md` |
| `BP` | Architecture blueprints and their labs | `BP-01` | `docs/blueprints/bp-01-ai-coding-agent.md` |
| `REF` | Reference implementations | `REF-01` | `examples/ai-gateway/` |
| `PAT` | Reusable architecture patterns | `PAT-01` | `docs/patterns/ai-gateway.md` |

## Blueprint Paths

Blueprint documents use lowercase path IDs:

```text
docs/blueprints/bp-01-ai-coding-agent.md
docs/blueprints/bp-24-ai-gateway-proxy.md
```

Blueprint-specific runnable labs reuse the same blueprint ID under the owning
reference implementation:

```text
examples/agent-workflow/labs/bp-01-ai-coding-agent/
examples/ai-gateway/labs/bp-16-latency-vs-quality/
```

Use `BP-xx` in prose, tables, diagrams, and book source maps. Use `bp-xx` only
inside filesystem paths.

## Local Sequence Numbers

Implementation guides and code comments may use local walkthrough labels:

```text
Sequence 05-06
Gate 1
```

These are not global IDs. They describe the order of operations inside one
implementation or lab. Do not use sequence numbers to identify blueprints,
chapters, patterns, or reference implementations.
