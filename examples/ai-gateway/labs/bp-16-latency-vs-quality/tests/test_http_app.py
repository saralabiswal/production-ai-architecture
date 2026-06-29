"""HTTP smoke tests for the Latency Quality Router workbench."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import json
import sys
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.main import create_server


class HttpAppTests(unittest.TestCase):
    """Smoke coverage for stdlib HTTP endpoints."""

    @classmethod
    def setUpClass(cls):
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def url(self, path: str) -> str:
        """Build a local URL for the ephemeral server port."""

        return f"http://127.0.0.1:{self.port}{path}"

    def get_json(self, path: str) -> dict:
        """Read one JSON endpoint."""

        with urlopen(self.url(path), timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))

    def test_health_config_and_audit_endpoints(self):
        health = self.get_json("/health")
        config = self.get_json("/v1/ai-routing/config")
        audit = self.get_json("/v1/ai-routing/audit")

        self.assertEqual(health["status"], "ok")
        self.assertEqual(config["policy_version"], "latency-quality-policy-2026-06")
        self.assertGreaterEqual(len(config["profiles"]), 1)
        self.assertIn("events", audit)

    def test_root_serves_workbench(self):
        with urlopen(self.url("/"), timeout=2) as response:
            html = response.read().decode("utf-8")

        self.assertIn("Latency Quality Router Workbench", html)
        self.assertEqual(response.status, 200)

    def test_decide_endpoint_returns_route_decision_and_audit(self):
        payload = {
            "tenant_id": "tnt_demo",
            "user_id": "usr_1",
            "request_id": "req_http_latency_quality",
            "task": {
                "type": "classification",
                "content": "Classify this support message.",
                "source_refs": [],
            },
            "constraints": {
                "latency_budget_ms": 300,
                "quality_tier": "fast",
                "allow_degraded": True,
                "cache_mode": "none",
            },
            "risk": {
                "tier": "low",
                "data_classification": "internal",
            },
        }
        request = Request(
            self.url("/v1/ai-routing/decide"),
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": "Bearer test-token",
                "X-Tenant-Id": "tnt_demo",
                "X-App-Id": "support-console",
                "X-Scopes": "ai-routing:execute",
                "Content-Type": "application/json",
            },
        )

        with urlopen(request, timeout=2) as response:
            result = json.loads(response.read().decode("utf-8"))

        audit = self.get_json("/v1/ai-routing/audit")

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["route_decision"]["profile_id"], "interactive_fast")
        self.assertTrue(any(event["request_id"] == "req_http_latency_quality" for event in audit["events"]))


if __name__ == "__main__":
    unittest.main()
