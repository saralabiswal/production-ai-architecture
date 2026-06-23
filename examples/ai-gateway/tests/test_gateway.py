"""Behavior tests for the AI Gateway learning example.

These tests are meant to be read after `GatewayService.handle()`.

Learning format:
- Setup: create a request/config condition that exercises one gateway branch.
- Exercise: call `gateway.handle(request, headers)`.
- Assert: verify status, reason codes, provider calls, cache, or audit effects.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]

# Tests run from the repository root, so the example directory is added to
# `sys.path` to make imports like `from app.service import ...` work without
# installing a package.
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.config import default_config
from app.providers.aws_bedrock import AwsBedrockProvider, BedrockRuntimeConfig
from app.providers.mock import MockProvider
from app.providers.oci_generative_ai import OciGenerativeAiConfig, OciGenerativeAiProvider
from app.schemas import GatewayInput, GatewayOptions, GatewayRequest, Route
from app.service import GatewayService


def headers(scopes: str = "organization-ai-gateway:execute", tenant_id: str = "tnt_demo"):
    """Build HTTP-style headers for `resolve_identity()`.

    Purpose: tests can vary scope or tenant to exercise auth/policy branches
    without repeating the same header boilerplate.
    """

    return {
        "Authorization": "Bearer test-token",
        "X-Tenant-Id": tenant_id,
        "X-App-Id": "support-console",
        "X-Scopes": scopes,
    }


def request(
    *,
    tenant_id: str = "tnt_demo",
    request_id: str = "req_1",
    task: str = "summarize this conversation",
    content: str = "customer asked for order status",
    quality_tier: str = "standard",
    requested_model: str | None = None,
    allow_degraded: bool = True,
):
    """Build a typed `GatewayRequest` with test-friendly defaults.

    Purpose: each test changes only the fields relevant to the behavior under
    test, such as tenant, requested model, risky task, or provider-failure marker.
    """

    return GatewayRequest(
        tenant_id=tenant_id,
        user_id="usr_1",
        request_id=request_id,
        input=GatewayInput(task=task, content=content),
        options=GatewayOptions(
            quality_tier=quality_tier,
            requested_model=requested_model,
            allow_degraded=allow_degraded,
            max_output_tokens=200,
        ),
    )


def service():
    """Create a fresh gateway service for each test.

    Purpose: every test gets isolated config, cache, audit log, and provider
    call counts. The primary mock provider is configured to fail when content
    contains `simulate-provider-failure`.
    """

    config = default_config()
    providers = {
        "mock-primary": MockProvider("mock-primary", fail_on=("simulate-provider-failure",)),
        "mock-fallback": MockProvider("mock-fallback"),
    }
    return GatewayService(config=config, providers=providers)


class FakeBedrockClient:
    """Small fake that records the Bedrock Converse request shape."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "output": {
                "message": {
                    "role": "assistant",
                    "content": [{"text": "Bedrock response text"}],
                }
            },
            "usage": {
                "inputTokens": 12,
                "outputTokens": 4,
                "totalTokens": 16,
            },
            "stopReason": "end_turn",
            "metrics": {"latencyMs": 123},
        }


class FakeOciModel:
    """Small mutable object that behaves like an OCI SDK model in tests."""

    def __init__(self, **kwargs) -> None:
        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeOciModels:
    """Subset of OCI SDK model classes used by `OciGenerativeAiProvider`."""

    class ChatDetails(FakeOciModel):
        pass

    class OnDemandServingMode(FakeOciModel):
        pass

    class GenericChatRequest(FakeOciModel):
        API_FORMAT_GENERIC = "GENERIC"

    class TextContent(FakeOciModel):
        pass

    class SystemMessage(FakeOciModel):
        def __init__(self, **kwargs) -> None:
            kwargs.setdefault("role", "SYSTEM")
            super().__init__(**kwargs)

    class UserMessage(FakeOciModel):
        def __init__(self, **kwargs) -> None:
            kwargs.setdefault("role", "USER")
            super().__init__(**kwargs)

    class AssistantMessage(FakeOciModel):
        def __init__(self, **kwargs) -> None:
            kwargs.setdefault("role", "ASSISTANT")
            super().__init__(**kwargs)


