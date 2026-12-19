# v71 分享快照 teamSlots 還原契約與一般存檔入口差異（F-234）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：唯讀靜態控制流程與 JavaScript 數值語意檢查；僅新增 audit 文件，不修改產品程式。

## 一、Repository 與檢查基準

- audit branch：`audit/w0-custom-state-flow-2026-12-18`
- 本輪主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- F-233 文件 Blob SHA（本輪核對）：`5166201945d23e8bf149f1629c90d6091ab60a9f`
- 本輪比較：main...audit 為 70 個差異檔案，均為 docs；產品程式無差異。
- 本文件是分享快照還原路徑的獨立入口差異，與 F-233 的 prefs/native/linked JSON 原值直通問題相鄰，但不把同一個根因重複計數。

## 二、F-234-A｜分享快照 decoder 有獨立的寬鬆轉型與夾限規則

程式位置：主程式約第 5829–5854 行，`decodeSharePayload()`。

分享連結建立時，`encodeSharePayload()` 將 Box 縮減為 `{v:14, view:'box', box:compactBox, team:state.teamSlots}`。其中 teamSlots 原樣序列化。

解碼時：
1. 必須是三格陣列，且每格的 `s.id` 必須對應 `AGENTS[s.id]`，才接受整組 team。
2. 接受後，逐欄使用 `Number(...)` 轉型，再以 `Number.isFinite` 檢查，最後夾限：
   - pct：0–105，不四捨五入（顯示值可能保留小數）。
   - m：0–6，四捨五入成整數。
   - w：0–5，四捨五入成整數。
   - 無法轉成有限數字時，分別回退 pct=85、m=0、w=1。
3. 這不是嚴格 schema 驗證：數字字串、空字串、null、布林值等可能經 `Number()` 轉成數字而被接受；超界值不是拒絕，而是被夾限；m/w 小數會被四捨五入。
4. 不額外檢查三格 agent 是否重複。是否允許重複角色屬既有產品規則，本稽核不擅自改變。

### 數值語意案例（依 JavaScript Number/coercion 與程式夾限規則推導）

| 輸入欄位 | 解碼後結果 | 意義 |
|---|---:|---|
| pct = null | 0 | null 被 Number() 轉為 0，不會走 fallback 85 |
| pct = "" | 0 | 空字串被轉為 0 |
| pct = true | 1 | 布林值被轉為 1 |
| pct = "120" | 105 | 數字字串接受並夾限 |
| pct = "bad" | 85 | 非有限數值回退 |
| m = 2.6 | 3 | 小數四捨五入 |
| w = -1 | 0 | 負值夾限 |
| m = "Infinity" | 0 | 非有限值回退 |

以上是對程式轉型規則的語意推導，不是瀏覽器故障注入或玩家實際資料觀測。

## 三、F-234-B｜分享快照與其他 teamSlots 還原入口的契約不一致

已對照的入口：

| 入口 | teamSlots 條件／處理 | 結果 |
|---|---|---|
| localStorage prefs 啟動還原 | 陣列長度=3、每格存在且 agent ID 有效；之後直接指定原物件 | pct/m/w 未正規化（F-233） |
| native hydrate | 同上；直接指定原物件 | pct/m/w 未正規化（F-233） |
| linked JSON bind | 同上；直接指定原物件 | pct/m/w 未正規化（F-233） |
| 一般 Box JSON 匯入 | 只匯入 Box，另可匯入 notes/portraits；不讀取 parsed.prefs.teamSlots | teamSlots 不受此入口更新 |
| linked JSON 檔案 bind | 三格與 agent ID 檢查後直接指定原物件 | pct/m/w 未正規化（F-233） |
| 分享快照 decoder | 三格與 agent ID 檢查後，Number coercion、有限值檢查、夾限及部分 fallback | 有數值轉換，但非嚴格型別驗證 |
| Box-only JSON 匯入 | 匯入/匯出對象是 userBox；不還原 prefs.teamSlots | 不應視為完整存檔匯入 |

因此不能把「分享快照已有數值處理」等同於「全產品共用且一致的 teamSlots schema」。相同來源資料經不同入口，可能得到不同結果：例如 pct=`"120"` 在分享快照會變成 105，在 prefs/native/linked bind 則保留字串 "120"；pct=null 在分享快照會變成 0，其他入口保留 null。後者可延續 F-233 所述的計分污染風險。

