"""Optional Amazon Bedrock planner for the Agent Workflow example.

This module shows where a production agent workflow might use an LLM to create
an inspectable tool plan before policy review and tool execution.

Actual AWS Bedrock Runtime API shown here:

    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = bedrock.converse(
        modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
        system=[{"text": "Return only JSON plan steps."}],
        messages=[
            {
                "role": "user",
                "content": [{"text": "Goal: summarize the customer issue"}],
            }
        ],
        inferenceConfig={"maxTokens": 800, "temperature": 0.0},
    )

The default `Planner` in `service.py` remains deterministic. This adapter is a
learning reference for the provider boundary only.

API docs used for actual implementation:
- Bedrock Runtime `converse`:
  https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-runtime/client/converse.html

Methods and fields used:
- `boto3.client("bedrock-runtime")`: creates the Bedrock Runtime client.
- `client.converse(...)`: asks a model to generate the JSON plan.
- `modelId`: selected planner model.
- `system`: instruction that the model must return JSON plan steps.
- `messages`: workflow goal and allowed-tool context.
- `inferenceConfig`: max token and sampling settings.
- `output.message.content[*].text`: generated JSON plan text.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from ..schemas import PlanStep, WorkflowRequest


class PlannerProviderError(Exception):
    """Cloud planner failure converted into a local example error.

    Teaching note: the workflow service should not need to know whether a
    failure came from Bedrock, OCI, or a local planner. Provider-specific errors
    are normalized at the adapter boundary.
    """


@dataclass(frozen=True)
class BedrockPlannerConfig:
    """Runtime configuration for the Bedrock planner adapter.

    Teaching note: this class contains cloud/provider settings only. It is kept
    separate from `WorkflowRequest` because callers should describe the work,
    while deployment config chooses which model and region perform planning.
    """

    # Bedrock `modelId` selected for planning.
    model_id: str

    # Boto3 client option. If None, Boto3 uses its normal region resolution.
    region_name: str | None = None

    # Bedrock `system` instruction. The adapter expects JSON, not prose.
    system_prompt: str = (
        "You create bounded agent workflow plans. Return only a JSON array. "
        "Each item must include step_id, tool_name, purpose, and input."
    )

    # Bedrock `inferenceConfig` settings.
    max_tokens: int = 800
    temperature: float | None = 0.0
    top_p: float | None = None

    # Bedrock `requestMetadata` for tracing and attribution.
    request_metadata: dict[str, str] = field(default_factory=dict)


class AwsBedrockPlanner:
    """Planner adapter that calls Bedrock Converse and returns `PlanStep`s.

    Teaching note: this class implements the same `.plan(request)` method as the
    deterministic planner in `service.py`. That is the key architecture pattern:
    the workflow does not care whether planning is local or cloud-backed.
    """

    def __init__(
        self,
        config: BedrockPlannerConfig,
        client: Any | None = None,
    ) -> None:
        """Create a planner with an optional fake Bedrock client for tests."""

        self.config = config
        self.client = client or self._create_client()

    def plan(self, request: WorkflowRequest) -> list[PlanStep]:
        """Create an inspectable plan from a workflow request.

        `AgentWorkflowService` only requires a `.plan(request)` method, so this
        cloud planner can be injected anywhere the deterministic planner is used.
        """

        # Step 1: translate the local workflow request into the Bedrock Converse
        # JSON payload. Nothing is executed yet; we are only building the API
        # request.
        payload = self._bedrock_request(request)
        try:
            # Step 2: actual AWS Bedrock Runtime call.
            #
            # Important field mapping:
            #   modelId -> model selected for planning
            #   system -> instruction that the model must return JSON
            #   messages -> user goal and allowed tool context
            #   inferenceConfig -> generation limits and determinism
            response = self.client.converse(**payload)
        except Exception as exc:
            raise PlannerProviderError(f"Bedrock planner call failed: {exc}") from exc

        # Step 3: extract provider text, parse JSON, and convert into local
        # `PlanStep` dataclasses. From this point onward, the workflow service is
        # back in provider-neutral code.
        return self._parse_steps(self._extract_text(response))

    def _create_client(self) -> Any:
        """Create the real Boto3 Bedrock Runtime client."""

        try:
            # Lazy import keeps the learning example runnable without installing
            # AWS dependencies. The import is needed only when this adapter is
            # actually constructed without a fake client.
            import boto3
        except ImportError as exc:
            raise PlannerProviderError("boto3 is required to use AwsBedrockPlanner") from exc

        # `bedrock-runtime` is the AWS data-plane client used for inference.
        # It is different from the Bedrock management/control-plane client.
        if self.config.region_name:
            return boto3.client("bedrock-runtime", region_name=self.config.region_name)
        return boto3.client("bedrock-runtime")

    def _bedrock_request(self, request: WorkflowRequest) -> dict[str, Any]:
        """Build the Bedrock `converse` request for planning."""

        # Bedrock uses lower camel case API fields. Keep those names here so the
        # example mirrors the real AWS request body.
        inference_config: dict[str, Any] = {"maxTokens": self.config.max_tokens}
        if self.config.temperature is not None:
            inference_config["temperature"] = self.config.temperature
        if self.config.top_p is not None:
            inference_config["topP"] = self.config.top_p

        payload: dict[str, Any] = {
            # `modelId` is the exact Bedrock model or inference profile selected
            # for planning.
            "modelId": self.config.model_id,
            # `system` tells the model how to behave. Here it must return JSON
            # plan steps, because free-form prose cannot safely drive tools.
            "system": [{"text": self.config.system_prompt}],
            # `messages` carries the per-request user goal and workflow context.
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": self._prompt_text(request)}],
                }
            ],
            "inferenceConfig": inference_config,
        }
        if self.config.request_metadata:
            # Metadata is useful for provider-side logs and cost analysis. Do not
            # put secrets or raw sensitive content here.
            payload["requestMetadata"] = dict(self.config.request_metadata)
        return payload

    def _prompt_text(self, request: WorkflowRequest) -> str:
        """Build the planner prompt from the workflow request."""

        # The prompt includes allowed tools so the generated plan stays inside
        # the policy-visible tool universe. The service still validates the plan
        # before execution.
        return (
            "Create a bounded plan for this workflow request.\n"
            f"tenant_id: {request.tenant_id}\n"
            f"user_id: {request.user_id}\n"
            f"risk_tier: {request.risk_tier}\n"
            f"goal: {request.goal}\n"
            "Allowed tools: search_knowledge, draft_response, create_ticket\n"
            "Return JSON only."
        )

    def _extract_text(self, response: dict[str, Any]) -> str:
        """Extract text blocks from the Bedrock Converse response."""

        # Bedrock Converse response shape:
        #   response["output"]["message"]["content"][*]["text"]
        # The model is expected to place the JSON plan in these text blocks.
        content = response.get("output", {}).get("message", {}).get("content", [])
        text_blocks = [block["text"] for block in content if "text" in block]
        if not text_blocks:
            raise PlannerProviderError("Bedrock planner response did not include text")
        return "\n".join(text_blocks)

    def _parse_steps(self, text: str) -> list[PlanStep]:
        """Parse provider JSON into local `PlanStep` dataclasses."""

        # Production systems should validate this JSON with a strict schema. The
        # example keeps validation small but still rejects invalid JSON and
        # non-list outputs.
        try:
            raw_steps = json.loads(text)
        except json.JSONDecodeError as exc:
            raise PlannerProviderError("Bedrock planner returned invalid JSON") from exc

        if not isinstance(raw_steps, list):
            raise PlannerProviderError("Bedrock planner must return a JSON array")

        steps = []
        for item in raw_steps:
            steps.append(
                PlanStep(
                    step_id=str(item["step_id"]),
                    tool_name=str(item["tool_name"]),
                    purpose=str(item["purpose"]),
                    input=dict(item.get("input", {})),
                )
            )
        return steps
