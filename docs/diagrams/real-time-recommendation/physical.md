# Real-time AI Recommendation Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  App[Web or Mobile App] --> Edge[API Gateway]
  Edge --> Service[Recommendation Service]
  Service --> FeatureStore[(Online Feature Store)]
  Service --> CandidateService[Candidate Service]
  Service --> Policy[Eligibility Policy]
  Service --> Ranker[Ranker Model]
  Service --> Fallback[(Fallback Lists)]
  Service --> Audit[(Serving Audit)]
  Service --> Metrics[Metrics and Traces]
  Events[Impression and Click Events] --> Stream[Event Stream]
  Stream --> Offline[Offline Training Pipeline]
  Offline --> FeatureStore
  Offline --> Ranker
```
