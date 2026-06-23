"""Cloud-provider adapter tests for the Latency Quality Router lab.

These tests do not call AWS or OCI. They use fake clients to prove that the
adapter builds the same request shape the real SDK methods expect.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.providers.aws_bedrock import AwsBedrockLatencyProvider, BedrockLatencyConfig
from app.providers.oci_generative_ai import OciGenerativeAiLatencyProvider, OciLatencyConfig
from app.schemas import (
    Constraints,
    LatencyQualityRequest,
    ModelRoute,
    RetrievedContext,
    RiskContext,
    TaskInput,
)


def request() -> LatencyQualityRequest:
    """Build a grounded-answer request for provider adapter tests."""

    return LatencyQualityRequest(
        tenant_id="tnt_demo",
        user_id="usr_1",
        request_id="req_cloud_1",
        task=TaskInput(
            type="grounded_answer",
            content="What is the refund window for enterprise support?",
            source_refs=["kb://refund-policy"],
        ),
        constraints=Constraints(latency_budget_ms=6000, quality_tier="premium"),
        risk=RiskContext(tier="medium", data_classification="internal"),
    )


def route(provider: str = "aws-bedrock") -> ModelRoute:
    """Build a provider route that looks like a cloud model route."""

    return ModelRoute(
        route_id="quality-large",
        provider=provider,
        model="anthropic.claude-3-5-sonnet-20240620-v1:0",
        timeout_ms=5000,
        quality_score=0.93,
        cost_per_1k_tokens=0.008,
    )


def contexts() -> list[RetrievedContext]:
    """Build retrieved context with a chunk ID the fake model can cite."""

    return [
        RetrievedContext(
            doc_id="refund_policy",
            chunk_id="refund_policy#1",
            text="Enterprise support refunds are available within 30 days.",
            source_uri="kb://refund-policy",
            score=3,
        )
    ]


class FakeBedrockClient:
    """Small fake that records the Bedrock Converse request shape."""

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
                                "Enterprise support refunds are available "
                                "within 30 days. Citation: refund_policy#1"
                            )
                        }
                    ]
                }
            },
            "usage": {"inputTokens": 101, "outputTokens": 22},
            "metrics": {"latencyMs": 321},
            "stopReason": "end_turn",
        }


class FakeOciModel:
    """Small mutable object that behaves like an OCI SDK model in tests."""

    def __init__(self, **kwargs) -> None:
        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeOciModels:
    """Subset of OCI SDK model classes used by the OCI provider adapter."""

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


class FakeOciClient:
    """Small fake that records the OCI chat request shape."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    def chat(self, chat_details, **kwargs):
        self.calls.append({"chat_details": chat_details, "kwargs": kwargs})
        message = FakeOciModels.AssistantMessage(
            content=[
                FakeOciModels.TextContent(
                    text=(
                        "Enterprise support refunds are available within "
                        "30 days. Citation: refund_policy#1"
                    )
                )
            ]
        )
        usage = FakeOciModel(prompt_tokens=88, completion_tokens=19)
        chat_response = FakeOciModel(
            choices=[FakeOciModel(message=message)],
            usage=usage,
        )
        return FakeOciModel(data=FakeOciModel(chat_response=chat_response))


class CloudProviderAdapterTests(unittest.TestCase):
    """Provider-specific request-shape tests for optional cloud adapters."""

    def test_aws_bedrock_provider_uses_converse_api_shape(self):
        """AWS adapter maps route/model/context into Bedrock Converse fields."""

        fake_client = FakeBedrockClient()
        provider = AwsBedrockLatencyProvider(
            config=BedrockLatencyConfig(
                max_tokens=256,
                performance_latency="optimized",
                request_metadata={"app": "latency-quality-router"},
            ),
            client=fake_client,
        )

        result = provider.generate(request(), route("aws-bedrock"), contexts())

        call = fake_client.calls[0]
        self.assertEqual(call["modelId"], "anthropic.claude-3-5-sonnet-20240620-v1:0")
        self.assertEqual(call["messages"][0]["role"], "user")
        self.assertIn("refund_policy#1", call["messages"][0]["content"][0]["text"])
        self.assertEqual(call["inferenceConfig"]["maxTokens"], 256)
        self.assertEqual(call["performanceConfig"]["latency"], "optimized")
        self.assertEqual(call["requestMetadata"]["request_id"], "req_cloud_1")
        self.assertEqual(call["requestMetadata"]["app"], "latency-quality-router")
        self.assertEqual(result.input_tokens, 101)
        self.assertEqual(result.output_tokens, 22)
        self.assertEqual(result.latency_ms, 321)
        self.assertEqual(result.citations, ["refund_policy#1"])

    def test_oci_provider_uses_chat_api_shape(self):
        """OCI adapter maps route/model/context into ChatDetails fields."""

        fake_client = FakeOciClient()
        provider = OciGenerativeAiLatencyProvider(
            config=OciLatencyConfig(
                compartment_id="ocid1.compartment.oc1..example",
                max_tokens=256,
                metadata={"app": "latency-quality-router"},
            ),
            client=fake_client,
            models=FakeOciModels,
        )
        oci_route = route("oci-generative-ai")

        result = provider.generate(request(), oci_route, contexts())

        call = fake_client.calls[0]
        details = call["chat_details"]
        self.assertEqual(details.compartment_id, "ocid1.compartment.oc1..example")
        self.assertEqual(details.serving_mode.model_id, oci_route.model)
        self.assertEqual(details.chat_request.api_format, "GENERIC")
        self.assertEqual(details.chat_request.max_tokens, 256)
        self.assertEqual(details.chat_request.metadata["request_id"], "req_cloud_1")
        self.assertEqual(details.chat_request.metadata["app"], "latency-quality-router")
        self.assertEqual(call["kwargs"]["opc_request_id"], "req_cloud_1")
        self.assertEqual(result.input_tokens, 88)
        self.assertEqual(result.output_tokens, 19)
        self.assertEqual(result.citations, ["refund_policy#1"])


if __name__ == "__main__":
    unittest.main()
