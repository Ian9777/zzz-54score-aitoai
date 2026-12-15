# 網站版本資訊

此目錄提供 Google Sites 可嵌入的版本資訊索引頁，以及五類版本入口的登錄資料。

- 完整獨立頁面來源：[`index.html`](index.html)（Blob SHA：`31bbf7f767eccd3beb89d34a505a7a3500ec6047`）
- Google Sites 嵌入片段：[`GOOGLE_SITES_EMBED_CODE.html`](GOOGLE_SITES_EMBED_CODE.html)（Blob SHA：`02798e9bbea959ec07e2509fb2f3b58097608b81`）
- 嵌入片段內的來源 SHA 註記必須與 `index.html` 一致；首頁或版本頁來源有修改時，需重新產生／同步嵌入片段。

- 五類入口規格：[`docs/VERSION_CENTER_SPEC.md`](../../docs/VERSION_CENTER_SPEC.md)。
- 版本登錄資料：[`VERSION_REGISTRY.json`](VERSION_REGISTRY.json)。依 D-025 登錄 v63 為最新正式及最穩定且完整、v70.15 為最新半成、v1 為最初；「正在趕工中」由專案負責人指定 TRUE，採人工覆寫。

## 目前已核實的資訊

- v70.15：**不完整留存版**，不屬於完整穩定版。HTML 快照與版本說明位於 `shared/releases/incomplete/v70.15/`；Google Sites 舊頁仍可查閱，但頁面存在不代表內容完整：<https://sites.google.com/view/zzz-54score-all/v70-15>。
- 依專案負責人 2026-12-14 的 D-025 確認，v63 是版本中心的最新正式版及最穩定且完整版本。其原始檔已於 2026-12-16 01:21（Asia/Taipei）歸檔至 `shared/releases/owner-designated/v63/ZZZ54Score_v63_Source_Snapshot.html`，Git Blob SHA 保持 `0a8f95cb815580f8d2f1cd7df63bc759e6747c65`。v63 為歷史舊版本；依專案負責人指示，不再安排離線或 Google Sites 實測，也不列為目前待辦。
- Windows 桌面版：目前 Repository 沒有已核實的正式 EXE／安裝包發布檔；GitHub Releases 目前為空。
- Preview／開發分支：不列入一般玩家下載入口，不得標成正式版本。
- 版本導覽仍依 D-013，以 Google Sites 側邊欄當下的正式入口為準；本頁不宣告永久最新版。

## 更新方式

1. 先確認 Google Sites 側邊欄當下正式版本入口及對應頁面。
2. 更新本頁來源與版本說明；歷史版本不因存檔位置而自動產生新的驗收工作。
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
- v70.15 顯示為最新半成，但仍明確標示不完整留存快照；只保留已核實的 Google Sites 留存頁，不提供完整工具的暗示。
- v63 顯示為最新正式及最穩定且完整版本；v1 顯示為最初版本。v63／v1 的原始頁面 URL 未核實前不提供下載連結。
- 「正在趕工中」依 D-025 人工指定 TRUE 顯示 v71 整合與驗收工作；此為負責人覆寫，不宣稱自動日期比較已通過。
- 前端及嵌入片段已同步至目前 Blob SHA；尚待站長重新嵌入及發布 Google Sites。

- FP：<https://sites.google.com/view/zzz-54score-all/fp>
- ver-p：<https://sites.google.com/view/zzz-54score-all/ver-p>
- v70.15：<https://sites.google.com/view/zzz-54score-all/v70-15>
- v63：<https://sites.google.com/view/zzz-54score-all/v63>
- v1：<https://sites.google.com/view/zzz-54score-all/v1>
- Ver-P 最新正式與最穩定槽位的 v63 連結，以及最初槽位的 v1 連結，已由 `VERSION_REGISTRY.json` 提供給四語前端。
- 網址由站長提供，不等於本輪已完成頁面內容／嵌入 SHA／裝置檢驗；需要線上網站檢驗時依 D-026 先交接給 1-2 並告知站長。
