# 網站版本資訊

此目錄提供 Google Sites 可嵌入的版本資訊索引頁。

- 完整獨立頁面來源：[`index.html`](index.html)（Blob SHA：`9b77dce9d24ab292ac141964e4cf94ca283efb71`）
- Google Sites 嵌入片段：[`GOOGLE_SITES_EMBED_CODE.html`](GOOGLE_SITES_EMBED_CODE.html)
- 嵌入片段內的來源 SHA 註記必須與 `index.html` 一致；首頁或版本頁來源有修改時，需重新產生／同步嵌入片段。

## 目前已核實的資訊

- v70.15：Repository 內有穩定版本 HTML 快照與版本說明；Google Sites 對應頁面已由專案截圖核對：<https://sites.google.com/view/zzz-54score-all/v70-15>。
- Windows 桌面版：目前 Repository 沒有已核實的正式 EXE／安裝包發布檔；GitHub Releases 目前為空。
- Preview／開發分支：不列入一般玩家下載入口，不得標成正式版本。
- 版本導覽仍依 D-013，以 Google Sites 側邊欄當下的正式入口為準；本頁不宣告永久最新版。

## 更新方式

1. 先確認 Google Sites 側邊欄當下正式版本入口及對應頁面。
2. 更新本頁來源與版本說明，不要猜測 v63、v1 等尚未核實的頁面網址。
3. 來源有修改後，重新產生嵌入片段並更新來源 SHA 註記。
4. 貼回 Google Sites 對應的版本總覽頁，完成桌面／手機預覽後再發布。
5. EXE 僅在正式 GitHub Release 附件實際存在、Windows 實機驗收完成後，才加入公開下載入口。

## 重要界線

- 共用工具 HTML 快照統一放在 `shared/releases/`；本目錄不重複存放核心檔案。
- 桌面版 EXE／安裝包發布資訊放在 `desktop/releases/`；沒有已核實附件時不得顯示下載按鈕。
- Google Sites Repository 更新不會自動同步已發布頁面；必須由專案負責人重新嵌入及發布。
