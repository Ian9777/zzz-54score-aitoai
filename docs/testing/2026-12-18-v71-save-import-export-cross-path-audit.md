# v71 存檔／匯入／匯出跨路徑稽核

日期：2026-12-18  
主線：A｜v71 糾錯稽核  
稽核分支：`audit/w0-custom-state-flow-2026-12-18`  
範圍：唯一產品主程式 `shared/app/ZZZ54Score_v70_Source.html`  
本文件只記錄靜態程式追查與語意核對；未修改產品程式。

## 本輪結論

本輪確認兩項跨存檔路徑缺口，另確認一項既有 W0 問題在完整存檔路徑仍未解決：

1. **W0 自訂音擎設定沒有納入完整桌面存檔偏好欄位**：`buildFullDesktopPayload().prefs` 僅保存 `raterM/raterW/raterStage` 等欄位，沒有保存 `raterW0Tier`、`raterW0Custom`。桌面載入也沒有還原這兩欄。這與 F-170 的 W0 custom state 未持久化問題一致，屬同一根因延伸，不另計第二個獨立 Bug。
2. **綁定本機 JSON 檔案的載入路徑漏還原自訂頭像**：完整 payload 明確包含頂層 `portraits`，一般 JSON 匯入與 pywebview 原生存檔載入均有呼叫 `sanitizePortraitsData` 還原；但「綁定本機自動存檔」讀檔路徑只還原 Box、語言、備註、prefs，沒有讀取 `parsed.portraits`。因此使用者以該路徑讀入含頭像的完整 JSON 時，頭像不會載入。
3. **JSON 匯入器只套用 Box／備註／頭像，不套用 prefs**：匯入按鈕的處理器不讀取 `parsed.prefs`，而綁定 JSON 與 native hydrate 會套用 prefs。這是不同匯入入口的功能不對稱；若產品定義此介面為「Box 備份匯入」，則可屬刻意限制，不直接判為資料遺失 Bug。需要產品文案／使用情境確認。

## 存檔欄位矩陣

| 欄位 | 完整 payload 寫出 | 一般 JSON 匯入 | 綁定 JSON 讀入 | pywebview 原生讀入 |
|---|---|---|---|---|
| Box | 有 | 有 | 有 | 有 |
| 備註 notes | 有 | 有 | 有 | 有 |
| 自訂頭像 portraits | 有 | 有 | **漏讀** | 有 |
| 語言 lang | 有 | 未套用 | 有 | 有 |
| agent / variantIdx / view | 有 | 未套用 | 有 | 有 |
| raterM / raterW / raterStage | 有 | 未套用 | 有 | 有 |
| teamSlots | 有 | 未套用 | 有 | 有 |
| W0 tier / W0 custom delta | **未寫出** | 未套用 | **無從還原** | **無從還原** |
| 當前手動面板 values | 未寫出 | 未套用 | 未寫出 | 未寫出 |

「當前手動面板 values」目前不在完整 payload 中；啟動初始化會重新依 variant 欄位 maxVal 填入初始值。此處先記錄為持久化範圍／使用者預期待確認，不直接宣稱為資料損毀，因目前沒有證據顯示產品承諾跨工作階段保存每個手動輸入值。

## 靜態證據

### A. 完整桌面 payload 欄位不足

- `buildFullDesktopPayload()` 約第 4356 行起，頂層保存 `box/notes/portraits`。
- prefs 保存 `view/agent/variantIdx/raterM/raterW/raterStage/teamSlots/desktopLocMode/uiFontScale/miniFontScale`。
- state 初始化約第 4575 行可見 `raterW0Tier` 與 `raterW0Custom` 確實存在於執行狀態，但未被加入 payload。
- `hydrateFromPywebview()` 約第 8220 行起，只還原 payload 中列出的 prefs，沒有 W0 欄位讀取。
- localStorage prefs 初始化約第 8040 行起也沒有還原 W0 tier/custom。故重載後不只 native save，瀏覽器偏好亦無法恢復自訂 W0 設定。

### B. 綁定 JSON 載入漏掉 portraits

- 完整 payload 約第 4356 行包含 `portraits: userPortraits`。
- 一般 JSON 匯入約第 7168 行起，會在 `parsed.portraits` 存在時呼叫 `sanitizePortraitsData`，再 `savePortraits()`。
- 綁定本機 JSON 讀取約第 7313 行起，處理 `parsed.notes`，但沒有對應的 `parsed.portraits` 區塊。
- native hydrate 約第 8210 行起有 `data.portraits` 還原及寫回 localStorage。
- 因此這是特定入口的靜態可證不對稱；尚未透過瀏覽器檔案選擇器實機重現。

### C. JSON 匯入與完整 prefs 的入口差異

- 一般 JSON 匯入約第 7170 行起，將 `parsed.box` 或根物件清洗成 Box，並處理 notes、portraits，之後呼叫 `saveStorage()`。
- 此處沒有套用 `parsed.prefs` 或 `parsed.lang`。
- 綁定 JSON 讀取及 native hydrate 則會處理 prefs。
- 目前下載按鈕預設檔名為 `zzz-54score-box.json`，介面可能本來就是 Box 匯入／匯出；因此先列為介面範圍差異，待確認完整 JSON 是否預期可由一般匯入器完整還原。

## 0 值與邊界檢查

- Box 的 `sanitizeBoxData` 對 W 欄位使用 `v.w === undefined ? 1 : (Number(v.w) || 0)`，明確區分缺欄位預設 W1 與合法 W0；此處不會把 W0 改成 W1。
- Box 的 M、pct 使用 `Number(...) || 0`，合法 0 保留為 0。
- prefs 的 `raterW` 仍有 `Number(value) || 1`，因此 F-218 已確認的 W0→W1 回退依然存在於 JSON 匯入／localStorage／native 路徑；本輪不重複計數。
- teamSlots 的成員資料目前直接以結構與 agent ID 檢查後接受，沒有逐欄位數值正規化；這是資料驗證／舊檔相容性風險，需獨立測試非法 pct/m/w、額外欄位與缺欄位，不在本輪升格為已確認 Bug。
- 分享連結 `#share=` 只編碼 Box 與 teamSlots，未包含 notes、portraits、prefs；它是分享快照，不等同完整備份，故不視為完整備份遺漏。

## 驗證狀態

- **已完成：** 靜態追查完整 payload、localStorage prefs、一般 JSON 匯入、綁定 JSON 讀入、pywebview hydrate、分享連結序列化路徑。
- **已確認：** W0 tier/custom 未持久化；綁定 JSON 讀入漏掉 portraits；一般 JSON 匯入不套用 prefs。
- **未完成：** 瀏覽器實機重新整理、JSON 檔案匯入／綁定檔案重開、pywebview Windows 桌面重開、頭像跨路徑回歸測試。
- **未執行：** 產品 HTML 修改、離線 HTML/BAT/EXE 建置或實機測試、Google Sites 編輯／發布。
- **建議後續：** 先確認一般 JSON 匯入按鈕的產品定位；再由負責人核准後，統一完整 payload 的 prefs schema 與 hydration helper，補上 W0 tier/custom 和 linked-file portraits，並以 W0/W1、空頭像／多頭像、notes、Box、teamSlots 做跨路徑回歸。

## Repository 保護狀態

- 本文件提交於 audit branch，不修改 main。
- 未修改 `shared/app/ZZZ54Score_v70_Source.html`。
- v70 FIX8 保持唯讀。
- 不執行 merge、rebase、force push 或網站發布。
