# v71 角色／變體切換與手動面板狀態覆蓋稽核

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
稽核分支：`audit/w0-custom-state-flow-2026-12-18`  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
本輪僅唯讀靜態稽核；未修改產品程式。

## 本輪結論

### 已確認：切換角色、影畫、音擎或配置會無提示覆蓋手動面板輸入

`selectAgent(key, variantIdx, presetMode = 'max')` 在完成角色／配置狀態更新後，會依目前變體的 fields 重設 `state.values`：

- `presetMode === 'clear'`：欄位歸零；
- `presetMode === 'max'`：欄位設為各自的 `maxVal`；
- `presetMode === 'keep'`：保留已有欄位值。

但目前所有已檢查的主要使用者切換入口都明確傳入 `'max'`：
1. 角色清單按鈕：`selectAgent(key, getRecommendedVariantIdx(...), 'max')`。
2. 音擎精煉 W 選擇：`selectAgent(state.agent, state.variantIdx, 'max')`。
3. 影畫 M 選擇：`selectAgent(state.agent, nextVar, 'max')`。
4. 手動變體選擇：`selectAgent(state.agent, ..., 'max')`。
5. W0 下位音擎方案／自訂差值選擇與套用：均再次呼叫 `selectAgent(..., 'max')`。

因此玩家手動輸入面板數值後，只要切換上述任一項，原輸入就會被新配置的極限 maxVal 覆蓋；畫面立即重繪，不會詢問是否保留、清空或先保存。這是程式流程可靜態確認的「未提示覆蓋手動輸入」問題。

### 持久化界線：手動面板值本來就不屬於目前偏好存檔

`buildFullDesktopPayload().prefs` 與 `savePrefs()` 保存角色、variantIdx、raterM、raterW、評分階段及 teamSlots 等偏好，但不保存 `state.values`。啟動流程也會將 `state.values` 清空，再把初始變體各欄位填為 `maxVal`（lazy 模式則套用 lazy 推算）。

所以：
- 關閉／重新開啟後手動面板值不會還原，是目前存檔格式與啟動邏輯的既定行為；不能僅憑此點判定為意外存檔故障。
- 但在同一工作階段內，使用者切換 M/W／角色／變體時，手動輸入被靜默重置，屬於另一個可明確重現的操作狀態覆蓋問題。
- F-219 已記錄手動面板值未納入完整 payload；本文件不重複計算該持久化範圍議題。

## 靜態證據

1. `selectAgent()` 先設定 `state.agent` 與 `state.variantIdx`，呼叫 `savePrefs()`，後續才依 `presetMode` 對 `state.values` 逐欄覆寫。
2. `selectAgent()` 預設參數即為 `'max'`；角色清單、M/W 選擇與變體選擇呼叫端也明確傳入 `'max'`。
3. `renderInputs()` 讀取 `state.values[f.key]` 作為輸入框值；切換完成後重新 render，因此被覆蓋的值會反映在畫面。
4. 手動輸入欄位的 `input` handler 只更新 `state.values` 並呼叫 `updateScore()`；沒有把每個欄位值寫入獨立的持久化記錄。
5. 啟動流程明確執行 `state.values = {}`，再將初始 variant fields 設成 `field.maxVal`。

## 影響範圍與判定

- **已確認行為：** 手動面板輸入會被 M/W／角色／變體切換覆蓋，沒有確認提示。
- **使用者風險：** 玩家可能為測試實際面板輸入數值，切換音擎或影畫後才發現數值已消失；若沒有另存 Box，無法由目前偏好存檔還原這組手動輸入。
- **不判定為 Bug 的部分：** 關閉後不保存手動面板值，現有程式看起來是刻意只保存配置偏好、重新開啟回到 max/lazy 初始狀態；是否要改為保存每角色每變體的面板輸入，屬產品決策，不能在稽核中擅自定案。
- **與 F-170/F-218～F-220 的關係：** W0 custom 跨角色隔離與持久化、W0 合法零值、teamSlots 自動存檔及正規化仍依既有文件追蹤。本輪確認切換 W0 custom 設定也會觸發面板 max 重置，但不另計 W0 根因。

## 建議修正方向（未執行）

1. 切換 M/W／變體時，優先評估採用 `presetMode='keep'`，並依新變體 fields 做欄位映射；只有新變體不存在的欄位才忽略，新增欄位才套用合理預設。
2. 切換角色時不應把前一角色的欄位值套給新角色；可採角色＋變體分開暫存，或在覆蓋前明確提示「目前手動面板將重設」。
3. W0 下位方案切換只改變有效 benchmark／目標計算時，應評估是否保留玩家輸入值，而不是每次重設成 max。
4. 若產品決策要跨工作階段保存面板值，應另訂 schema（至少以 agentId＋variantId 為鍵），再同步處理 JSON 匯入匯出、localStorage、綁定 JSON、native payload；不可只把單一 `state.values` 塞進 prefs，否則角色間會互相污染。
5. 驗收需涵蓋：手動輸入後切換 M、W、同角色 variant、其他角色、W0 tier/custom；確認是否保留／提示符合正式決策，且不同角色欄位不互相串值。

## 驗證狀態

- **已完成：** Repository 分支與主程式 SHA 核對；靜態追查 selectAgent、主要呼叫端、state.values 寫入／讀取、savePrefs 與啟動初始化。
- **靜態可確認：** 上述主要切換入口傳入 max，selectAgent 會覆蓋當前 variant 欄位值；state.values 未納入 prefs。
- **尚未驗證：** 瀏覽器與 Windows 桌面實機操作；尚未執行自動化互動測試。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
