# v71 JSON 匯入與桌面存檔 Hydrate 結構驗證稽核

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
稽核方式：唯讀靜態流程追查；未修改產品程式。

## 結論一：一般 JSON 匯入將不相容物件視為空 Box，直接取代現有玩家資料（高風險）

`btn-io-confirm` 匯入流程會：
1. 對文字執行 `JSON.parse(raw)`。
2. 只拒絕 null、非物件及陣列。
3. 若 `parsed.box` 是物件就取它，否則把整個 parsed 當作 Box。
4. 呼叫 `sanitizeBoxData(boxSource)`。
5. 不論清理結果是否為空，直接執行 `userBox = cleaned`，再 `saveStorage()`。

`sanitizeBoxData()` 只保留 `AGENTS` 中存在且值為物件的角色鍵。故合法 JSON 但不含任何可識別角色鍵（例如 `{}`、`{"hello":"world"}`、其他應用程式的 JSON 物件），會得到空物件；接著直接取代現有 `userBox` 並保存。原 Box 資料可能因此被清空。

匯入功能本身可能允許玩家用空 Box 備份清空資料，因此不能把「清理結果為空」一律視為錯誤；真正缺口是沒有辨識備份結構／格式版本，也沒有在零筆有效角色時提供覆蓋確認或保護既有資料的選項。

## 結論二：桌面 hydrate 對任何可解析 JSON 都先標記讀取成功，缺少頂層 schema 驗證

`hydrateFromPywebview()` 取得 native save 後：
- `JSON.parse(raw)` 成功便立即設 `nativeSaveReadOk = true`。
- 只有 `data.box` 是物件時才更新 `userBox`；若缺少 box，便沿用目前瀏覽器的 `userBox`。
- `finally` 一律把目前 `userBox` 與 prefs 寫入 localStorage。
- 只要 `nativeSaveReadOk` 為 true，就呼叫 `syncDesktopDiskSave()`，把目前應用 payload 寫回 native save。

因此，可解析但不符合預期存檔 schema 的 JSON（例如只有其他應用欄位、缺少 box/prefs 的物件）會被當成 hydrate 成功，接著可能被目前瀏覽器狀態取代並寫回 native save。這是結構驗證不足與遷移保護缺口；實際 native 檔案覆寫仍待桌面實機驗證。

注意：`raw` 為空字串時目前程式也標記讀取成功並回傳，之後 finally 會以目前狀態初始化 native save。這可能是首次啟動的預期初始化流程，單獨不列為 Bug；需要與「非空但不相容 JSON」分開處理。


## 補充：Python native writer 的 schema gate 也僅驗證 root/box

本輪讀取 Builder 實際檔案：
`desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`，Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`。

- `_is_valid_player_save_dict(data)` 僅回傳 `isinstance(data, dict) and isinstance(data.get("box"), dict)`。
- `ApiController.write_save(payload)` 先要求 payload 是字串、可被 `json.loads` 解析，再呼叫上述 validator；通過就進入暫存檔、flush/fsync、`os.replace` 原子寫入。
- 因此 Python writer 雖然比完全不驗證好，但它只保護 JSON 語法、根節點 dict 與 box dict；不驗證 version/schemaVersion、box 內部角色鍵與欄位、prefs/teamSlots/notes/portraits 型別及完整性。
- 例如 `{"box":{}}`、`{"box":{},"prefs":"wrong-type"}` 仍符合目前 writer 的最低 gate。這是依實際 predicate 推導的接受條件，未在 Windows 實機呼叫 writer 做故障注入。
- 此項與本文既有「native hydrate parse 成功即標記成功」屬同一個完整存檔 schema/version gate 修正控制點，不另計獨立 Bug。前端 reader 與 Python writer 必須共用同一份契約，否則可能出現「前端以為成功、後端只做最低限度接受」的不一致。

建議修正方向補充：
1. 定義完整桌面 payload schema，並由 HTML reader、Python load/write、migration source/destination inspector 共用一致的版本與必要欄位規則。
2. writer 不應只驗證 box 是 dict；至少逐欄驗證 prefs/teamSlots、notes、portraits、語言與版本，且未知版本不得原子覆蓋現有檔案。
3. 對合法空 Box 的情境，仍需依正式格式標記辨識，不可以「box 是 dict」單獨推斷這是可信的完整存檔。

## 與 F-222 的區別

- F-222：綁定 JSON 檔案的讀取失敗／結構不相容後，仍將 handle 用於自動寫入；另有 linked JSON 寫入競態。
- 本文件：一般匯入會將不相容物件清理成空 Box 並取代目前資料；桌面 hydrate 對非空但不相容 JSON 缺少 schema 驗證，可能將瀏覽器狀態寫回 native save。
- 三者入口不同，應各自測試；不合併成單一 Bug 數。

## 建議修正方向（未執行）

1. 匯入前驗證備份 schema：辨識正式 Box-only 格式與完整備份格式；對未知格式拒絕匯入，不要把任意 JSON object 當作 Box。
2. 若格式有效但有效角色數為 0，顯示「此備份沒有可匯入角色，是否確定清空目前 Box？」確認後才覆蓋；取消時保留現有資料。
3. 若允許合法空 Box 備份，需明確版本／格式標記，避免與未知 JSON 混淆。
4. native hydrate 應在解析後驗證頂層 schema／版本及必要欄位；非空但不相容資料不得設 `nativeSaveReadOk=true)，也不得在 finally 後回寫原生檔。
5. 對舊版存檔提供明確 migration path；未知未來版本應保留原檔並提示，不可自動降版覆寫。
6. 驗收前後保存來源檔 SHA-256；測試空 Box 正式備份、未知 JSON、缺 box、缺 prefs、格式錯誤 JSON、舊版 schema、未來版本與一般有效備份。

## 驗證狀態

- **已完成：** 重新核對 main/audit 狀態及主程式 SHA；追查一般匯入按鈕、JSON parse、sanitizeBoxData、userBox 指派、saveStorage、pywebview hydrate 及 finally 回寫流程。
- **靜態可確認：** 匯入時任意可解析 object 可被轉成 cleaned Box 並覆蓋 userBox；native hydrate 只以 JSON.parse 成功作為 nativeSaveReadOk 的依據，缺少頂層 schema 驗證。
- **尚未驗證：** 瀏覽器匯入後資料實際清空、Windows native save 原檔覆寫與舊版遷移行為。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
