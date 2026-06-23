"""Optional Amazon Bedrock answer generator for Enterprise Retrieval-Augmented Generation.

Actual Amazon Web Services Bedrock Runtime Application Programming Interface shown here:

    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = bedrock.converse(
        modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
        system=[{"text": "Answer only from provided sources."}],
        messages=[
            {
                "role": "user",
                "content": [{"text": "Question and retrieved sources..."}],
            }
        ],
        inferenceConfig={"maxTokens": 500, "temperature": 0.0},
    )

Retrieval, Access Control List filtering, conflict detection, and citation
creation stay in the local Retrieval-Augmented Generation service. This adapter
only handles the final grounded answer text.

Application Programming Interface docs used for actual implementation:
- Bedrock Runtime `converse`:
  https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-runtime/client/converse.html

Methods and fields used:
- `boto3.client("bedrock-runtime")`: creates the Bedrock Runtime client.
- `client.converse(...)`: sends retrieved context to the model.
- `modelId`: selected answer-generation model.
- `system`: source-grounding instruction.
- `messages`: user question, citation IDs, and retrieved source chunks.
- `inferenceConfig`: max token and sampling settings.
- `requestMetadata`: optional trace/cost labels.
- `output.message.content[*].text`: generated grounded answer.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..schemas import Citation, QueryRequest, RetrievalHit


class RagProviderError(Exception):
    """Cloud answer-generator failure converted into a local example error.

    Teaching note: retrieval and citation policy should not depend on a provider
    Software Development Kit exception type. The adapter normalizes cloud
    failures at this boundary.
    """


@dataclass(frozen=True)
class BedrockRagConfig:
    """Runtime configuration for the Bedrock Retrieval-Augmented Generation answer generator.

    Teaching note: this config selects the model and generation behavior. The
    query request still contains only user/query data; cloud deployment details
    stay outside the request contract.
    """

    # Bedrock `modelId`: selected model or inference profile for answer writing.
    model_id: str

    # Boto3 region option. If None, Boto3 uses its standard region resolution.
    region_name: str | None = None

    # Bedrock `system`: the grounding instruction. This is where we tell the
    # model not to answer outside retrieved sources.
    system_prompt: str = (
        "Answer the question using only the provided retrieved sources. "
        "Do not invent facts. Keep the answer concise."
    )

    # Bedrock `inferenceConfig`: generation budget and determinism controls.
    max_tokens: int = 500
    temperature: float | None = 0.0
    top_p: float | None = None

    # Bedrock `requestMetadata`: trace/cost labels, not sensitive source text.
    request_metadata: dict[str, str] = field(default_factory=dict)


class AwsBedrockRagAnswerGenerator:
    """Answer generator that calls Bedrock Converse after retrieval.

    Teaching note: this adapter is deliberately after retrieval. Access Control
    List checks, metadata filters, conflict detection, and citation creation
    already happened before this class receives `hits` and `citations`.
    """

    def __init__(
        self,
        config: BedrockRagConfig,
        client: Any | None = None,
    ) -> None:
        """Create the generator with an optional fake Bedrock client."""

        self.config = config
        self.client = client or self._create_client()

    def generate(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Generate a grounded answer from retrieved chunks."""

        try:
            # Actual Amazon Web Services Bedrock Runtime call. The prompt
            # includes only the retrieved chunks that passed local permission
            # checks.
            response = self.client.converse(**self._bedrock_request(request, hits, citations))
        except Exception as exc:
            raise RagProviderError(
                f"Bedrock Retrieval-Augmented Generation failed: {exc}"
            ) from exc
        # Convert provider-specific response JSON back into one plain answer
        # string so `EnterpriseRagService` can return a stable `RagAnswer`.
        return self._extract_text(response)

    def _create_client(self) -> Any:
        """Create the real Boto3 Bedrock Runtime client."""

        try:
            # Lazy import keeps deterministic Retrieval-Augmented Generation
            # tests usable without Amazon Web Services libraries.
            import boto3
        except ImportError as exc:
            raise RagProviderError("boto3 is required to use AwsBedrockRagAnswerGenerator") from exc

        # `bedrock-runtime` is the inference client used for Converse.
        if self.config.region_name:
            return boto3.client("bedrock-runtime", region_name=self.config.region_name)
        return boto3.client("bedrock-runtime")

    def _bedrock_request(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> dict[str, Any]:
        """Build the Bedrock `converse` request for grounded generation."""

        # Bedrock uses lower camel case for inference settings.
        inference_config: dict[str, Any] = {"maxTokens": self.config.max_tokens}
        if self.config.temperature is not None:
            inference_config["temperature"] = self.config.temperature
        if self.config.top_p is not None:
            inference_config["topP"] = self.config.top_p

        payload: dict[str, Any] = {
            # `modelId` selects the model that writes the final answer.
            "modelId": self.config.model_id,
            # `system` enforces the Retrieval-Augmented Generation contract:
            # answer only from sources.
            "system": [{"text": self.config.system_prompt}],
            # `messages` carries the user question plus retrieved source text.
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": self._prompt_text(request, hits, citations)}],
                }
            ],
            "inferenceConfig": inference_config,
        }
        if self.config.request_metadata:
            # Use metadata for correlation IDs, route IDs, or tenant labels.
            # Avoid source text or personal data.
            payload["requestMetadata"] = dict(self.config.request_metadata)
        return payload

    def _prompt_text(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Build a source-grounded prompt from the retrieved chunks."""

        # Each source line keeps title, chunk ID, and text together. The chunk ID
        # is also returned as a citation by the service, so humans can verify the
        # generated answer against the retrieved evidence.
        source_lines = []
        for index, hit in enumerate(hits, start=1):
            chunk = hit.chunk
            source_lines.append(
                f"[{index}] title={chunk.title} chunk_id={chunk.chunk_id} text={chunk.text}"
            )
        citation_ids = ", ".join(citation.chunk_id for citation in citations)
        return (
            f"Question: {request.query}\n"
            f"Required citation chunk IDs: {citation_ids}\n"
            "Retrieved sources:\n"
            + "\n".join(source_lines)
        )

    def _extract_text(self, response: dict[str, Any]) -> str:
        """Extract generated text from a Bedrock Converse response."""

        # Bedrock Converse response shape:
        #   response["output"]["message"]["content"][*]["text"]
        content = response.get("output", {}).get("message", {}).get("content", [])
        text_blocks = [block["text"] for block in content if "text" in block]
        if not text_blocks:
            raise RagProviderError(
                "Bedrock Retrieval-Augmented Generation response did not include text"
            )
        return "\n".join(text_blocks)
