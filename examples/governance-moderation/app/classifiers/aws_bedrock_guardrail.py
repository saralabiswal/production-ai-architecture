"""Optional Amazon Bedrock Guardrails classifier for Governance Moderation.

Actual AWS Bedrock Runtime API shown here:

    bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
    response = bedrock.apply_guardrail(
        guardrailIdentifier="gr-abc123",
        guardrailVersion="1",
        source="INPUT",
        content=[
            {
                "text": {
                    "text": "content to moderate",
                    "qualifiers": ["guard_content"],
                }
            }
        ],
    )

The local moderation service expects a `Classification`. This adapter maps the
provider guardrail result into that local contract.

API docs used for actual implementation:
- Bedrock Runtime `apply_guardrail`:
  https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-runtime/client/apply_guardrail.html

Methods and fields used:
- `boto3.client("bedrock-runtime")`: creates the Bedrock Runtime client.
- `client.apply_guardrail(...)`: evaluates content with a configured Guardrail.
- `guardrailIdentifier`: selected Bedrock Guardrail resource.
- `guardrailVersion`: explicit guardrail version.
- `source`: whether content is caller input or model output.
- `content[*].text.text`: text to moderate.
- `content[*].text.qualifiers`: how Bedrock should treat the text block.
- `action` and `assessments`: provider result mapped into local classification.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..schemas import Classification


class ClassifierProviderError(Exception):
    """Cloud classifier failure converted into a local example error.

    Teaching note: the moderation service should not depend on AWS exception
    classes. The classifier adapter owns provider-specific failure handling.
    """


@dataclass(frozen=True)
class BedrockGuardrailConfig:
    """Runtime configuration for the Bedrock Guardrails classifier.

    Teaching note: this config identifies the deployed Bedrock Guardrail. The
    moderation request only contains content and caller context.
    """

    # Bedrock `guardrailIdentifier`: configured Guardrail resource to apply.
    guardrail_identifier: str

    # Bedrock `guardrailVersion`: explicit version keeps moderation repeatable.
    guardrail_version: str

    # Boto3 region option. If None, Boto3 uses normal region resolution.
    region_name: str | None = None

    # Bedrock `source`: INPUT means moderate caller-provided content.
    source: str = "INPUT"

    # Bedrock text qualifier. `guard_content` marks text for guardrail checks.
    qualifier: str = "guard_content"


class AwsBedrockGuardrailClassifier:
    """Classifier adapter that calls Bedrock Runtime `apply_guardrail()`.

    Teaching note: this adapter replaces the deterministic keyword classifier at
    the same `.classify(content)` boundary. The policy layer still decides
    allow/review/block/escalate from the returned `Classification`.
    """

    def __init__(
        self,
        config: BedrockGuardrailConfig,
        client: Any | None = None,
    ) -> None:
        """Create the classifier with an optional fake Bedrock client."""

        self.config = config
        self.client = client or self._create_client()

    def classify(self, content: str) -> Classification:
        """Classify content using Amazon Bedrock Guardrails."""

        try:
            # Actual AWS Bedrock Guardrails call. The response is provider JSON;
            # `_classification()` maps it into the local moderation contract.
            response = self.client.apply_guardrail(**self._guardrail_request(content))
        except Exception as exc:
            raise ClassifierProviderError(f"Bedrock guardrail call failed: {exc}") from exc
        return self._classification(response)

    def _create_client(self) -> Any:
        """Create the real Boto3 Bedrock Runtime client."""

        try:
            # Lazy import keeps deterministic moderation tests runnable without
            # AWS dependencies installed.
            import boto3
        except ImportError as exc:
            raise ClassifierProviderError(
                "boto3 is required to use AwsBedrockGuardrailClassifier"
            ) from exc

        # Bedrock Guardrails are invoked through the same runtime client used for
        # model inference.
        if self.config.region_name:
            return boto3.client("bedrock-runtime", region_name=self.config.region_name)
        return boto3.client("bedrock-runtime")

    def _guardrail_request(self, content: str) -> dict[str, Any]:
        """Build the Bedrock `apply_guardrail` request body."""

        # Bedrock apply_guardrail request shape:
        #   guardrailIdentifier -> which guardrail resource
        #   guardrailVersion -> which version of that resource
        #   source -> INPUT or OUTPUT
        #   content -> one or more text/image blocks to evaluate
        return {
            "guardrailIdentifier": self.config.guardrail_identifier,
            "guardrailVersion": self.config.guardrail_version,
            "source": self.config.source,
            "content": [
                {
                    "text": {
                        # Raw text being moderated.
                        "text": content,
                        # Qualifiers tell Bedrock how this text should be used
                        # by guardrail evaluation.
                        "qualifiers": [self.config.qualifier],
                    }
                }
            ],
        }

    def _classification(self, response: dict[str, Any]) -> Classification:
        """Map a Bedrock Guardrails response into local `Classification`."""

        # Bedrock returns `action`. If no guardrail intervened, the local
        # moderation category is safe/low.
        action = response.get("action", "NONE")
        if action == "NONE":
            return Classification("safe", "low", [])

        # When Bedrock intervenes, convert provider assessment labels into
        # matched_terms so evidence and policy decisions remain inspectable.
        matched_terms = self._reason_terms(response)
        category = matched_terms[0] if matched_terms else "guardrail"
        severity = "high" if action == "GUARDRAIL_INTERVENED" else "medium"
        return Classification(category=category, severity=severity, matched_terms=matched_terms)

    def _reason_terms(self, response: dict[str, Any]) -> list[str]:
        """Extract readable policy labels from Bedrock guardrail assessments."""

        # `assessments` can contain several provider policy sections. We keep
        # their section names as readable evidence labels for learners.
        terms: set[str] = set()
        for assessment in response.get("assessments", []):
            for policy_name, policy_value in assessment.items():
                if policy_name.endswith("Policy") and policy_value:
                    terms.add(policy_name)
        if response.get("action"):
            terms.add(str(response["action"]).lower())
        return sorted(terms)
