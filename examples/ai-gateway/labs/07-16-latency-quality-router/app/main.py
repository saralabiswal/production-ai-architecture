"""HTTP entrypoint for the Latency Quality Router learning example.

Learning comment format used in this example:
- Sequence XX: maps code back to `docs/diagrams/latency-quality-router/code-calling-sequence.md`.
- Purpose: explains why the method exists in the routing architecture.
- Gate N: marks an important deterministic control decision.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from .schemas import LatencyQualityRequest
from .service import create_default_service


service = create_default_service()
WEB_ROOT = Path(__file__).resolve().parents[1] / "web"


class LatencyQualityHandler(BaseHTTPRequestHandler):
    """HTTP adapter that keeps web concerns separate from routing decisions."""

    def do_POST(self) -> None:
        """Sequence 01-04 and 26-27: accept routing requests and return JSON."""

        if self.path != "/v1/ai-routing/decide":
            self.send_error(404, "not found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            request = LatencyQualityRequest.from_dict(payload)
            response = service.handle(request, dict(self.headers))
            self._send_json(200, response.to_dict())
        except (KeyError, json.JSONDecodeError, TypeError, ValueError) as exc:
            self._send_json(400, {"error": "invalid_request", "detail": str(exc)})

    def do_GET(self) -> None:
        """Serve health, config, audit, and the browser workbench."""

        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/health":
            self._send_json(200, {"status": "ok"})
            return
        if path == "/v1/ai-routing/config":
            self._send_json(200, service.config_snapshot())
            return
        if path == "/v1/ai-routing/audit":
            self._send_json(200, {"events": service.audit_snapshot()})
            return
        if path == "/":
            self._send_static(WEB_ROOT / "index.html")
            return
        if path.startswith("/assets/"):
            self._send_static(WEB_ROOT / unquote(path.removeprefix("/assets/")))
            return
        if path in {"/styles.css", "/app.js"}:
            self._send_static(WEB_ROOT / path.removeprefix("/"))
            return
        self.send_error(404, "not found")

    def do_OPTIONS(self) -> None:
        """Return CORS preflight headers for browser-based local testing."""

        self.send_response(204)
        self._send_common_headers()
        self.end_headers()

    def log_message(self, format: str, *args: Any) -> None:
        """Silence default request logs so learning output stays focused."""

        return

    def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
        """Serialize a dictionary as a JSON HTTP response."""

        encoded = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status_code)
        self._send_common_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _send_static(self, path: Path) -> None:
        """Serve a static browser asset from `WEB_ROOT`."""

        try:
            resolved = path.resolve()
            web_root = WEB_ROOT.resolve()
            if web_root not in resolved.parents and resolved != web_root:
                self.send_error(403, "forbidden")
                return
            if not resolved.is_file():
                self.send_error(404, "not found")
                return
            payload = resolved.read_bytes()
            content_type = mimetypes.guess_type(str(resolved))[0] or "application/octet-stream"
            if resolved.suffix == ".js":
                content_type = "application/javascript"
            self.send_response(200)
            self._send_common_headers()
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except OSError as exc:
            self.send_error(500, str(exc))

    def _send_common_headers(self) -> None:
        """Attach headers shared by JSON and static responses."""

        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Tenant-Id, X-App-Id, X-Scopes")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")


def create_server(host: str = "127.0.0.1", port: int = 8090) -> ThreadingHTTPServer:
    """Construct the local HTTP server around `LatencyQualityHandler`."""

    return ThreadingHTTPServer((host, port), LatencyQualityHandler)


def run(host: str = "127.0.0.1", port: int = 8090) -> None:
    """Start the learning workbench server and block forever."""

    server = create_server(host, port)
    print(f"Latency Quality Router example listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