一般 Box JSON 匯入的程式位置約第 7125–7165 行：它會取 parsed.box 或根節點作為 Box，清理後寫入 userBox；可選擇讀取 notes/portraits，但完全不讀取 parsed.prefs.teamSlots。即使使用者把完整桌面 payload 貼入這個 Box 匯入器，它也不是完整還原器，且不會更新隊伍欄位。linked JSON 檔案 bind 約第 7290–7355 行，才會檢查並直接指派 parsed.prefs.teamSlots。Box-only JSON 匯出約第 7095 行。分享快照進入 app 後，在約第 8036 行將 decoder 回傳的 teamSlots 指派到 state。

## 四、F-234-C｜分享快照並非完整玩家存檔

本輪再次核對分享連結產生器與完整桌面 payload：

- 分享快照：`v/view/box/team`，Box 只保留已擁有角色的 m/w/pct 三欄，另帶 teamSlots。
- 完整桌面 payload：`version/savedAt/lang/box/notes/portraits/prefs`，prefs 含 view/agent/variantIdx/raterM/raterW/raterStage/teamSlots/desktopLocMode/uiFontScale/miniFontScale。
- Box-only JSON：只序列化 `userBox`，不包含 teamSlots、notes、portraits 或 prefs。
- 完整桌面 payload 的欄位中未見手動面板 `state.values` 或 W0 custom state 欄位；這與 F-225 已記錄的完整桌面 payload 範圍限制一致，本節只作格式對照，不另計新 Bug。

分享快照頁面有「套用到我的存檔」操作；其行為是將目前快照狀態套入 Box/畫面並呼叫保存流程，不代表它包含完整桌面存檔的所有資料。分享連結與 Box JSON 均不得當作完整玩家資料備份。

## 五、影響與風險判定

- 已確認：不同匯入/還原入口的 teamSlots 數值規則不一致。
- 已確認：分享 decoder 會寬鬆轉型及夾限；其他 prefs/native/linked bind 路徑則直接接受通過身分檢查的原始欄位。
- 可推導風險：同一份帶有非標準 teamSlots 數值的 payload，經不同入口還原會得到不同計算結果；未經正規化的路徑仍可能觸發 F-233 的 NaN／型別污染。
- 未證實：任何玩家實際存檔已包含這些異常值；分享連結的實際故障頻率；瀏覽器或 Windows/pywebview 的實機表現。

## 六、修正方向（僅建議，未授權實作）

1. 定義單一 teamSlots schema sanitizer，讓 localStorage、native、linked JSON、一般 JSON、share decoder 共用同一規則。
2. 明確決定是拒絕整組不合法資料、隔離該欄位，或以明確且可提示的預設值修復；不可由各入口自行猜測。
3. 對數值欄位採明確型別與有限範圍驗證，避免 `Number(null)`、`Number("")`、`Number(true)` 這類隱式轉型被當成合法玩家輸入。
4. UI 產生的正常數值、歷史存檔相容性及舊版分享連結需分別建立測試樣本。
5. 分享快照與 Box-only JSON 的介面文案應持續清楚標示資料範圍，不應宣稱完整備份。

## 七、驗收矩陣（未執行產品修改）

- [ ] 同一組合法 teamSlots 經五種入口後，欄位值一致。
- [ ] pct 為 null、空字串、布林值、數字字串、NaN/Infinity、負值、超過 105、小數時，所有入口結果一致且符合正式 schema。
- [ ] m/w 為字串、null、布林值、小數、負值、超上限時，所有入口結果一致。
- [ ] slot 缺欄、非物件、agent ID 無效、陣列不足/超過三格時，均按同一政策處理。
- [ ] 重複 agent 的處理遵循既有產品決策，不由本修正擅自限制。
- [ ] 分享快照、Box-only JSON 匯入/匯出、linked JSON bind、完整桌面存檔的資料範圍與 UI 文案一致；Box-only importer 不得被描述為會還原完整 prefs。
- [ ] 修復後執行實際瀏覽器匯入、分享連結載入/套用、Windows pywebview native hydrate 與 linked JSON 讀寫測試。

## 八、測試界線

- 靜態程式確認：已完成，依主程式實際程式碼與行為路徑比對。
- 數值語意測試：已完成，依 JavaScript Number/coercion、Math.round、Math.min/Math.max 的語意推導。
- 瀏覽器 UI 故障注入：未執行。
- Windows/pywebview 實機測試：未執行。
- 玩家真實存檔抽樣：未執行。
- 產品 HTML、Builder、BAT、EXE、Google Sites：均未修改、未發布。
