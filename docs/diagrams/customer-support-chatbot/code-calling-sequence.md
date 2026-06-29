# Customer Support Chatbot Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps blueprint `BP-02` to the concrete methods in `examples/agent-workflow/labs/bp-02-customer-support-chatbot`.

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_customer_support_chatbot.py
  participant Req as SupportRequest
  participant S as CustomerSupportChatbotService
  participant Store as ConversationStore
  participant Policy as policy.py
  participant Intent as IntentClassifier
  participant KB as SupportKnowledgeBase
  participant Planner as SupportActionPlanner
  participant Tools as SupportToolExecutor

  Test->>Req: 01. SupportRequest(...)
  Test->>S: 02. handle(request)
  S->>Store: 03. get_result(idempotency_key)
  alt Replayed request
    Store-->>S: SupportResponse(replayed=true)
    S-->>Test: replayed result
  else New request
    Store-->>S: None
    S->>Policy: 04. evaluate_request(request)
    alt Request denied
      S->>S: _result(policy_denied)
      S-->>Test: policy_denied
    else Request allowed
      S->>Store: 05. load(conversation_id)
      S->>Intent: 06. classify(request, state)
      S->>KB: 07. retrieve(request, intent)
      alt Request policy handoff
        S->>S: _result(waiting_handoff)
        S-->>Test: waiting_handoff
      else Continue
        S->>Planner: 09. plan(request, intent)
        S->>Policy: 11. evaluate_action(request, action, intent)
        alt Action policy handoff
          S->>S: _result(waiting_handoff)
          S-->>Test: waiting_handoff
        else Action allowed
          S->>Tools: 12. execute(action)
          Tools-->>S: ToolResult
          S->>S: 13. _answer(...)
          S->>Store: 15. append(...)
          S->>Store: 16. save_result(...)
          S-->>Test: SupportResponse
        end
      end
    end
  end
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `SupportRequest(...)` | Build the typed support request. | Tenant, user, conversation ID, message, auth, idempotency. | `SupportRequest`. |
| 02 | `CustomerSupportChatbotService.handle()` | Orchestrate one support turn. | `SupportRequest`. | `SupportResponse`. |
| 03 | `ConversationStore.get_result()` | Prevent duplicate tool side effects for repeated keys. | Optional idempotency key. | Stored response or `None`. |
| 04 | `evaluate_request()` | Stop sensitive data or explicit escalation before intent work. | `SupportRequest`. | `PolicyDecision`. |
| 05 | `ConversationStore.load()` | Load bounded conversation memory. | Conversation ID. | `ConversationState`. |
| 06 | `IntentClassifier.classify()` | Map message to a controlled support intent. | Request and state. | `IntentResult`. |
| 07 | `SupportKnowledgeBase.retrieve()` | Return approved support articles. | Request and intent. | `list[KnowledgeArticle]`. |
| 09 | `SupportActionPlanner.plan()` | Propose a support action. | Request and intent. | Optional `ToolAction`. |
| 11 | `evaluate_action()` | Check the proposed tool side effect. | Request, action, intent. | `PolicyDecision`. |
| 12 | `SupportToolExecutor.execute()` | Execute one approved support tool. | `ToolAction`. | `ToolResult`. |
| 15-16 | `append()` and `save_result()` | Persist conversation state and terminal result. | Turn data and response. | Stored state/result. |
