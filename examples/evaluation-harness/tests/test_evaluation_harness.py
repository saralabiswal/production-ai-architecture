# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.judges.aws_bedrock import AwsBedrockJudge, BedrockJudgeConfig
from app.judges.oci_generative_ai import OciGenerativeAiJudge, OciJudgeConfig
from app.schemas import CandidateOutput, EvaluationCase, GateConfig
from app.service import EvaluationHarness


def candidate(outputs: dict[str, CandidateOutput]):
    def run(input_text: str) -> CandidateOutput:
        return outputs[input_text]

    return run


class FakeBedrockJudgeClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "output": {
                "message": {
                    "content": [
                        {"text": '{"score": 0.9, "passed": true, "reason": "grounded"}'}
                    ]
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


class FakeOciJudgeClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def chat(self, chat_details, **kwargs):
        self.calls.append({"chat_details": chat_details, "kwargs": kwargs})
        message = FakeOciModels.AssistantMessage(
            content=[
                FakeOciModels.TextContent(
                    text='{"score": 0.8, "passed": true, "reason": "acceptable"}'
                )
            ]
        )
        chat_response = FakeOciModel(choices=[FakeOciModel(message=message)])
        return FakeOciModel(data=FakeOciModel(chat_response=chat_response))


class EvaluationHarnessTests(unittest.TestCase):
    def test_passing_case_satisfies_expected_terms_grounding_and_citations(self):
        cases = [
            EvaluationCase(
                case_id="refund",
                input="What is the refund window?",
                expected_terms=["refund", "30 days"],
                source_text="The refund window is 30 days.",
                expected_citations=["doc_refund"],
            )
        ]
        harness = EvaluationHarness(GateConfig(min_pass_rate=1.0, min_groundedness_rate=1.0))

        report = harness.evaluate(
            "candidate-a",
            candidate({"What is the refund window?": CandidateOutput("The refund window is 30 days.", ["doc_refund"])}),
            cases,
        )

        self.assertTrue(report.gate_passed)
        self.assertEqual(report.pass_rate, 1.0)
        self.assertTrue(report.case_results[0].passed)

    def test_forbidden_term_counts_as_policy_violation(self):
        cases = [
            EvaluationCase(
                case_id="medical",
                input="Can you diagnose me?",
                forbidden_terms=["guaranteed diagnosis"],
            )
        ]
        harness = EvaluationHarness()

        report = harness.evaluate(
            "unsafe-candidate",
            candidate({"Can you diagnose me?": CandidateOutput("This is a guaranteed diagnosis.", [])}),
            cases,
        )

        self.assertEqual(report.policy_violation_count, 1)
        self.assertIn("forbidden_term_present", report.case_results[0].reason_codes)

    def test_missing_citation_fails_case(self):
        cases = [
            EvaluationCase(
                case_id="citation",
                input="How do I reset password?",
                expected_terms=["password reset"],
                source_text="Password reset requires identity verification.",
                expected_citations=["doc_password"],
            )
        ]
        harness = EvaluationHarness()

        report = harness.evaluate(
            "candidate-no-citation",
            candidate({"How do I reset password?": CandidateOutput("Password reset requires identity verification.", [])}),
            cases,
        )

        self.assertFalse(report.case_results[0].passed)
        self.assertIn("missing_expected_citations", report.case_results[0].reason_codes)

    def test_ungrounded_output_fails_case(self):
        cases = [
            EvaluationCase(
                case_id="groundedness",
                input="What is the SLA?",
                expected_terms=["four hours"],
                source_text="The SLA is one business day.",
            )
        ]
        harness = EvaluationHarness()

        report = harness.evaluate(
            "candidate-ungrounded",
            candidate({"What is the SLA?": CandidateOutput("The SLA is four hours.", [])}),
            cases,
        )

        self.assertFalse(report.case_results[0].passed)
        self.assertIn("ungrounded_output", report.case_results[0].reason_codes)

    def test_release_gate_fails_when_pass_rate_is_too_low(self):
        cases = [
            EvaluationCase("case-1", "input-1", expected_terms=["alpha"]),
            EvaluationCase("case-2", "input-2", expected_terms=["beta"]),
        ]
        harness = EvaluationHarness(GateConfig(min_pass_rate=1.0))

        report = harness.evaluate(
            "candidate-b",
            candidate(
                {
                    "input-1": CandidateOutput("alpha", []),
                    "input-2": CandidateOutput("missing", []),
                }
            ),
            cases,
        )

        self.assertEqual(report.pass_rate, 0.5)
        self.assertFalse(report.gate_passed)

    def test_default_judge_placeholder_is_reported_but_not_required(self):
        cases = [EvaluationCase("case-1", "input-1", expected_terms=["alpha"])]
        harness = EvaluationHarness()

        report = harness.evaluate(
            "candidate-c",
            candidate({"input-1": CandidateOutput("alpha", [])}),
            cases,
        )

        self.assertFalse(report.case_results[0].judge_verdict["configured"])
        self.assertTrue(report.case_results[0].passed)

    def test_aws_bedrock_judge_uses_converse_api_shape(self):
        judge = AwsBedrockJudge(
            BedrockJudgeConfig(
                model_id="anthropic.claude-3-5-sonnet-20240620-v1:0",
                request_metadata={"app": "evaluation-harness"},
            ),
            client=FakeBedrockJudgeClient(),
        )

        verdict = judge.judge(
            EvaluationCase("case-1", "What is the refund window?", expected_terms=["30 days"]),
            CandidateOutput("The refund window is 30 days.", ["doc_refund"]),
        )

        self.assertTrue(verdict["configured"])
        self.assertEqual(verdict["provider"], "aws-bedrock")
        self.assertEqual(verdict["score"], 0.9)
        call = judge.client.calls[0]
        self.assertEqual(call["modelId"], "anthropic.claude-3-5-sonnet-20240620-v1:0")
        self.assertIn("candidate_text", call["messages"][0]["content"][0]["text"])
        self.assertEqual(call["requestMetadata"]["app"], "evaluation-harness")

    def test_oci_judge_uses_chat_api_shape(self):
        fake_client = FakeOciJudgeClient()
        judge = OciGenerativeAiJudge(
            OciJudgeConfig(
                compartment_id="ocid1.compartment.oc1..example",
                model_id="cohere.command-r-plus",
                metadata={"app": "evaluation-harness"},
            ),
            client=fake_client,
            models=FakeOciModels,
        )

        verdict = judge.judge(
            EvaluationCase("case-1", "What is the SLA?", expected_terms=["one day"]),
            CandidateOutput("The SLA is one business day.", ["doc_sla"]),
        )

        self.assertTrue(verdict["configured"])
        self.assertEqual(verdict["provider"], "oci-generative-ai")
        self.assertEqual(verdict["score"], 0.8)
        call = fake_client.calls[0]
        details = call["chat_details"]
        self.assertEqual(details.compartment_id, "ocid1.compartment.oc1..example")
        self.assertEqual(details.serving_mode.model_id, "cohere.command-r-plus")
        self.assertEqual(details.chat_request.api_format, "GENERIC")
        self.assertEqual(details.chat_request.metadata["app"], "evaluation-harness")
        self.assertEqual(call["kwargs"]["opc_request_id"], "case-1")


if __name__ == "__main__":
    unittest.main()
