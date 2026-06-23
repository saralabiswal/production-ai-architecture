# Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_llm_fraud_detection.py
  participant Account as AccountContext
  participant Txn as TransactionEvent
  participant Service as LlmFraudDetectionService
  participant Policy as policy.py
  participant Signals as FraudSignalExtractor
  participant LLM as DeterministicLlmFraudReviewer
  participant Cases as FraudCaseQueue
  participant Holds as TransactionHoldStore
  participant Audit as AuditLog
  Test->>Account: 01. AccountContext(...)
  Test->>Txn: 02. TransactionEvent(...)
  Test->>Service: 03. evaluate(event)
  Service->>Policy: 04. evaluate_event(event)
  Service->>Signals: 05. extract(event, policy)
  Service->>LLM: 06. assess(event, signals)
  Service->>Policy: 07. decide(event, signals, assessment)
  opt challenge hold or decline
    Service->>Cases: 08. add(FraudCase)
  end
  opt hold
    Service->>Holds: 09. hold(transaction_id)
  end
  opt decline
    Service->>Holds: 10. decline(transaction_id)
  end
  Service->>Audit: 11. write(event, decision, signals, assessment)
  Service-->>Test: 12. FraudDetectionResult
```
