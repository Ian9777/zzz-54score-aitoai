# 首頁與版本中心 Repository 靜態核查

- 核查時間：2026-12-16（Asia/Taipei）
- 基準分支：`main`
- 基準 Commit：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 範圍：首頁來源／嵌入碼、版本中心來源／嵌入碼、版本登錄、D-025／D-026 決策與歷史驗收紀錄。
- 本文件僅記錄靜態核查；沒有進入 Google Sites、沒有檢查線上頁面、沒有重新嵌入或發布。

## 1. 來源與嵌入碼核對

| 項目 | Source Blob SHA | Embed Blob SHA | Embed 內來源 SHA | 靜態結果 |
|---|---|---|---|---|
| FP 首頁 | `bdd14438ebffef48f9f5e527d1ed09fac597cde3` | `7d78e24744f1b989570d4f5f3ac7882fbdf6e5b3` | `bdd14438ebffef48f9f5e527d1ed09fac597cde3` | 一致 |
| Ver-P 版本中心 | `31bbf7f767eccd3beb89d34a505a7a3500ec6047` | `02798e9bbea959ec07e2509fb2f3b58097608b81` | `31bbf7f767eccd3beb89d34a505a7a3500ec6047` | 一致 |

以上只證明 main 中 source 與 embed 標頭 SHA 一致，不證明 Google Sites 已部署相同內容。

## 2. 發現問題

### SITE-01｜版本登錄仍指向搬遷前的 v63 路徑

main 的 `site/versions/VERSION_REGISTRY.json`（Blob `8a509998b79448e501b6be8417d50d31c2a42a91`）在 `latestOfficial` 與 `mostStable` 兩個槽位仍使用：
- `mailbox/00-Shared/未整理/zzz-54score-v63-offline.html`

但實際 v63 檔案已在獨立 Draft PR #9 分支歸檔為：
- `shared/releases/owner-designated/v63/ZZZ54Score_v63_Source_Snapshot.html`
- Git Blob SHA 不變：`0a8f95cb815580f8d2f1cd7df63bc759e6747c65`

PR #9 尚未合併，因此 main 路徑尚未更新。不要直接以 main 現況發布新版 Ver-P；先處理 PR #9 的檔案搬遷與隱私審查，再確認登錄路徑。

### SITE-02｜版本中心規格文件有搬遷前敘述

`docs/VERSION_CENTER_SPEC.md`（Blob `af386a9e355720ee8af420244c1343e9d31dad5c`）第 78、109 行仍記錄 v63 在未整理區，並說「本輪不移動、不改寫」。這是搬遷前的歷史描述，應在 PR #9 後續文件同步時更正；不應改動 D-025 的版本定位。

### SITE-03｜版本中心資料呈現與後續線上觀察紀錄有衝突

- D-025（`docs/DECISIONS.md`）由專案負責人指定：最新正式 v63、最新半成 v70.15、最穩定完整 v63、最初 v1；v71 正在整合與驗收。
- `site/versions/index.html`（Blob `31bbf7f767eccd3beb89d34a505a7a3500ec6047`）、其嵌入碼及 `VERSION_REGISTRY.json` 都是 D-025 五槽位版本。
- 但 `docs/STATUS.md` 的 2026-12-14 第 56 節後續線上實機回報，記載當時已發布 Ver-P 呈現另一種四類盤點：最新正式暫無已完成驗收版本；最新測試快照為 v70.x Preview 1.4；最穩定與最初暫不指定；無已核實正式 EXE。該節也明確指出線上已發布頁與 main 的五槽位版本中心不一致，不能把 main 舊 embed 重貼回線上。
- 此紀錄是當時的線上觀察，不足以證明 2026-12-16 的當前線上狀態；也不能自行覆蓋 D-025 的正式決策。

處理原則：保留 D-025，不自行改成 Preview 1.4；也不把舊五槽位 embed 重貼上線。若需檢查目前線上頁，必須依 D-026 先交接 1-2（Gemini Hydrogen），取得新實機證據後再由負責人決定線上頁與 Repository 如何收斂。

### SITE-04｜首頁與版本中心都未能由 GitHub 狀態證明已部署

- 首頁 `site/index.html` 與 embed 在 main 內部一致；`docs/HOMEPAGE_MVP_ACCEPTANCE.md` 及 `docs/STATUS.md` 均記載最新公開告知嵌入碼仍待重新貼回 Google Sites。
- 版本中心 source/embed 在 main 內部一致；`docs/ROADMAP.md`、`docs/STATUS.md` 記載更新後版本區仍待重新嵌入及發布。
- GitHub main／PR 狀態不能代替 Google Sites 實際發布證據。

### SITE-05｜首頁 MVP 文件中的核查項目仍未全部結案

`docs/HOMEPAGE_MVP_ACCEPTANCE.md` 記載仍有項目待確認，包括資料入口在資料頁未上線時的清楚標示、報名入口未上線時不得宣稱成功、瀏覽器 Console 錯誤紀錄、最新 D-020 公開告知嵌入後的桌面／手機回歸。不得把較早版本的實機通過結果直接當成最新嵌入碼已通過。

## 3. 決策界線與禁止動作

1. D-025 是正式決策，不以舊線上頁面觀察自行改寫槽位。
2. D-013：訪客尋找最新版仍以 Google Sites 側欄當下順序為準；不可在首頁硬編碼固定版本號。
3. D-026：需要 GPT-6 檢驗線上 Google Sites 時，必須先新增交接信至 `mailbox/01-Gemini-Hydrogen/`，告知專案負責人並附信件連結；本次僅做靜態檢查，沒有發信。
4. 不把 v63 舊版離線／Google Sites 實測重新列為待辦；依專案負責人最新指示，該項不再執行。
5. 不重貼舊 embed、不修改 D-025 槽位、不改 Google Sites、不刪歷史頁面。
6. PR #9 尚未合併；其 v63 搬遷與路徑更正仍需先完成審查，且公開截圖的隱私風險仍待負責人處理。

## 4. 本次操作與測試結果

- 僅新增本靜態核查文件。
- 未修改 `site/index.html`、`site/GOOGLE_SITES_EMBED_CODE.html`、`site/versions/index.html`、`site/versions/GOOGLE_SITES_EMBED_CODE.html`、`VERSION_REGISTRY.json` 或任何玩家資料。
- 已確認兩組 source/embed 標頭 SHA 相符。
- 已確認 v63 登錄路徑在 main 與 PR #9 歸檔位置不一致。
- 已確認 D-025 與 2026-12-14 線上觀察紀錄描述不同，不能自行判斷哪一份代表目前線上狀態。
- 未做瀏覽器測試、手機測試、Google Sites 線上測試、發布或發布後抽查。

## 5. 建議後續順序

1. 先完成 PR #9 的檔案搬遷與公開截圖隱私風險處理，再讓 main 的版本登錄路徑與歸檔位置一致。
2. 依 D-026 交接 1-2 檢查目前 FP／Ver-P 線上狀態，並將目前畫面、版本槽位、裝置、嵌入 SHA 可辨識資訊及差異回報給負責人。
3. 取得負責人對「D-025 槽位資料」與「當時線上四類盤點頁」如何收斂的明確決定後，才修正版本中心內容。
4. 再依最新 source 重新產生 embed，交由負責人貼回 Google Sites；發布後才做桌面／手機驗收。
5. 最後更新 STATUS／ROADMAP／HOMEPAGE_MVP_ACCEPTANCE，逐項標示靜態、實機、未驗證。

