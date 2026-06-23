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
        return f"http://127.0.0.1:{self.port}{path}"

    def get_json(self, path: str) -> dict:
        with urlopen(self.url(path), timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))

    def test_health_config_and_audit_endpoints(self):
        health = self.get_json("/health")
        config = self.get_json("/v1/gateway/config")
        audit = self.get_json("/v1/gateway/audit")

        self.assertEqual(health["status"], "ok")
        self.assertEqual(config["policy_version"], "policy_2026_01")
        self.assertGreaterEqual(len(config["routes"]), 1)
        self.assertIn("events", audit)

    def test_root_serves_workbench(self):
        with urlopen(self.url("/"), timeout=2) as response:
            html = response.read().decode("utf-8")

        self.assertIn("AI Gateway Workbench", html)
        self.assertEqual(response.status, 200)

    def test_chat_endpoint_returns_decision_flow_and_audit(self):
        payload = {
            "tenant_id": "tnt_demo",
            "user_id": "usr_1",
            "request_id": "req_http_smoke",
            "input": {
                "task": "summarize this support conversation",
                "content": "Customer asked for order status.",
            },
            "options": {
                "quality_tier": "standard",
                "allow_degraded": True,
                "cache_mode": "none",
                "max_output_tokens": 200,
            },
        }
        request = Request(
            self.url("/v1/gateway/chat"),
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": "Bearer test-token",
                "X-Tenant-Id": "tnt_demo",
                "X-App-Id": "support-console",
                "X-Scopes": "organization-ai-gateway:execute",
                "Content-Type": "application/json",
            },
        )

        with urlopen(request, timeout=2) as response:
            result = json.loads(response.read().decode("utf-8"))

        audit = self.get_json("/v1/gateway/audit")

        self.assertEqual(result["status"], "completed")
        self.assertIn("decision_flow", result["observability"])
        self.assertTrue(any(event["request_id"] == "req_http_smoke" for event in audit["events"]))


if __name__ == "__main__":
    unittest.main()
