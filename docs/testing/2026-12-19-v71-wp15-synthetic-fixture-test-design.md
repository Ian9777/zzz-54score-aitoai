# v71 WP-15 合成存檔 fixture 測試設計（唯讀稽核）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
稽核分支：`audit/w0-custom-state-flow-2026-12-18`  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：測試設計與靜態證據整理；不含產品程式修改，不代表 fixture 已執行。

## 1. 本輪目的與範圍

WP-15 已完成存檔格式盤點、共用 Validator 契約草案及 S-01～S-14 初始測試向量。本文件把測試落地前的測試資料、執行邊界、跨入口觀察點與通過條件拆開，避免把「JSON 可解析」「root/box 型別正確」誤當成完整玩家存檔有效。

測試只能使用匿名化、人工合成 fixture。不得讀取、複製或上傳真實玩家存檔；不得以正式玩家資料測試破壞性覆寫。每個測試需在隔離暫存目錄／獨立瀏覽器 profile 執行，並記錄輸入 fixture SHA-256、執行入口、預期狀態、實際狀態及任何寫入副作用。

## 2. 目前實際程式基線（靜態確認）

| 區域 | 目前實際行為 | 測試設計上的意義 |
|---|---|---|
| HTML 完整 payload | `buildFullDesktopPayload()` 輸出 `version:'v70'`、savedAt、lang、box、notes、portraits、prefs；沒有 schemaVersion | 不能先假設已有正式 schema 版本欄位 |
| HTML localStorage | Box、prefs、notes、portraits 分別讀取；parse 或 root 型別不合時 fallback 到空物件 | 測試必須逐 key 注入損壞值，並監看後續是否回寫空物件 |
| HTML Box sanitizer | 對 pct/m/w 使用 Number coercion 與 clamp | 必須區分「validator 拒絕」與「sanitizer 清理」；不得把清理後資料當成來源有效 |
| Python writer | `_is_valid_player_save_dict` 僅檢 root dict 且 `box` 為 dict，之後原子寫入 | root+box 合法但其餘欄位缺失／非法的 fixture 目前可能通過 |
| Python load | 檔案不存在與讀取例外都回傳空字串 | 測試需分別注入 not-found 與 I/O error，確認 HTML 不可把兩者當成有效空存檔 |
| Legacy migration | 目前有效性檢查仍以 dict + box:dict 為主 | 不可將搬遷成功等同完整 schema 已驗證 |

## 3. 合成 fixture 分層

所有 fixture 由一份人工建立的最小基準 payload 派生；每次只改動一個欄位或一個失敗條件，避免測試結果無法歸因。

### A. 語法與根節點層
- FJ-001：合法 JSON 完整物件。
- FJ-002：截斷 JSON／多餘逗號／錯誤引號。
- FJ-003：根節點為 array、null、string、number、boolean。
- FJ-004：根節點 object，但缺少 box。
- FJ-005：box 為 array、null、string、number。

### B. Box 與數值欄位層
- FJ-010：一個已知 agent 的合法 Box 記錄。
- FJ-011：未知 agent ID。
- FJ-012：agent value 為 null／array／primitive。
- FJ-013：pct 分別為 null、boolean、空字串、數字字串、負數、105、超過 105。
- FJ-014：m 分別為小數、字串、boolean、負數、超過 6。
- FJ-015：w 分別為小數、字串、boolean、負數、超過 5。
- FJ-016：JSON 文字中的 NaN／Infinity token（預期 JSON.parse 拒絕）。
- FJ-017：直接呼叫純 Validator 時傳入 NaN／正負 Infinity（若介面接受已解析物件，必須另外拒絕）。

### C. 完整 payload 與 prefs 層
- FJ-020：完整合法 payload，prefs 所有已知欄位均合法。
- FJ-021：version 為 v70 但沒有 schemaVersion。
- FJ-022：未知／未來 schemaVersion。
- FJ-023：variantIdx 非整數、負數或超過該角色 variants 範圍。
- FJ-024：raterM、raterW 超界或型別錯誤。
- FJ-025：teamSlots 非三格；slot agent 不存在；pct/m/w 型別與範圍錯誤。
- FJ-026：uiFontScale、miniFontScale 非有限數字或超出已盤點範圍。
- FJ-027：notes／portraits 欄位缺漏、錯型別、未知 agent key；具體 reject/preserve/optional 規則待決策。

### D. 來源與寫入保護層
- FJ-030：合法空 Box（與損壞 Box 明確區分）。
- FJ-031：Box-only JSON 被送入完整桌面 payload 入口。
- FJ-032：分享快照被送入完整桌面 payload 入口。
- FJ-033：linked JSON 來源讀取成功但 schema 不相容。
- FJ-034：localStorage 四個 key 中任一 key 損壞，其餘 key 合法。
- FJ-035：native save 檔案不存在。
- FJ-036：native save 檔案存在但讀取發生權限／I/O 例外。
- FJ-037：舊版 migration 來源合法、目的檔已存在且禁止覆蓋。
- FJ-038：migration 寫入後 state 記錄失敗。

