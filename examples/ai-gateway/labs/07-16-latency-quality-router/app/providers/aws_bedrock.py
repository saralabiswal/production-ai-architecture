"""Optional AWS Bedrock adapter for the Latency Quality Router lab.

This module is a learning reference for how the lab's provider-neutral
`ModelProvider` contract can call a real cloud API. It is not used by the
default workbench, which stays offline with `MockLatencyProvider`.

Official API documentation:
- Bedrock Runtime Converse, Boto3:
  https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/bedrock-runtime/client/converse.html
- Bedrock Runtime Converse, API reference:
  https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html

Actual AWS API shape shown here:

    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = bedrock.converse(
        modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
        messages=[
            {
                "role": "user",
                "content": [{"text": "Answer using source chunk IDs..."}],
            }
        ],
        system=[{"text": "Return citations as source chunk IDs."}],
        inferenceConfig={"maxTokens": 512, "temperature": 0.0},
        performanceConfig={"latency": "optimized"},
        requestMetadata={"tenant_id": "tnt_demo", "route_id": "quality-large"},
    )

Adapter mapping:
- `ModelRoute.model` -> Bedrock `modelId`
- request task/content/context -> Bedrock `messages`
- generation knobs -> Bedrock `inferenceConfig`
- latency preference -> Bedrock `performanceConfig`
- Bedrock output/usage/metrics -> local `ProviderResult`
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re
from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from ..schemas import LatencyQualityRequest, ModelRoute, ProviderResult, RetrievedContext
from .base import ProviderError


@dataclass(frozen=True)
class BedrockLatencyConfig:
    """Runtime configuration for the AWS Bedrock Converse adapter.

    Purpose: keep AWS-specific settings out of `LatencyQualityService` and make
    cloud behavior visible at the adapter boundary.
    """

    region_name: str | None = None
    system_prompt: str = (
        "You are serving a latency-quality router. Answer using the supplied "
        "context when present, and cite source chunk IDs exactly when grounding "
        "is required."
    )
    max_tokens: int = 512
    temperature: float | None = 0.0
    top_p: float | None = None
    stop_sequences: list[str] = field(default_factory=list)
    request_metadata: dict[str, str] = field(default_factory=dict)
    performance_latency: str | None = None
    service_tier_type: str | None = None
    default_confidence: float = 0.82
    guardrail_identifier: str | None = None
    guardrail_version: str | None = None


class AwsBedrockLatencyProvider:
    """Provider adapter that calls Amazon Bedrock Runtime `converse()`.

    Purpose: show how a real AWS model route can preserve the same
    provider-neutral contract used by the mock provider.
    """

    def __init__(
        self,
        name: str = "aws-bedrock",
        config: BedrockLatencyConfig | None = None,
        client: Any | None = None,
    ) -> None:
        """Create the provider with an optional injected Bedrock client.

        `client` exists so tests can pass a fake object. In production, omit it
        and the adapter lazily creates a Boto3 Bedrock Runtime client.
        """

        self.name = name
        self.config = config or BedrockLatencyConfig()
        self.client = client or self._create_client()
        self.call_count = 0

    def generate(
        self,
        request: LatencyQualityRequest,
        route: ModelRoute,
        contexts: list[RetrievedContext],
    ) -> ProviderResult:
        """Sequence 19-20: call Bedrock and normalize the response.

        Purpose: translate the lab request into Bedrock's Converse request
        shape, then translate Bedrock's response back into `ProviderResult`.
        """

        self.call_count += 1
        bedrock_request = self._bedrock_request(request, route, contexts)
        start = perf_counter()
        try:
            # Actual AWS API call:
            #   client.converse(modelId=..., messages=..., inferenceConfig=...)
            #
            # The fake test client records this exact payload, so the lab can
            # teach the API shape without AWS credentials.
            response = self.client.converse(**bedrock_request)
        except Exception as exc:
            raise ProviderError(f"{self.name} Converse call failed: {exc}") from exc
        elapsed_ms = int((perf_counter() - start) * 1000)

        text = self._extract_text(response)
        usage = response.get("usage", {})
        latency_ms = int(response.get("metrics", {}).get("latencyMs", elapsed_ms) or elapsed_ms)
        return ProviderResult(
            text=text,
            citations=self._extract_citations(text, contexts),
            confidence=self.config.default_confidence,
            latency_ms=latency_ms,
            input_tokens=int(usage.get("inputTokens", 0)),
            output_tokens=int(usage.get("outputTokens", 0)),
        )

    def _create_client(self) -> Any:
        """Create a Boto3 Bedrock Runtime client.

        Importing this module does not require `boto3`; constructing a real
        client does. This keeps the lab runnable offline.
        """

        try:
            import boto3
        except ImportError as exc:
            raise ProviderError("boto3 is required to use AwsBedrockLatencyProvider") from exc

        if self.config.region_name:
            return boto3.client("bedrock-runtime", region_name=self.config.region_name)
        return boto3.client("bedrock-runtime")

    def _bedrock_request(
        self,
        request: LatencyQualityRequest,
        route: ModelRoute,
        contexts: list[RetrievedContext],
    ) -> dict[str, Any]:
        """Build the Bedrock `converse` request body.

        Bedrock field names are lower camel case because they mirror the AWS
        API: `modelId`, `messages`, `inferenceConfig`, and `requestMetadata`.
        """

        payload: dict[str, Any] = {
            "modelId": route.model,
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": self._prompt_text(request, contexts)}],
                }
            ],
            "inferenceConfig": self._inference_config(),
            "requestMetadata": self._request_metadata(request, route),
        }

        if self.config.system_prompt:
            payload["system"] = [{"text": self.config.system_prompt}]

        if self.config.performance_latency:
            # Bedrock supports latency preferences such as "optimized" through
            # performanceConfig. Use route policy to decide when this is allowed.
            payload["performanceConfig"] = {"latency": self.config.performance_latency}

        if self.config.service_tier_type:
            payload["serviceTier"] = {"type": self.config.service_tier_type}

        if self.config.guardrail_identifier and self.config.guardrail_version:
            payload["guardrailConfig"] = {
                "guardrailIdentifier": self.config.guardrail_identifier,
                "guardrailVersion": self.config.guardrail_version,
            }

        return payload

    def _prompt_text(
        self,
        request: LatencyQualityRequest,
        contexts: list[RetrievedContext],
    ) -> str:
        """Combine task, latency constraints, risk, and retrieved context."""

        lines = [
            f"Task type: {request.task.type}",
            f"Latency budget ms: {request.constraints.latency_budget_ms}",
            f"Quality tier: {request.constraints.quality_tier}",
            f"Risk tier: {request.risk.tier}",
            "",
            "User content:",
            request.task.content.strip(),
        ]

        if contexts:
            lines.extend(["", "Retrieved context. Cite chunk IDs exactly:"])
            for context in contexts:
                lines.append(f"- [{context.chunk_id}] {context.text} Source: {context.source_uri}")

        return "\n".join(line for line in lines if line is not None)

    def _inference_config(self) -> dict[str, Any]:
        """Build Bedrock `inferenceConfig` from adapter settings."""

        config: dict[str, Any] = {"maxTokens": self.config.max_tokens}
        if self.config.temperature is not None:
            config["temperature"] = self.config.temperature
        if self.config.top_p is not None:
            config["topP"] = self.config.top_p
        if self.config.stop_sequences:
            config["stopSequences"] = list(self.config.stop_sequences)
        return config

    def _request_metadata(self, request: LatencyQualityRequest, route: ModelRoute) -> dict[str, str]:
        """Build non-sensitive Bedrock request metadata for provider-side traces."""

        metadata = {
            "tenant_id": request.tenant_id,
            "request_id": request.request_id,
            "route_id": route.route_id,
            "model": route.model,
        }
        metadata.update(self.config.request_metadata)
        return metadata

    def _extract_text(self, response: dict[str, Any]) -> str:
        """Extract assistant text blocks from a Bedrock Converse response."""

        content = response.get("output", {}).get("message", {}).get("content", [])
        text_blocks = [block["text"] for block in content if "text" in block]
        if not text_blocks:
            raise ProviderError(f"{self.name} response did not include text output")
        return "\n".join(text_blocks)

    def _extract_citations(self, text: str, contexts: list[RetrievedContext]) -> list[str]:
        """Extract cited source chunk IDs from provider text."""

        citations: list[str] = []
        for context in contexts:
            if re.search(rf"(?<!\w){re.escape(context.chunk_id)}(?!\w)", text):
                citations.append(context.chunk_id)
        return citations
