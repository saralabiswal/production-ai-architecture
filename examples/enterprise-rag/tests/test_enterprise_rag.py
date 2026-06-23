# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.providers.aws_bedrock import AwsBedrockRagAnswerGenerator, BedrockRagConfig
from app.providers.oci_generative_ai import OciGenerativeAiRagAnswerGenerator, OciRagConfig
from app.schemas import Document, QueryRequest
from app.service import EnterpriseRagService


def service_with_docs(*documents: Document) -> EnterpriseRagService:
    service = EnterpriseRagService()
    service.ingest(list(documents))
    return service


class FakeBedrockRagClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "output": {
                "message": {
                    "content": [{"text": "Generated answer from Bedrock."}],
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


class FakeOciRagClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def chat(self, chat_details, **kwargs):
        self.calls.append({"chat_details": chat_details, "kwargs": kwargs})
        message = FakeOciModels.AssistantMessage(
            content=[FakeOciModels.TextContent(text="Generated answer from OCI.")]
        )
        chat_response = FakeOciModel(choices=[FakeOciModel(message=message)])
        return FakeOciModel(data=FakeOciModel(chat_response=chat_response))


class EnterpriseRagTests(unittest.TestCase):
    def test_permission_filtering_hides_restricted_chunks(self):
        service = service_with_docs(
            Document("pub", "Public Support", "Refund policy summary for support teams.", ["support"]),
            Document("legal", "Legal Memo", "Refund litigation strategy for legal counsel.", ["legal"]),
        )

        answer = service.answer(QueryRequest("refund policy", "usr_1", ["support"], top_k=5))

        self.assertEqual(answer.status, "answered")
        self.assertEqual([citation.doc_id for citation in answer.citations], ["pub"])
        self.assertEqual(answer.denied_chunk_count, 1)

    def test_answer_includes_citations(self):
        service = service_with_docs(
            Document(
                "doc1",
                "Password Reset",
                "Password reset requires identity verification.",
                ["support"],
                source_uri="kb://password-reset",
            )
        )

        answer = service.answer(QueryRequest("password reset", "usr_1", ["support"]))

        self.assertEqual(answer.status, "answered")
        self.assertEqual(answer.citations[0].source_uri, "kb://password-reset")
        self.assertIn("Password reset", answer.answer)

    def test_metadata_filtering_limits_retrieval_scope(self):
        service = service_with_docs(
            Document("support", "Support Policy", "Refund policy for support.", ["support"], {"department": "support"}),
            Document("finance", "Finance Policy", "Refund policy for finance.", ["support"], {"department": "finance"}),
        )

        answer = service.answer(
            QueryRequest("refund policy", "usr_1", ["support"], filters={"department": "finance"})
        )

        self.assertEqual([citation.doc_id for citation in answer.citations], ["finance"])

    def test_conflicting_sources_route_to_review(self):
        service = service_with_docs(
            Document("old", "Old Refund Policy", "The refund window is 30 days.", ["support"], updated_at=20240101),
            Document("new", "New Refund Policy", "The refund window is 45 days.", ["support"], updated_at=20240601),
        )

        answer = service.answer(QueryRequest("refund window days", "usr_1", ["support"], top_k=5))

        self.assertEqual(answer.status, "needs_review")
        self.assertTrue(answer.conflict_detected)
        self.assertEqual(len(answer.citations), 2)

    def test_freshness_breaks_score_ties(self):
        service = service_with_docs(
            Document("old", "Old Reset Policy", "Password reset requires email verification.", ["support"], updated_at=1),
            Document("new", "New Reset Policy", "Password reset requires hardware key verification.", ["support"], updated_at=2),
        )

        answer = service.answer(QueryRequest("password reset verification", "usr_1", ["support"]))

        self.assertEqual(answer.citations[0].doc_id, "new")
        self.assertIn("hardware key", answer.answer)

    def test_aws_bedrock_rag_generator_uses_converse_api_shape(self):
        fake_client = FakeBedrockRagClient()
        generator = AwsBedrockRagAnswerGenerator(
            BedrockRagConfig(
                model_id="anthropic.claude-3-5-sonnet-20240620-v1:0",
                request_metadata={"app": "enterprise-rag"},
            ),
            client=fake_client,
        )
        service = EnterpriseRagService(generator=generator)
        service.ingest(
            [
                Document(
                    "doc1",
                    "Refund Policy",
                    "The refund window is 30 days.",
                    ["support"],
                    source_uri="kb://refund",
                )
            ]
        )

        answer = service.answer(QueryRequest("refund window", "usr_1", ["support"]))

        self.assertEqual(answer.answer, "Generated answer from Bedrock.")
        call = fake_client.calls[0]
        self.assertEqual(call["modelId"], "anthropic.claude-3-5-sonnet-20240620-v1:0")
        self.assertIn("Required citation chunk IDs", call["messages"][0]["content"][0]["text"])
        self.assertEqual(call["inferenceConfig"]["maxTokens"], 500)
        self.assertEqual(call["requestMetadata"]["app"], "enterprise-rag")

    def test_oci_rag_generator_uses_chat_api_shape(self):
        fake_client = FakeOciRagClient()
        generator = OciGenerativeAiRagAnswerGenerator(
            OciRagConfig(
                compartment_id="ocid1.compartment.oc1..example",
                model_id="cohere.command-r-plus",
                metadata={"app": "enterprise-rag"},
                opc_request_id="rag_req",
            ),
            client=fake_client,
            models=FakeOciModels,
        )
        service = EnterpriseRagService(generator=generator)
        service.ingest(
            [
                Document(
                    "doc1",
                    "Password Policy",
                    "Password reset requires identity verification.",
                    ["support"],
                    source_uri="kb://password",
                )
            ]
        )

        answer = service.answer(QueryRequest("password reset", "usr_1", ["support"]))

        self.assertEqual(answer.answer, "Generated answer from OCI.")
        call = fake_client.calls[0]
        details = call["chat_details"]
        self.assertEqual(details.compartment_id, "ocid1.compartment.oc1..example")
        self.assertEqual(details.serving_mode.model_id, "cohere.command-r-plus")
        self.assertEqual(details.chat_request.api_format, "GENERIC")
        self.assertEqual(details.chat_request.max_tokens, 500)
        self.assertEqual(details.chat_request.metadata["app"], "enterprise-rag")
        self.assertEqual(call["kwargs"]["opc_request_id"], "rag_req")


if __name__ == "__main__":
    unittest.main()
