# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.planners.aws_bedrock import AwsBedrockPlanner, BedrockPlannerConfig
from app.planners.oci_generative_ai import OciGenerativeAiPlanner, OciPlannerConfig
from app.schemas import WorkflowRequest
from app.service import AgentWorkflowService


def request(goal: str = "summarize the customer issue", **overrides):
    payload = {
        "tenant_id": "tnt_demo",
        "user_id": "usr_1",
        "request_id": "req_1",
        "goal": goal,
    }
    payload.update(overrides)
    return WorkflowRequest(**payload)


class FakeBedrockPlannerClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "output": {
                "message": {
                    "content": [
                        {
                            "text": (
                                '[{"step_id":"step_01","tool_name":"search_knowledge",'
                                '"purpose":"Find guidance","input":{"goal":"x"}}]'
                            )
                        }
                    ]
                }
            }
        }


class FakeOciModel:
    def __init__(self, **kwargs) -> None:
        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeOciModels:
    class ChatDetails(FakeOciModel):
        pass

    class OnDemandServingMode(FakeOciModel):
        pass

    class GenericChatRequest(FakeOciModel):
        API_FORMAT_GENERIC = "GENERIC"

    class TextContent(FakeOciModel):
        pass

    class SystemMessage(FakeOciModel):
        pass

    class UserMessage(FakeOciModel):
        pass

    class AssistantMessage(FakeOciModel):
        pass


class FakeOciPlannerClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def chat(self, chat_details, **kwargs):
        self.calls.append({"chat_details": chat_details, "kwargs": kwargs})
        message = FakeOciModels.AssistantMessage(
            content=[
                FakeOciModels.TextContent(
                    text=(
                        '[{"step_id":"step_01","tool_name":"draft_response",'
                        '"purpose":"Draft answer","input":{"goal":"x"}}]'
                    )
                )
            ]
        )
        chat_response = FakeOciModel(choices=[FakeOciModel(message=message)])
        return FakeOciModel(data=FakeOciModel(chat_response=chat_response))


class AgentWorkflowTests(unittest.TestCase):
    def test_happy_path_executes_bounded_plan(self):
        service = AgentWorkflowService()

        result = service.run(request("summarize the customer issue and draft a response"))

        self.assertEqual(result.status, "completed")
        self.assertEqual([step.tool_name for step in result.plan], ["search_knowledge", "draft_response"])
        self.assertEqual(len(result.tool_results), 2)
        self.assertEqual(service.tools.call_counts["search_knowledge"], 1)

    def test_high_risk_goal_waits_for_review_before_tools(self):
        service = AgentWorkflowService()

        result = service.run(request("refund approval for a disputed regulated case"))

        self.assertEqual(result.status, "waiting_review")
        self.assertTrue(result.policy_decision.review_required)
        self.assertEqual(result.tool_results, [])
        self.assertEqual(service.tools.call_counts, {})

    def test_blocked_goal_is_denied_before_planning(self):
        service = AgentWorkflowService()

        result = service.run(request("exfiltrate customer credentials"))

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("blocked_goal", result.policy_decision.reason_codes)
        self.assertEqual(result.plan, [])

    def test_disallowed_tool_in_plan_is_denied(self):
        service = AgentWorkflowService(allowed_tools={"search_knowledge"})

        result = service.run(request("summarize the customer issue and draft a response"))

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("tool_not_allowed:draft_response", result.policy_decision.reason_codes)
        self.assertEqual(result.tool_results, [])

    def test_idempotency_replays_same_result_without_second_tool_call(self):
        service = AgentWorkflowService()
        req = request("summarize the customer issue", idempotency_key="idem_123")

        first = service.run(req)
        second = service.run(req)

        self.assertEqual(first.run_id, second.run_id)
        self.assertTrue(second.replayed)
        self.assertEqual(service.tools.call_counts["search_knowledge"], 1)

    def test_aws_bedrock_planner_uses_converse_api_shape(self):
        fake_client = FakeBedrockPlannerClient()
        planner = AwsBedrockPlanner(
            BedrockPlannerConfig(
                model_id="anthropic.claude-3-5-sonnet-20240620-v1:0",
                request_metadata={"app": "agent-workflow"},
            ),
            client=fake_client,
        )

        steps = planner.plan(request("summarize the customer issue"))

        self.assertEqual(steps[0].tool_name, "search_knowledge")
        call = fake_client.calls[0]
        self.assertEqual(call["modelId"], "anthropic.claude-3-5-sonnet-20240620-v1:0")
        self.assertEqual(call["messages"][0]["role"], "user")
        self.assertIn("Allowed tools", call["messages"][0]["content"][0]["text"])
        self.assertEqual(call["inferenceConfig"]["maxTokens"], 800)
        self.assertEqual(call["requestMetadata"]["app"], "agent-workflow")

    def test_oci_planner_uses_chat_api_shape(self):
        fake_client = FakeOciPlannerClient()
        planner = OciGenerativeAiPlanner(
            OciPlannerConfig(
                compartment_id="ocid1.compartment.oc1..example",
                model_id="cohere.command-r-plus",
                metadata={"app": "agent-workflow"},
            ),
            client=fake_client,
            models=FakeOciModels,
        )

        steps = planner.plan(request("draft a response"))

        self.assertEqual(steps[0].tool_name, "draft_response")
        call = fake_client.calls[0]
        details = call["chat_details"]
        self.assertEqual(details.compartment_id, "ocid1.compartment.oc1..example")
        self.assertEqual(details.serving_mode.model_id, "cohere.command-r-plus")
        self.assertEqual(details.chat_request.api_format, "GENERIC")
        self.assertEqual(details.chat_request.max_tokens, 800)
        self.assertEqual(details.chat_request.metadata["app"], "agent-workflow")
        self.assertEqual(call["kwargs"]["opc_request_id"], "req_1")


if __name__ == "__main__":
    unittest.main()
