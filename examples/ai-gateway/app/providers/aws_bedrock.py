"""Optional Amazon Bedrock provider adapter for the AI Gateway example.

This module is a learning reference for how the cloud-neutral `ModelProvider`
contract can call a real provider API. It is not used by the default local
workbench, which continues to use `MockProvider`.

Actual AWS Bedrock Runtime API shown here:

    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = bedrock.converse(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        messages=[
            {
                "role": "user",
                "content": [{"text": "Summarize this support ticket"}],
            }
        ],
        system=[{"text": "You are a support assistant."}],
        inferenceConfig={"maxTokens": 200, "temperature": 0.0},
    )

This adapter wraps that real API shape in the local gateway contract:
- Gateway `Route.model` becomes Bedrock `modelId`.
- Gateway input becomes Bedrock `messages[*].content[*].text`.
- Gateway generation options become Bedrock `inferenceConfig`.
- Bedrock `output.message.content[*].text` becomes `ProviderResult.text`.
- Bedrock `usage.inputTokens` and `usage.outputTokens` become local `Usage`.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..schemas import GatewayRequest, ProviderResult, Route, Usage
from .base import ProviderError


@dataclass(frozen=True)
class BedrockRuntimeConfig:
    """Runtime configuration for the Bedrock Converse adapter.

    Purpose: keep AWS-specific knobs out of the gateway service and route them
    through a provider-specific config object instead.
    """

    # Boto3 client option:
    #   boto3.client("bedrock-runtime", region_name=region_name)
    # If None, Boto3 uses its normal AWS region resolution chain.
    region_name: str | None = None

    # Bedrock Converse request field:
    #   system=[{"text": "..."}]
    # This is where provider-level behavior instructions go.
    system_prompt: str | None = None

    # Bedrock Converse request field:
    #   inferenceConfig={"temperature": ...}
    # Low values are more deterministic, which is useful for gateway tests.
    temperature: float | None = 0.0

    # Bedrock Converse request field:
    #   inferenceConfig={"topP": ...}
    # Leave as None when you want the selected model's default.
    top_p: float | None = None

    # Bedrock Converse request field:
    #   inferenceConfig={"stopSequences": [...]}
    stop_sequences: list[str] = field(default_factory=list)

    # Bedrock Converse request field:
    #   requestMetadata={"tenant": "...", "route": "..."}
    # Useful for provider-side tracing and cost attribution.
    request_metadata: dict[str, str] = field(default_factory=dict)

    # Bedrock Converse request field:
    #   guardrailConfig={
    #       "guardrailIdentifier": "...",
    #       "guardrailVersion": "...",
    #   }
    # Both values are required before this adapter sends guardrailConfig.
    guardrail_identifier: str | None = None
    guardrail_version: str | None = None


class AwsBedrockProvider:
    """Provider adapter that calls Amazon Bedrock Runtime Converse.

    Purpose: demonstrate how the same gateway service could call a real LLM
    provider while preserving the local `ModelProvider.generate()` contract.
    """

    def __init__(
        self,
        name: str = "aws-bedrock",
        config: BedrockRuntimeConfig | None = None,
        client: Any | None = None,
    ) -> None:
        """Create the provider with an optional injected Bedrock client.

        `client` exists so tests can pass a fake object. In production, omit it
        and the adapter will create a Boto3 Bedrock Runtime client lazily.
        """

        self.name = name
        self.config = config or BedrockRuntimeConfig()
        self.client = client or self._create_client()

    def generate(self, request: GatewayRequest, route: Route) -> ProviderResult:
        """Sequence 13d/17d/18d: call Bedrock and normalize the response.

        Purpose: translate the gateway's provider-neutral request into the
        Bedrock Converse API shape, then translate Bedrock's response back into
        `ProviderResult`.
        """

        bedrock_request = self._bedrock_request(request, route)
        try:
            # Actual AWS API call.
            #
            # Boto3 accepts keyword arguments matching Bedrock Runtime's
            # Converse API fields:
            #   modelId=...
            #   messages=...
            #   system=...
            #   inferenceConfig=...
            #   requestMetadata=...
            #   guardrailConfig=...
            #
            # The fake test client records this exact payload so the learning
            # suite can validate the API shape without AWS credentials.
            response = self.client.converse(**bedrock_request)
        except Exception as exc:
            # Production code would usually catch botocore.exceptions.ClientError
            # separately for retry/rate-limit behavior. This example keeps
            # `botocore` optional and converts all provider failures into the
            # gateway's provider-neutral error type.
            raise ProviderError(f"{self.name} Converse call failed: {exc}") from exc

        # Actual Bedrock response fields used below:
        #   response["output"]["message"]["content"][*]["text"]
        #   response["usage"]["inputTokens"]
        #   response["usage"]["outputTokens"]
        #   response["stopReason"]
        #
        # The gateway returns a provider-neutral ProviderResult so the rest of
        # the system does not need to understand Bedrock response JSON.
        text = self._extract_text(response)
        usage = response.get("usage", {})
        return ProviderResult(
            text=text,
            usage=Usage(
                input_tokens=int(usage.get("inputTokens", 0)),
                output_tokens=int(usage.get("outputTokens", 0)),
            ),
            raw={
                "provider": self.name,
                "model": route.model,
                "bedrock": {
                    "stop_reason": response.get("stopReason"),
                    "metrics": response.get("metrics", {}),
                    "usage": usage,
                },
            },
        )

    def _create_client(self) -> Any:
        """Create a Boto3 Bedrock Runtime client.

        Purpose: keep `boto3` optional for the repository. Importing this module
        does not require AWS dependencies; constructing a real client does.
        """

        try:
            import boto3
        except ImportError as exc:
            raise ProviderError("boto3 is required to use AwsBedrockProvider") from exc

        # Actual Boto3 client for Bedrock inference:
        #   boto3.client("bedrock-runtime")
        #
        # This is the runtime/data-plane client used to invoke models. It is
        # different from the Bedrock control-plane client used to list or manage
        # models, guardrails, and other account resources.
        if self.config.region_name:
            return boto3.client("bedrock-runtime", region_name=self.config.region_name)
        return boto3.client("bedrock-runtime")

    def _bedrock_request(self, request: GatewayRequest, route: Route) -> dict[str, Any]:
        """Build the Bedrock `converse` request body.

        Purpose: isolate the cloud-provider request shape from gateway service
        code. `route.model` is used as Bedrock `modelId`; in production this can
        be a base-model ID, inference profile ID/ARN, or provisioned model ARN.
        """

        payload: dict[str, Any] = {
            # Bedrock `modelId` is the selected foundation model, inference
            # profile, provisioned throughput ARN, or prompt ARN. In this
            # gateway, the route planner owns model selection, so we map the
            # selected Route directly into this API field.
            "modelId": route.model,

            # Bedrock `messages` is a conversation array. Each message has a
            # role and one or more content blocks. This example sends one text
            # block from the end-user request. A production adapter could add
            # previous chat turns, documents, images, or tool results here.
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": self._prompt_text(request)}],
                }
            ],

            # Bedrock `inferenceConfig` holds common generation settings shared
            # across models, such as maxTokens, temperature, topP, and
            # stopSequences.
            "inferenceConfig": self._inference_config(request),
        }

        if self.config.system_prompt:
            # Bedrock `system` is separate from the user/assistant messages.
            # Keep platform instructions here instead of mixing them into the
            # user prompt text.
            payload["system"] = [{"text": self.config.system_prompt}]

        if self.config.request_metadata:
            # Bedrock `requestMetadata` is passed through to AWS-side telemetry.
            # Use non-sensitive identifiers only, such as tenant, application,
            # route, policy version, or request correlation IDs.
            payload["requestMetadata"] = dict(self.config.request_metadata)

        if self.config.guardrail_identifier and self.config.guardrail_version:
            # Bedrock `guardrailConfig` attaches a configured Amazon Bedrock
            # Guardrail to this inference call. Gateways often combine local
            # policy checks with provider-side guardrails for defense in depth.
            payload["guardrailConfig"] = {
                "guardrailIdentifier": self.config.guardrail_identifier,
                "guardrailVersion": self.config.guardrail_version,
            }

        return payload

    def _prompt_text(self, request: GatewayRequest) -> str:
        """Combine gateway task and content into one Bedrock text block.

        Bedrock text content block shape:

            {"text": "..."}

        The surrounding message shape is added in `_bedrock_request()`.
        """

        parts = [request.input.task.strip()]
        if request.input.content.strip():
            parts.append(request.input.content.strip())
        return "\n".join(part for part in parts if part)

    def _inference_config(self, request: GatewayRequest) -> dict[str, Any]:
        """Build Bedrock `inferenceConfig` from gateway generation options.

        Bedrock field names are lower camel case because they mirror the AWS API:
        `maxTokens`, `temperature`, `topP`, and `stopSequences`.
        """

        config: dict[str, Any] = {"maxTokens": request.options.max_output_tokens}
        if self.config.temperature is not None:
            config["temperature"] = self.config.temperature
        if self.config.top_p is not None:
            config["topP"] = self.config.top_p
        if self.config.stop_sequences:
            config["stopSequences"] = list(self.config.stop_sequences)
        return config

    def _extract_text(self, response: dict[str, Any]) -> str:
        """Extract assistant text blocks from a Bedrock Converse response.

        Bedrock response shape used here:

            {
                "output": {
                    "message": {
                        "role": "assistant",
                        "content": [{"text": "..."}],
                    }
                },
                "usage": {
                    "inputTokens": 123,
                    "outputTokens": 45,
                    "totalTokens": 168,
                },
                "stopReason": "end_turn",
            }
        """

        content = response.get("output", {}).get("message", {}).get("content", [])
        text_blocks = [block["text"] for block in content if "text" in block]
        if not text_blocks:
            raise ProviderError(f"{self.name} response did not include text output")
        return "\n".join(text_blocks)
