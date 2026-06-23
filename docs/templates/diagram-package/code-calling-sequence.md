# Scenario Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the architecture to the implementation call path.

Use this file when the scenario has runnable code. If the scenario is documentation-only, keep this file as a placeholder and mark implementation as pending.

```mermaid
sequenceDiagram
  autonumber
  participant UI as UI or Client
  participant H as HTTP Handler
  participant Req as Request Schema
  participant S as Service
  participant P as Policy
  participant E as Executor
  participant A as Audit

  UI->>H: 01. Submit request
  H->>Req: 02. Parse and validate payload
  Req-->>H: 03. Request object
  H->>S: 04. handle(request, headers)
  S->>P: 05. evaluate policy
  P-->>S: 06. policy decision

  alt Denied
    S->>A: 07a. write denial audit
    S-->>H: 08a. denied response
  else Allowed
    S->>E: 07b. execute workflow
    E-->>S: 08b. result
    S->>A: 09b. write completed audit
    S-->>H: 10b. completed response
  end

  H-->>UI: 11. JSON response
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `clientSubmit()` | Submit scenario request. | Form or API payload. | HTTP request. |
| 02 | `Request.from_dict()` | Normalize raw payload. | JSON dictionary. | Request object. |
| 04 | `Service.handle()` | Orchestrate workflow. | Request and headers. | Response object. |
| 05 | `evaluate_policy()` | Apply deterministic controls. | Request and identity. | Policy decision. |
| 07b | `execute()` | Run the allowed workflow. | Request context. | Result. |
| 09b | `audit.write()` | Persist decision event. | Request, decision, result. | Audit event. |

