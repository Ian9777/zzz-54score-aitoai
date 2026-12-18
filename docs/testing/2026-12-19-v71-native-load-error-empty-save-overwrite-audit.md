# v71 native 存檔讀取失敗被誤判為空存檔稽核（F-232）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
檢查對象：
- `shared/app/ZZZ54Score_v70_Source.html`
- `desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`

性質：唯讀靜態稽核；只新增 audit 文件，不修改產品程式、Builder、BAT、EXE 或網站。

## 一、Repository 基準

- audit branch：`audit/w0-custom-state-flow-2026-12-18`
- 本輪開始核對：ahead 95、behind 2；68 個差異檔案全是 docs，non-docs empty。
- 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- 前一份 F-231 Blob SHA：`3f218c3a33249c25a40e945fe0f4cc1235796b8d`

## 二、F-232-A｜native load 的「不存在」與「讀取失敗」共用空字串回傳

### Python 實際流程

`ApiController.load_save()`：
- 若存檔存在，讀取文字並回傳。
- 若存檔不存在，函式最後回傳空字串 `""`。
- 若讀檔期間發生任何例外，記錄 `PY_LOAD_SAVE_ERR` 後同樣回傳 `""`。

因此 API 回傳值無法區分：
1. 確認沒有存檔（檔案不存在）。
2. 存檔存在但內容為空。
3. 因權限、磁碟／檔案系統錯誤或其他讀取例外而失敗。

### HTML 實際流程

`hydrateFromPywebview()`：
1. await `load_save()`，並設 6 秒 timeout。
2. 收到任何 falsy `raw`（包含空字串）時，直接設定 `nativeSaveReadOk = true` 並 return。
3. finally 一律把目前記憶體中的 `userBox` 與 prefs 寫回 localStorage。
4. 只要 `nativeSaveReadOk` 為 true，就呼叫 `syncDesktopDiskSave()`，將目前記憶體 payload 排入 native write queue。

### 風險情境

若玩家原本有 native 存檔，但啟動時讀檔遇到暫時性權限／I/O 錯誤：
- Python 把錯誤轉成空字串。
- HTML 把空字串當作「沒有舊存檔」且標記讀取成功。
- HTML 可能以啟動時從 localStorage 載入的舊資料，或空的初始記憶體資料，回寫覆蓋原 native 存檔。

這是一條可由靜態控制流程推導出的覆蓋風險；是否在特定 Windows 權限／I/O 故障條件實際重現，仍需故障注入測試。

## 三、判定與嚴重性

- **靜態確認：** Python 的「檔案不存在」與「讀取例外」都回傳 `""`。
- **靜態確認：** HTML 將空字串當成成功讀取，並在 finally 觸發 native 回寫。
- **靜態確認：** 此路徑不會顯示「桌面存檔讀取失敗」toast，因為 falsy raw 直接 return，沒有進入 catch。
- **風險：** native 原存檔可能被較舊的 browser/localStorage 狀態覆蓋；若 browser state 也空，存在更嚴重的資料清空風險。
- **獨立性：** 與 F-226 的「JSON parse 成功即視為讀取成功／版本 schema 未驗證」不同。F-232發生在 JSON parse 前，是 API 回傳契約把讀取錯誤偽裝成不存在。與 F-224 的 localStorage 損壞回寫也不同。

## 四、修正要求（未執行）

1. Python load API 必須明確回傳狀態，例如 `{status: "ok", exists: true, data: "..."}`、`{status: "not_found"}`、`{status: "error", code: "..."}`；不可用空字串同時表示不存在與讀取失敗。
2. 若讀取失敗，前端必須進入「保護模式」：禁止自動回寫 native、禁止把空資料當新存檔，提示玩家保留原檔並先匯出其他可讀來源。
3. 只有明確確認 `not_found`，且完成來源優先序判定後，才允許初始化新 native 存檔。
4. 空檔案必須視為損壞／格式錯誤，而不是不存在。
5. 讀取狀態、來源檔存在狀態、資料解析狀態、schema 驗證狀態、回寫狀態必須分開記錄。
6. 讀取失敗後不可自動以 localStorage 覆蓋 native；應提供人工選擇備份／復原路徑。

## 五、驗收矩陣（未執行）

| 案例 | Python API 預期 | HTML 預期 |
|---|---|---|
| 存檔不存在 | status=not_found | 不報讀取錯誤；依明確初始化政策處理 |
| 正常有效存檔 | status=ok + data | hydrate、schema 驗證後才標記可用 |
| 零位元組檔案 | status=error/corrupt | 不可當作無存檔；禁止自動覆蓋 |
| 權限拒絕 | status=error | 顯示讀取失敗；禁止 native write |
| 瞬時 I/O 例外 | status=error | 保留原檔；禁止自動 native write |
| load API timeout | 前端 timeout | 保護模式；不得標記 read success |
| JSON 語法錯誤 | status=ok raw + parse error，或 API 明確 corrupt | 保留原檔；不得回寫 |
| JSON 根節點／schema 不符 | status=ok raw + schema invalid | 保留原檔；不得回寫 |
| localStorage 比 native 新 | 兩來源均有效 | 依明確 revision／時間仲裁，不可盲目以任一方覆蓋 |
| native 不存在、localStorage 有資料 | not_found | 可依核准政策初始化，但必須保留 browser source |

## 六、與其他保存問題的關聯

- F-223／F-226：JSON schema/version gate；F-232是 load API 狀態契約與 parse 前覆蓋風險。
- F-224：localStorage 損壞／空值回寫；F-232可能把 localStorage 初始結果拿去覆蓋 native 原檔。
- F-227：localStorage/native 多來源載入與回寫仲裁；F-232是 native 讀取失敗被誤判為不存在的具體獨立分支。
- F-229：保存根因整合索引；本項應加入來源讀取失敗與自動回寫保護案例。
- F-231：保存失敗可觀察性及關閉前 flush；本項是啟動讀取階段的錯誤狀態，不重複計數。

## 七、驗證界線

- **已完成：** 重新讀取 Python `load_save()`、`write_save()`，HTML `hydrateFromPywebview()` 的讀取、空值分支、catch/finally 與 native 回寫條件。
- **靜態確認：** empty string 同時代表不存在與讀取例外；前端對 falsy raw 標記讀取成功並觸發回寫。
- **未執行：** Windows/pywebview 權限拒絕、檔案鎖定、I/O 例外、零位元組檔案故障注入。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8 均未修改；Google Sites 未操作；未發布網站。
