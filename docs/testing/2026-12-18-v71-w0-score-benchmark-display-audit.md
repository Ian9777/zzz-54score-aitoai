# F-172｜W0 差值已改變目標面板，但基準文字與角色提示仍沿用 0+1 專武（2026-12-18）

## 分類與優先級

- 分類：評分呈現／武器狀態相依提示未更新
- 優先級：高（可能讓使用者誤判 W0 實際達標狀態）
- 狀態：最新 main 靜態程式路徑確認；未做瀏覽器實機驗收
- main HEAD：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 產品主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 未修改產品 HTML、Builder、BAT、EXE、Google Sites 或玩家資料。

## 可確認的程式事實

1. `getEffectiveVariant()` 依 W0 的 `W0_RANK_SHIFTS` 或 `raterW0Custom.deltas` 計算 `totalCh`，建立新的 `fields.maxVal`，並以 `ratioMap` 將輸入值轉換到原始基準分數函式。
2. 該函式最後回傳 `{ ...baseV, fields: newFields, shiftMsg, score: ... }`。它沒有重建或更新 `benchmarkText`，也沒有依 W0 更新角色 `reason`。
3. 評分頁約 379935 字元位置直接執行 `benchmark-line`.textContent = v.benchmarkText；因此 W0 時仍顯示原始 variant 的 0+1 基準文字。
4. `score` 函式的 `notes` 也使用原始角色公式中的固定武器條件文字。W0 變更只透過 `ratioMap` 調整數值輸入，不會改寫這些敘述。
5. 因此分數數值可能已按 W0 delta 重新映射，但基準說明、進戰條件及達標提示仍沿用 0+1 專武敘述。數值與文字可能互相矛盾。

## 可重現靜態案例：浮波柚葉 × W0 啜泣搖籃

### 0+1 基準

最新 main 的柚葉 variant：
- `benchmarkText`：局外掌控 171（進戰 201）、局外攻 3,329、精通 396、回能 2.16。
- `AGENT_FIELD_REASONS.yuzuha.am` 與 `makeSupportDefenseAgent` 的角色說明明確指出：局外 171 需依靠 0+1 專武 +30 才達進戰 201，吃滿 200 天賦。
- score notes 在局外掌控達 171 時，也會輸出「進戰配專武 +30 達 201，吃滿 200 天賦」。

### W0 基準

- `W0_RANK_SHIFTS.yuzuha.sRank` 對 W0 S 級啜泣搖籃記錄 `er: -0.72`，說明局外回能降為 1.44。
- W0 啜泣搖籃沒有柚葉專武提供的 +30 異常掌控被動。
- `getEffectiveVariant()` 只將回能欄位上限改為 1.44，並將輸入值映射回 0+1 分數函式；它不更新 `benchmarkText`、`reason` 或 `score.notes`。
- 所以使用者選 W0 啜泣搖籃時，基準行與滿掌控提示仍可能宣稱「進戰 +30 達 201／吃滿 200 天賦」，但這個 +30 來自已經換掉的 0+1 專武。

### 影響

- 這不證明 W0 分數百分比本身一定算錯；目前 `ratioMap` 將 W0 可達欄位上限映射回 0+1 基準的做法，可能是刻意維持相對評分尺度。
- 但 UI 對 W0 的武器效果、進戰門檻與滿拐狀態仍顯示專武敘述，構成明確的狀態文字錯誤。
- 玩家可能以為 W0 柚葉仍能達到 200 異常掌控天賦，進而誤判配裝效果。

## 公式核心初步檢查

- 已確認 W0 差值進入 `getEffectiveVariant()`，轉成 `newFields.maxVal` 與 `ratioMap`，並在 `updateScore()` 呼叫 `getVariant().score(state.values)` 時進入角色 score 函式。
- 對單純以基準值比例計算的公式，將輸入值按 `baseMax / adjustedMax` 映射，可維持「相對調整後目標」的比例；目前不能僅憑這段程式就宣稱所有 W0 百分比計算錯誤。
- 但固定門檻、專武被動、進戰轉化等文字／條件並沒有跟著 W0 狀態變更。這部分已由柚葉案例直接證明。
- 尚未逐一審完 40 個角色 score 函式的所有絕對門檻、條件分支及 bars 對應；不能宣稱公式核心全面通過。

## 修正方向（尚未執行）

1. 將 W0 的基準文字與 score notes 改為由「角色 × variant × 音擎」狀態產生，不能沿用 0+1 專武敘述。
2. 把局內武器被動、進戰門檻與局外面板欄位分開建模；W0 不得繼承已不存在的專武被動。
3. W0 選取後，基準行應顯示調整後目標數值，並明確說明哪些專武效果已失去、哪些門檻仍可達。
4. 加入柚葉 × 啜泣搖籃、柚葉 × 專武、維琳娜 × 嵌合編譯器、琉音 × 索魂影瞳等回歸案例。
5. 先完成其餘角色公式門檻盤點，再決定是否需要調整 `ratioMap`；不得因文字錯誤而貿然改動已可能正確的比例換算。

## 驗收狀態

- 靜態路徑核對：完成。
- W0 差值進入 score 呼叫路徑：確認。
- W0 基準文字仍沿用原 variant：確認。
- 瀏覽器實機驗收：未執行。
- 各角色 score 函式完整數值回歸：未完成。
- 產品 HTML Diff：無。
- Google Sites：未修改、未發布。
