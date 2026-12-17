# F-170｜W0 自訂音擎狀態跨角色共用，切換角色後沿用舊差值（2026-12-18）

## 分類與優先級

- 分類：狀態污染／錯誤評分風險
- 優先級：高
- 狀態：最新 main 靜態程式路徑確認；尚未瀏覽器實機驗收
- 核對 main HEAD：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 產品主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- v70 FIX8 唯讀；本輪沒有修改產品程式、Builder、BAT、EXE 或 Google Sites。

## 可確認的程式事實

1. 全域 `state` 只有一份 `raterW0Tier` 與 `raterW0Custom`，自訂物件沒有保存所屬角色 ID、variant ID 或音擎相容性識別。
2. `getEffectiveVariant(agentId, variantIdx, ...)` 在 W0 custom 模式下直接讀取 `state.raterW0Custom.deltas`，再依目前角色 `baseV.fields` 的 key 套用。
3. `selectAgent(key, variantIdx, ...)` 只更新 `state.agent` 與 `state.variantIdx`，未清除自訂音擎狀態，也未將自訂差值按角色重新載入。
4. `render` 自訂面板以目前角色欄位顯示輸入框，但來源仍是同一份全域 `state.raterW0Custom.deltas`；已選預設也依同一個 `preset` 顯示 selected。
5. `getEffectiveVariant` 只更新目前角色存在的相同 key；不存在的 key 靜默忽略。不同角色若有相同 key（例如 atk、cr、cd、er），舊差值仍會套用到新角色的同名欄位。
6. `buildFullDesktopPayload()` 的 prefs 包含 agent、variant、M/W 等欄位，但不包含 `raterW0Tier` 或 `raterW0Custom`；因此桌面完整保存檔不會保存目前 W0 自訂狀態。

## 影響

這不是單純 UI 顯示殘留。自訂差值會改動 `fields.maxVal`，再透過 `ratioMap` 進入分數計算。

當使用者先在角色 A 選擇一把音擎／手動輸入差值，再切換到角色 B：
- 角色 B 可能仍顯示角色 A 選取的預設名稱。
- 與角色 B 欄位 key 重疊的差值會直接套入角色 B 的面板上限。
- 不重疊的 key 會被靜默忽略，沒有明確警告。
- 因角色 A、B 的專武基準不同，相同差值不一定適用於角色 B，可能污染角色 B 的分數。

因此同一個玩家工作階段中，W0 自訂音擎結果會受到上一個角色操作影響，無法保證角色間獨立。

## 最小受控驗證方案（尚未執行）

使用虛構測試資料，不匯入或讀取玩家資料：
1. 開啟 W0，切至 custom。
2. 在角色 A 選一個預設，確認面板差值與分數。
3. 不重置 custom，切換至同職業角色 B，再切換至不同職業角色 C。
4. 檢查 preset 是否仍顯示已選、重疊 key 是否沿用、非重疊 key 是否消失，以及分數是否被改動。
5. 重新載入頁面，確認 W0 custom 是否重置；匯出桌面完整保存檔，確認 payload 是否含 custom 設定。

驗收時需記錄角色 A/B/C、variant、預設 ID、套用前後 fields、ratioMap、分數及保存檔內容。實測前不宣稱已發生玩家資料損壞。

## 修正方向（尚未執行）

- 將自訂狀態改為 `agentId + variantId + engineId` 的獨立紀錄，不可跨角色共用。
- 切換角色／variant 時重新驗證相容性；不相容時清空套用狀態並提示，不得靜默忽略。
- 預設 delta 必須來自角色 × 音擎資料，不得以角色職業作唯一索引。
- 若產品需求是保存 W0 自訂選擇，將 tier/custom 納入桌面保存 payload 與還原流程；若不保存，UI 應清楚提示重新載入後會重置。
- 增加角色切換、variant 切換、重新載入、匯出／匯入回歸測試。

## 驗收狀態

- 靜態程式路徑：完成。
- 實際瀏覽器操作：未執行。
- 分數污染實測：未執行。
- 桌面保存／還原實測：未執行。
- 產品 HTML Diff：無。
- Google Sites：未修改、未發布。
