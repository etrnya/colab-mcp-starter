# 🛠️ 實戰踩坑與排雷指南 (Troubleshooting)

本文件整理在 Windows / macOS / Linux 接通 **Google Colab CLI** 與 **官方代管 Colab MCP** 時最常遇到的問題與標準解法。

---

## 1. 複製授權網址時不小心按到 `Ctrl + C`，貼上授權碼報錯

* **症狀**：在 PowerShell 看到 `Enter the authorization code:` 後，按 `Ctrl + C` 複製網址，結果貼上授權碼時 PowerShell 報出 `ParserError: 您必須在 '/' 運算子的後面提供一個值運算式`。
* **原因**：在終端機按 `Ctrl + C` 會發送 `SIGINT` 中斷 `colab sessions`，退回 PowerShell 提示字元。
* **解法**：
  1. 重新執行 `.\.venv\Scripts\colab.exe sessions`。
  2. **不要按 `Ctrl + C`**！改用 **`Ctrl + 滑鼠左鍵點擊`** 直接開啟網址（或反白後按**滑鼠右鍵**複製）。
  3. 確認游標仍停在 `Enter the authorization code:` 再貼上新授權碼按 `Enter`。

---

## 2. Windows 未安裝 `uv` 時安裝 `google-colab-cli` 相依套件版本不符

* **症狀**：直接 `pip install` 時抓到 PyPI 舊版 `jupyter-kernel-client`，導致建立 Session 或連線失敗。
* **原因**：官方 `pyproject.toml` 在 `[tool.uv.sources]` 指定了 Google 分支版 `jupyter-kernel-client`，純 `pip` 會忽略該區塊。
* **解法**：使用本專案提供的 `scripts/setup_env.ps1`，或手動先安裝 Google 分支版：
  ```powershell
  .\.venv\Scripts\python.exe -m pip install git+https://github.com/googlecolab/jupyter-kernel-client.git
  .\.venv\Scripts\python.exe -m pip install git+https://github.com/googlecolab/google-colab-cli.git
  ```

---

## 3. Windows 升級 `pip` 出現權限鎖定拒絕

* **症狀**：執行 `.\.venv\Scripts\pip.exe install --upgrade pip` 報錯無法覆寫執行中的 `pip.exe`。
* **解法**：永遠改用模組方式呼叫：
  ```powershell
  .\.venv\Scripts\python.exe -m pip install --upgrade pip
  ```

---

## 4. 呼叫官方 Colab MCP 回傳 `403 ACCESS_TOKEN_SCOPE_INSUFFICIENT`

* **症狀**：使用一般 `gcloud auth application-default login` 取得的 Token 呼叫 `https://colaboratory.googleapis.com/mcp` 回傳 `403`。
* **原因**：缺少必要 Scope `https://www.googleapis.com/auth/colaboratory`。
* **解法**：
  * **推薦**：直接透過本專案 `colab sessions` 完成 OAuth 登入，並使用 `colab_mcp_starter.mcp_stdio_bridge`（自動帶齊全部 Scope 且自動續期）。
  * **若改用 ADC (`--auth=adc`)**：必須顯式帶齊四個 Scope：
    ```bash
    gcloud auth application-default login \
      --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory
    ```

---

## 5. 開啟 GPU 時回傳無容量或 `400`

* **常見三大原因**：
  1. 該型號 GPU 當下暫時無可用容量（例如尖峰時段的 A100/L4）。
  2. 帳號 Compute Units (CU) 額度已用盡。
  3. 同時開啟的執行環境數量已達上限。
* **解法**：
  * 先用 `colab sessions` 確認並關閉殘留的閒置環境（`colab stop -s <name>`）。
  * 改用較易取得的 `--gpu T4` 或省略 `--gpu` 先以 CPU 測試程式邏輯。

---

## 6. 避免空燒 Compute Units (CU) 的黃金鐵律

* 單次批次腳本**一律使用 `colab run`**（不管程式成功或報錯，都會自動刪除 Runtime）。
* 透過 MCP 操作時，務必遵守標準四步：**`list_runtime_specs` → `create_runtime` → `execute_code` → `delete_runtime`**。
* 切記：Colab 有執行時間與閒置上限，**不要將它當成 24/7 常駐伺服器使用**。
