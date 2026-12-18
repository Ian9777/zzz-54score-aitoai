# v71 舊版存檔搬遷後驗證與失敗回復稽核（F-228）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
桌面後端檢查對象：`desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`  
Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`  
性質：唯讀靜態追查；只新增稽核文件，不修改產品程式、Builder 或 BAT。

## 一、Repository 狀態與檢查範圍

本輪重新讀取 GitHub：
- `main` HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`。
- `audit/w0-custom-state-flow-2026-12-18` HEAD：`620ee4e71a1312ae5e681bb442b7825bccae7076`。
- compare：audit ahead 91、behind 2；merge base `cbe7fb3cc7103749773ecb3d8c2656efff41a042`。
- v71 唯一主程式在 main 的 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。
- 桌面 Builder 在 main 可讀取，且是 Python 3.15.3 Preview 診斷線；`desktop/README.md` 明確說明尚未完成 Windows 建置及完整測試，不可宣稱為正式可用建置器。
- compare 的差異檔案均為 audit 文件；產品主程式沒有被本輪修改。

## 二、舊版 LOCALAPPDATA → portable 搬遷實際順序

1. portable 模式的舊來源固定取自 `%LOCALAPPDATA%\\ZZZ-54Score\\zzz-54score-save.json`；portable 目的檔為 EXE 目錄下 `ZZZ-54Score-Data\\zzz-54score-save.json`，migration state 同在目的資料目錄。
2. 啟動時 `get_runtime_info()` 呼叫 `evaluate_legacy_migration_status()`，檢查來源、目的檔與 migration-state；只有 portable 模式才提供舊版搬遷入口。
3. 狀態判斷只有在來源 SHA-256、正規化目的路徑、目的檔實際 SHA-256、目的檔 JSON 結構四者都吻合紀錄時，才回報同一來源已搬遷。來源變動、目的路徑不同或目的內容 hash 不同會重新提供搬遷選項。
4. 前端先呼叫 `migrate_legacy_save(false)`。目的檔已存在時，後端回傳 `destination_exists`；前端要求使用者明確確認，並告知先為目前 portable 存檔建立可驗證備份、來源 LOCALAPPDATA 原檔保留。取消則停止，不覆蓋。
5. 使用者確認後，前端再呼叫 `migrate_legacy_save(true)`。後端先讀取來源 bytes、解析 UTF-8 JSON，要求根節點為 dict 且 `box` 為 dict；通過才計算來源 SHA-256。
6. 若目的檔存在且 overwrite=True，先以時間戳及序號建立不覆蓋既有備份的檔名，將舊目的檔 bytes 寫入備份，並驗證備份 SHA-256。
7. 再把來源 bytes 寫到目的檔同目錄暫存檔，flush、fsync，使用 `os.replace` 替換目的檔，最後重新讀取目的檔核對 SHA-256。
8. 目的檔寫入與 SHA-256 核對成功後，才寫 migration-state.json。state 記錄來源路徑/hash、目的路徑/hash、完成時間及備份路徑；state 寫入同樣採暫存檔、fsync、replace、讀回 hash。
9. 搬遷成功時回傳 `copied_verified`；目的檔已複製驗證但 state 寫入失敗時回傳 `copied_but_state_write_failed`，保留來源、備份及 hash。前端會顯示專用訊息，仍嘗試 hydrate，再刷新 runtime banner。
10. 一般成功後前端呼叫 `hydrateFromPywebview()`。來源檔沒有刪除或清理程式；整個搬遷流程是複製，不是搬走。

## 三、確認具備的保護

