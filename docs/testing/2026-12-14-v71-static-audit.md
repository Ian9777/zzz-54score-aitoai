# v71 預實測候選｜靜態自動稽核紀錄

- 日期：2026-12-14（Asia/Taipei）
- 分支：`work/2026-12-14-pretest-delivery`
- 來源檔：`shared/app/ZZZ54Score_v70_Source.html`
- Git Blob SHA：`e46c167d5fb03ecef5fa13595eb3d516da00405d`
- 狀態：靜態檢查完成；未進行瀏覽器／Windows／Google Sites 實機驗收。

## 已執行檢查

本輪在工具執行環境直接讀取分支上的完整 HTML，並對兩個 inline script 以 V8 編譯；另對 40 個 `score(v)` 函式逐一擷取函式區塊檢查。

| 項目 | 結果 |
|---|---|
| canonical source Blob SHA 與候選鎖定值一致 | PASS |
| Inline JavaScript 區塊數 | 2 |
| 兩個 JavaScript 區塊 V8 語法編譯 | PASS |
| score(v) 函式數 | 40 |
| 40 個 score 函式均無外層 105% 截斷 | PASS |
| updateScore 仍保留 105% 顯示上限 | PASS |
| modelPct 與 displayPct 分離 | PASS |
| lastModelPct 保存完整浮點值，不先 round 到 1 位 | PASS |
| Box 保存 display pct 與 modelPct 兩欄 | PASS |
| Share 新格式寫入第 4 欄 modelPct | PASS |
| 舊三欄分享格式回退到 pct | PASS |
| 桌面存檔標記 v71-candidate／schemaVersion 2 | PASS |
| 挽晝 +72、克拉蕾 +71 | PASS |
| 兩角色 200% 封頂提示門檻 | PASS |
| 前瞻角色需明確名稱／ID 搜尋才進入一般搜尋結果 | PASS |
| 舊 44 個 ID 改標「已有基準紀錄」，不再冒稱理論已測定 | PASS |
| 理論狀態 UI 明確標示六槽合法性／理論最優性未驗證 | PASS |
| 單檔 HTML 無外部 script、外部 stylesheet/link 或 fetch/XHR 依賴 | PASS |

以上 23 項檢查均通過。另以獨立 Python 數學計算重現 BUG-SCORE-01 的邊界值；回歸測試檔已加入 Repository，供 clone 後執行。

## 自動檢查腳本

- `tools/qa/v71-static-audit.mjs`
- 執行方式：在 Repository 根目錄執行 `node tools/qa/v71-static-audit.mjs`。
- 腳本會鎖定本次候選 Blob SHA；若 HTML 有任何內容變更，必須更新 SHA 與檢查紀錄後再執行，避免對錯誤版本產生 PASS。

## 尚未測試

- 真實瀏覽器 DOM／事件互動、Canvas／圖片／下載、LocalStorage 寫入及重新載入。
- Box／分享／JSON round-trip 真實資料測試。
- 四語完整介面、手機窄螢幕與桌面操作。
- 離線開啟與長時間執行。
- Windows WebView2、EXE、Portable／System 存檔路徑及桌寵。
- 遊戲內角色增益條件及 54 詞合法性。

因此此紀錄只證明靜態結構與程式語法檢查，不代表功能驗收或正式發版。


## 資料狀態語義修正

另將舊 `THEORY_MEASURED_AGENT_IDS` 改為 `LEGACY_RECORDED_BENCHMARK_AGENT_IDS`。44 個舊 ID 只代表存在歷史面板／公式紀錄，不代表六槽合法裝盤或理論最優性已被驗證。UI 現在顯示「已有基準紀錄」，並明確註明六槽合法性與理論最優性尚未驗證；16 個未有基準紀錄者仍為未測定。此修改避免將舊硬編碼名單誤當驗證器結果。


## GitHub Actions 自動驗收（已執行）

- Workflow：`v71 static QA`
- 最新成功 Run：`49243324911`（commit `6c40c37c1eee1502aa1a81c0d4fca3f1492d7886`）
- Run URL：https://github.com/SRVSZiwei/zzz-54score-aitoai/actions/runs/49243324911
- canonical HTML 靜態稽核：23/23 PASS。
- 公式／角色資料盤點：9/9 assertions PASS（60 IDs、44 recorded、16 unmeasured、60 source-unverified、40 score functions、4 shared factories、14 attack configs、9 anomaly configs）。
- Python 單元測試：16 tests PASS（54 詞合法性與 BUG-SCORE-01）。
- Python QA／Preflight 工具 `py_compile`：PASS。
- Runner 環境：Ubuntu Linux、Node.js 20、CPython 3.13.18。這只證明跨平台靜態／單元測試；不是 Windows Builder 或玩家瀏覽器實測。
