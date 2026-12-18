# v71 多來源存檔啟動優先序與部分 hydrate 混合狀態矩陣（F-227）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：唯讀靜態交叉稽核；只新增文件，不修改產品程式。

## 一、目的與結論

本文件把 localStorage、桌面 native save、linked JSON 三條保存來源放在同一個啟動／恢復流程中檢查，確認多份資料同時存在時，哪些來源會覆蓋哪些欄位。

**靜態確認：桌面啟動不是「整份存檔選一份還原」，而是先載入瀏覽器資料，再由 native hydrate 逐欄選擇性覆蓋。若 native payload 欄位缺失，瀏覽器先前載入的值會被保留；hydrate 最後又會把目前組合狀態寫回 native。**

這可能是為了兼容舊格式而設計，但目前沒有明確標示資料來源或版本，也沒有整份 schema 驗證。與 F-223、F-224、F-226 同屬資料完整性／hydrate 保護範圍，不將同一混合回寫風險重複計為新 Bug。

## 二、實際啟動順序

1. HTML 初始化時先從 localStorage 讀取：
   - Box：`zzz_v34_box_v1`
   - prefs：`zzz_v34_prefs_v1`
   - notes：`zzz_v34_notes_v1`
   - portraits：`zzz_v34_portraits_v1`
2. JSON parse 失敗或型別不符時，對應記憶體值靜默退回空物件；此階段不等於已立即寫回。
3. 桌面 pywebview ready 後呼叫 `hydrateFromPywebview()`，最多等待 native `load_save()` 六秒。
4. native raw 為空值時，`nativeSaveReadOk` 仍被設為 true，並由 finally 繼續執行；native raw 非空則 JSON.parse 成功後即設 true，未先驗證完整 payload schema。
5. native payload 有 Box、notes、portraits 等欄位時才各自覆蓋；欄位缺失時保留目前瀏覽器記憶體值。
6. prefs 存在時才套用角色／面板偏好；缺少 prefs 時不執行該組還原。
7. finally 無論讀取成功與否，都會嘗試將目前 Box、prefs 寫回 localStorage；若 `nativeSaveReadOk` 為 true，還會呼叫 `syncDesktopDiskSave()` 將當前整體 payload 寫回 native。

## 三、欄位來源優先序矩陣

| 欄位 | 啟動初始來源 | native 欄位存在且型別通過 | native 欄位缺失／不合條件 | finally 行為 |
|---|---|---|---|---|
| Box | localStorage | 覆蓋為 sanitize 後 Box | 保留瀏覽器 Box | 寫回 localStorage；native成功旗標為true時整包回寫 |
| notes | localStorage | 覆蓋為 sanitize 後 notes | 保留瀏覽器 notes | 不論是否來自native，整包回寫 native |
| portraits | localStorage | 覆蓋為 sanitize 後 portraits | 保留瀏覽器 portraits | 不論是否來自native，整包回寫 native |
| prefs | localStorage prefs | 僅部分欄位更新 state | 保留目前 state／初始預設 | 以目前 state 重建 prefs 寫回 localStorage與native |
| lang | 預設／瀏覽器語言狀態 | 有效值才覆蓋 | 保留目前語言 | 完整 payload 以目前語言寫回 |
| W0 custom／手動面板值 | 不在已檢視完整 payload | 無此還原欄位 | 保留初始化／當前記憶體狀態 | payload目前也未保存這些值 |

## 四、代表性衝突情境（靜態推演，非實機測試）

### 情境 A：瀏覽器有完整資料，native payload 只有 Box

- 瀏覽器先載入 Box、notes、portraits、prefs。
- native hydrate 覆蓋 Box；notes、portraits、prefs 沿用瀏覽器資料。
- finally 將混合後狀態寫回 native。
- 結果：native save 變成「native Box + browser notes/portraits/prefs」，不是原 native payload 的完整還原。

### 情境 B：native payload 有 Box，但 notes／portraits 欄位缺失

- Box 被 native 覆蓋。
- notes、portraits 沿用 localStorage。
- finally 將目前整包組合資料同步到 native。
- localStorage 的 notes／portraits不會因 native 欄位缺失而清空，兩處資料可能在 hydrate 前後有不同歷史來源。

### 情境 C：native payload JSON 合法但只有空物件

- `JSON.parse('{}')` 成功，`nativeSaveReadOk` 設為 true。
- Box、notes、portraits、prefs皆不被更新。
- finally 以瀏覽器目前狀態回寫 localStorage，並同步整包到 native。
- 因此空物件不會被辨識為「缺少必要存檔結構」；它會走成功回寫分支。

### 情境 D：native load 超時／拒絕

- Promise.race 走 catch，成功旗標維持 false。
- toast 提示保留瀏覽器資料。
- finally 仍會將目前 Box、prefs 寫回 localStorage，但不呼叫 native 整包回寫。
- 六秒超時後原始 load_save promise 的晚到結果不會再被此 race await 流程採用；實際 native API 是否另有副作用未驗證。

### 情境 E：linked JSON 與 native save 同時存在

- linked JSON 是獨立檔案 handle／排程寫入路徑；native save 有自己的 Promise chain。
- 目前沒有證據顯示兩條路徑共用跨來源版本號或最後寫入時間衝突仲裁。
- F-222已記錄 linked JSON 讀取驗證不足與非序列化寫入風險；本文件只補充多來源整體優先序，實際哪份資料應優先仍是產品決策。

## 五、判定與待決事項

- **靜態確認：** 啟動先讀 localStorage，再由 native hydrate 逐欄覆蓋；缺欄位保留瀏覽器值；native成功旗標為true時，finally會將混合狀態回寫native。
- **風險：** 部分 payload 可能被當成完整資料；沒有來源版本／欄位完整度標記，難以區分舊格式、刻意省略欄位、損壞資料及未來版本。
- **不直接判定：** 缺欄位沿用瀏覽器值是否符合產品預期，須先決定桌面資料是整包權威來源，還是欄位級合併。
- **不重複計數：** F-223記錄native schema驗證不足；F-224記錄損壞資料與hydrate回寫；F-226記錄version/schema version未參與相容性判斷；F-222記錄linked JSON覆寫／競態。F-227是跨路徑優先序矩陣。
- **產品決策待定：** 桌面啟動遇到不完整payload時，應整包拒絕、明確migration、或逐欄合併？若採合併，欄位來源與衝突優先序必須可見且可追溯。

## 六、建議恢復原則（未實作）

1. 先對每份來源做完整 schema/version 驗證；不能把 JSON parse 成功當成讀取成功。
2. 將「讀取」「驗證」「遷移」「套用」「回寫」分成不同狀態；只有全部通過才允許自動回寫。
3. 若採欄位合併，記錄每個欄位的來源與版本，且先建立可回復快照。
4. localStorage、native save、linked JSON 的寫入應使用一致的修訂序號或時間戳仲裁，並避免較舊的非同步寫入覆蓋新資料。
5. 損壞或未知版本時保留原始 bytes／檔案，不以空物件取代，不自動覆蓋。
6. 以真實匿名化備份做衝突測試；不可使用玩家個資或未經同意的真實存檔。

## 七、驗證界線

- **已完成：** 讀取主程式初始化 localStorage、native hydrate、finally回寫及 linked JSON 分支。
- **靜態可確認：** 來源載入順序、逐欄覆蓋條件、native成功旗標及混合狀態回寫路徑。
- **尚未驗證：** 實際 pywebview 環境、native save後端行為、linked JSON與native同時寫入時的磁碟競態、各種舊版真實備份。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