- 來源不存在：拒絕搬遷。
- 來源 JSON 格式錯誤，或根節點不是 object／沒有 dict 型別的 box：拒絕搬遷，來源保留。
- 目的檔已存在而未明確確認：拒絕覆蓋。
- 覆蓋前：先建立目的檔備份並驗證 SHA-256；備份失敗時在進入目的檔複製前中止。
- 寫入使用同目錄暫存檔、flush、fsync、os.replace，避免直接以半份內容覆蓋目標。
- migration-state 寫入失敗會被辨識為獨立狀態，不會謊報完整搬遷成功；來源與備份保留。
- 不會刪除舊版 LOCALAPPDATA 來源檔。
- 目的檔存在但不是可解析且具 dict box 的 JSON 時，runtime banner 會顯示復原警告，並拒絕自動覆蓋。

## 四、仍存在的風險／缺口

### F-228-A｜目的檔替換後的 SHA-256 驗證失敗，沒有自動回復（靜態可確認）

`_atomic_write_verified_bytes()` 的順序是先 `os.replace(temp, target)`，再讀取 target 計算 SHA-256。若替換已發生、但替換後讀回 hash 不符，函式才拋出 IOError。呼叫端將其轉成 `sha256_mismatch`，但沒有把先前備份自動還原，也沒有在首次搬遷（原本沒有目的檔、因此沒有備份）時移除／隔離驗證失敗的目的檔。

這表示「寫入後 hash 驗證失敗」不等於「目的檔仍維持舊內容」。覆蓋模式有備份可人工復原，但程式不會自動還原；首次搬遷沒有舊目的檔備份。來源仍保留。

判定：這是搬遷失敗回復流程的獨立缺口。尚未在真實磁碟故障或受控錯誤注入下重現，不宣稱已造成玩家資料損失。

### F-228-B｜migration-state 寫入失敗後，已複製目的檔仍可能再次要求搬遷（靜態可確認）

目的檔已複製並驗證成功、但 migration-state 寫入失敗時，前端仍 hydrate；由於沒有成功 state 記錄，下一次啟動的狀態檢查無法證明「同一來源已搬遷」，因此仍可能顯示搬遷入口。若目的檔存在，使用者會再次看到覆蓋確認；再次覆蓋前會再建立備份。

此流程保留資料，但重複提示可能讓使用者誤以為第一次失敗，進而再次操作。前端已有專用提示，仍未建立可在 state 寫入失敗後可靠辨識已驗證複製的替代紀錄。

判定：屬於可恢復性／操作體驗風險，非已證實資料遺失 Bug。

### F-228-C｜搬遷 schema gate 只驗根節點與 box，不是完整 payload schema（靜態可確認）

`_is_valid_player_save_dict()` 只要求 dict 根節點及 dict 型別的 `box`。其他欄位（version、prefs、notes、portraits、teamSlots 等）沒有在搬遷前完整驗證。這與 F-223／F-226 已記錄的完整 hydrate schema/version gate 不足相連，不另計為第二個資料遺失 Bug。

因此「搬遷通過驗證」目前只能解讀為最小結構與位元組一致，不可解讀為完整 v71 schema 相容或所有玩家資料欄位均可正確還原。

### F-228-D｜搬遷成功後的 hydrate 仍受既有 native hydrate 寬鬆規則影響（跨項目）

前端在 `copied_verified` 後呼叫 hydrate；而目前唯一主程式 hydrate 仍有 F-223／F-226 記錄的 parse 成功即設成功旗標、缺欄位沿用記憶體狀態及 finally 回寫路徑。搬遷後複製位元組正確，不代表 hydrate 已完成完整 schema 驗證或所有欄位完整恢復。

此項屬 F-223／F-226 同根問題，不重複計數。

## 五、搬遷中斷／失敗情境矩陣

