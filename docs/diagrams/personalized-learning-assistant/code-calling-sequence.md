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
  participant Test as test_personalized_learning_assistant.py
  participant Profile as LearnerProfile
  participant Req as LearningRequest
  participant Service as PersonalizedLearningAssistantService
  participant Policy as policy.py
  participant Assess as DiagnosticAssessor
  participant Catalog as LearningCatalog
  participant Planner as AdaptiveLearningPlanner
  participant Tutor as TutorComposer
  participant Progress as ProgressStore
  participant Audit as AuditLog
  Test->>Profile: 01. LearnerProfile(...)
  Test->>Req: 02. LearningRequest(...)
  Test->>Service: 03. handle(request)
  Service->>Policy: 04. evaluate_request(request)
  Service->>Assess: 05. assess(request)
  Service->>Catalog: 06. recommend(skill, level)
  Service->>Planner: 07. plan(learner, assessment, resources)
  Service->>Tutor: 08. compose(request, plan, resources)
  Service->>Progress: 09. update(...)
  Service->>Audit: 10. write(...)
  Service-->>Test: 11. LearningAssistantResult
```
