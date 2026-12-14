# v71 預實測自動化與本輪工程紀錄

- 日期：2026-12-14（Asia/Taipei）
- 工作分支：`work/2026-12-14-v71-pretest-automation`
- 基底：PR #5 HEAD `9aa047eb458d0747ca8d2a2ac8a16789c2a5fae4`
- 狀態：**可自動完成的靜態工程持續推進；不代表瀏覽器、Google Sites 或 Windows 驗收通過。**

## 1. 唯一來源與保護邊界

- 唯一產品 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- 本輪 HTML Blob SHA：`ca125b2ed9e61bc82355533ceccaaf9602b5e27e`（703,420 bytes）
- 首頁：`site/index.html`
- 本輪首頁 Blob SHA：`bb19ee9633f5425e67a49ef2169c206cd966b1ba`
- v70 FIX8 唯讀基準 SHA-256：`26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a`
- PR #5 保持 Draft／Open；本分支從 PR #5 HEAD 延伸，沒有合併 PR、沒有改 main、沒有部署 Google Sites。

## 2. 本輪已做的程式修正

### 2.1 Mini Pet 的 Box 儲存遺漏 modelPct

原本主畫面「存入我的 Box」會保存 `modelPct: lastModelPct`，但 Mini Pet 面板的「save-box」分支只保存已受 105% 限制的 `pct`，沒有保存原始模型分數。這會令玩家從桌寵小面板存入 Box 時遺失 105% 以上的模型值。

已修正同一 canonical HTML 的該路徑：
- 先取得一次 score result。
- 將未顯示截斷的模型結果存入 `modelPct`。
- 將 `pct` 保留為 105% 顯示上限。
- 不更動角色公式、FIX8 基準或畫面顯示規則。

這是程式碼層修正；Mini Pet、Box、關閉重開及資料 roundtrip 仍待瀏覽器／Windows 實測。

### 2.2 首頁草稿保存安全

原首頁在讀取／保存草稿時都用 `slice(0,30)`，超過 30 筆時可能靜默丟棄較舊草稿。已改為：
- 載入及保存不再靜默截斷既有草稿。
- 新增草稿達 30 筆時顯示四語提示，要求先刪除舊草稿。
- 草稿清單在其他分頁更新時自動刷新。
- 點擊操作前比較目前儲存快照；若跨分頁資料已變更，拒絕使用舊索引並重新整理。
- 首頁主要入口的 aria-label 改為四語切換。

未做 Google Sites iframe、跨瀏覽器或手機實測。

## 3. 本輪靜態結構檢查

本輪直接讀取 branch 上的 canonical HTML 與首頁，完成 16 項結構斷言，結果 16 PASS、0 FAIL：

1. 40 個 `score(v)` 定義的盤點數量。
2. `modelPct` 與 `displayPct` 分離。
3. 主畫面 Box 保存 modelPct。
4. Mini Pet Box 保存 modelPct。
5. Box sanitizer 保留 modelPct。
6. 分享資料寫入第四欄 modelPct。
7. 舊三欄分享資料有 fallback。
8. Kafka 前瞻角色需直接搜尋才出現。
9. Kafka 不計入一般角色篩選數量。
10. 桌面 JSON payload 包含 Box、備註、頭像及偏好。
11. 首頁回報詳細內容上限維持 D-020 的 450 字。
12. 草稿不再靜默截斷。
13. 30 筆上限有明確提示。
14. 跨分頁草稿競態有保護。
15. 首頁主要入口 aria-label 四語化。
16. 公開告知仍存在。

以上為靜態字串／結構檢查，不是 Node 語法編譯或瀏覽器測試。可重複執行的 Node 稽核工具為 `tools/v71_static_audit.mjs`；GitHub Actions 工作流程為 `.github/workflows/v71-static-audit.yml`。CI 執行結果必須以實際 workflow run 為準。

## 4. 新增自動化工具

在 Repository 根目錄執行：

```bash
node tools/v71_static_audit.mjs
```

指定其他候選檔：

```bash
node tools/v71_static_audit.mjs --html path/to/candidate.html --homepage site/index.html
```

輸出 JSON 報告：

```bash
node tools/v71_static_audit.mjs --report artifacts/v71-static-audit.json
```

此工具會：
- 以 Node `vm.Script` 編譯 inline JavaScript。
- 檢查 40 個 score variants 的盤點數量。
- 檢查 raw/display、Box、分享、Kafka preview 排除。
- 檢查首頁回饋告知、草稿容量、跨分頁與四語 aria-label。
- 對未見到明確 54 詞合法性驗證器的情況標示 GAP，而不是猜測已完成。

## 5. 已知工程缺口（不以靜態檢查冒充完成）

- 54 詞合法性驗證器：canonical HTML 中未找到明確的獨立驗證器入口；仍需設計與測試。
- 40 個 score variants：數量盤點完成，不代表逐角色公式已獨立複核。
- 挽晝暴率敏感度／BUG-SCORE-01：+44／+43 保留，未有足夠歷史公式證據前不改。
- Desktop JSON payload 的 `version: 'v70'` 尚未改動；需先確認它是產品版本標記還是舊 schema 欄位，避免破壞舊資料相容性。
- 存檔遷移、Box roundtrip、JSON roundtrip、分享回復仍需瀏覽器及 Windows 實測。
- R3 Builder 仍為 Python 3.15.3 Preview 診斷線；尚未核准穩定工具鏈，沒有建立 EXE。
- 桌寵透明、滑鼠穿透、多螢幕、DPI、系統匣仍需 Windows 實機。
- Google Sites 線上檢驗仍依 D-026 先交接 1-2（Gemini Hydrogen）；本輪沒有進行線上檢驗。
- Ver-P 已發布版與 Repository 目前版型存在既有差異；不可將舊 Repository embed 覆蓋線上頁。

## 6. 版本識別

`docs/V71_SOURCE_MANIFEST.json` 記錄本輪來源 SHA、FIX8 唯讀基準、首頁 SHA、Builder 狀態及未發布界線。資料包版號與玩家存檔 schema 版號仍標為 undetermined，不自行猜定。

**本分支不是正式版，不得合併、部署或提供為玩家穩定下載，直到必要驗收及負責人核准完成。**
