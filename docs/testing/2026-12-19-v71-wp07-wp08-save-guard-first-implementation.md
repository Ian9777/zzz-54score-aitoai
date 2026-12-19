# v71 存檔安全第一批實作與驗證紀錄

日期：2026-12-19  
分支：`audit/w0-custom-state-flow-2026-12-18`  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
本紀錄涵蓋：WP-07／WP-08 第一批低風險修正。所有測試資料均為合成資料。

## 1. 本批實際修改

### 1.1 Builder：native save read failure fail-closed

檔案：`desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`

- 舊行為：`load_save()` 讀取例外時回傳空字串；HTML 將 falsy 空字串視為「沒有舊存檔且讀取成功」，之後可能把目前瀏覽器狀態回寫 native save。
- 新行為：檔案不存在回傳 `None`（代表新檔／尚無 native save）；讀取例外記錄錯誤後拋出 `RuntimeError`。HTML hydrate catch 保持 `nativeSaveReadOk=false`，不會在 finally 中呼叫 native writeback。
- 這是讀取失敗與新檔狀態分離，不會把錯誤偽裝成空存檔。

### 1.2 Builder：嚴格 JSON 常數

- 新增 `_reject_nonstandard_json_constant` 與 `_strict_json_loads`。
- 存檔寫入、目的存檔檢查、遷移來源與 migration-state 解析統一拒絕 Python JSON parser 預設接受的 `NaN`、`Infinity`、`-Infinity`。
- 正規 JSON 的 `null` 仍然合法。
- 既有 root dict + box dict gate 尚未升級成完整 field schema；本批不宣稱解決未知欄位、版本相容與所有欄位型別問題。

### 1.3 HTML：teamSlots restore schema gate

檔案：`shared/app/ZZZ54Score_v70_Source.html`

新增 `sanitizeTeamSlots()`，在 JSON import、localStorage prefs、native hydrate、share payload restore 共用檢查：

- 恰好 3 個 slot。
- 每個 slot 必須是物件且角色 ID 存在。
- pct 必須是有限數值且介於 0–105。
- m 必須是整數且介於 0–6；舊資料缺欄時使用原有預設 0。
- w 必須是整數且介於 0–5；舊資料缺欄時使用原有預設 1。
- 任一 slot 不合法，整組拒絕載入，不把 NaN／Infinity 傳入隊伍平均或 DPS share 計算。
- 載入時建立乾淨物件，只保留 id/pct/m/w。

### 1.4 HTML：linked JSON 驗證後才綁定

- 選取檔案後先解析 JSON，再檢查 root 及 Box 結構。
- full payload 必須有非陣列 object 的 box；Box-only JSON 僅允許已知角色 key（空 Box 仍可接受）。
- 非空來源若清理後沒有任何已知 Box 記錄，拒絕綁定。
- 只有通過驗證才設定 `linkedFileHandle`；失敗會提示且不把無效檔案當作後續 autosave 目標。
- 不宣稱這已完成所有未來版本欄位相容政策。

### 1.5 HTML：linked JSON 寫入序列化

- 新增 `linkedFileSaveChain`，把每次實際 linked JSON 寫入排成 Promise chain。
- 先前已啟動的慢寫入不會在較新 payload 寫完後才回頭覆蓋。
- 寫入失敗時嘗試 abort writable，並保留既有錯誤提示。
- 關閉／pagehide flush 尚未完成，本批不宣稱已解決突然關閉時的最後一筆寫入風險。

## 2. 測試與驗證

### 已執行

- v71 HTML 兩個 inline script 以 V8 `new Function` 編譯：2/2 成功（修正 linked JSON 區塊括號後重新執行）。
- `sanitizeTeamSlots` 從實際 HTML 函式擷取並執行 7 組合成案例：正常資料通過；NaN、Infinity、非法 m、非法 w、未知角色、錯誤 slot 數均拒絕，7/7 通過。
- Builder save guard 對應邏輯的隔離合成測試：8/8 通過，涵蓋嚴格 JSON 常數、null、缺檔、正常讀取、讀取例外、NaN 不覆寫、合法 payload 寫入、缺 box 拒絕。