## 4. 每個入口必須共用的觀察欄位

每個 fixture 至少記錄下列結果，不得只記「成功／失敗」：

1. `parseStatus`：JSON 語法成功、失敗或未進行。
2. `formatStatus`：full-payload、box-only、share-snapshot、legacy、unknown。
3. `schemaStatus`：valid、invalid、incompatible、needs-migration。
4. `applyStatus`：是否套用到記憶體；失敗時必須保持原記憶體狀態。
5. `writeStatus`：是否觸發 localStorage/native/linked JSON 寫入，各目的地分開記錄。
6. `sourceHashBefore/After`：拒絕、不相容、讀取錯誤時原始來源 SHA-256 必須相同。
7. `warnings/errors`：機器可判讀的錯誤碼；不得只依賴 toast 文案。
8. `selectedSource`：最後被選為權威來源者；未完成來源仲裁決策前，只記錄觀察值，不把現況當正式政策。

## 5. 入口覆蓋矩陣

| 入口 | 必測 fixture | 主要安全斷言 |
|---|---|---|
| localStorage 四 key 啟動讀取 | FJ-020、034 | 任一 key 損壞不得靜默變空後自動回寫覆蓋原始值 |
| 一般 JSON 匯入 | FJ-001～017、030～032 | 格式必須先辨識；未知格式不得清成空 Box 後當成功 |
| linked JSON bind | FJ-020～027、033 | 驗證成功前不得啟用寫入 handle；不相容來源原檔不變 |
| native hydrate | FJ-020～027、035～036 | not-found、I/O error、invalid、incompatible 分離；失敗不得進入成功回寫路徑 |
| Python native writer | FJ-001～027 | HTML/Python 必須接受相同 schema 結果；不能只以 root+box 判定完整有效 |
| legacy migration | FJ-021、037～038 | 僅執行核准 mapping；來源保留；目的檔／備份 SHA 可核對 |
| 分享 decoder | FJ-031～032及獨立分享向量 | 分享格式只能走分享 decoder，不得冒充完整桌面 payload |

## 6. 不可妥協的負向測試斷言

- schema invalid 或 incompatible：不得套用至玩家現有記憶體狀態。
- schema invalid 或 incompatible：不得觸發任何目的地寫入。
- localStorage parse／型別失敗：原始字串必須保留，不能先 fallback 空物件再保存。
- native not-found 與 native I/O error 必須是不同狀態；I/O error 不得被視為新玩家空存檔。
- linked JSON bind 失敗：不得保留可寫入 handle 或排程 debounce write。
- Python writer 拒絕：既有目的檔 bytes 與 SHA-256 必須完全不變。
- migration 失敗：來源、既有目的檔及備份各自保留；不得自動再試一次覆蓋。
- 所有測試完成後，暫存目錄及測試 profile 必須可清理；不得觸及正式使用者資料位置。

## 7. 執行順序與停止條件

1. 先只建立純資料 fixture 與 SHA-256 清單，不啟動產品寫入功能。
2. 先測 JSON parser 與 Python 現有 root+box gate，建立現況基線。
3. 再以瀏覽器隔離 profile 測 HTML 各讀取入口；攔截並記錄 localStorage／File System Access API 寫入。
4. 最後才在 Windows 隔離測試目錄測 pywebview native load/write/migration；不得把真實 LOCALAPPDATA 當測試目標。
5. schemaVersion、v70 legacy mapping、空 Box、未知欄位及 teamSlots 非法值處置未經負責人核定前，只能跑「現況觀察測試」，不能把候選政策當成通過標準。
6. 不得在本測試階段修改正式 HTML、Builder、BAT、EXE 或資料格式。

## 8. 本輪結論與狀態

- **已完成：** 以目前實際 HTML／Python 程式碼核對 WP-15 格式盤點；拆出 38 個合成 fixture 識別碼、7 條入口覆蓋矩陣及 8 項負向斷言。
- **靜態確認：** HTML payload 目前仍為 version v70 且無 schemaVersion；Python writer 目前只檢 root dict + box dict；Python load 仍以空字串混合 not-found 與 I/O error。
- **尚未執行：** 本文件只定義 fixture，不含可執行測試程式；沒有宣稱 38 個 fixture 已通過。
- **尚未實機驗證：** 瀏覽器 localStorage／linked JSON、File System Access API、Windows／pywebview I/O 故障注入。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8、Google Sites；未發布網站。
- **決策依賴：** WP-15 的 schema/version、legacy、未知欄位、空 Box、teamSlots 錯誤策略仍待負責人核定。

## 9. Repository 基線

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit HEAD（本文件提交前）：`7f820a21a2e26a3c131124968ac56a5cd6028e88`
- audit 相對 main：ahead 110、behind 2。
- merge base：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- v71 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- WP-15 契約文件 Blob SHA：`e2e7ceef145c61acaeaed63dd92e000a3d149f6f`
- 本文件僅新增稽核文件；不修改產品檔，不合併、不 rebase、不 force push。
