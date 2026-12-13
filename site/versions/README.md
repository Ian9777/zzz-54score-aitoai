# 網站版本資訊

此目錄提供 Google Sites 可嵌入的版本資訊索引頁，以及五類版本入口的登錄資料。

- 完整獨立頁面來源：[`index.html`](index.html)（Blob SHA：`edc341f492ea307da72f232db1db4017905ce52a`）
- Google Sites 嵌入片段：[`GOOGLE_SITES_EMBED_CODE.html`](GOOGLE_SITES_EMBED_CODE.html)（Blob SHA：`0b59e0696ab8bdf153774477921041f6d26f7008`）
- 嵌入片段內的來源 SHA 註記必須與 `index.html` 一致；首頁或版本頁來源有修改時，需重新產生／同步嵌入片段。

- 五類入口規格：[`docs/VERSION_CENTER_SPEC.md`](../../docs/VERSION_CENTER_SPEC.md)。
- 版本登錄資料：[`VERSION_REGISTRY.json`](VERSION_REGISTRY.json)。目前只有 Preview 1.4 被登錄為最新可追溯半成品候選；最新正式、最穩定、最初仍為空值；「正在趕工中」因缺少正式版比較基準而隱藏。

## 目前已核實的資訊

- v70.15：**不完整留存版**，不屬於完整穩定版。HTML 快照與版本說明位於 `shared/releases/incomplete/v70.15/`；Google Sites 舊頁仍可查閱，但頁面存在不代表內容完整：<https://sites.google.com/view/zzz-54score-all/v70-15>。
- 目前沒有可宣稱為「完整穩定版」的工具版本。只有完成當期驗收並經專案負責人核准的快照，才可放入 `shared/releases/stable/`。v63 是專案負責人放在 `mailbox/00-Shared/未整理/` 的舊版本，不是本頁推薦或正式備援版。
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

## GitHub 來源連結呈現原則

- 一般訪客首先只看到已核實的 Google Sites 留存頁入口；對不完整版本必須在主畫面明確標示不完整。
- GitHub 版本說明與 HTML 原始檔保留在「進階資訊（GitHub）」展開區內，供想追溯來源的使用者主動查看；一般使用不需要開啟 GitHub。
- GitHub 連結採唯讀公開頁面，不要求訪客授權 Repository、不要求登入、不包含 Token，也不會因點擊而修改 Repository。
- 此呈現方式可降低一般玩家誤入 GitHub 或不必要地暴露專案維護細節的機會；公開 Repository 本身仍然是公開資料，無法藉由收合按鈕變成私人資料。


## 五槽位前端（2026-12-14）

- Ver-P 已改為五類版本入口，資料以 VERSION_REGISTRY.json 為準。
- Preview 1.4 僅顯示為內部測試快照；不提供公開下載。
- 最新正式、最穩定、最初目前沒有核實資料，保持空狀態；v63 不自動成為最初或穩定版本。
- 「正在趕工中」僅在最新半成與最新正式均有有效日期，且半成更新時間嚴格晚於正式發布時間時顯示；目前隱藏。
- 前端及嵌入片段已同步至目前 Blob SHA；尚待站長重新嵌入及發布 Google Sites。
