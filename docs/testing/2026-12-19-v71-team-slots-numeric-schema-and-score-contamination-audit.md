# v71 teamSlots 匯入／hydrate 缺少數值 schema 驗證，可能污染隊伍評分（F-233）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：唯讀靜態控制流程與數值語意測試；只新增 audit 文件，不修改產品程式。

## 一、Repository 基準

- audit branch：`audit/w0-custom-state-flow-2026-12-18`
- 本輪檢查主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- 前置整合：F-227 已指出 teamSlots 只檢查陣列長度與 agent ID，未逐欄位正規化；本文件補上其可達的計分後果。

## 二、F-233-A｜三條持久化讀取路徑只驗證 slot 身分，未驗證 pct／m／w 數值

### 靜態證據

下列路徑都接受長度為 3、每個 slot 存在且 `AGENTS[s.id]` 有效的陣列，之後直接把原物件指定給 `state.teamSlots`：

1. localStorage prefs 啟動還原：`savedPrefs.teamSlots`。
2. 綁定 JSON 還原：`parsed.prefs.teamSlots`。
3. pywebview native hydrate：`data.prefs.teamSlots`。

三處均未在賦值前驗證／正規化：
- `pct` 是否為有限數字，以及是否介於 0～105。
- `m` 是否為 0～6 的有限整數。
- `w` 是否為 0～5 的有限整數。

因此，已知 agent ID 的 slot 即使包含 `pct: "bad"`、`m: "bad"` 等非數值欄位，仍會通過現有接受條件。

### 下游計算證據

- `renderTeamView()` 直接使用 slot.pct 顯示百分比與設定 range input；未在載入後先正規化 state。
- `getInvestInfo(id, m, w)` 對 m/w 使用 Math.min／Math.max，但未先確認 Number.isFinite；非數值 m 會使 mVal 成為 NaN，進而令 mBonus 與 mult 成為 NaN。
- `updateTeamSummary()` 直接計算 `s.pct * inv.mult`，再以結果計算隊伍平均值。
- `finalPct = Math.min(105, Math.max(0, avg * synMult))` 不會修復 NaN；顯示使用 `finalPct.toFixed(1)`，結果仍為字串 `NaN`。
- DPS share 計算也直接使用 `s.pct / 100` 與 `inv.mult`；非數值輸入可使分配值與條狀圖寬度變成 NaN。

### 風險情境

例如三個 slot 的 agent ID 都合法，但其中一格為 `{id: "remiel", pct: 85, m: "bad", w: 1}`：
- 現有三處接受條件只檢查 slot 與 agent ID，會接受該物件。
- `getInvestInfo` 的 mVal 會成為 NaN，對應 mBonus／mult 也成為 NaN。
- `updateTeamSummary` 的隊伍平均值隨之成為 NaN，最終隊伍分數可顯示 NaN%。

若 `pct` 本身是非數值字串，也會在隊伍平均值與 DPS share 計算中產生 NaN。

這是由現有條件與下游算式可重現的靜態語意結果，不代表已發現真實玩家存檔曾遭污染。

## 三、數值語意測試

以程式目前使用的接受條件與相同數值運算做最小語意測試：

| slot 欄位 | 現有接受條件 | 下游結果 |
|---|---|---|
| pct = "bad" | 會接受（只看 id） | `pct * mult` 為 NaN |
| m = "bad" | 會接受（只看 id） | mVal、mBonus、mult 為 NaN |
| w = "bad" | 會接受（只看 id） | wVal 為 NaN；投資加成分支可能退回預設倍率，但成本標示亦可能出現 NaN |
| pct = 999 | 會接受（只看 id） | 隊伍分數最後可能被 105 上限截住，但原始 slot 值仍超出 UI 範圍 |
| m = 99／w = 99 | 會接受（只看 id） | getInvestInfo 會夾在上限 6／5，卻未修正原始 slot 值 |

## 四、判定與去重

- **靜態確認：** localStorage、linked JSON、native hydrate 的 teamSlots 接受條件未驗證 pct/m/w 的數值型別與合法範圍。
- **語意確認：** 非數值 m 或 pct 可傳入隊伍計分算式並產生 NaN；最終分數顯示不會將 NaN 修復為有效數字。
- **問題分類：** 持久化 teamSlots 的欄位 schema 驗證不足，並可污染隊伍評分呈現。
- **去重：** F-227 原先只將此列為待測風險；本文件補上可達路徑與下游算術後果。與 F-223/F-226 的完整 payload schema/version gate 同屬資料契約缺口，但本項聚焦 teamSlots 欄位與計分污染，不重複描述一般 payload 根節點驗證。
- **不代表：** 未證明目前正常 UI 產生的 teamSlots 會出現這些值；正常 slider/select 操作有自己的範圍限制。
- **修正方向（未執行）：** 三條讀取路徑應共用 teamSlots sanitizer：必須恰為三格、agent ID 有效、pct 為有限數字並夾在 0～105、m 為有限整數並夾在 0～6、w 為有限整數並夾在 0～5；無效資料應拒絕或隔離，不可直接進入計分 state。是否允許重複 agent 維持既有產品規則，不在本項擅自改動。

## 五、驗收矩陣（未執行）

| 案例 | 預期 |
|---|---|
| 正常 3 格合法 teamSlots | 完整還原且計分有限 |
| pct 為字串／NaN／Infinity | 拒絕或採明確預設；不可產生 NaN |
| m 為字串／NaN／Infinity | 拒絕或正規化至合法值；mult 必須有限 |
| w 為字串／NaN／Infinity | 拒絕或正規化至合法值；成本標示與 mult 必須有限 |
| pct 超過 105 或低於 0 | 依正式規格夾限或拒絕；不得保留超界值 |
| m 超過 6／w 超過 5 | 依正式規格夾限或拒絕 |
| teamSlots 缺欄位／slot null／未知 agent | 不可直接賦值；保留原始來源並顯示資料問題 |
| 三條入口載入相同測試資料 | localStorage、linked JSON、native hydrate 結果一致 |

## 六、驗證界線

- **已完成：** 靜態追查 localStorage prefs、linked JSON bind、native hydrate、renderTeamView、getInvestInfo、updateTeamSummary 與 DPS share 算式。
- **靜態確認：** 三條入口均只驗證 slot 身分，未驗證 pct/m/w 數值。
- **語意測試：** 已依實際算式確認非數值 m/pct 會傳播 NaN；未執行瀏覽器 UI 故障注入。
- **未執行：** Windows／pywebview實機、真實玩家存檔回歸、任何產品程式修改。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8 均未修改；Google Sites 未操作；未發布網站。
