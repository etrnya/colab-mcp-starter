@echo off
cd /d %~dp0..
echo === Google Colab CLI OAuth 登入 ===
echo 請用 Ctrl+點擊 或滑鼠右鍵複製下方網址（勿按 Ctrl+C），登入後貼回授權碼：
.\\.venv\Scripts\colab.exe sessions
pause
