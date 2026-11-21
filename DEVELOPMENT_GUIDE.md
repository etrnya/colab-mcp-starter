# Development Guide (`colab-mcp-starter`)

本指南提供本專案的分層架構說明、本機開發與除錯步驟。

## 1. DDD 分層架構

- **Domain**：[GLOSSARY.md](GLOSSARY.md) 定義核心術語、端點與憑證不變性。
- **Infrastructure (`src/colab_mcp_starter/auth_bridge.py`)**：封裝 `colab_cli.auth.get_credentials()`，從作業系統鑰匙圈載入並自動刷新 OAuth 憑證。
- **Application (`src/colab_mcp_starter/mcp_client.py`)**：實作 JSON-RPC 2.0 請求封裝、SSE / JSON 雙格式回應解析與錯誤處理。
- **Presentation (`src/colab_mcp_starter/mcp_stdio_bridge.py`)**：提供標準 MCP `stdio` 傳輸層，無縫銜接 Antigravity、Claude Desktop、Claude Code 與 Cursor。

## 2. 本機離線測試

```powershell
# 不需連網、不消耗任何 Colab CU
python -m unittest discover -s tests -v
```

## 3. 端對端驗證（需先完成 OAuth 登入）

```powershell
# 驗證官方 Colab MCP Endpoint (不開啟任何 VM，0 CU 消耗)
.\.venv\Scripts\python.exe examples\verify_mcp_endpoint.py

# 驗證最小 GPU T4 POC (執行後自動刪除 Runtime)
.\.venv\Scripts\colab.exe run --gpu T4 examples\poc_gpu_check.py
```

## 4. 常見架構決策說明

- **為什麼要做 `mcp_stdio_bridge.py` 而不是直接填 URL + Bearer Token？**
  Google OAuth Access Token 約 1 小時即過期。若寫死在 `mcp_config.json`，每隔一小時就要手動重抓 Token 且有明文外洩風險。透過本機 Stdio Bridge 複用 `colab_cli` 的 `AuthorizedSession`，Token 永遠只存於 OS Keyring 並自動續期。
