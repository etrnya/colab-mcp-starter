"""Presentation layer: Local MCP Stdio-to-HTTPS bridge for Google Colab Managed MCP.

Allows MCP hosts (Antigravity, Claude Desktop, Claude Code, Cursor) to connect to
https://colaboratory.googleapis.com/mcp without placing plaintext OAuth tokens in
mcp_config.json. Tokens stay inside the OS keyring and refresh automatically.

Protocol invariant:
  - stdout: strictly newline-delimited JSON-RPC 2.0 messages only.
  - stderr: diagnostic / error logs only (never log tokens).
"""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .mcp_client import ColabMcpClient


class ColabMcpStdioBridge:
    """Line-delimited JSON-RPC 2.0 stdio bridge to Google Colab Managed MCP."""

    def __init__(self, client: ColabMcpClient | None = None) -> None:
        self.client = client or ColabMcpClient()

    def handle_line(self, raw_line: str) -> dict[str, Any] | None:
        """Process a single JSON-RPC line. Returns response dict or None for notifications."""
        line = raw_line.strip()
        if not line:
            return None

        try:
            request = json.loads(line)
        except json.JSONDecodeError as exc:
            return {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }

        if not isinstance(request, dict):
            return {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Invalid Request: expected JSON object"},
            }

        is_notification = "id" not in request
        method = request.get("method", "")

        # Local handshake fast-path for notifications/initialized
        if is_notification and method.startswith("notifications/"):
            return None

        try:
            response = self.client.send_jsonrpc(request)
        except Exception as exc:  # noqa: BLE001
            if is_notification:
                return None
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {"code": -32603, "message": f"Bridge error: {exc}"},
            }

        if is_notification or not response:
            return None
        return response

    def serve(self, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> None:
        """Run the blocking stdio loop until EOF."""
        for raw_line in stdin:
            response = self.handle_line(raw_line)
            if response is not None:
                stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
                stdout.flush()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    bridge = ColabMcpStdioBridge()
    bridge.serve()


if __name__ == "__main__":
    main()
