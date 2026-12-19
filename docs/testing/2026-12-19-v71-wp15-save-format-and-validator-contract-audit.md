# v71 WP-15 存檔格式盤點與共用 Validator 契約稽核

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
稽核分支：audit/w0-custom-state-flow-2026-12-18  
唯一產品主程式：shared/app/ZZZ54Score_v70_Source.html  
Builder：desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py  
範圍：唯讀靜態稽核、格式盤點、驗證契約草案；未修改產品程式。

## 1. 結論摘要

WP-15 是 WP-16 一般 JSON 匯入、WP-17 localStorage 損壞隔離、WP-19 native load status、WP-20 linked JSON 綁定，以及 WP-22 teamSlots 驗證的共同前置工作。

目前程式沒有一套可供各入口共用的完整玩家存檔 Validator：

1. 完整桌面 payload 有固定欄位，但版本欄位仍輸出 version: "v70"，沒有 schemaVersion。
2. Python writer／搬遷檢查只確認 root dict 與 box dict，不代表完整資料格式有效。
3. Native hydrate 只要 JSON.parse 成功便將讀取標記成功，沒有版本與完整欄位驗證。
4. 一般 JSON 匯入與 linked JSON 綁定都允許把不符合完整存檔形狀的 JSON 物件當成 Box 資料來源。
5. Box-only 備份、完整桌面存檔、分享快照、localStorage 分散欄位是不同格式，不可共用同一個「完整存檔」判定。
6. 現階段可先完成 Validator 契約、fixture 與測試矩陣；schema/version、legacy 相容、空 Box、未知欄位等政策尚待負責人核定，不能直接寫入產品。

**判定：WP-15 尚未完成；格式盤點與契約草案已完成。** 本文件是靜態證據與規格整理，不是產品修正，也不是實機驗收。

## 2. 目前實際存在的資料格式

### 2.1 完整桌面 payload

HTML buildFullDesktopPayload() 建立，供 native save 與 linked JSON 寫入。合成資料形狀如下（不是實際玩家存檔）：

    {
      "version": "v70",
      "savedAt": "2026-12-19T00:00:00.000Z",
      "lang": "zh-TW",
      "box": {},
      "notes": {},
      "portraits": {},
      "prefs": {
        "view": "rater",
        "agent": "sunbringer",
        "variantIdx": 0,
        "raterM": 0,
        "raterW": 1,
        "raterStage": "extreme",
        "teamSlots": [],
        "desktopLocMode": "localappdata",
        "uiFontScale": 1.0,
        "miniFontScale": 1.15
      }
    }

實際根欄位：version、savedAt、lang、box、notes、portraits、prefs。  
實際 prefs 欄位：view、agent、variantIdx、raterM、raterW、raterStage、teamSlots、desktopLocMode、uiFontScale、miniFontScale。

靜態確認：
- version 固定輸出 v70。
- 沒有輸出 schemaVersion、payload revision 或 generation。
- teamSlots 直接取自目前 state，可能是 null 或三格陣列；建立 payload 時未先經完整 validator。
- state.values 手動面板值與 W0 custom state 不在此 payload 中；這是目前格式範圍，是否擴充屬產品決策。

### 2.2 Box-only JSON 備份

HTML 匯出功能直接對 userBox 執行 JSON.stringify。它只包含 Box 角色資料，不包含 notes、portraits、prefs、teamSlots、語言與版本資訊。此格式只能稱為 Box 備份，不得被完整存檔 Validator 認成完整桌面 payload。它應由獨立的 Box-only parser／validator 處理。

### 2.3 分享快照

encodeSharePayload() 目前產生 v:14、view:"box"、box（壓縮角色陣列資料）、team（目前 teamSlots）。分享快照使用獨立版本欄位與壓縮結構，不包含完整桌面 payload 的 notes、portraits、prefs。decoder 有自己的數字轉型與夾限邏輯，不能直接當成完整存檔，也不能直接重用完整存檔的資料遷移語意。

### 2.4 localStorage 分散資料

目前分開保存：
- STORAGE_KEY：Box
- PREFS_KEY：prefs
- NOTES_KEY：notes
- PORTRAITS_KEY：portraits

