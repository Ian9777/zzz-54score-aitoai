# v71 隊伍配置自動存檔與狀態驗證稽核

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
稽核分支：`audit/w0-custom-state-flow-2026-12-18`  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
本輪僅唯讀靜態稽核，未修改產品程式。

## 本輪結論

### 已確認：隊伍達成率滑桿的變更不會立即觸發存檔

`renderTeamView()` 內的隊伍達成率滑桿使用 `input` 事件更新 `state.teamSlots[i].pct`，並呼叫 `updateTeamSummary()` 更新摘要；該事件處理器沒有呼叫 `savePrefs()`、`saveStorage()` 或 `syncDesktopDiskSave()`。

`renderTeamView()` 本身在進入時會呼叫 `savePrefs()`，因此其他會重新渲染隊伍頁面的操作可能順便保存最新滑桿值。但使用者只拖動滑桿、尚未觸發其他存檔事件便關閉頁面／桌面程式時，最後的 pct 變更不保證寫入 localStorage、綁定 JSON 或桌面原生存檔。

這是由事件處理器缺少存檔呼叫可靜態確認的自動存檔缺口。是否每次關閉都會遺失，仍需瀏覽器與 Windows 桌面實機測試確認。

### 相鄰風險：teamSlots 讀入時只檢查角色 ID 與陣列長度

localStorage prefs 與 native payload hydration 都只檢查：
- teamSlots 是陣列；
- 長度恰為 3；
- 每個 slot 存在且 `AGENTS[s.id]` 有效。

未逐欄驗證 `pct/m/w` 的型別、有限數值與合法範圍。一般 UI 控制項可限制正常操作範圍，但舊版、手動編輯或損壞 JSON 若包含字串、NaN 無法表示值、Infinity（JSON 解析後通常成 null）、負數或超界值，會直接進入 state。後續隊伍總評的乘法／加總可能產生異常結果或錯誤顯示。

目前列為輸入驗證與舊存檔相容性風險，尚未以完整惡意／損壞 JSON 測試確認實際 UI 影響，不升格為已確認 Bug。

## 靜態證據

- `buildFullDesktopPayload()` 將 `state.teamSlots` 寫入 prefs。
- `savePrefs()` 會寫入 localStorage prefs，並呼叫 `syncDesktopDiskSave()`。
- `renderTeamView()` 起始呼叫 `savePrefs()`。
- 隊伍滑桿 `.team-range` 的 `input` handler 僅更新 state、呼叫 `updateTeamSummary()` 並更新旁邊文字；未呼叫任何存檔函式。
- 同一隊伍頁面的角色、影畫、音擎與換位事件會呼叫 `renderTeamView()`，因此會間接保存；滑桿輸入事件則不會重新渲染。
- 啟動時 localStorage 與 native hydration 對 teamSlots 均採相同的三格／角色 ID 檢查，沒有欄位正規化。

## 建議修正方向（未執行）

1. 滑桿 `input` 事件保留即時畫面更新；另於 `change` 事件呼叫一次 `savePrefs()`，避免拖動期間大量寫入；或採節流／防抖存檔。
2. 建立共用 `sanitizeTeamSlots()`，明確驗證三格、角色 ID、pct 0–105、m 0–6、w 0–5，拒絕或安全回退非法欄位，且保留合法 W0。
3. 對 localStorage、一般 JSON 匯入（若未來納入 prefs）、綁定 JSON、native payload 使用同一正規化函式，避免入口間規則不一致。
4. 驗收時分別測試拖動後立即關閉、拖動後切換頁面、重新整理、綁定 JSON 重開、Windows 原生存檔重開；並測試 pct=0/105、m=0/6、w=0/5 及非法型別／超界值。

## 驗證狀態

- **已完成：** Repository 狀態核對；靜態檢查 teamSlots 寫出、讀入與隊伍 UI 事件處理器。
- **已確認：** 滑桿 input handler 本身沒有立即存檔呼叫。
- **待驗證：** 關閉頁面／程式後實際資料是否遺失；舊檔／損壞資料對 UI 的實際影響。
- **未執行：** 產品 HTML 修改、瀏覽器實機測試、Windows 桌面測試、離線 HTML/BAT/EXE 建置、Google Sites 編輯或發布。

## Repository 保護

- 僅新增本稽核文件至 audit branch。
- 未修改 `shared/app/ZZZ54Score_v70_Source.html`。
- v70 FIX8 唯讀。
- 未 merge、rebase、force push 或發布網站。
