"""Optional Amazon Bedrock model judge for the Evaluation Harness example.

Actual AWS Bedrock Runtime API shown here:

    response = bedrock.converse(
        modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
        system=[{"text": "Return JSON evaluation verdicts."}],
        messages=[{"role": "user", "content": [{"text": "Case and output..."}]}],
        inferenceConfig={"maxTokens": 400, "temperature": 0.0},
    )

The harness still runs deterministic checks. This adapter adds optional judge
metadata for teams that also want model-based review signals.

API docs used for actual implementation:
- Bedrock Runtime `converse`:
  https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-runtime/client/converse.html

Methods and fields used:
- `boto3.client("bedrock-runtime")`: creates the Bedrock Runtime client.
- `client.converse(...)`: asks a model to judge one evaluation case.
- `modelId`: selected judge model.
- `system`: instruction that the model must return JSON verdicts.
- `messages`: golden case plus candidate output.
- `inferenceConfig`: max token and sampling settings.
- `requestMetadata`: optional evaluation run labels.
- `output.message.content[*].text`: generated JSON judge verdict.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from ..schemas import CandidateOutput, EvaluationCase


class JudgeProviderError(Exception):
    """Cloud judge failure converted into a local example error.

    Teaching note: the evaluation harness should not leak AWS exceptions into
    report construction. Provider errors are normalized at the judge boundary.
    """


@dataclass(frozen=True)
class BedrockJudgeConfig:
    """Runtime configuration for the Bedrock judge adapter.

    Teaching note: the judge model is configuration, not test-case data. Golden
    cases should remain stable even if the judging provider changes.
    """

    # Bedrock `modelId`: model that reviews candidate output.
    model_id: str

    # Boto3 region option. If None, Boto3 uses normal region resolution.
    region_name: str | None = None

    # Bedrock `system`: tells the judge to return machine-readable JSON.
    system_prompt: str = (
        "You are an evaluation judge. Return only JSON with keys: "
        "score, passed, reason."
    )

    # Bedrock `inferenceConfig`: keep judging bounded and deterministic.
    max_tokens: int = 400
    temperature: float | None = 0.0

    # Bedrock `requestMetadata`: labels for provider-side observability.
    request_metadata: dict[str, str] = field(default_factory=dict)


class AwsBedrockJudge:
    """Judge adapter that calls Bedrock Converse for one evaluation case.

    Teaching note: this judge does not replace deterministic checks. It adds
    optional model-based metadata to the same `judge_verdict` field that
    `NoopJudge` uses.
    """

    def __init__(
        self,
        config: BedrockJudgeConfig,
        client: Any | None = None,
    ) -> None:
        """Create the judge with an optional fake Bedrock client."""

        self.config = config
        self.client = client or self._create_client()

    def judge(self, case: EvaluationCase, output: CandidateOutput) -> dict[str, object]:
        """Return judge metadata for one case/output pair."""

        try:
            # Actual AWS Bedrock Runtime call for model-based judging.
            #
            # The request includes the golden case, candidate output, expected
            # terms, citations, and source text. The judge must return JSON.
            response = self.client.converse(**self._bedrock_request(case, output))
        except Exception as exc:
            raise JudgeProviderError(f"Bedrock judge call failed: {exc}") from exc

        # Convert provider text into a small verdict dictionary. The harness
        # stores this as metadata alongside deterministic check results.
        verdict = self._parse_verdict(self._extract_text(response))
        return {
            "configured": True,
            "provider": "aws-bedrock",
            "model": self.config.model_id,
            **verdict,
        }

    def _create_client(self) -> Any:
        """Create the real Boto3 Bedrock Runtime client."""

        try:
            # Lazy import keeps the evaluation harness runnable without AWS libs.
            import boto3
        except ImportError as exc:
            raise JudgeProviderError("boto3 is required to use AwsBedrockJudge") from exc

        # `bedrock-runtime` is the inference client used for Converse.
        if self.config.region_name:
            return boto3.client("bedrock-runtime", region_name=self.config.region_name)
        return boto3.client("bedrock-runtime")

    def _bedrock_request(self, case: EvaluationCase, output: CandidateOutput) -> dict[str, Any]:
        """Build the Bedrock `converse` request for judging."""

        # Bedrock `inferenceConfig` controls token budget and determinism.
        inference_config: dict[str, Any] = {"maxTokens": self.config.max_tokens}
        if self.config.temperature is not None:
            inference_config["temperature"] = self.config.temperature

        payload: dict[str, Any] = {
            # `modelId` selects the LLM used as judge.
            "modelId": self.config.model_id,
            # `system` defines the output contract: JSON verdict only.
            "system": [{"text": self.config.system_prompt}],
            # `messages` carries the specific case and candidate output.
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": self._prompt_text(case, output)}],
                }
            ],
            "inferenceConfig": inference_config,
        }
        if self.config.request_metadata:
            # Metadata can carry evaluation suite, candidate, or run labels.
            payload["requestMetadata"] = dict(self.config.request_metadata)
        return payload

    def _prompt_text(self, case: EvaluationCase, output: CandidateOutput) -> str:
        """Build a compact judge prompt with the golden case and candidate output."""

        # Keep the judge prompt explicit. The model sees what the candidate was
        # asked, what terms/citations were expected, and what it actually said.
        return (
            f"case_id: {case.case_id}\n"
            f"input: {case.input}\n"
            f"expected_terms: {case.expected_terms}\n"
            f"forbidden_terms: {case.forbidden_terms}\n"
            f"source_text: {case.source_text}\n"
            f"expected_citations: {case.expected_citations}\n"
            f"candidate_text: {output.text}\n"
            f"candidate_citations: {output.citations}\n"
            "Return JSON only."
        )

    def _extract_text(self, response: dict[str, Any]) -> str:
        """Extract generated text from a Bedrock Converse response."""

        # Bedrock Converse response shape:
        #   response["output"]["message"]["content"][*]["text"]
        content = response.get("output", {}).get("message", {}).get("content", [])
        text_blocks = [block["text"] for block in content if "text" in block]
        if not text_blocks:
            raise JudgeProviderError("Bedrock judge response did not include text")
        return "\n".join(text_blocks)

    def _parse_verdict(self, text: str) -> dict[str, object]:
        """Parse the model's JSON judge verdict."""

        # This is intentionally small. Production systems should validate score
        # ranges and require all fields with a JSON schema.
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise JudgeProviderError("Bedrock judge returned invalid JSON") from exc
        return {
            "score": parsed.get("score"),
            "passed": parsed.get("passed"),
            "reason": parsed.get("reason", ""),
        }
