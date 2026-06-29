# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import SearchAsset, SearchQuery, UserContext
from app.service import MultiModalSearchService


def user(
    *,
    groups: list[str] | None = None,
    allowed_classifications: list[str] | None = None,
) -> UserContext:
    return UserContext(
        user_id="usr_1",
        tenant_id="tnt_acme",
        groups=groups or ["employees"],
        allowed_classifications=allowed_classifications or ["public", "internal"],
    )


def query(
    text: str,
    *,
    modalities: list[str] | None = None,
    filters: dict[str, str] | None = None,
    idempotency_key: str = "idem_1",
    top_k: int = 5,
    groups: list[str] | None = None,
    allowed_classifications: list[str] | None = None,
) -> SearchQuery:
    return SearchQuery(
        request_id=f"req_{idempotency_key}",
        query=text,
        user=user(groups=groups, allowed_classifications=allowed_classifications),
        idempotency_key=idempotency_key,
        modalities=modalities or ["text", "image", "audio", "video"],
        filters=filters or {},
        top_k=top_k,
    )


def service_with_assets(*assets: SearchAsset) -> MultiModalSearchService:
    service = MultiModalSearchService()
    service.ingest(list(assets))
    return service


class MultiModalSearchTests(unittest.TestCase):
    def test_text_query_finds_image_through_visual_labels_and_ocr(self):
        service = service_with_assets(
            SearchAsset(
                asset_id="img_gateway_diagram",
                title="Architecture Diagram",
                modality="image",
                source_uri="s3://docs/gateway-diagram.png",
                updated_at=20240601,
                acl_groups=["employees"],
                visual_labels=["gateway", "control plane", "routing"],
                ocr_text="AI gateway control plane routes model requests.",
            )
        )

        response = service.search(query("gateway control plane", modalities=["image"]))

        self.assertEqual(response.status, "answered")
        self.assertEqual(response.hits[0].asset_id, "img_gateway_diagram")
        self.assertIn("visual_labels", response.hits[0].matched_fields)
        self.assertIn("ocr_text", response.hits[0].matched_fields)

    def test_modality_filter_limits_results(self):
        service = service_with_assets(
            SearchAsset(
                "txt_refund",
                "Refund Policy",
                "text",
                "sharepoint://refund/policy",
                20240501,
                ["employees"],
                text="Refund window is 30 days.",
            ),
            SearchAsset(
                "audio_refund",
                "Refund Training Call",
                "audio",
                "media://training/refund-call",
                20240601,
                ["employees"],
                transcript="The refund window is now 45 days.",
            ),
        )

        response = service.search(query("refund window", modalities=["audio"]))

        self.assertEqual(response.status, "answered")
        self.assertEqual([hit.asset_id for hit in response.hits], ["audio_refund"])

    def test_access_control_counts_denied_matching_assets_without_leaking_content(self):
        service = service_with_assets(
            SearchAsset(
                "public_launch",
                "Launch FAQ",
                "text",
                "sharepoint://launch/faq",
                20240501,
                ["employees"],
                text="Launch plan public readiness dates are approved.",
            ),
            SearchAsset(
                "exec_launch",
                "Executive Launch Plan",
                "video",
                "media://exec/launch",
                20240601,
                ["executives"],
                classification="restricted",
                transcript="Launch plan includes confidential revenue target.",
            ),
        )

        response = service.search(query("launch plan", top_k=5))

        self.assertEqual(response.status, "answered")
        self.assertEqual([hit.asset_id for hit in response.hits], ["public_launch"])
        self.assertEqual(response.denied_asset_count, 1)
        self.assertNotIn("confidential revenue", response.hits[0].snippet)

    def test_multimodal_fusion_ranks_asset_with_multiple_matching_signals_first(self):
        service = service_with_assets(
            SearchAsset(
                "txt_latency",
                "Latency Note",
                "text",
                "sharepoint://latency/note",
                20240601,
                ["employees"],
                text="Latency router changes provider timeouts.",
            ),
            SearchAsset(
                "vid_latency",
                "Router Demo Video",
                "video",
                "media://demo/latency-router",
                20240602,
                ["employees"],
                visual_labels=["latency", "router"],
                transcript="The latency router chooses quality profiles.",
            ),
        )

        response = service.search(query("latency router quality", top_k=2))

        self.assertEqual(response.status, "answered")
        self.assertEqual(response.hits[0].asset_id, "vid_latency")
        self.assertGreater(response.hits[0].score, response.hits[1].score)

    def test_metadata_filter_selects_department_assets(self):
        service = service_with_assets(
            SearchAsset(
                "hr_image",
                "Benefits Enrollment Screenshot",
                "image",
                "s3://hr/benefits.png",
                20240601,
                ["employees"],
                ocr_text="Benefits enrollment opens in November.",
                metadata={"department": "hr"},
            ),
            SearchAsset(
                "it_image",
                "Benefits Access Runbook",
                "image",
                "s3://it/benefits-access.png",
                20240602,
                ["employees"],
                ocr_text="Benefits portal access is managed by IT.",
                metadata={"department": "it"},
            ),
        )

        response = service.search(query("benefits", filters={"department": "hr"}))

        self.assertEqual(response.status, "answered")
        self.assertEqual([hit.asset_id for hit in response.hits], ["hr_image"])

    def test_unsupported_modality_is_denied_before_search(self):
        service = service_with_assets(
            SearchAsset(
                "doc_1",
                "Policy",
                "text",
                "sharepoint://policy",
                20240601,
                ["employees"],
                text="policy",
            )
        )

        response = service.search(query("policy", modalities=["spreadsheet"]))

        self.assertEqual(response.status, "policy_denied")
        self.assertEqual(response.reason_codes, ["unsupported_modality"])
        self.assertEqual(response.hits, [])

    def test_idempotency_replays_without_duplicate_audit(self):
        service = service_with_assets(
            SearchAsset(
                "doc_1",
                "Gateway Guide",
                "text",
                "sharepoint://gateway/guide",
                20240601,
                ["employees"],
                text="Gateway guide explains routing.",
            )
        )

        first = service.search(query("gateway routing", idempotency_key="same_key"))
        second = service.search(query("gateway routing", idempotency_key="same_key"))

        self.assertEqual(first.status, "answered")
        self.assertTrue(second.replayed)
        self.assertEqual(second.hits[0].asset_id, first.hits[0].asset_id)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
