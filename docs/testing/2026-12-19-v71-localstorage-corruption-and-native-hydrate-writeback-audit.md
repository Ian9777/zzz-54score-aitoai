# v71 localStorage 損壞資料與桌面 hydrate 回寫風險稽核

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
稽核方式：唯讀靜態流程追查；未修改產品程式。

## 結論：localStorage Box JSON 解析失敗會靜默退回空物件；桌面 hydrate 可能把空狀態寫回 native save

啟動初始化流程：
1. 讀取 `localStorage.getItem(STORAGE_KEY)`。
2. 嘗試 `JSON.parse(...)`。
3. 解析失敗時 catch 直接設 `userBox = {}`，沒有保留原始字串、備份副本或顯示資料損壞警告。
4. 合法 JSON 但不是 object，或是 array，也會設成空物件。

單純瀏覽器啟動時，這段初始化本身沒有立即呼叫 `saveStorage()`，所以不能說載入當下已經覆寫原 localStorage；但程式會以空 Box 繼續運作，之後任何會執行 `saveStorage()` 的正常操作，都可能把空 Box 寫回 `STORAGE_KEY`，覆蓋原本損壞但仍可能可救援的字串。

桌面版另有更直接的回寫路徑：
- 若 pywebview `load_save()` 回傳空字串，hydrate 將 `nativeSaveReadOk = true` 後 return。
- finally 區塊仍會把目前 `userBox` 寫入 localStorage，並在 `nativeSaveReadOk` 為 true 時呼叫 `syncDesktopDiskSave()`。
- 若此前 localStorage Box JSON 已損壞，`userBox` 已被初始化為空物件；此時空 native save 被當成成功讀取，可能觸發將空 Box 寫入 native save。

空 native save 可能是首次啟動的正常初始化情境，因此不能一概視為錯誤；風險在於程式沒有區分「確定是新安裝／首次初始化」與「既有使用者資料損壞但 native load 回傳空值」的情況。

## 相關資料鍵

- Box：`zzz_v34_box_v1`
- prefs：`zzz_v34_prefs_v1`
- notes：`zzz_v34_notes_v1`
- portraits：`zzz_v34_portraits_v1`

notes 與 portraits 也在初始化時採取 parse 失敗後靜默改用空物件的模式。其後保存路徑需分別驗證；本文件不將它們直接計入 Box 覆寫結論。

## 與既有稽核的關係

- F-222：linked JSON 選取／驗證失敗後仍可能寫回來源檔，並有非序列化寫入競態。
- F-223：一般 JSON 匯入未知結構會被當成空 Box；native hydrate 對非空不相容 JSON 缺少 schema 驗證。
- 本文件：瀏覽器 localStorage 損壞後退回空 Box，與桌面空 native save 的 hydrate finally 回寫路徑交會。
- 不合併計算為同一入口；修正時應共用「保留原始資料、驗證成功才替換、明確初始化」原則。

## 建議修正方向（未執行）

1. parse 失敗時保留原始 localStorage 字串，不要立即把它視為可覆蓋的空資料。
2. 顯示可理解的資料損壞警告，提供先匯出／複製原始內容，再選擇恢復預設的流程。
3. 對合法但不符合 schema 的 object/array 同樣採保護策略；不要只以 JSON.parse 成功作為有效資料判準。
4. 桌面 hydrate 不應因 native 回傳空字串就無條件宣告讀取成功並回寫；應以首次安裝／明確初始化狀態區分空檔與讀取異常。
5. localStorage/native save 的任何覆寫前，先保留原值或建立可回復備份；失敗不得以空物件補寫。
6. 測試有效資料、格式錯誤字串、array、null、未知 object、空 native save、native timeout、native malformed JSON，並記錄 localStorage 與 native save 前後 SHA-256。

## 驗證狀態

- **已完成：** 重新核對 main/audit、主程式 SHA，追查 localStorage 四組資料鍵初始化、Box parse catch、saveStorage，以及 pywebview hydrate finally。
- **靜態可確認：** Box JSON parse 失敗／型別不符會靜默變成空物件；桌面 hydrate 的空 raw 分支標記成功，finally 會寫回目前 Box 並在成功旗標下同步 native save。
- **尚未驗證：** 真實瀏覽器 localStorage 損壞後的使用者操作覆寫、Windows 桌面空存檔與既有資料交會時的實際覆寫結果。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