class FakeOciClient:
    """Small fake that records the OCI Generative AI `chat()` call shape."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    def chat(self, chat_details, **kwargs):
        self.calls.append({"chat_details": chat_details, "kwargs": kwargs})
        assistant_message = FakeOciModels.AssistantMessage(
            content=[FakeOciModels.TextContent(text="OCI response text")]
        )
        chat_response = FakeOciModel(
            choices=[
                FakeOciModel(
                    index=0,
                    message=assistant_message,
                    finish_reason="stop",
                )
            ],
            usage=FakeOciModel(
                prompt_tokens=11,
                completion_tokens=5,
                total_tokens=16,
            ),
        )
        return FakeOciModel(
            data=FakeOciModel(
                model_id="model-returned-by-oci",
                model_version="2026.01",
                chat_response=chat_response,
            )
        )


class GatewayServiceTests(unittest.TestCase):
    """Core service-level tests for gateway control-path branches."""

    def test_tenant_without_budget_is_blocked(self):
        """Gate 3: budget preflight denies requests before provider execution.

        Production lesson: the gateway should reject over-budget requests before
        spending model tokens or calling a provider.
        """

        # Setup: shrink the demo tenant's remaining budget below the estimated
        # request size.
        gateway = service()
        gateway.config.tenant_policies["tnt_demo"].remaining_tokens = 1

        # Exercise: run the normal request through the full service path.
        response = gateway.handle(request(), headers())

        # Assert: the request is denied with a budget reason and still audited.
        self.assertEqual(response.status, "policy_denied")
        self.assertIn("budget_exhausted", response.policy_decision.reason_codes)
        self.assertEqual(len(gateway.audit_log.events), 1)

    def test_disallowed_model_is_rejected(self):
        """Gate 2: tenant model allowlist blocks unauthorized model requests.

        Production lesson: HTTP callers may request a model, but policy decides
        whether that tenant is allowed to use it.
        """

        # Setup: restricted tenant asks for `mock-large`, which is not in its
        # configured model allowlist.
        gateway = service()
        req = request(
            tenant_id="tnt_restricted",
            requested_model="mock-large",
        )

        response = gateway.handle(req, headers(tenant_id="tnt_restricted"))

        # Assert: policy denial happens before route/provider execution.
        self.assertEqual(response.status, "policy_denied")
        self.assertIn("model_not_allowed", response.policy_decision.reason_codes)
        self.assertEqual(len(gateway.audit_log.events), 1)

    def test_high_risk_request_routes_to_review(self):
        """Gate 2: high-risk content pauses for review before provider calls.

        Production lesson: review-required requests are not failed, but the
        gateway must not call the model until approval happens elsewhere.
        """

        # Setup: this phrase appears in the configured review terms.
        gateway = service()
        req = request(task="medical diagnosis for patient symptoms")

        response = gateway.handle(req, headers())

        # Assert: request waits for review and primary provider was never called.
        self.assertEqual(response.status, "waiting_review")
        self.assertTrue(response.policy_decision.review_required)
        self.assertIn("human_review_required", response.policy_decision.reason_codes)
        self.assertEqual(gateway.providers["mock-primary"].call_count, 0)

    def test_provider_failure_uses_fallback_when_degraded_allowed(self):
        """Provider path: primary failure routes to fallback when allowed.

        Production lesson: degraded behavior should be explicit, routed, and
        visible in the response instead of silently hiding provider failures.
        """

        # Setup: `mock-primary` raises ProviderError when this marker appears in
        # the prompt content.
        gateway = service()
        req = request(content="simulate-provider-failure")

        response = gateway.handle(req, headers())

        # Assert: primary failed once, fallback served once, and response exposes
        # degraded status and reason.
        self.assertEqual(response.status, "degraded")
        self.assertEqual(response.route.route_id, "fallback")
        self.assertEqual(response.degraded_reason, "primary_provider_failed")
        self.assertEqual(gateway.providers["mock-primary"].call_count, 1)
        self.assertEqual(gateway.providers["mock-fallback"].call_count, 1)

    def test_audit_event_is_emitted_for_policy_denial(self):
        """Audit path: denied requests still produce audit events.

        Production lesson: rejected requests are important security/governance
        evidence and should not disappear from operational records.
        """

        # Setup: remove required execution scope so policy denies the request.
        gateway = service()

        response = gateway.handle(request(), headers(scopes=""))

        # Assert: terminal policy denial wrote exactly one audit event.
        self.assertEqual(response.status, "policy_denied")
        self.assertEqual(len(gateway.audit_log.events), 1)
        self.assertEqual(gateway.audit_log.events[0].action, "policy_denied")

    def test_cache_hit_avoids_second_provider_call(self):
        """Gate 4: repeated identical context returns cached response.

        Production lesson: safe, stable, scoped requests can skip duplicate model
        calls when the cache key matches tenant/app/route/model/policy/content.
        """

        # Setup: same request object and same headers means the generated cache
        # key is identical across calls.
        gateway = service()
        req = request(request_id="req_cache")

        # Exercise: first call writes cache; second call should read it.
        first = gateway.handle(req, headers())
        second = gateway.handle(req, headers())

        # Assert: both responses complete, the second is cached, and provider was
        # called only once across both requests.
        self.assertEqual(first.status, "completed")
        self.assertEqual(second.status, "completed")
        self.assertTrue(second.cached)
        self.assertEqual(gateway.providers["mock-primary"].call_count, 1)

    def test_aws_bedrock_provider_uses_converse_api_shape(self):
        """Provider adapter: Bedrock implementation uses the Converse API shape.

        Production lesson: the gateway service can stay provider-neutral while a
        provider adapter maps `GatewayRequest` and `Route` to a real cloud API.
        This test uses a fake client, so it does not require AWS credentials.
        """

        fake_client = FakeBedrockClient()
        provider = AwsBedrockProvider(
            config=BedrockRuntimeConfig(
                system_prompt="You are a support assistant.",
                temperature=0.0,
                request_metadata={"app_id": "support-console"},
            ),
            client=fake_client,
        )
        route = Route(
            route_id="bedrock-standard",
            provider="aws-bedrock",
            model="anthropic.claude-3-5-sonnet-20240620-v1:0",
            quality_tier="standard",
            timeout_ms=12_000,
        )

        result = provider.generate(request(), route)

        self.assertEqual(result.text, "Bedrock response text")
        self.assertEqual(result.usage.input_tokens, 12)
        self.assertEqual(result.usage.output_tokens, 4)
        self.assertEqual(fake_client.calls[0]["modelId"], route.model)
        self.assertEqual(fake_client.calls[0]["messages"][0]["role"], "user")
        self.assertEqual(
            fake_client.calls[0]["messages"][0]["content"][0]["text"],
            "summarize this conversation\ncustomer asked for order status",
        )
        self.assertEqual(fake_client.calls[0]["inferenceConfig"]["maxTokens"], 200)
        self.assertEqual(fake_client.calls[0]["system"][0]["text"], "You are a support assistant.")

    def test_oci_provider_uses_chat_api_shape(self):
        """Provider adapter: OCI implementation uses Generative AI chat shape.

        Production lesson: OCI uses SDK model objects rather than Bedrock-style
        dictionaries, but the gateway service can still depend on the same
        provider-neutral `generate()` method.
        """

        fake_client = FakeOciClient()
        provider = OciGenerativeAiProvider(
            config=OciGenerativeAiConfig(
                compartment_id="ocid1.compartment.oc1..example",
                system_prompt="You are a support assistant.",
                temperature=0.0,
                metadata={"app_id": "support-console"},
            ),
            client=fake_client,
            models=FakeOciModels,
        )
        route = Route(
            route_id="oci-standard",
            provider="oci-generative-ai",
            model="cohere.command-r-plus",
            quality_tier="standard",
            timeout_ms=12_000,
        )

        result = provider.generate(request(), route)

        self.assertEqual(result.text, "OCI response text")
        self.assertEqual(result.usage.input_tokens, 11)
        self.assertEqual(result.usage.output_tokens, 5)

        call = fake_client.calls[0]
        chat_details = call["chat_details"]
        chat_request = chat_details.chat_request
        self.assertEqual(chat_details.compartment_id, "ocid1.compartment.oc1..example")
        self.assertEqual(chat_details.serving_mode.model_id, route.model)
        self.assertEqual(call["kwargs"]["opc_request_id"], "req_1")
        self.assertEqual(chat_request.api_format, "GENERIC")
        self.assertEqual(chat_request.max_tokens, 200)
        self.assertEqual(chat_request.temperature, 0.0)
        self.assertEqual(chat_request.metadata["app_id"], "support-console")
        self.assertEqual(chat_request.messages[0].role, "SYSTEM")
        self.assertEqual(chat_request.messages[0].content[0].text, "You are a support assistant.")
        self.assertEqual(chat_request.messages[1].role, "USER")
        self.assertEqual(
            chat_request.messages[1].content[0].text,
            "summarize this conversation\ncustomer asked for order status",
        )


if __name__ == "__main__":
    unittest.main()