啟動時各 key 分別 JSON.parse；parse 失敗或 root 型別不符時，多數路徑靜默改成空物件。這四份資料不是一個具原子性的完整 JSON payload，必須逐 key 記錄讀取狀態，不可把其中一個 key 失敗直接推論為其他 key 也失敗。

### 2.5 Python native save

Builder 的 _is_valid_player_save_dict(data) 目前只檢查 root 為 Python dict，且 data["box"] 為 Python dict。write_save() 解析 JSON 後呼叫此函式；搬遷檢查也使用相同的寬鬆條件。這不是完整 schema 驗證。Python load_save() 目前以文字或空字串回傳，無法區分 not_found 與 I/O error（詳 WP-19／F-232）。

## 3. 各入口實際驗證差異

| 入口 | 目前接受條件 | 主要缺口 |
|---|---|---|
| localStorage Box | JSON root object | 損壞／型別錯誤靜默變空物件 |
| localStorage prefs | JSON root object | 沒有欄位級完整驗證與版本 |
| localStorage notes／portraits | JSON root object | 各自 sanitizer 過濾欄位，缺少狀態隔離 |
| Box JSON import | root object；有 object box 就取 box，否則 root 當 Box | 未辨識格式；未知 object 可被清成空 Box 後套用 |
| linked JSON bind | 空檔略過；其他 JSON parse 成功後寬鬆找 box/root | 先啟用 handle，再讀取驗證；catch 後仍可能進入保存路徑 |
| native hydrate | 非空字串 JSON.parse 成功 | 不檢查 version/schema；空字串被當成成功的無存檔 |
| Python native writer | root dict + box dict | 不檢查其他完整欄位、型別、版本與 teamSlots |
| 分享快照 decoder | 分享格式自有 v14 與壓縮欄位 | coercion／夾限與其他入口不一致；不是完整存檔 |

## 4. 建議的格式識別邊界（尚待核定）

入口必須先辨識格式，再呼叫對應 validator；不得使用「只要是 JSON object 就當完整存檔」的 fallback。

1. FULL_DESKTOP_SAVE：完整桌面 payload。
2. BOX_ONLY_BACKUP：Box-only JSON 備份。
3. SHARE_SNAPSHOT：分享 hash／v14 壓縮快照。
4. LOCAL_STORAGE_RECORD：單一 localStorage key 的專用資料。
5. UNKNOWN：無法辨識或不支援格式。

格式辨識失敗時必須停止套用與自動回寫，保留來源原始內容並回報可理解的錯誤。不得將未知 JSON 物件清洗成空 Box 後當成成功匯入。

## 5. 共用 Validator 契約草案

Validator 應為純驗證，不直接修改 UI、localStorage、檔案或 state；回傳結果至少包含：
- ok：是否通過該格式驗證
- format：辨識出的格式種類
- status：valid、invalid、unsupported_version、unknown_format
- errors[]：欄位路徑、錯誤碼、可讀原因
- warnings[]：可保留但需提示的相容性問題
- data：僅在驗證成功時提供已驗證資料；不得在失敗時提供可直接套用的空白替代資料

驗證與正規化分兩階段：
1. Validator 僅判斷原始輸入是否符合格式、型別、範圍與版本規則。
2. 經使用者明確選擇相容處理後，才進行欄位轉換／遷移；不得用 sanitizer 的寬鬆預設值掩蓋輸入不合法。

### 5.1 完整 payload 欄位候選表

