"""Verify Google Colab Managed MCP endpoint (0 Compute Units consumed).

Lists all available MCP tools from https://colaboratory.googleapis.com/mcp
using the OS-keyring OAuth credentials created by `colab sessions`.
"""

from __future__ import annotations

import pathlib
import sys

# Allow running directly without pip install -e .
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from colab_mcp_starter import COLAB_MCP_ENDPOINT  # noqa: E402
from colab_mcp_starter.mcp_client import ColabMcpClient  # noqa: E402


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print(f"Endpoint: {COLAB_MCP_ENDPOINT}")
    client = ColabMcpClient()
    tools = client.list_tools()

    print(f"\n[OK] Connected to Google Colab Managed MCP ({len(tools)} tools available):\n")
    for idx, tool in enumerate(tools, start=1):
        name = tool.get("name", "<unknown>")
        desc = (tool.get("description") or "").splitlines()[0]
        print(f"  {idx:2d}. {name:<22} - {desc}")

    print("\nNote: This verification is read-only and consumes 0 Compute Units.")


if __name__ == "__main__":
    main()
