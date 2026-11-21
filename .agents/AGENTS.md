# Project AI Agent Rules (`colab-mcp-starter`)

本規則為 `colab-mcp-starter` 專案專屬防坑守則，與全域 `AGENTS.md` 搭配使用。

1. **憑證零外洩鐵律 (`NEVER_LOG_TOKEN`)**：
   - 嚴禁在程式碼、日誌、測試輸出或 `mcp_config.json` 中印出、硬編碼或寫入任何 OAuth Access Token、Refresh Token 或 Authorization Code。
   - 所有認證一律透過 `colab_cli.auth.get_credentials()` 從作業系統加密鑰匙圈取得 `AuthorizedSession`。

2. **Stdio 協定純淨原則**：
   - `mcp_stdio_bridge.py` 的 `stdout` 僅允許輸出合法的單行 JSON-RPC 2.0 訊息；所有除錯或錯誤日誌一律寫入 `stderr`。

3. **Compute Units (CU) 節流原則**：
   - 測試或示範雲端運算時，一律優先使用 `colab run`（自動釋放 Runtime）或於操作完成後明確呼叫 `delete_runtime`，避免閒置 VM 空燒用戶額度。

4. **Windows 相依性與編碼守則**：
   - 若環境未安裝 `uv`，安裝 `google-colab-cli` 前必須先從 GitHub 安裝 Google 分支版 `jupyter-kernel-client`。
   - Windows `.bat` 檔案含中文時，必須以 `CP950` + `CRLF` 編碼寫入。

5. **測試驗證門禁**：
   - 修改 `src/` 後必須執行 `python -m unittest discover -s tests -v` 確認離線測試 100% 通過。