| 欄位 | 現況型別 | 建議驗證重點 | 決策狀態 |
|---|---|---|---|
| root | object | 必須是非 null、非 array 的 object | 基本格式 |
| version | string | 已知版本識別；未知版本拒絕自動寫回 | 待核定版本政策 |
| schemaVersion | 不存在 | 是否新增、如何遞增 | 待核定 |
| savedAt | string | 日期格式與可否缺省 | 待核定 |
| lang | string | zh-TW／zh-CN／en／ja 或相容 fallback | 現有白名單 |
| box | object | 每個 agent key、owned/pct/m/w 欄位驗證 | 空 Box 政策待核定 |
| notes | object | agent key、字串型別、長度上限 | 是否必填待核定 |
| portraits | object | agent key、data:image 格式、大小限制 | 是否必填待核定 |
| prefs | object | prefs 子欄位逐項驗證 | 是否必填待核定 |
| prefs.view | string | 僅接受現有 view 白名單 | 現有程式有白名單 |
| prefs.agent | string | 必須為有效 agent ID | 待納入完整 validator |
| prefs.variantIdx | integer | 對應 agent 的有效 variant 範圍 | 待納入完整 validator |
| prefs.raterM | integer | 0–6 | 現有夾限，不等於嚴格驗證 |
| prefs.raterW | integer | 0–5 | 現有夾限，不等於嚴格驗證 |
| prefs.raterStage | string | starter／mid／extreme | 現有白名單 |
| prefs.teamSlots | array | 恰好三格；agent ID 有效；pct/m/w 型別與範圍 | 拒絕或隔離待核定 |
| prefs.desktopLocMode | string | localappdata／portable | 現有白名單 |
| prefs.uiFontScale | number | 有限數字及合理上下限 | 上下限待核定 |
| prefs.miniFontScale | number | 有限數字及合理上下限 | 上下限待核定 |
| unknown fields | 任意 | 不得靜默改寫後覆蓋來源 | 保留／拒絕／警告待核定 |

### 5.2 teamSlots 共用子驗證

延續既有 WP-22 草案：
- 必須為恰好 3 格陣列。
- 每格必須是 object，且 id 為有效 agent ID。
- pct 必須為有限數字，範圍 0–105。
- m 必須為有限整數，範圍 0–6。
- w 必須為有限整數，範圍 0–5。
- 不接受 null、布林、空字串、數字字串、NaN、Infinity。
- 重複 agent 是否允許沿用既有規則，不在本輪擅自更改。
- 非法時拒絕整組或隔離單格，需負責人決策。

JSON 標準文字本身不允許 NaN／Infinity token；測試需分成 JSON.parse 拒絕案例，以及直接呼叫內部 validator 傳入 NaN／Infinity 的防禦性案例。

## 6. 跨入口一致性測試矩陣（待執行）

以下為測試設計，不代表已執行：

| ID | Fixture | 預期 |
|---|---|---|
| V-01 | 合法完整 payload、已知版本 | 完整 validator 通過 |
| V-02 | root null／array／primitive | 拒絕 |
| V-03 | 缺少 box | 拒絕完整存檔；不可 fallback 成 Box |
| V-04 | box 為 array／null／primitive | 拒絕 |
| V-05 | 合法空 Box | 依負責人核定政策處理，不可自行判定 |
| V-06 | Box-only JSON | 只能由 Box-only 匯入器處理 |
| V-07 | 分享快照 v14 | 只能由分享 decoder 處理 |
| V-08 | 未知 version | 隔離，不得自動覆寫 |
| V-09 | 缺少 schemaVersion | 依 legacy 政策處理 |
| V-10 | 未來 schemaVersion | 不支援版本，不得降級清洗後寫回 |
| V-11 | prefs 缺失／錯型 | 依完整格式規則拒絕或明確相容處理 |
| V-12 | notes／portraits 缺失 | 依 optional 政策處理，不可默默清空現有資料 |
| V-13 | teamSlots 數量不是 3 | 拒絕或隔離，依決策 |
| V-14 | teamSlots pct/m/w 越界或錯型 | 拒絕或隔離，依決策 |
| V-15 | unknown root／prefs 欄位 | 不得靜默覆寫來源；依未知欄位政策 |
| V-16 | JSON 語法錯誤／空檔 | parse error／corrupt，不得當成 not_found |
| V-17 | 同一完整 fixture 走 native／linked／import | 驗證結果與欄位語意一致 |
| V-18 | 同一 Box-only fixture 走完整存檔入口 | 必須拒絕格式不符，不得清成空 Box |
| V-19 | 分享快照走完整存檔入口 | 必須拒絕格式不符 |
| V-20 | direct validator 收到 NaN／Infinity | 明確拒絕 |

