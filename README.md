# 依澗 BeauTween｜教師展示與原始碼評分版

管理學士班三年級｜B11333029 吳禹萱

本版本由正式開發版整理，提供課程評分及本機操作。與雲端展示網站共用程式版本，包含可閱讀的 Python 原始碼、展示資料與測試。

## 執行方式
建議使用 Python 3.13，於本資料夾開啟終端機：

```sh
python -m venv .venv
```

macOS：`source .venv/bin/activate`；Windows PowerShell：`.venv\Scripts\Activate.ps1`。

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

依終端機顯示的本機網址開啟。雲端部署入口為 app.py，建議 Python 3.13。授權至 2027/01/06 23:59:59（台灣時間），詳見 LICENSE.txt。GitHub 儲存庫保持私人，網站可獨立設定公開。雲端資料由訪客共用，重啟可能重置。

## 檔案與功能
- app.py：主介面與流程
- database.py、deletion.py：資料管理與封存
- recommendation.py：規則式推薦
- pages_extra.py、wardrobe_analysis.py：日曆、購物與衣櫃分析
- image_upload.py、photo_analysis.py：圖片處理及商品照片分析
- outfit.db、images/：展示資料及圖片
- tests/：自動化測試，執行 `python -m unittest discover -s tests -v`

展示資料包含 35 件單品、53 套穿搭及 33 筆紀錄。圖片為展示用途。天氣查詢需要網路；核心推薦不需 AI 金鑰，未設定 OPENAI_API_KEY 時商品圖片分析使用有限的本機辨識，其他欄位可手動確認。若自行設定金鑰，外部圖片分析可能產生費用並傳送圖片至外部服務。

線上展示：https://beautween-teacher.streamlit.app

本機資料與線上展示資料獨立。教師展示與原始碼評分版僅供課程評閱，請勿未經同意公開散布。
