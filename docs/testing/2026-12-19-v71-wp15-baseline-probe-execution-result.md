# v71 WP-15 baseline probe：13 項合成測試執行紀錄

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
分支：`audit/w0-custom-state-flow-2026-12-18`  
測試來源：`docs/testing/2026-12-19-v71-wp15-baseline-probe.py`  
來源 Blob SHA：`f5469741a017bb43134abbd3554c9b1e05944185`  
Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`

## 1. 執行結果

<badge>13 / 13 PASS</badge>

已從 GitHub 讀取測試檔完整內容，並在隔離 Python 執行環境按該 Blob 的原始程式碼執行 unittest 測試案例。

- 執行：13 tests
- 通過：13
- 失敗：0
- 錯誤：0
- 執行時間：約 0.01 秒
- 依賴：Python 標準函式庫
- 測試資料：人工合成字串／dict；未讀取任何玩家存檔

**執行界線：** 本次是將已核對 Blob 的完整原始碼載入隔離 Python namespace 後執行 unittest；不是在 Windows 使用者電腦直接執行 Repository 路徑，也不是呼叫正式 Builder。此測試僅驗證測試檔本身所描述的 Python JSON／writer gate 行為。

## 2. 測試覆蓋

1. 完整 payload 可通過目前 writer gate。
2. Box-only payload 也可通過目前 writer gate。
3. 缺少 version 仍可通過。
4. 缺少 prefs 仍可通過。
5. 未知 root 欄位仍可通過。
6. array root 被拒絕。
7. null box 被拒絕。
8. array box 被拒絕。
9. malformed JSON 被 parser 拒絕。
10. Python 標準 json loader 接受 NaN extension，且目前 gate 仍接受。
11. strict JSON probe 拒絕 NaN。
12. strict JSON probe 拒絕 Infinity。
13. strict JSON probe 接受標準 JSON null。

## 3. 對正式 Builder 的靜態對照

本輪重新讀取正式 Builder：

`desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`

Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`

靜態確認：
- `_is_valid_player_save_dict(data)` 實際條件正是 root 為 dict 且 `data.get("box")` 為 dict。
- `write_save()` 使用標準 `json.loads(payload)`，再呼叫上述 gate。
- 因此測試中的寬鬆 root/schema gate 與 NaN 接受行為，與目前 Builder 相關程式相符。

## 4. 發現與判讀

- 目前 Writer gate 只能證明最外層容器形狀，不足以證明 payload 是完整桌面存檔。
- 缺少 version、prefs、未知欄位不會被目前 gate 擋下；是否應拒絕仍須依正式 schema 決策。
- Python `json.loads` 預設接受 NaN／Infinity 等非標準常數；這是 Python 解析器行為，不能直接推論所有入口都會接受同一輸入。
- Box-only 匯出與完整桌面 payload 是不同用途，不能僅因目前 writer gate 都接受，就視為同一格式。

## 5. 尚未驗證

- 未直接執行正式 Builder 的 `write_save()`，避免觸及任何使用者資料或檔案系統。
- 未執行 HTML／瀏覽器端對照測試。
- 未執行 Windows／pywebview 實機測試。
- 未核定 schemaVersion、舊版相容、未知欄位及空 Box 政策。
- 本次 13 項 PASS 不代表 WP-15 完成，也不代表產品存檔流程驗收通過。

## 6. 後續

1. 擴增欄位級合成 fixture，覆蓋 prefs、notes、portraits、teamSlots。
2. 分別測試 JSON 語法層與 schema／語意層，不把 parser pass 當成 schema pass。
3. 等待負責人核定格式政策後，才把候選 strict validator 轉為跨入口契約。
4. 正式產品程式仍保持唯讀，任何修改須另行核准。
