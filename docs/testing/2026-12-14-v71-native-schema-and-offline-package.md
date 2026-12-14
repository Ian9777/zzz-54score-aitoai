# v71 原生資料格式與離線封裝更新紀錄

- 日期：2026-12-14（Asia/Taipei）
- 工作分支：`work/2026-12-14-v71-v70.15-canonical-rebase`
- 本輪產品 HTML Blob SHA：`783243d531847a1fb76f256c3285bf48667aeb79`
- 本輪 HTML 主要版本標籤／離線封裝更新 Commit：`859af67e2605edde1b191da270c654c29d1250df`
- 本輪瀏覽器測試更新 Commit：`9478e8782433330e75f784b6b226ec40f9edf959`
- 最新測試：v71 static QA Run #172、v71 pretest Run #117 均成功。
- 狀態：Box／JSON／分享已採 v71 schema v2；離線 BAT 產生器已改用 v71 檔名與獨立資料夾。Windows 實機仍未驗證。

## 1. 正式採用的新資料格式

依專案負責人決策，本階段不要求 v71 匯入舊版檔案或分享資料。採用新 schema，舊格式不列為相容目標。

| 資料用途 | schema | 版本 |
|---|---|---|
| Windows 桌面存檔 | `zzz54score.desktop` | 2 |
| Box JSON 備份 | `zzz54score.backup` | 2 |
| 分享網址 | `zzz54score.share` | 2（payload v15） |

### 分數欄位

- `modelPct`：未封頂的模型原始分數，保留完整精度。
- `pct`：畫面／Box 使用的顯示分數，限制 0–105。
- Box 每個角色同時保存兩個值；Box 列表可見模型值，平均分提示與戰報區分顯示平均及模型平均。
- Box 的既有排名、畢業門檻及投資指數本階段仍以顯示值計算；未擅自改變這些產品定義。

### 匯入規則

- JSON 匯入只接受 `schema: "zzz54score.backup"` 且 `schemaVersion: 2`，必須包含 `box` 物件。
- 分享網址只接受 `schema: "zzz54score.share"`、`schemaVersion: 2`、`v: 15`。
- 舊 v14 分享資料與無 schema 的舊 JSON 已由自動測試確認拒絕。
- 這不是刪除使用者資料的操作；匯入舊格式會被拒絕，原始檔案不會被新程式改寫。

## 2. 產品 HTML 實際修改

產品唯一路徑仍為 `shared/app/ZZZ54Score_v70_Source.html`，本輪 Blob SHA：

`783243d531847a1fb76f256c3285bf48667aeb79`

主要變更：
1. `sanitizeBoxData()` 將 `modelPct` 與 `pct` 分開處理；不對 `modelPct` 套 105% 封頂。
2. `saveStorage()` 統一正規化 Box 寫入，避免不同入口漏存 `modelPct`。
3. 單人面板「存入 Box」及桌寵存入 Box 都寫入兩個分數。
4. 手動編輯 Box 顯示值時，同步更新該項 `modelPct`，避免手動改分後留下舊模型值。
5. 分享 payload 改成 v15 物件欄位，Box 與隊伍欄位皆攜帶 `modelPct`。
6. JSON 備份改成具版本標記的完整物件，包含 Box、備註及自訂頭像資料。
7. 桌面存檔根節點改標記為 v71 desktop schema v2。
8. Box 顯示模型分數，平均值提示與戰報區分畫面平均、未封頂模型平均。
9. 頁面標題與主要版本標籤改為 v71。
10. 離線 HTML 檔名改為 `zzz-54score-v71-offline.html`。

## 3. Windows BAT 離線封裝隔離

產生器原本沿用 v70.15／FIX8 名稱與路徑，本輪改成 v71 獨立路徑：

- BAT：`ZZZ-54Score-v71-Desktop.bat`
- 內嵌離線 HTML：`zzz-54score-v71-offline.html`
- Portable 資料目錄：`ZZZ-54Score-v71-Data`
- System 資料目錄：`%LOCALAPPDATA%\\ZZZ-54Score-v71`
- Browser profile：`ZZZ-Profile-v71`
- 自訂頭像目錄：`ZZZ-Portraits-v71`
- 封裝標記：`.ver_v71_schema2`

