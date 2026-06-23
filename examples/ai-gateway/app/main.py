"""HTTP entrypoint for the AI Gateway learning example.

Learning comment format used in this example:
- Sequence XX: maps code back to `docs/diagrams/ai-gateway/code-calling-sequence.md`.
- Purpose: explains why the method exists in the gateway architecture.
- Used by: explains who calls the method during the demo flow.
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

from .schemas import GatewayRequest
from .service import create_default_service

# One in-memory service instance backs the local workbench. In production this
# would be dependency-injected per process and wired to external stores/providers.
service = create_default_service()

# Static browser assets live next to the example so the workbench can run with
# the Python standard library HTTP server only.
WEB_ROOT = Path(__file__).resolve().parents[1] / "web"


class GatewayHandler(BaseHTTPRequestHandler):
    """HTTP adapter that turns browser requests into gateway service calls.

    Purpose: keep HTTP parsing/serialization separate from gateway decisions.
    Used by: `ThreadingHTTPServer`, which calls `do_GET`, `do_POST`, and
    `do_OPTIONS` based on incoming requests.
    """

    def do_POST(self) -> None:
        """Sequence 01-04 and 26-27: accept chat requests and return JSON.

        Purpose: this is the only mutating API route in the MVP. It parses the
        incoming JSON, normalizes it into `GatewayRequest`, delegates all real
        gateway logic to `GatewayService.handle`, then serializes the response.
        """

        # The example intentionally exposes one model request endpoint. Any
        # other POST path is rejected at the HTTP boundary.
        if self.path != "/v1/gateway/chat":
            self.send_error(404, "not found")
            return

        try:
            # Sequence 01: the browser posts JSON from `web/app.js`.
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))

            # Sequence 02-03: convert untyped JSON into typed request objects.
            request = GatewayRequest.from_dict(payload)

            # Sequence 04: hand off to the service layer. The handler passes
            # headers along because auth and tenant checks need them.
            response = service.handle(request, dict(self.headers))

            # Sequence 26-27: convert the dataclass response back to browser JSON.
            self._send_json(200, response.to_dict())
        except (KeyError, json.JSONDecodeError, TypeError) as exc:
            # Bad JSON or missing required fields are request-shape failures,
            # not model/provider failures.
            self._send_json(400, {"error": "invalid_request", "detail": str(exc)})

    def do_GET(self) -> None:
        """Serve workbench pages and read-only support APIs.

        Purpose: the UI needs static assets, a health check, a config snapshot,
        and recent audit records to make the gateway behavior visible.
        """

        parsed = urlparse(self.path)
        path = parsed.path

        # Health is useful for the browser status indicator and smoke tests.
        if path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        # Config shows route and tenant policy state without exposing secrets.
        if path == "/v1/gateway/config":
            self._send_json(200, service.config_snapshot())
            return

        # Audit shows the trail written by `GatewayService._audit`.
        if path == "/v1/gateway/audit":
            self._send_json(200, {"events": service.audit_snapshot()})
            return

        # The remaining routes serve the static browser workbench.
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
        """Serialize a dictionary as a JSON HTTP response.

        Purpose: centralize response headers so every JSON API behaves the same.
        """

        encoded = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status_code)
        self._send_common_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _send_static(self, path: Path) -> None:
        """Serve a static browser asset from `WEB_ROOT`.

        Purpose: keep the example dependency-free while still preventing path
        traversal outside the workbench directory.
        """

        try:
            resolved = path.resolve()
            web_root = WEB_ROOT.resolve()

            # Security boundary: only files inside `examples/ai-gateway/web`
            # should be readable through the demo server.
            if web_root not in resolved.parents and resolved != web_root:
                self.send_error(403, "forbidden")
                return
            if not resolved.is_file():
                self.send_error(404, "not found")
                return

            payload = resolved.read_bytes()
            content_type = mimetypes.guess_type(str(resolved))[0] or "application/octet-stream"

            # `mimetypes` can return text/plain for JS on some machines; the
            # browser workbench expects an executable JavaScript content type.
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


def create_server(host: str = "127.0.0.1", port: int = 8088) -> ThreadingHTTPServer:
    """Construct the local HTTP server around `GatewayHandler`."""

    return ThreadingHTTPServer((host, port), GatewayHandler)


def run(host: str = "127.0.0.1", port: int = 8088) -> None:
    """Start the learning workbench server and block forever."""

    server = create_server(host, port)
    print(f"AI gateway example listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
