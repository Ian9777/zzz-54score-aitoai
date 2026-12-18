# v71 portable 搬遷與一般自動存檔之跨路徑寫入競態稽核（F-230）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
檢查對象：
- `shared/app/ZZZ54Score_v70_Source.html`
- `desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`

性質：唯讀靜態追查；只新增稽核文件，不修改產品程式、Builder、BAT 或網站。

## 一、Repository 基準

本輪重新核對：
- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit 分支：`audit/w0-custom-state-flow-2026-12-18`
- audit ahead 93、behind 2；merge base：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- compare：66 個差異檔案，全部位於 docs；non-docs 為空。
- v71 唯一主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- F-228 Blob SHA：`b0b8b2ac3766b8b71dd4f51caa2959b5720890d2`
- F-229 Blob SHA：`e642c5bf28087c3a50d82fd645ef59786f932f92`

## 二、F-230-A｜搬遷寫入未與一般 native save 共用鎖或序列化佇列

### 靜態程式證據

1. Builder 的 `Core.migrate_legacy_save()` 直接呼叫 `copy_and_verify_legacy_save(...)`。
2. `copy_and_verify_legacy_save()` 直接呼叫 `_atomic_write_verified_bytes(dst, raw_src, src_hash)` 替換目的存檔。
3. `Core.write_save()` 則使用 `with self._save_lock:` 保護暫存檔寫入及 `os.replace`。
4. 搬遷路徑未取得同一個 `self._save_lock`，也未加入前端 `desktopDiskSaveChain`。
5. HTML 的 `syncDesktopDiskSave()` 將一般 native 寫入放入 `desktopDiskSaveChain`，但 portable 搬遷按鈕直接呼叫 `window.pywebview.api.migrate_legacy_save()`，不會先等待該佇列清空，也不會暫停新的自動保存。
6. 搬遷 UI 沒有在整段搬遷期間停用一般存檔入口；成功後才呼叫 `hydrateFromPywebview()`。

### 可能競態

若搬遷按鈕啟動時，前端已有一筆 native save 在佇列中，或搬遷期間又有新的保存請求：

- 一般 `write_save` 可能在搬遷前先完成，之後被搬遷覆蓋；
- 搬遷可能先完成，而先前已排隊的 `write_save` 隨後才執行，將搬遷目的檔覆蓋回舊的瀏覽器記憶體快照；
- 若兩條路徑時間交錯，最後落盤內容取決於實際替換順序，而非明確的「搬遷完成後以來源資料為準」或「保留目的端較新資料」規則。

這是與 F-222 linked JSON/native save 競態不同的跨入口問題：F-222 討論 linked JSON 非同步寫入與 native 佇列；F-230 討論搬遷 API 繞過 native 佇列及 Python save lock。

### 判定

**靜態可確認缺少共用互斥／序列化。**  
競態造成最終資料被舊快照覆蓋是依呼叫與鎖範圍推導的可能結果；尚未在 Windows/pywebview 實機以延遲注入重現，因此不宣稱已實際遺失玩家資料。

## 三、F-230-B｜搬遷覆蓋確認與實際複製之間缺少目的檔版本再確認

### 靜態程式證據

前端先呼叫 `migrate_legacy_save(false)`。若目的檔存在，使用者確認後再呼叫 `migrate_legacy_save(true)`。

第二次呼叫會重新讀取來源檔並重新檢查目的檔是否存在，但沒有把第一次顯示確認視窗時的目的檔 SHA-256 傳入第二次呼叫，也沒有比較「確認時看到的目的檔版本」與「真正備份／覆蓋前的目的檔版本」。

### 可能情境

若確認視窗停留期間，另一個程序或已排隊的存檔先更新目的檔，使用者確認的其實是舊目的檔狀態；第二次呼叫會把最新目的檔備份後覆蓋。備份仍有保留，但使用者沒有看到新版本內容或其更新時間。

此項與 F-230-A 有交集，根因屬搬遷交易缺少鎖定與 compare-and-swap；不另計獨立資料遺失 Bug，作為同一競態的確認視窗子情境。

## 四、修正要求（未執行）

1. **共用交易鎖：** 搬遷與 `write_save` 必須取得同一把 Python lock，整個「讀取來源、檢查目的、備份、替換、hash 驗證、寫 migration state」交易需有一致的互斥範圍。
2. **排空前端佇列：** 呼叫搬遷前先 await `desktopDiskSaveChain`；搬遷期間暫停新 native save enqueue，直到 hydrate 與狀態更新完成。
3. **版本確認：** 第一次回報 `destination_exists` 時回傳目的檔 SHA-256；使用者確認後第二次呼叫需帶入 expected destination hash，若目的檔已改變則拒絕並要求重新確認。
4. **結果狀態：** 搬遷成功後明確刷新記憶體狀態；搬遷失敗不得讓舊佇列快照不經仲裁地覆蓋新目的檔。
5. **故障測試：** 在 native write 前、搬遷備份後、replace 前、replace 後及 hydrate 前分別注入延遲，檢查最終目的檔 hash、備份 hash、來源 hash 與 UI 顯示。

## 五、驗收矩陣（未執行）

| 案例 | 注入方式 | 通過條件 |
|---|---|---|
| 佇列已有舊寫入 | 搬遷開始前排入一筆延遲 native write | 搬遷流程先排空或明確取消舊寫入；不可在搬遷後回寫舊快照 |
| 搬遷中新增保存 | 備份／copy 階段觸發一般保存 | 保存被暫停或排隊至搬遷及 hydrate 完成後；最終 revision 符合明確規則 |
| 兩程序同時寫入 | 第二程序於使用者確認後更新目的檔 | expected hash 不符時拒絕覆蓋並要求重新確認 |
| 搬遷成功後舊佇列完成 | 延遲佇列在 copy 完成後才返回 | 不可讓舊快照覆蓋剛搬遷的目的檔 |
| 搬遷失敗 | 在各階段注入錯誤 | 保留來源、目的端可還原、UI 不宣稱成功 |
| 重複點擊搬遷 | 快速連點按鈕 | 同一時間只允許一個搬遷交易，不建立多份互相覆蓋的交易 |

## 六、與既有稽核去重

- F-222：linked JSON 與 native save 之間缺少共同寫入序列；F-230 是 migration API 繞過 native queue/lock，屬另一條入口。
- F-227：多來源混合與回寫優先序；F-230 補上搬遷交易亦須納入跨來源仲裁。
- F-228-A：搬遷 replace 後 hash mismatch 沒有自動回復；F-230 不重複該項，專注搬遷與一般存檔併發。
- F-229：已列出 native/linked 衝突與 revision 驗收；F-230 把搬遷交易具體補入驗收案例。

## 七、驗證界線

- **已完成：** 重新讀取 main Builder 的 `migrate_legacy_save`、`copy_and_verify_legacy_save`、`write_save`，以及 HTML 的搬遷按鈕、`syncDesktopDiskSave` 與 `desktopDiskSaveChain`。
- **靜態可確認：** 搬遷路徑未使用 native save lock，也未等待／加入前端 save chain；覆蓋確認沒有 expected destination hash。
- **未執行：** 未進行 Windows、pywebview、雙程序或延遲故障注入；未使用真實玩家存檔。
- **未修改：** 未修改產品 HTML、Builder、BAT、v70 FIX8；未操作 Google Sites；未發布網站；未產生 EXE。
