# 依澗 BeauTween V1.9.10 教師授權展示版

授權至 2027/01/06 23:59:59（台灣時間）。請使用 Python 3.13（非 3.12 或 3.14）。解壓縮完整資料夾，在終端機進入含 app.py 的目錄。

## Mac
```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```
## Windows PowerShell
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
開啟 http://localhost:8501，停止按 Ctrl+C。Python 可由 https://www.python.org/downloads/ 安裝。套件安裝及天氣更新需網路。預設僅本機可連線。

## 操作
今日穿搭：選天氣、溫度、活動及標籤後探索搭配。我的衣櫃：新增、編輯、上傳、刪除或封存、衣櫃分析。穿搭紀錄：新增搭配、記錄日期、點選日曆。購物助手：上傳照片或手動輸入後分析搭配價值。無 API 金鑰可使用粗略顏色提示，其他欄位手填；若自行設定 OPENAI_API_KEY，照片會傳至外部服務並可能收費。支援 JPG、PNG、WEBP、HEIC/HEIF（需 pillow-heif）。

資料庫為獨立展示副本，35 件、53 套、33 筆；修改僅影響此副本。圖片為示範型錄。主要程式以 Python 3.13 位元組碼交付，並非不可反編譯。期限依本機時鐘判斷，每次 Streamlit 重跑時檢查。授權詳見 LICENSE.txt。

## 雲端部署
Streamlit Community Cloud：選擇 Python 3.13，入口 app.py，網站設為 Private，僅邀請老師。雲端資料可能於重啟後重置。