## 7. 必須先核定的決策

1. 完整 payload 是否新增 schemaVersion，以及 version 與 schemaVersion 的分工。
2. v70 現有格式如何識別為 legacy，是否允許唯讀匯入及如何升級。
3. 空 Box 是否為合法完整存檔；空 Box 匯入是否需要二次確認。
4. notes／portraits／prefs 哪些欄位必填、哪些 optional；缺欄時是否保留現有資料。
5. 未知欄位採拒絕、保留或警告；若保留，是否必須 round-trip 不遺失。
6. teamSlots 非法時整組拒絕或隔離單格；重複 agent 規則是否維持現狀。
7. 多來源（localStorage、native、linked JSON）衝突時的權威來源與 revision 仲裁政策。
8. state.values 手動面板值與 W0 custom 是否納入未來完整存檔；此決策不應阻塞先修正既有欄位的讀取安全。

未核定前，Validator 可先以明確 policy/config 參數與 fixture 測試方式設計，但不得自行選定會改變玩家資料語意的預設值。

## 8. 可先做與不可先做

### 可先做（不改變產品政策）
- 建立格式識別測試 fixture，全部使用合成資料。
- 建立純函式 Validator 的介面草案與錯誤碼目錄。
- 建立各入口一致性測試表。
- 建立不寫入資料的 dry-run 測試 harness。
- 對現有資料執行唯讀盤點並輸出欄位缺漏報告。

### 不可先做（需決策或產品修改授權）
- 不新增／變更正式 schemaVersion。
- 不將 Box-only 或分享快照升格為完整存檔。
- 不因缺欄而自動補空物件並覆蓋原檔。
- 不擅自決定空 Box 清空政策。
- 不改變未知欄位保留策略。
- 不執行產品 HTML、Builder、BAT、EXE 修改。
- 不操作 Google Sites 或發布。

## 9. 驗證狀態與證據界線

**已完成**
- 重新核對 main、audit、ahead/behind 與主程式／Builder SHA。
- 靜態讀取 HTML payload builder、Box-only 匯出／匯入、分享快照 encoder／decoder、localStorage 啟動讀取與保存函式、native hydrate。
- 靜態讀取 Python _is_valid_player_save_dict()、load_save()、write_save() 與搬遷檢查。
- 建立格式差異矩陣、欄位契約草案、跨入口測試矩陣與待核定決策清單。

**靜態確認**
- 完整 payload 使用 version: "v70"，無 schemaVersion。
- Python writer／搬遷檢查只驗 root dict + box dict。
- native hydrate 不檢查 version/schema；falsy load result 被當成讀取成功。
- Box-only import 與 linked bind 都採用寬鬆 box/root fallback。
- 分享快照為獨立 v14 壓縮格式。

**尚未驗證**
- 未執行瀏覽器、File System Access API、Windows／pywebview 實機測試。
- 未執行 JSON fixture 自動化測試或故障注入。
- 未建立可執行 Validator 程式碼；本輪只完成契約與測試設計。
- 未確認實際玩家存檔中是否存在上述非法欄位或資料損壞。

**未修改**
- 未修改產品 HTML、Builder、BAT、EXE。
- 未修改 v70 FIX8。
- 未操作 Google Sites、未發布網站。
- 未合併、rebase 或 force push。

## 10. Repository 基準

本文件建立前重新核對：
- main：8f1a43d76c5a8be6b35e49719de00e7ff359b645
- audit：fd1ce5aee36fba8248bd5f512b32df9d72192401
- ahead／behind：108／2
- compare：74 files，全部位於 docs/，non-docs = 0
- 主程式 Blob：1923bfe9ea6e1d892a9ec2630f064ed207fd97db
- Builder Blob：a95ebc29c80dc1f88666efabe88109102c19c533
- 工作包總表 Blob：39e4c84794baf634d22419e45220cea39f57bb33
- P0 執行計畫 Blob：d20168cdfa41ad96b3fb138d2c5d07a24384e88c
- 多來源決策矩陣 Blob：9d8030d24a5f719c776c81701912b615d4ecc601

本文件只新增於 audit 分支，不改動 main 或產品程式。
