# v71 pre-test delivery report — 2026-12-14

## Scope
基於 main commit `a1aab1144fb2a7f00af30675b1ef41aa36f1f85c`，只修改唯一產品主程式 `shared/app/ZZZ54Score_v70_Source.html`。不建立平行產品 HTML；v70 FIX8 唯讀；未部署 Google Sites。

## Changes
1. Kafka 前瞻排除：一般清單不再因搜尋「前瞻／未測定／來源未核實」等泛詞而自動顯示前瞻角色。只有直接搜尋角色 ID、名稱或多語名稱時才顯示。既有隊伍槽位、已擁有 Box 角色仍依既有例外保留。
2. 27 個 score variant 的外層 `Math.min(105, ...)` 改為僅保留下限的 `Math.max(0, ...)`，使模型回傳值不再在模型層被 105% 截斷。
3. `updateScore()` 分離 `modelPct` 與 `displayPct`：畫面仍維持原有 105% 顯示上限；診斷提示在非極限基準或模型結果超過 105% 時顯示未夾制模型值。
4. Box 同時保存 `pct`（畫面值）及 `modelPct`（模型值）；JSON／本機資料保留欄位，分享連結陣列新增第 4 欄。舊分享連結只有 3 欄時，回退以舊 `pct` 作為 `modelPct`，維持向後相容。
5. Box 手動調整面板百分比時，同步更新 `modelPct`，避免舊模型值殘留。

## Static checks performed
- 產品 HTML 內嵌的 2 個 JavaScript 區塊均以 V8 `new Function` 編譯檢查通過。
- 靜態不變量：27 個模型外層 105% clamp 已移除；畫面更新流程仍保留 105% 顯示 clamp。
- 靜態不變量：Box modelPct 儲存、JSON／本機物件保存、分享連結寫入及舊分享資料 fallback 均存在。
- 靜態不變量：Kafka preview role gate 改為明確角色搜尋。
- 未執行產品頁面互動；沒有 DOM／瀏覽器／Playwright／jsdom 執行環境，因此不能宣稱 Box round-trip、模型 54-roll 邊界或角色逐一分數回歸通過。

## Not changed
- BUG-SCORE-01 的 `+44`／`+43` 未改。當前 Repository 的路徑歷史只有重整後首次加入紀錄，尚未取得足以確認原始公式來源的歷史依據；禁止猜改成 +72／+71。
- `site/index.html`、Google Sites embed、D-020 公開回報流程均未修改。
- main、v70 FIX8、PR #4、Release、Google Sites 部署均未修改。

## Required real-world tests before acceptance
1. 真實 Chromium／Edge：所有角色、variants、54 詞合法邊界、超過 105% 的模型值及顯示值。
2. Box：儲存、重開、JSON 匯出／匯入、分享 URL 新版往返；舊版三欄分享 URL 還原。
3. 玩家資料：使用複製測試資料，不得使用唯一玩家存檔；測試前先備份整個 Box、Portraits、Notes 及 JSON 匯出。
4. Windows 10／11：若納入桌面交付，再測 WebView2／EXE／檔案持久性；本分支不是 EXE 發行版。
5. 若之後修改線上首頁或 Ver-P，依 D-026 先交接 1-2（Gemini Hydrogen），收到證據後再由 GPT-6 複核。

## Status
**Pre-test candidate only.** Static syntax checks passed; runtime, browser, Windows and player-data migration tests remain unverified. Do not merge or publish as final v71 until real-world tests pass.
