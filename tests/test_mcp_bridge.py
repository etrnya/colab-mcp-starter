"""Offline unit tests for colab-mcp-starter (0 network calls, 0 CU consumed)."""

from __future__ import annotations

import io
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from colab_mcp_starter.mcp_client import ColabMcpClient, parse_mcp_http_body  # noqa: E402
from colab_mcp_starter.mcp_stdio_bridge import ColabMcpStdioBridge  # noqa: E402


class FakeResponse:
    def __init__(self, status_code: int, text: str, content_type: str = "application/json") -> None:
        self.status_code = status_code
        self.text = text
        self.headers = {"Content-Type": content_type}


class FakeAuthorizedSession:
    def __init__(self, response: FakeResponse) -> None:
        self._response = response
        self.calls: list[dict] = []

    def post(self, url: str, json: dict, headers: dict, timeout: int) -> FakeResponse:  # noqa: A002
        self.calls.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        return self._response


class TestColabMcpBridge(unittest.TestCase):
    def test_parse_json_response(self) -> None:
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"tools": []}})
        parsed = parse_mcp_http_body(body, "application/json")
        self.assertEqual(parsed["id"], 1)
        self.assertEqual(parsed["result"]["tools"], [])

    def test_parse_sse_response(self) -> None:
        sse = "event: message\ndata: {\"jsonrpc\":\"2.0\",\"id\":7,\"result\":{\"ok\":true}}\n\n"
        parsed = parse_mcp_http_body(sse, "text/event-stream")
        self.assertEqual(parsed["id"], 7)
        self.assertTrue(parsed["result"]["ok"])

    def test_client_list_tools_success(self) -> None:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"tools": [{"name": "create_runtime", "description": "Create runtime"}]},
        }
        fake_session = FakeAuthorizedSession(FakeResponse(200, json.dumps(payload)))
        client = ColabMcpClient(session_factory=lambda: fake_session)

        tools = client.list_tools()
        self.assertEqual(len(tools), 1)
        self.assertEqual(tools[0]["name"], "create_runtime")
        self.assertEqual(fake_session.calls[0]["headers"]["Accept"], "application/json, text/event-stream")

    def test_client_http_error_returns_jsonrpc_error(self) -> None:
        fake_session = FakeAuthorizedSession(FakeResponse(403, "ACCESS_TOKEN_SCOPE_INSUFFICIENT"))
        client = ColabMcpClient(session_factory=lambda: fake_session, quota_project="")

        resp = client.send_jsonrpc({"jsonrpc": "2.0", "method": "tools/list", "id": 9})
        self.assertEqual(resp["id"], 9)
        self.assertIn("error", resp)
        self.assertIn("403", resp["error"]["message"])
        self.assertIn("ACCESS_TOKEN_SCOPE_INSUFFICIENT", resp["error"]["message"])
        self.assertNotIn("X-Goog-User-Project", fake_session.calls[0]["headers"])

    def test_client_sends_quota_project_header(self) -> None:
        payload = {"jsonrpc": "2.0", "id": 2, "result": {"content": []}}
        fake_session = FakeAuthorizedSession(FakeResponse(200, json.dumps(payload)))
        client = ColabMcpClient(session_factory=lambda: fake_session, quota_project="demo-quota-proj")

        resp = client.call_tool("get_subscription")
        self.assertEqual(resp["id"], 2)
        self.assertEqual(fake_session.calls[0]["headers"].get("X-Goog-User-Project"), "demo-quota-proj")

    def test_stdio_bridge_forwards_request_and_ignores_notifications(self) -> None:
        payload = {"jsonrpc": "2.0", "id": 1, "result": {"tools": [{"name": "execute_code"}]}}
        fake_session = FakeAuthorizedSession(FakeResponse(200, json.dumps(payload)))
        bridge = ColabMcpStdioBridge(client=ColabMcpClient(session_factory=lambda: fake_session))

        stdin = io.StringIO(
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n"
            + json.dumps({"jsonrpc": "2.0", "method": "tools/list", "id": 1}) + "\n"
        )
        stdout = io.StringIO()
        bridge.serve(stdin=stdin, stdout=stdout)

        lines = [ln for ln in stdout.getvalue().splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1)
        out_obj = json.loads(lines[0])
        self.assertEqual(out_obj["result"]["tools"][0]["name"], "execute_code")

    def test_stdio_bridge_parse_error(self) -> None:
        fake_session = FakeAuthorizedSession(FakeResponse(200, "{}"))
        bridge = ColabMcpStdioBridge(client=ColabMcpClient(session_factory=lambda: fake_session))

        resp = bridge.handle_line("{not-valid-json")
        self.assertIsNotNone(resp)
        self.assertEqual(resp["error"]["code"], -32700)


if __name__ == "__main__":
    unittest.main()
