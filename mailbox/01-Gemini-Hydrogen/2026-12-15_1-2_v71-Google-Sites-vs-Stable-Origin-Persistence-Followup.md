# 2026-12-15｜交接 1-2（Gemini Hydrogen）：v71 Google Sites 與固定 Origin 持久化對照複核

## 目的
請 1-2 接續 D-026，獨立複核 v71 在 Google Sites 與固定 Origin（GitHub Pages）兩種環境的 LocalStorage 持久化差異，提出有證據的根因分類與符合既有決策的修正方向。這是診斷交接，不是修改或發布授權。

## 最新已知結果

### A. 固定 Origin：使用者實機驗收成功
- 測試站：https://srvsziwei.github.io/zzz-54score-aitoai/
- 部署分支：`test/v71-stable-origin-pages`
- 部署 Commit：`f4a4283650d5f15970bf2b7a733f9cc8eb7bde67`
- GitHub Actions Run：`49367268016`，attempt 3，completed / success。
- 使用者回報以下三項全部成功：
  1. 帶入示範 Box，資料正常顯示。
  2. 重新整理頁面後，資料仍存在。
  3. 關閉瀏覽器，再重新開啟測試網址，資料自動回復。
- PR #8 記錄 comment：`7710782317`。
- 此結果是使用者實機回報，不是 1-2 或 GPT-6 獨立錄影驗證。

### B. Google Sites：重整後資料消失
- 候選頁：https://sites.google.com/view/zzz-54score/v71_candidate
- 2026-12-15 01:06:15 登出一般訪客測試：Box 載入 13 位角色、29 金、82.2%；修改單人面板及匯入 Box 後，整頁重新整理回到預設值。
- DevTools 已有以下紀錄：
  - 02:22:18，在 `userHtmlFrame` 執行 LocalStorage set/get/remove round-trip 成功；Origin 為 `https://1780516867-atari-embeds.googleusercontent.com`。
  - 02:30:55，帶入示範 Box 後，`zzz_v34_box_v1` exists=true、length=589；`zzz_v34_prefs_v1` exists=true、length=573。
  - 02:47:46 的截圖是重整前，正確執行環境；Box data 589 bytes、13 keys/13 owned。不可當作重整後還原成功證據。
  - 02:56:39，整頁重整後在正確的 `userHtmlFrame` 執行環境中，Origin 為 `https://1387129869-atari-embeds.googleusercontent.com`；`zzz_v34_box_v1` absent、dataLength=0。
  - 另一張重整前紀錄曾出現 `https://1527179033-atari-embeds.googleusercontent.com`。
  - 02:45:43 的截圖執行環境是 top（`https://sites.google.com`），不是產品 iframe，不可用來判斷產品 LocalStorage。
- 已有證據顯示不同檢查時刻的內嵌產品 frame host 不同；這支持「Origin 改變」假說，但尚未完整證明每次 reload 必定改變 Origin，也未釐清是否另有 partition、清除儲存或啟動覆寫因素。
- PR #8 診斷 comment：`7708181733`；Google Sites 初次重現紀錄：`7707347862`。

## canonical source 靜態核對
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`。
- Blob SHA：`239d95e7244ecfda3f68b6a319d623ab1dd4a45e`；本次未修改。
- Box key：`zzz_v34_box_v1`；Prefs key：`zzz_v34_prefs_v1`；Notes key：`zzz_v34_notes_v1`；Portraits key：`zzz_v34_portraits_v1`。
- 初始化時直接從 `localStorage.getItem(...)` 讀取；`saveStorage()` 將 Box 寫入 LocalStorage，再呼叫 `savePrefs()`。Notes、Portraits 也直接寫 LocalStorage。
- `saveStorage()` 對 Box 使用同步 `localStorage.setItem`，例外時呼叫既有儲存失敗提示。
- pywebview disk save 是桌面補充路徑；不是網站版 LocalStorage 的替代品。
- 本次未發現可作為網站跨 Origin 同步的 IndexedDB／雲端備份層。不得把 IndexedDB 當成已證實可解法；它同樣受 Origin／儲存分區影響。
- 不可只因固定 Origin 通過就宣稱 Google Sites 已修復；也不可將 Google Sites 問題直接定義為平台正常限制。

## 請 1-2 完成的複核
1. 對照以上證據與既有 D-026 交接，明確區分已證實事實、合理推論、仍待驗證假說。
2. 評估內嵌 frame 的 hostname／Origin 是否由 Google Sites 動態配置；若要定案，指出需要哪些最小證據（例如連續多次 reload 前後在正確 frame execution context 記錄 location.origin、LocalStorage key、寫入與讀回結果）。
3. 分析資料消失最可能的分類：Origin 變動、Storage partition／第三方儲存政策、瀏覽器儲存被清除、產品啟動流程覆寫，或其他。請給出證據強度與排除理由，不要猜測。
4. 提出至少兩種不違反 D-001 的技術方向，列明可行性、限制、資料安全與遷移風險；優先考慮保留單一 canonical HTML，不改分數公式、角色資料、存檔格式或存檔位置。
5. 明確指出哪些方案需要專案負責人另行核准。不得自行建立私人後端、Google Sheets、Apps Script API、雲端帳戶或收集玩家資料。
6. 建議下一個最小可驗證實驗及通過標準；若必須由專案負責人操作 DevTools，請提供最短步驟並標明要切換到正確的產品 iframe execution context。

## 權限與禁止事項
- 本交接只授權診斷、分析及提出方案；不授權修改 canonical HTML、Google Sites、正式頁面、PR 合併或發布。
- 不修改 v70 FIX8，不修改 main，不刪除歷史。
- 不提交真實玩家存檔、個資、Token 或任何私人資料；只使用虛構測試資料。
- 不要要求使用者重做已完成的固定 Origin 三項驗收。
- 不可將 GitHub Pages 測試站的成功當成 Google Sites 通過。

## 回覆格式
請回傳：
- 根因分類與信心等級（每項附證據）
- 已排除／未排除項目
- 建議方案比較（含風險及需核准項）
- 最小下一步實驗與驗收標準
- 是否需要專案負責人操作；若需要，只列真正必要的一次操作
