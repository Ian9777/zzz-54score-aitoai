# v71 手動面板覆蓋：selectAgent 呼叫點完整盤點

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
稽核分支：`audit/w0-custom-state-flow-2026-12-18`  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：唯讀靜態追查；不修改產品程式，不代表已完成互動實測。

## 1. 本輪範圍

以目前 audit branch 的主程式全文搜尋 `selectAgent(`，共找到 **16 個文字命中**：1 個函式定義、15 個呼叫點。逐一查看呼叫上下文，區分玩家直接操作、程式導覽／初始化及語言重繪，避免把所有呼叫都當成玩家手動切換，也避免漏掉非主面板入口。

主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。

## 2. 呼叫點分類

| 呼叫位置／動作 | presetMode | 分類 | 對手動輸入的影響 |
|---|---|---|---|
| 角色清單按鈕 | max | 玩家直接操作 | 換角色時以新角色欄位 maxVal 覆蓋 |
| W0 tier 選擇 | max | 玩家直接操作 | 同角色重新套用目前變體欄位 maxVal |
| W0 custom preset 選擇 | max | 玩家直接操作 | 同角色重新套用 maxVal |
| W0 custom apply | max | 玩家直接操作 | 套用自訂差值後仍重設面板 maxVal |
| Raising／跳轉卡片 | max | 玩家導覽操作 | 切換至指定角色後套用 maxVal |
| tier jump | max | 玩家導覽操作 | 切換至指定角色後套用 maxVal |
| 音擎精煉 W 選擇 | max | 玩家直接操作 | 同角色同 variant 仍重設 maxVal |
| 影畫 M 選擇 | max | 玩家直接操作 | 可能切換推薦 variant，並重設 maxVal |
| variant 下拉選擇 | max | 玩家直接操作 | 切換 variant 並重設 maxVal |
| mini 面板角色選擇 | max | 玩家直接操作 | 切換角色並重設 maxVal |
| mini 面板上一位／下一位 | max | 玩家直接操作 | 切換角色並重設 maxVal |
| 語言切換內部重繪 | keep | 程式重繪 | 保留同 key 欄位值；不主動套 max |
| 分享快照載入 | max | 資料載入流程 | 先套初始角色 max，再切換分享檢視；需與分享快照 Box 還原流程分開驗證 |
| 一般啟動初始選角 | max | 啟動初始化 | 初始面板建立為 max／lazy，不是玩家在工作階段輸入被覆蓋 |
| native payload hydrate | max | 存檔載入流程 | 還原 prefs 後以 max 初始化面板；payload 本身目前不含 state.values |

註：表格依呼叫點上下文分類；實際 UI 操作仍需瀏覽器／Windows 實機驗證。某些呼叫發生在同一段啟動分支，故呼叫點數量不等於獨立功能數。

## 3. 更精確的根因描述

`selectAgent(key, variantIdx, presetMode='max')` 在設定角色與 variant 後，會逐一走訪新 variant 的 fields：

- `keep`：若同 key 的 `state.values[f.key]` 已存在則保留；新欄位才套 maxVal。
- `clear`：欄位設 0。
- 其他模式（目前主要是 `max`）：欄位設 maxVal。
- lazy 模式下，只有既非 `clear` 亦非 `keep` 才重新套用 lazy 值。

因此問題不是單純「切換角色會重置」：**即使同角色、同 variant，只改 W 精煉或 W0 custom preset，也會再次把手動輸入設成 maxVal。** 這是比角色切換更容易忽略的資料覆蓋入口。

## 4. 目前能確定與不能確定的事

### 靜態可確定
1. 玩家輸入 handler 將欄位數字寫入 `state.values`，並更新分數。
2. 主要直接操作入口使用 `max`，會覆蓋目前 variant fields 對應的值。
3. `renderInputs()` 以 `state.values[f.key]` 顯示目前輸入值。
4. 完整桌面 payload 的 prefs 不包含 `state.values`；重新啟動時會初始化欄位，不會還原上次手動面板。
5. W 精煉與 W0 custom preset 即使不改角色，也會觸發覆蓋。

### 尚不能定案
1. 是否所有欄位都應在 M/W/variant 變更時保留：不同 variant 可能有不同欄位、不同語意或不同上限。
2. 是否跨角色保留手動值：不能把同名 key 的值直接帶到不同角色，否則會產生角色間污染。
3. 是否跨工作階段保存：目前不保存是現有格式行為；是否改變屬產品決策。
4. 是否採用 `keep` 作為所有同角色切換策略：`keep` 只按欄位 key 保留，沒有驗證新舊欄位單位、語意與範圍是否相容，不能直接全域替換 max。

## 5. 修正設計的安全邊界（供後續規格，不是核准）

建議將手動面板狀態拆成三種操作政策，而不是將所有呼叫一律改成 keep：

- **同角色、同欄位語意的 M/W/variant 切換：** 優先保留相容欄位；新增欄位使用新 variant 合理預設；不再存在的欄位暫存但不參與計分。
- **跨角色切換：** 不帶入前一角色數值；可選擇依角色＋variant 暫存，或在離開前提示將重置。
- **W0 benchmark/custom 切換：** 若只改 benchmark／有效基準而不改欄位定義，保留玩家實際輸入；重新計算分數與提示。

若未來保存跨工作階段手動面板，key 至少要包含 agentId 與 variantId，並另訂匯入／匯出／linked/native schema；不可只把單一 state.values 塞進 prefs。

## 6. 建議的最小驗收矩陣

使用虛構數值，不用玩家真實資料：

1. 手動輸入後只改 W 精煉：確認值是否被覆蓋。
2. 手動輸入後只改 M：確認相同欄位是否被覆蓋，新增欄位如何初始化。
3. 手動輸入後切同角色 variant：確認同 key 不同語意／上限的欄位不會錯誤沿用。
4. 手動輸入後切另一角色：確認前一角色值不會串入。
5. 手動輸入後改 W0 tier／preset／custom apply：確認面板值是否重設。
6. 手動輸入後從 raising／tier jump／mini panel 跳角色：確認所有導覽入口行為一致。
7. 切換語言：確認 keep 重繪不改變輸入值。
8. 切換後立即查看分數、notes、benchmark：確認三者使用同一份有效面板狀態。

每例需記錄切換前後 `state.agent`、`variantIdx`、`state.values`、欄位定義、畫面值與 score；目前尚未執行互動測試。

## 7. 驗證狀態與限制

- **已完成：** 對目前主程式全文搜尋 16 個命中，檢視 15 個呼叫點並分類；補足 W0、raising/tier jump、mini panel 等入口。
- **靜態確認：** 所有主要玩家直接操作呼叫點使用 max；語言重繪使用 keep；啟動與載入流程另列，不混作玩家操作事故。
- **尚未執行：** 未建立瀏覽器自動化測試，未在 Windows／pywebview 實機操作。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8、Google Sites 均未修改；未發布網站。
- **未定案：** 欄位相容映射、跨角色暫存、跨工作階段保存均需產品負責人決策。

## 8. Repository 基線（提交前）

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit HEAD：`1cdba2fdc597ba2585a9033747656a3271b0533e`
- audit 相對 main：ahead 111、behind 2。
- v71 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- 本文件僅新增稽核文件；不修改產品檔，不合併、不 rebase、不 force push。
