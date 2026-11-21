# ⚡ colab-mcp-starter

> **Connect Google Colab CLI GPU POC + Google's Official Managed Colab MCP (`https://colaboratory.googleapis.com/mcp`) in 5 minutes.**  
> Includes a **zero-plaintext-token local MCP Stdio-to-HTTPS Bridge** so Antigravity, Claude Desktop, Claude Code, and Cursor can rent a Colab GPU (T4/L4/A100), run Python, and auto-terminate runtimes without hardcoding expiring OAuth tokens.

🌐 **Languages**: [繁體中文](README.md) | [English](README_EN.md)

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/MCP-Managed_Colab_Endpoint-4285F4.svg)](https://developers.google.com/colab/api/reference/mcp)

---

## 🎯 Why This Starter Kit?

1. **No Plaintext / Expiring Tokens in `mcp_config.json`**: Google OAuth access tokens expire roughly every hour. Our local `mcp_stdio_bridge.py` reuses `colab_cli.auth.get_credentials()` from your OS keyring (Windows Credential Manager / macOS Keychain) and refreshes tokens automatically.
2. **Smooth Windows & Cross-Platform Setup**: One-click scripts handle the `jupyter-kernel-client` GitHub source override when `uv` is not installed, plus safe `python -m pip` upgrades.
3. **CU-Safe Workflow**: Uses `colab run` (auto-terminates VM on exit or error) and documents the 4-step MCP lifecycle (`list_runtime_specs` → `create_runtime` → `execute_code` → `delete_runtime`).

---

## 🏗️ Architecture

```mermaid
graph LR
    A["MCP Host<br/>(Antigravity / Claude / Cursor)"] -->|stdio JSON-RPC 2.0| B["colab_mcp_starter<br/>mcp_stdio_bridge.py"]
    B -->|Auto-refresh OAuth| C["OS Keyring"]
    B -->|HTTPS + Bearer Token| D["Managed Colab MCP<br/>https://colaboratory.googleapis.com/mcp"]
    D -->|10 Official Tools| E["Google Colab GPU<br/>(T4 / L4 / A100 / TPU)"]
```

---

## 🚀 5-Minute Quickstart

### 1. Setup Virtual Environment

**Windows (PowerShell):**
```powershell
git clone https://github.com/etrnya/colab-mcp-starter.git
cd colab-mcp-starter
.\scripts\setup_env.ps1
```

**macOS / Linux:**
```bash
git clone https://github.com/etrnya/colab-mcp-starter.git
cd colab-mcp-starter
chmod +x scripts/setup_env.sh && ./scripts/setup_env.sh
```

### 2. One-Time OAuth Sign-In

```powershell
# Windows (or double-click scripts\login_colab.bat)
.\.venv\Scripts\colab.exe sessions

# macOS / Linux
.venv/bin/colab sessions
```
> **Tip**: Do **not** press `Ctrl + C` in the terminal to copy the auth URL (it interrupts the CLI). Use `Ctrl + Click` or right-click copy, then paste the authorization code back into the prompt.

### 3. Verify Managed Colab MCP Endpoint (0 CU)

```powershell
.\.venv\Scripts\python.exe examples\verify_mcp_endpoint.py
```

Lists all 10 official tools: `list_runtime_specs`, `get_subscription`, `create_runtime`, `get_runtime`, `list_runtimes`, `delete_runtime`, `create_session`, `list_sessions`, `delete_session`, `execute_code`.

### 4. Run Minimal GPU POC (Auto-Terminates Runtime)

```powershell
.\.venv\Scripts\colab.exe run --gpu T4 examples\poc_gpu_check.py
```

### 5. Connect Your MCP Host (Zero Plaintext Token)

Copy [mcp_config.example.json](mcp_config.example.json) into your MCP host configuration and update the paths:

```json
{
  "mcpServers": {
    "google-colab": {
      "command": "/path/to/colab-mcp-starter/.venv/bin/python",
      "args": ["-m", "colab_mcp_starter.mcp_stdio_bridge"],
      "env": {
        "PYTHONPATH": "/path/to/colab-mcp-starter/src"
      }
    }
  }
}
```

---

## 🧪 Offline Unit Tests

```bash
python -m unittest discover -s tests -v
```

## 📜 License

Copyright © 2026 `etrnya`.  
Licensed under the **[Apache License 2.0](LICENSE)**.
