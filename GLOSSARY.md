# GLOSSARY — 術語與變數字典 (`colab-mcp-starter`)

本專案遵循「字典先行 (Dictionary First)」原則，所有文件、程式碼與測試須嚴格對齊以下命名標準。

| 中文術語 | 英文標準名稱 | 代碼變數 / 符號名 | 說明 |
| :--- | :--- | :--- | :--- |
| 官方代管 Colab MCP 端點 | Managed Colab MCP Endpoint | `COLAB_MCP_ENDPOINT` | Google 官方代管之遠端 MCP 端點 (`https://colaboratory.googleapis.com/mcp`) |
| 運算單元 | Compute Units (CU) | `compute_units` | Google Colab 訂閱方案之計費單位（非直接等於 GPU 小時） |
| 執行環境 | Colab Runtime | `runtime_id` | 雲端配置的 CPU/GPU/TPU 虛擬機器實例（`runtimes/{runtime_id}`） |
| 核心工作階段 | Jupyter Kernel Session | `session_id` | 執行環境內開啟之 Python 核心（`runtimes/{id}/sessions/{sid}`） |
| 授權工作階段 | Authorized Session | `authorized_session` | 由 `colab_cli.auth.get_credentials()` 回傳、具備自動續期 OAuth 權杖之 HTTP Session |
| 本機 MCP 橋接器 | Local MCP Stdio Bridge | `ColabMcpStdioBridge` | 將本機 AI 客戶端之 `stdio` JSON-RPC 轉發至遠端 Colab MCP Endpoint 的無明文憑證代理 |
| 遠端 MCP 用戶端 | Remote MCP Client | `ColabMcpClient` | 封裝 JSON-RPC 2.0 請求與 `Accept: application/json, text/event-stream` 標頭之客戶端 |
| 最小 GPU 概念驗證 | Minimal GPU POC | `poc_gpu_check.py` | 驗證 T4/L4 GPU 分配、CUDA 運算與執行後自動釋放 Runtime 之最小腳本 |
| 憑證零外洩原則 | Zero-Leak Credential Invariant | `NEVER_LOG_TOKEN` | 嚴禁將任何 OAuth Access Token、Refresh Token 或 Authorization Code 寫入設定檔、日誌或版控 |