### 已新增但尚未在本執行環境直接執行

`docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py`

此測試檔以 AST 從 Repository 的 Builder 原始檔抽出 helper 與 `ApiController.load_save/write_save` 方法，在最小 harness 中執行；需在 Repository checkout 根目錄執行：

```bash
python docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py
```

本執行環境沒有把 GitHub checkout 掛載為本機 working tree，因此尚未宣稱此 AST production-method test 已執行。上面的 8/8 是隔離方法鏡像測試，不冒充該 AST 測試。

### 尚未驗證

- 真正瀏覽器 File System Access API 的 permission／abort／重開行為。
- pywebview／Windows 實際 read error 故障注入。
- Windows Builder 正式執行與 EXE 測試。
- 瀏覽器 pagehide、程式強制關閉時的 pending write flush。
- 完整存檔 schema、版本遷移、欄位語意相容、W0 custom／手動面板狀態保存。
- 真實玩家存檔；本批未讀取真實玩家資料。

## 3. 變更界線

- 只修改 v71 唯一產品主程式與現有診斷 Builder。
- v70 FIX8 未修改。
- 未建立平行產品 HTML。
- 未修改 BAT、EXE、Google Sites。
- 未 merge／rebase／force push，未發布未核准版本。

## 4. 下一批必做

1. localStorage 損壞／型別錯誤時防止空資料自動覆蓋原始值，建立可復原提示與明確恢復路徑。
2. linked/native/browser 三來源讀寫仲裁、revision 與 flush。
3. Box、notes、portraits、prefs、state.values、W0 custom 的完整 payload／round-trip 契約。
4. Python Builder 完整存檔 schema gate 與遷移後回復。
5. 完整 agent/variant schema 解析，按 C0–C4 實作手動面板保留政策。
6. 逐角色公式／提示及 54 詞驗證器回歸。

**結論：本批已修正幾個明確資料覆蓋與數值污染入口，尚非玩家資料安全整體通過，也不是 v71 發布驗收。**


## 5. 後續追加修正（同日）

- localStorage Box 啟動解析失敗、根型別錯誤，或出現未知角色 key／非物件紀錄時，設定 `boxStorageReadBlocked`；保留讀到的原始物件於記憶體，不自動寫回 STORAGE_KEY。
- `saveStorage()` 與 `syncDesktopDiskSave()` 在 Box recovery flag 未解除時停止寫入，避免空 Box 回寫 native save。
- 只有成功匯入有效 Box、成功綁定已驗證 JSON，或成功 hydrate 合法 native Box 後，才解除 recovery flag。
- native hydrate 現在要求 root object 與非陣列 Box object；未知角色 key／無法辨識的非空 Box 會拒絕。只有完整 hydrate 成功後才設定 `nativeSaveReadOk=true`；空字串不再與「檔案不存在」混為一談（僅 `null/undefined` 表示沒有 native save）。
- native hydrate finally 不會在 Box recovery flag 仍啟用時覆寫 browser STORAGE_KEY。
- 一般 JSON 匯入也拒絕未知 root object、錯誤 Box 型別及非空但完全無法辨識的 Box，避免清理成空 Box 後覆蓋目前資料。
- linked full payload 匯入補上 portraits 還原及 localStorage 持久化；notes／portraits 陣列型別不再被當作正常 object 匯入。

追加靜態／語法驗證：
- 最新 HTML 兩個 inline script 再次 V8 編譯：2/2 成功。
- 最新 HTML 中三個 teamSlots restore 弱 gate 已全部移除，統一走 `sanitizeTeamSlots`。
- 以上為靜態／V8 語法檢查；未執行實際瀏覽器 localStorage 故障注入、原生 hydrate、Windows／pywebview 實機。
