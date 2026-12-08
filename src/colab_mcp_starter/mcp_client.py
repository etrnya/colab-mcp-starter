"""Application layer: JSON-RPC 2.0 client for Google's managed Colab MCP endpoint."""

from __future__ import annotations

import json
import os
from typing import Any, Callable

from . import COLAB_MCP_ENDPOINT
from .auth_bridge import create_authorized_session


def parse_mcp_http_body(raw_text: str, content_type: str = "") -> dict[str, Any]:
    """Parse either direct JSON or text/event-stream (SSE) JSON-RPC payloads."""
    text = (raw_text or "").strip()
    if not text:
        return {}

    if "text/event-stream" in content_type.lower() or text.startswith("data:") or "\ndata:" in text:
        data_lines: list[str] = []
        for line in text.splitlines():
            if line.startswith("data:"):
                payload = line[5:].strip()
                if payload and payload != "[DONE]":
                    data_lines.append(payload)
        for candidate in reversed(data_lines):
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                continue
        raise ValueError("Unable to parse JSON-RPC payload from SSE response.")

    return json.loads(text)


class ColabMcpClient:
    """Thin client that forwards JSON-RPC 2.0 requests to Google Colab Managed MCP."""

    def __init__(
        self,
        endpoint: str = COLAB_MCP_ENDPOINT,
        session_factory: Callable[[], Any] = create_authorized_session,
        timeout_seconds: int = 60,
        quota_project: str | None = None,
    ) -> None:
        self.endpoint = endpoint
        self._session_factory = session_factory
        self._timeout_seconds = timeout_seconds
        self._authorized_session: Any | None = None
        resolved_quota_project = (
            quota_project
            if quota_project is not None
            else (
                os.environ.get("GOOGLE_CLOUD_QUOTA_PROJECT")
                or os.environ.get("COLAB_MCP_QUOTA_PROJECT")
                or ""
            )
        ).strip()
        self.quota_project: str | None = resolved_quota_project or None

    def _get_session(self) -> Any:
        if self._authorized_session is None:
            self._authorized_session = self._session_factory()
        return self._authorized_session

    def send_jsonrpc(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Forward a JSON-RPC 2.0 request object and return the parsed JSON-RPC response."""
        session = self._get_session()
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.quota_project:
            headers["X-Goog-User-Project"] = self.quota_project

        response = session.post(
            self.endpoint,
            json=payload,
            headers=headers,
            timeout=self._timeout_seconds,
        )

        if response.status_code >= 400:
            req_id = payload.get("id")
            detail = (response.text or "").strip()[:400]
            msg = f"Colab MCP HTTP {response.status_code}"
            if detail:
                msg = f"{msg}: {detail[:200]}"
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": -32000,
                    "message": msg,
                    "data": detail,
                },
            }

        content_type = ""
        if hasattr(response, "headers") and response.headers is not None:
            content_type = response.headers.get("Content-Type", "")
        return parse_mcp_http_body(response.text, content_type=content_type)

    def list_tools(self) -> list[dict[str, Any]]:
        """Convenience wrapper for MCP tools/list."""
        resp = self.send_jsonrpc({"jsonrpc": "2.0", "method": "tools/list", "id": 1})
        if "error" in resp:
            raise RuntimeError(f"tools/list failed: {resp['error']}")
        return resp.get("result", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None, req_id: int = 2) -> dict[str, Any]:
        """Convenience wrapper for MCP tools/call."""
        return self.send_jsonrpc(
            {
                "jsonrpc": "2.0",
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments or {}},
                "id": req_id,
            }
        )
