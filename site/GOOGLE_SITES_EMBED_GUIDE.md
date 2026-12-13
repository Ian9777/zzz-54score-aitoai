# Google Sites 首頁嵌入操作說明

- 正式來源：`site/index.html`
- 嵌入片段：`site/GOOGLE_SITES_EMBED_CODE.html`
- 片段來源 Blob SHA：`aa1f0bed7c30c153430638d0b96d4d209588f092`
- 本檔是從正式首頁自動擷取的嵌入片段，不是獨立維護的第二份首頁。首頁更新後必須重新產生片段。

## 在 Google Sites 編輯器加入

1. 開啟 FP 頁面的 Google Sites 編輯畫面。
2. 右側選擇「插入」→「嵌入」→「嵌入程式碼」。
3. 打開 `GOOGLE_SITES_EMBED_CODE.html`，複製整份檔案內容。
4. 將內容貼入「嵌入程式碼」視窗，按「下一步」再按「插入」。
5. 將新加入的嵌入區塊拉到合適寬度與高度，先以桌面預覽檢查完整內容。
6. 不要立刻發布；先完成桌面與手機預覽測試，再決定是否發布。

## 重要注意

- 不要貼 GitHub 的 `blob` 檔案檢視頁網址當成首頁 iframe 來源。
- 不要把 `site/index.html` 的整份文件殼（`<!doctype>`、`<html>`、`<head>`、`<body>`）當成嵌入片段；請使用本目錄的 `GOOGLE_SITES_EMBED_CODE.html`。
- 嵌入片段包含頁面所需的 `<style>` 與 `<script>`；Google 官方說明要求 CSS 與 JavaScript 分別放在這兩種標籤內。
- 本機草稿使用瀏覽器儲存空間；嵌入環境可能受瀏覽器隱私設定影響，請實測新增、重新整理、讀取及清除。重要回饋請先複製或下載備份。
- Google Sites 嵌入高度、手機排版、彈窗與側邊欄導覽尚未通過實測。不要只因程式片段成功插入，就宣稱首頁正式驗收或已發布。
