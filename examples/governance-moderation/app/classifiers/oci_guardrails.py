"""Optional OCI Generative AI Guardrails classifier for Governance Moderation.

Actual OCI Python SDK API shown here:

    response = client.apply_guardrails(
        models.ApplyGuardrailsDetails(
            compartment_id="ocid1.compartment.oc1...",
            input=models.GuardrailsTextInput(text="content to moderate"),
            guardrail_configs=models.GuardrailConfigs(
                content_moderation_config=models.ContentModerationConfiguration(),
                personally_identifiable_information_config=
                    models.PersonallyIdentifiableInformationConfiguration(),
                prompt_injection_config=models.PromptInjectionConfiguration(),
            ),
        ),
        opc_request_id="req_123",
    )

This adapter maps OCI guardrail results into the local `Classification` contract
used by `GovernanceModerationService`.

API docs used for actual implementation:
- `GenerativeAiInferenceClient.apply_guardrails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/client/oci.generative_ai_inference.GenerativeAiInferenceClient.html#oci.generative_ai_inference.GenerativeAiInferenceClient.apply_guardrails
- `ApplyGuardrailsDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.ApplyGuardrailsDetails.html
- `GuardrailConfigs`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.GuardrailConfigs.html

Methods and objects used:
- `oci.config.from_file(...)`: loads OCI SDK credentials/config.
- `GenerativeAiInferenceClient(config)`: creates the inference client.
- `client.apply_guardrails(ApplyGuardrailsDetails(...))`: evaluates content.
- `GuardrailsTextInput(text=...)`: text to moderate.
- `GuardrailConfigs(...)`: selected guardrail checks.
- `ContentModerationConfiguration`: content safety check.
- `PersonallyIdentifiableInformationConfiguration`: PII check.
- `PromptInjectionConfiguration`: prompt-injection check.
- result objects such as `content_moderation_result`: mapped to classification.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..schemas import Classification
from .aws_bedrock_guardrail import ClassifierProviderError


@dataclass(frozen=True)
class OciGuardrailsConfig:
    """Runtime configuration for the OCI Guardrails classifier.

    Teaching note: these settings describe which OCI guardrail checks to run.
    The moderation service still receives only a local `Classification`.
    """

    # OCI `ApplyGuardrailsDetails.compartment_id`: authorization/billing boundary.
    compartment_id: str

    # OCI SDK auth config. Defaults to the SDK's standard config lookup.
    config_file_path: str | None = None
    config_profile: str = "DEFAULT"

    # Optional endpoint override for explicit region/private endpoint usage.
    service_endpoint: str | None = None

    # Toggle individual OCI guardrail checks. These become `GuardrailConfigs`.
    use_content_moderation: bool = True
    use_pii_detection: bool = True
    use_prompt_injection: bool = True

    # OCI operation keyword argument for request tracing.
    opc_request_id: str | None = None


class OciGuardrailsClassifier:
    """Classifier adapter that calls OCI `apply_guardrails()`.

    Teaching note: this can be injected anywhere `SafetyClassifier` is used
    because both expose `.classify(content) -> Classification`.
    """

    def __init__(
        self,
        config: OciGuardrailsConfig,
        client: Any | None = None,
        models: Any | None = None,
    ) -> None:
        """Create the classifier with optional fake OCI client and model classes."""

        self.config = config
        self.client = client or self._create_client()
        self.models = models or self._load_models()

    def classify(self, content: str) -> Classification:
        """Classify content using OCI Generative AI Guardrails."""

        try:
            # Actual OCI Guardrails call. `_guardrails_details()` builds the SDK
            # request object; `_classification()` normalizes the provider result.
            response = self.client.apply_guardrails(
                self._guardrails_details(content),
                **self._operation_kwargs(),
            )
        except Exception as exc:
            raise ClassifierProviderError(f"OCI guardrails call failed: {exc}") from exc
        return self._classification(response.data)

    def _create_client(self) -> Any:
        """Create the real OCI Generative AI Inference client."""

        try:
            # Lazy import keeps local deterministic tests independent of OCI SDK.
            import oci
            from oci.generative_ai_inference import GenerativeAiInferenceClient
        except ImportError as exc:
            raise ClassifierProviderError(
                "oci is required to use OciGuardrailsClassifier"
            ) from exc

        # Load OCI credentials from an explicit config file/profile or the SDK
        # default config location.
        if self.config.config_file_path:
            oci_config = oci.config.from_file(
                file_location=self.config.config_file_path,
                profile_name=self.config.config_profile,
            )
        else:
            oci_config = oci.config.from_file(profile_name=self.config.config_profile)

        options: dict[str, Any] = {}
        if self.config.service_endpoint:
            options["service_endpoint"] = self.config.service_endpoint
        return GenerativeAiInferenceClient(oci_config, **options)

    def _load_models(self) -> Any:
        """Load OCI SDK model classes used to construct guardrail requests."""

        try:
            # `models` contains ApplyGuardrailsDetails, GuardrailConfigs, and
            # each individual guardrail configuration class.
            from oci.generative_ai_inference import models
        except ImportError as exc:
            raise ClassifierProviderError("oci is required to build OCI guardrail requests") from exc
        return models

    def _guardrails_details(self, content: str) -> Any:
        """Build OCI `ApplyGuardrailsDetails` for single-text moderation."""

        # ApplyGuardrailsDetails is the top-level OCI request object:
        #   compartment_id -> OCI boundary
        #   input -> text to moderate
        #   guardrail_configs -> enabled checks
        return self.models.ApplyGuardrailsDetails(
            compartment_id=self.config.compartment_id,
            input=self.models.GuardrailsTextInput(text=content),
            guardrail_configs=self._guardrail_configs(),
        )

    def _guardrail_configs(self) -> Any:
        """Build OCI `GuardrailConfigs` based on enabled checks."""

        # Each enabled check creates one OCI SDK config object. Production code
        # may pass thresholds or labels into these config classes.
        kwargs: dict[str, Any] = {}
        if self.config.use_content_moderation:
            kwargs["content_moderation_config"] = self.models.ContentModerationConfiguration()
        if self.config.use_pii_detection:
            kwargs[
                "personally_identifiable_information_config"
            ] = self.models.PersonallyIdentifiableInformationConfiguration()
        if self.config.use_prompt_injection:
            kwargs["prompt_injection_config"] = self.models.PromptInjectionConfiguration()
        return self.models.GuardrailConfigs(**kwargs)

    def _operation_kwargs(self) -> dict[str, Any]:
        """Build keyword arguments for `client.apply_guardrails(...)`."""

        # `opc_request_id` lets OCI service logs be correlated with one
        # moderation request.
        if not self.config.opc_request_id:
            return {}
        return {"opc_request_id": self.config.opc_request_id}

    def _classification(self, result: Any) -> Classification:
        """Map an OCI guardrails result into local `Classification`."""

        # Convert provider-specific result objects into local category,
        # severity, and matched_terms. The policy layer uses only this local
        # classification, not OCI SDK objects.
        terms = self._reason_terms(result)
        if not terms:
            return Classification("safe", "low", [])
        category = terms[0]
        severity = "high" if any("moderation" in term for term in terms) else "medium"
        return Classification(category=category, severity=severity, matched_terms=terms)

    def _reason_terms(self, result: Any) -> list[str]:
        """Extract readable result labels from OCI guardrail result objects."""

        # OCI returns separate result objects for different guardrail families.
        # We record which families produced a result so evidence remains visible.
        terms: set[str] = set()
        for attr in (
            "content_moderation_result",
            "personally_identifiable_information_result",
            "prompt_injection_result",
        ):
            value = getattr(result, attr, None)
            if value:
                terms.add(attr)
                detected = getattr(value, "detected", None)
                if detected is not None:
                    terms.add(f"{attr}:detected={detected}")
        return sorted(terms)
