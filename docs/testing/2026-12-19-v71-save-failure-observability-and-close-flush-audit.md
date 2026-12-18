# v71 保存失敗回報、關閉前 flush 與佇列生命週期稽核（F-231）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
檢查對象：
- `shared/app/ZZZ54Score_v70_Source.html`
- `desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`

性質：唯讀靜態稽核；只新增文件，不修改產品程式、Builder、BAT 或網站。

## 一、Repository 基準

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit：`audit/w0-custom-state-flow-2026-12-18`，ahead 94、behind 2。
- compare：67 個差異檔案，全部是 docs；non-docs empty。
- v71 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`。

## 二、F-231-A｜native save 失敗有警告，但沒有可供 UI 確認的持久化結果

### 靜態證據

HTML 的 `syncDesktopDiskSave()`：
1. 先將目前 payload 序列化。
2. 把 `nativeApi.write_save(payloadStr)` 加入 `desktopDiskSaveChain`。
3. 回傳 `false` 時轉成 rejected Promise。
4. catch 顯示「桌面本機存檔失敗，請立即匯出 JSON 備份」。
5. catch 沒有重新 throw，也沒有回傳可供呼叫端等待的成功／失敗狀態；chain 會以已處理的 Promise 繼續。

Python `write_save()`：
- 非字串、JSON parse 失敗、根節點或 box schema 不符會回傳 False。
- 寫入例外也回傳 False。
- 成功時使用 `_save_lock`、同目錄暫存檔、flush/fsync、os.replace。

### 判定

- **已確認：** 寫入失敗會產生 toast 警告；Python API 有明確 bool 結果。
- **已確認：** HTML 把失敗 catch 成 toast 後，不把失敗狀態交給觸發保存的操作，也沒有提供 awaitable flush/status API。
- **風險：** 玩家無法在關閉前透過程式化狀態確認「最新版本已成功落盤」；警告出現後若玩家忽略或 toast 消失，資料仍可能只存在記憶體／部分瀏覽器儲存。
- 不可將此描述成「失敗完全沒有警告」；正確問題是有警告但缺少可驗證、可等待、可重試的保存狀態。

## 三、F-231-B｜linked JSON debounce 寫入沒有 flush 或可等待完成的出口

### 靜態證據

`syncDesktopDiskSave()` 對 linked JSON：
- 每次更新先 clearTimeout 舊 timer，再設定 250ms timer。
- timer callback 才呼叫 `linkedFileHandle.createWritable()`、`write()`、`close()`。
- 成功／失敗只更新內部 warning flag 並顯示 toast。
- 沒有回傳該 async 寫入 Promise，也沒有提供 flush 函式讓呼叫端等待。
- 若在 250ms timer 尚未觸發時頁面／WebView 結束，該次 linked JSON 寫入不會開始。
- 若寫入已開始但程式／頁面被終止，無法由靜態程式保證 close 已完成。

### 判定

**靜態可確認 debounce callback 沒有 flush／await 出口。**  
關閉前實際是否有足夠時間完成寫入，需用瀏覽器與 WebView 實機測試；不能只憑靜態碼宣稱每次關閉必然遺失。

## 四、F-231-C｜未找到明確的關閉前保存屏障

在完整主程式 HTML 中搜尋下列事件／機制：
- `beforeunload`
- `pagehide`
- `visibilitychange`
- `desktopDiskSaveChain` 的關閉前 await／flush
- linked JSON timer 的關閉前 flush

未找到將 native queue 與 linked-file timer 一起排空的關閉屏障。

Builder Python 的 pywebview Window event 註冊目前可見 `shown`、`loaded`，沒有看到 `closing`／`closed` 事件處理來要求前端先 flush。主程式在 `webview.start()` 返回後記錄 clean exit，但沒有呼叫保存佇列排空 API。

### 判定

- **靜態確認：** 目前可見的前端與 Python 生命週期程式沒有保存 flush handshake。
- **限制：** OS 強制終止、工作管理員結束、斷電本來就不能保證執行 unload；正確設計應採即時保存、可觀察狀態、明確關閉確認，而非只依賴 unload 事件。

## 五、重要補充：native queue 與 linked timer 的錯誤處理不同

- native queue：catch 後 toast 並吞掉錯誤，後續 queue 可繼續；但呼叫端無法得知該筆失敗。
- linked JSON：獨立 250ms timer；沒有和 native queue 共用順序，也沒有可等待的完成狀態。
- 因此「native save 成功」不能代表「linked JSON 也成功」；反之亦然。
- localStorage 寫入是同步呼叫，但失敗只透過共用 warning toast 提示；沒有每欄位持久化結果紀錄。

## 六、修正要求（未執行）

1. `syncDesktopDiskSave` 應回傳包含 native 與 linked JSON 結果的 Promise／結果物件，分開記錄每個目的地的 revision、pending、success、failure。
2. 增加 `flushAllSaves()`：取消並立即執行尚未觸發的 linked JSON timer，等待 linked JSON write/close，並等待 native save chain。
3. 不可把 catch 後吞錯的 Promise 當成成功；保留錯誤狀態，允許明確重試。
4. UI 應顯示「保存中／已保存／保存失敗」及最後成功時間或 revision；不同目的地分開顯示。
5. 正常關閉應有 pywebview closing handshake：暫停新編輯／保存、flush 所有目的地、收到完成確認後才允許關閉；逾時則提示玩家取消關閉或確認風險。
6. 不可把 beforeunload 當唯一保存保證；每次變更仍需即時保存並保留可恢復資料。
7. 若 native save 成功但 linked JSON 失敗，或相反，必須清楚顯示部分成功，不能只顯示單一「已保存」。

## 七、驗收矩陣（未執行）

| 案例 | 測試方式 | 通過條件 |
|---|---|---|
| native API 回傳 False | mock write_save=False | UI 狀態為失敗；flush 回傳失敗；可重試 |
| native API 拋出例外 | mock Promise reject | 不被轉成成功；後續 queue 不會錯誤標記前一筆成功 |
| linked timer 尚未觸發即關閉 | 更新後 50ms 關閉 | 正常關閉流程先 flush，檔案含最新 revision |
| linked write 執行中關閉 | 延遲 write/close | 關閉等待完成或明確顯示逾時，不默默放行 |
| native queue 尚有兩筆 | 第一筆延遲、第二筆新資料 | flush 等待兩筆；最後落盤是最新 revision |
| native 成功、linked 失敗 | linked 權限拒絕 | UI 分開顯示部分成功；可只重試失敗目的地 |
| linked 成功、native 失敗 | native 回傳 False | UI 分開顯示部分成功；不可宣稱全部保存成功 |
| 正常關閉 | 點擊視窗關閉 | closing handshake 等待 flush 完成 |
| 強制終止 | 工作管理員終止／斷電模擬 | 不宣稱可保證；檢查最近一次已成功落盤的 revision 可恢復 |

## 八、與既有稽核去重

- F-220：team slider 變更未觸發保存；F-231 是已觸發保存後的回報與關閉生命週期，不重複。
- F-222：linked JSON 寫入競態；F-231 聚焦 debounce flush 與失敗可觀察性。
- F-225：portrait 容量及保存不一致；F-231 補充多目的地部分成功語意。
- F-227：多來源合併／回寫優先序；F-231 是寫入完成與關閉屏障。
- F-229：已列出保存容量／權限失敗案例；F-231 補上可等待結果與關閉前 flush 規格。

## 九、驗證界線

- **已完成：** 重新閱讀 HTML 的 `syncDesktopDiskSave`、`saveNotes`、`savePortraits`、`savePrefs`、`saveStorage`；Python 的 `write_save`、pywebview event 註冊及 `webview.start` 退出流程。
- **靜態可確認：** native catch 吞掉失敗狀態但顯示 toast；linked JSON debounce 無 flush Promise；未找到關閉前 flush handshake。
- **未執行：** 尚未做瀏覽器／Windows／pywebview實機測試、延遲寫入測試、強制終止測試。
- **未修改：** 產品 HTML、Builder、BAT、v70 FIX8 均未修改；Google Sites 未操作；未發布網站；未產生 EXE。


## 十、F-231-D 補充｜localStorage 失敗警告在工作階段內不會復位

### 靜態證據（本輪補查）

- `storageBlockedWarned` 在初始化時設為 `false`。
- `warnStorageWriteFailure()` 一旦進入，若旗標已為 true 就立即 return；首次警告後會將旗標設為 true。
- 全檔未找到任何將 `storageBlockedWarned` 重設為 false 的成功寫入路徑。
- 對照同一區域的其他目的地：`desktopDiskSaveWarned` 在 native write 成功後會復位；`linkedFileSaveWarned` 在 linked JSON write 成功後也會復位。

### 判定

若 localStorage 曾發生一次寫入失敗，警告出現後即使稍後儲存空間／權限恢復，之後再次發生寫入失敗，`warnStorageWriteFailure()` 仍會因旗標維持 true 而靜默返回。這不直接證明資料必然遺失，但會使同一工作階段後續的保存故障失去再次提醒，降低玩家察覺資料未保存的機會。

- **性質：** 保存失敗可觀測性／警告生命週期缺口。
- **去重：** 納入 F-231 的保存失敗回報範圍，不新增獨立 Bug 編號；不與 F-232 的 native load 空字串問題混算。
- **修正方向（未執行）：** 若採用一次性 toast，應在一次成功的 localStorage 寫入後復位；更完整作法是記錄各 storage key 的最後成功／失敗狀態，並讓 UI 顯示持續性狀態，而非只靠單次 toast。

### 驗證界線

- **靜態確認：** 旗標初始化、首次設值、早退條件，以及全檔沒有成功後復位的程式路徑；native／linked 警告旗標則有成功後復位。
- **未執行：** 尚未在瀏覽器以 quota／權限故障注入方式測試「失敗→恢復→再次失敗」的 toast 行為。
- **未修改：** 只更新本稽核文件；產品 HTML、Builder、BAT、EXE、v70 FIX8 與 Google Sites 均未修改。
