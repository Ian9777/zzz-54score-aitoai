# v71 綁定 JSON 自動存檔：無效來源覆寫與非同步寫入競態稽核

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
稽核方式：唯讀靜態流程追查；未修改產品程式。

## 結論一：綁定無效／不相容 JSON 後，程式可能直接覆寫原檔（高風險，靜態可確認）

綁定按鈕 `btn-bind-local-save` 的流程：

1. 使用者透過 `showSaveFilePicker()` 選取既有 JSON 檔案。
2. 程式立即將 handle 指派給全域 `linkedFileHandle`。
3. 接著讀取檔案並嘗試 `JSON.parse(txt)`。
4. 若 JSON 解析失敗，內層 `catch(e) {}` 靜默吞掉錯誤；若 JSON 可解析但不是預期 Box／完整備份結構，也會落入同一個後續分支。
5. 後續無條件呼叫 `syncDesktopDiskSave()`。
6. `syncDesktopDiskSave()` 發現 `linkedFileHandle` 存在，就排程 250ms 後 `createWritable()`、寫入目前應用程式 payload 並 close。

因此，使用者選取一個格式錯誤、空白以外但不相容、或缺少可辨識 Box 結構的 JSON 時，程式不會明確告知讀取失敗，也沒有要求確認是否覆蓋；反而可能在 250ms 後以目前應用資料取代原檔內容。

這不是單純提示不足：來源檔可能被覆寫，屬玩家資料保護的高風險問題。程式碼路徑可靜態證明；實際檔案系統寫入尚未實機重現。

## 結論二：綁定 JSON 的多次非同步寫入未序列化，存在舊內容晚於新內容完成的競態

`syncDesktopDiskSave()` 對 pywebview native save 使用 `desktopDiskSaveChain` 串接 Promise，註解也明確表示避免快速修改時寫入完成順序顛倒。

但 linked JSON 路徑只使用：
- `clearTimeout(fileSaveTimer)` 清除尚未開始的計時器；
- 250ms 後建立新的 async callback；
- callback 內依序 await `createWritable()`、`write(payloadStr)`、`close()`。

若前一次 callback 已開始、寫入仍在等待中，後續狀態變更無法取消已開始的 Promise；250ms 後可啟動第二個 callback。兩次寫入沒有共用 Promise chain 或互斥鎖，因而存在兩個 writable 工作重疊、較舊 payload 最後完成的可能性。

這是靜態可確認的併發保護缺口；是否能在特定瀏覽器／檔案系統造成最終舊版覆蓋，仍須實機壓力測試，不將其寫成已重現事故。

## 影響與風險分級

| 項目 | 靜態判定 | 風險 |
|---|---|---|
| 無效／不相容 JSON 綁定後被自動覆寫 | 控制流程明確存在 | 高：可能破壞使用者選取的原檔 |
| linked JSON 非同步寫入競態 | 缺少序列化／互斥可確認 | 中高：可能讓舊快照晚完成 |
| pywebview native save 寫入順序 | 已有 Promise chain | 本段未發現相同缺口 |

## 建議修正方向（未執行）

1. 將「選取檔案」、「讀取驗證」、「確認綁定」、「開始自動寫入」拆成明確階段。
2. 在 JSON 成功解析且結構驗證通過前，不要將新 handle 設為正式 `linkedFileHandle`，也不可呼叫任何會寫入該 handle 的存檔函式。
3. 解析失敗或結構不相容時，保留原檔、顯示原因，提供另行匯出／使用空白新檔的明確選擇；不得靜默覆蓋。
4. 若使用者確實要以目前資料初始化空白檔，應明確辨識空白檔並顯示確認，不可把所有無效 JSON 都當成空白新檔。
5. linked JSON 寫入也應使用 Promise chain（或等效單寫入佇列），確保後一份快照只能在前一份完成後寫入；錯誤處理不可讓佇列永久中斷。
6. 增加驗收案例：格式錯誤 JSON、合法但不相容 JSON、空白檔、有效舊備份、快速連續修改、寫入延遲／失敗；逐一比對原檔 SHA-256 與最終內容。

## 驗證狀態

- **已完成：** 核對 main、audit 分支、主程式 SHA；追查綁定按鈕、JSON 解析例外處理、linkedFileHandle 指派、syncDesktopDiskSave 寫入排程及 native save Promise chain。
- **靜態可確認：** handle 在來源驗證前即被指派；解析／辨識失敗後仍呼叫會寫入該 handle 的 syncDesktopDiskSave；linked JSON callback 無序列化佇列。
- **尚未驗證：** 實際瀏覽器檔案覆寫、檔案系統併發完成順序、Windows 桌面實機。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
