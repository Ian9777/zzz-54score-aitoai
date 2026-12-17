# F-177｜耀嘉音 M2 攻擊滿拐門檻未同步進入評分計算（2026-12-18）

## 核對基準與保護界線
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- main HEAD：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 稽核分支核對前 HEAD：`89045493b9a7612fe9b6087e09bd4bbbbf2de996`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 本輪只讀靜態檢查；未修改產品 HTML、Builder、BAT、EXE；未操作 Google Sites、未發布；未接觸玩家資料。

## 一、問題摘要
耀嘉音的影畫說明宣稱：
- M1：全隊降低全抗 18%。
- M2：攻擊滿拐門檻由 3,429 降至約 2,960。

但目前 `MINDSCAPE_STAT_SHIFTS.astra` 設定為：
- `minM: 1`
- `changes: {}`
- 訊息同時寫入 M1 與 M2 效果，並提及 M2 約 2,960 攻擊滿拐。

耀嘉音原始評分函式仍固定以 3,429 攻擊作滿拐判斷，未讀取影畫等級，也沒有 M2 專屬門檻分支。

## 二、程式路徑證據
1. `AGENTS.astra` 由 `makeSupportDefenseAgent` 建立單一 `m0` variant。
2. 原始 `score(v)` 使用：
   - `atkBase = Math.min(1.0, v.atk / 3429)`
   - `atkOver = v.atk > 3429 ? ...`
   - notes 以 `v.atk < 3429` 判斷是否達滿拐。
3. `MINDSCAPE_STAT_SHIFTS.astra` 為 `minM: 1, changes: {}`，沒有任何 `atk` 差值或其他門檻參數。
4. `getEffectiveVariant()` 只有把 `mShift.changes` 逐項加進 `totalCh`，再依 `totalCh` 改寫 fields.maxVal；此案例 changes 為空，因此不會將攻擊欄位的 3,650 上限或 score 內的 3,429 滿拐條件改成約 2,960。
5. `getEffectiveVariant()` 最後仍呼叫原始 `baseV.score(mappedVals)`；沒有另外傳入 M2 攻擊門檻。

## 三、可確認的矛盾
- 影畫訊息宣稱 M2 約 2,960 攻擊即可滿拐。
- 目前程式的 M2 評分實際仍以 3,429 為滿拐。
- 兩者相差約 469 攻擊；此差距是訊息數值與程式門檻的差，不代表已驗證遊戲內正確門檻一定是 2,960。
- 因 `minM: 1`，M1 起就會符合顯示該影畫訊息的條件；但訊息包含 M2 才有的門檻變更敘述。這會讓 M1 狀態也可能看到 M2 的 2,960 說明。
- M1/M2 仍共用單一 M0 評分 variant；目前沒有可供 M2 獨立計算的攻擊門檻分支。

## 四、分類
### 已確認的程式靜態矛盾
- M2 約 2,960 的門檻只出現在影畫說明文字，沒有實際進入 fields.maxVal 或 score 函式。
- score 函式仍以 3,429 判斷滿拐。
- M1 起就可能顯示含有 M2 門檻變更的合併訊息。

### 尚待外部／實機驗證
- 遊戲內耀嘉音 M2 是否真的把 +1,200 攻擊隊友增益的封頂門檻降至約 2,960。
- 約 2,960 是精確值還是估算值，及是否受技能等級、音擎、影畫以外條件影響。
- 未執行瀏覽器影畫切換或遊戲內增益實測。

## 五、建議修正方向（本輪不執行）
- 將 M1 與 M2 分開表達，不讓 M1 顯示 M2 專屬門檻。
- 若外部驗證確認 M2 門檻為約 2,960，應在 M2 狀態下同步調整攻擊滿拐計算、notes、bars 與有效面板基準，而不只改訊息文字。
- 若 2,960 尚未驗證，應先標示待核，不可把它當成已確認公式值。

## 六、驗收與狀態
- 新增已確認程式靜態矛盾：1 項。
- 新增已驗證遊戲機制 Bug：0；遊戲內門檻尚未驗證。
- 產品主程式 Diff：無。
- Google Sites：未修改、未發布。
- 下一步：盤點其他 `MINDSCAPE_STAT_SHIFTS` 中提及攻擊／生命／掌控／回能封頂門檻改變，但 `changes` 為空的角色，避免只改提示文字而漏掉評分門檻。