這會讓新 BAT 使用獨立瀏覽器 profile，不把舊 v70／FIX8 profile 當作必要輸入，也不會主動遷移舊資料。

**尚未驗證：** 本輪沒有在 Windows 10／11 實際下載、執行 BAT、檢查 Edge／Chrome 啟動、資料夾權限或桌面捷徑。此處僅完成程式碼修改與 CI 靜態／瀏覽器測試。

## 4. TXT 使用指南精簡

- 將原本包含大量 Google Sites、GitHub Pages、FIX8、舊檔名及舊 Python 3.10 指示的長版 TXT，改為中、英、日三語快速指南。
- 新指南說明網站、Offline HTML、BAT、EXE 的差異。
- 明確說明 v71 schema v2 匯出／匯入、資料隱私、舊格式不保證相容。
- 明確標示穩定 EXE Builder 尚未交付，不再教玩家使用舊 Preview R3 建置 EXE。

## 5. 自動測試

### v71 static QA

- Run：`49323217070`（Run #172）
- 對應 Commit：`9478e8782433330e75f784b6b226ec40f9edf959`
- Python 3.14：PASS
- Python 3.15.3：PASS
- 來源 SHA／v70.15 provenance／40 個計分函式：PASS
- 公式盤點：PASS
- 54 詞合法性測試：PASS
- Python QA／Preflight 語法編譯：PASS
- HTML artifact：PASS

### Chromium pretest

- Run：`49323216979`（Run #117）
- 結果：PASS
- LocalStorage 單人輸入 round-trip：PASS
- Box `modelPct` 持久化與 reload：PASS
- 極端測試輸入模型值：`75777.36603055529`
- 畫面封頂：`105`
- 分享 v15 schema round-trip：PASS
- JSON schema v2 round-trip：PASS
- 舊分享 v14 拒絕：PASS
- 舊／無 schema JSON 拒絕：PASS
- 桌面 payload v71 schema v2：PASS
- v71 Offline HTML／BAT／profile 隔離字串檢查：PASS
- 未捕捉頁面錯誤：0

這些是 GitHub-hosted Chromium 自動測試，不等於 Windows WebView2、BAT 或 EXE 實機驗收。

## 6. Windows Builder 狀態

- `ZZZ54Score_v71_Preflight.py` 讀取共用 source config，支援檢查 CPython 3.14.x–3.15.3。
- `requirements-v71-py314.in` 仍是直接依賴候選，非完整 transitive/hash lock。
- 舊 `Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py` 保留為診斷參照，不升格、不改名、不交付玩家。
- 本輪未產生新的穩定 Builder、未安裝 Windows 套件、未編譯 EXE、未測試 WebView2。
- README 與 Builder 規格已更新目前 canonical SHA 及 v71 schema v2 狀態。

## 7. 保護與發布狀態

- v70.15 唯讀基底 Blob SHA `9f40b138b9bafe8986edc6a2883aba28865593c1` 未變。
- v70 FIX8 仍唯讀。
- PR #5、PR #8 仍 Draft/Open/未合併。
- Google Sites 未發布。
- 沒有核准的 v71 EXE 下載入口。
- 本輪只更新工作分支，不授權合併或發布。

## 8. 下一步

1. 建立真正的 v71 Windows onedir Builder，直接讀取 source config，驗證 canonical Blob SHA；不採用舊資料搬遷。
2. 固定完整依賴 lock 與 hashes，分別在 CPython 3.14.x、3.15.3 Windows x64 驗證套件。
3. 產生 onedir EXE，完成 SHA／Manifest、WebView2、存檔 schema v2、Portable/System 隔離與桌寵實測。
4. 再同步修正 BAT／EXE/TXT 產物版本，確保所有交付物都指向同一 HTML SHA。
5. 依 D-026 交接 1-2（Gemini Hydrogen）完成線上網站人工測試前，不發布 Google Sites。