| 情境 | 靜態程式預期 | 狀態 |
|---|---|---|
| 來源不存在 | 回傳 legacy_not_found；不寫目的檔 | 已讀碼確認 |
| 來源 JSON 格式錯誤／缺 dict box | 拒絕；保留來源 | 已讀碼確認 |
| 目的檔存在、使用者取消 | 不進行覆蓋 | 已讀碼確認 |
| 目的檔存在、覆蓋前備份成功 | 備份先寫入並驗 hash，再寫目的檔 | 已讀碼確認 |
| 備份寫入或驗證失敗 | 尚未進行目的檔複製；前端顯示失敗 | 流程靜態推導，未注入故障 |
| 暫存檔寫入／replace 前失敗 | 目的檔原內容應維持；來源保留 | 依流程推導，未注入故障 |
| replace 已發生、讀回 hash 不符 | 回傳 sha256_mismatch；沒有自動還原備份 | 已讀碼確認缺口，未實機重現 |
| 目的檔 hash 成功、state 寫入失敗 | 回傳 copied_but_state_write_failed；保留來源與備份；前端仍 hydrate | 已讀碼確認 |
| 搬遷成功後再次啟動 | 只有來源 hash、目的路徑、目的 hash及目的結構均吻合 state 才判定已搬遷 | 已讀碼確認 |
| 搬遷成功後來源更新 | source_changed，重新提供搬遷入口 | 已讀碼確認 |
| 搬遷後 hydrate 遇到不相容欄位 | 仍受現行寬鬆 hydrate 與 finally 回寫影響 | F-223／F-226交叉，未實機 |
| 搬遷來源清理 | 程式沒有刪除來源；保留舊檔 | 已讀碼確認 |

## 六、修正依賴順序（僅建議，未執行）

1. **完整 schema/version gate：** 搬遷與 hydrate 共用清楚的 payload schema 定義；最小 `box` 檢查不得標示為完整相容。
2. **讀取保護：** 未通過 schema/version 驗證前，不得設定 hydrate 成功旗標或觸發整包回寫。
3. **遷移原子性與回復：** 替換後 hash 驗證失敗時，若有備份應自動驗證並還原；首次搬遷則隔離失敗目的檔並保留來源，不能把未驗證檔當正常存檔。
4. **state 可恢復性：** state 寫入失敗後，提供可驗證的「目的檔已複製」恢復辨識方式，避免下一次啟動重複要求覆蓋。
5. **一致性寫入：** 搬遷、native save、linked JSON 需有一致的版本／寫入序列策略，接續 F-222／F-227。
6. **資料範圍決策：** 最後才處理手動面板 `state.values` 與 W0 custom 持久化範圍；不在本輪擅自決定。

## 七、驗證界線

- **已完成：** 讀取目前 main 的 Python Builder、前端搬遷 UI、runtime status、migration state 與寫入流程；取得實際 Python 後端，不再只依前端 API 名稱推測。
- **靜態可確認：** 搬遷來源與目的路徑、最小 schema gate、覆蓋確認、備份、原子替換、SHA-256、state 寫入、來源保留、失敗回傳與 hydrate 呼叫順序。
- **未執行：** 未在 Windows 執行 Builder／EXE；未使用真實玩家存檔；未做磁碟空間不足、權限拒絕、replace 後 hash mismatch、state 寫入失敗、程序強制中斷等故障注入；未驗證真實舊版資料跨版本完整性。
- **未修改：** 未修改 v71 主程式 HTML、Python Builder、BAT、v70 FIX8；未操作 Google Sites；未發布網站；未產生或交付 EXE。

## 八、與既有稽核的關係

- F-222：linked JSON 無效來源覆寫與非序列化寫入競態。
- F-223：JSON 匯入與 native hydrate 缺完整 schema gate。
- F-224：localStorage 損壞與 native hydrate 回寫風險。
- F-226：產品版本標記未成為 hydrate 相容性 gate。
- F-227：多來源資料混合及回寫優先序。
- F-228：補查舊版 LOCALAPPDATA → portable 搬遷後端；新增「目的檔替換後驗證失敗不自動回復」缺口，並記錄 state 寫入失敗後重複搬遷提示風險。F-228-C／D與既有 schema/hydrate 問題交叉，不重複計數。
