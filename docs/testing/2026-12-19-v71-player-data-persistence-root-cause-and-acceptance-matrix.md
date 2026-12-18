# v71 玩家資料保存跨路徑根因整合與修正驗收矩陣（F-229）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
桌面 Builder：`desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`  
性質：唯讀整合稽核；只新增文件，不修改產品程式、Builder、BAT 或網站。

## 一、Repository 基準與範圍

本輪重新讀取 main、audit 分支、主程式、Builder 與 F-227/F-228 文件。

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- main 與 audit 比較：audit ahead 92、behind 2；merge base `cbe7fb3cc7103749773ecb3d8c2656efff41a042`。
- compare 顯示 65 個差異檔案，均為新增 docs；沒有產品程式差異。
- v71 唯一主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`。
- Builder README 明確標示 Python 3.15.3 Preview 診斷線，未完成 Windows 建置與完整測試，不是可交付玩家的正式建置器。

## 二、整體結論

F-222～F-228 不是七個互不相關的資料遺失 Bug。它們集中在四個共同控制點：

1. **來源驗證不足：** JSON parse 成功或只含 dict box，就被視為可採用資料；未知 schema、未知 version、缺欄位及不相容格式沒有一致拒絕規則。
2. **讀取與寫回耦合：** hydrate 在未完整驗證前設定成功旗標，finally 又可能將目前記憶體組合狀態回寫 localStorage/native save。
3. **寫入缺乏跨來源協調：** linked JSON、native save、localStorage 各自寫入；部分非同步路徑沒有共同序列化或修訂版本仲裁。
4. **回復與資料範圍規格不足：** 搬遷目的檔替換後驗證失敗沒有自動復原；面板手動值與 W0 custom 是否納入完整存檔仍待產品決策。

不得將同一根因在不同入口重複計數。F-229 是整合索引與驗收規格，不新增獨立 Bug 數。

## 三、既有文件對照與去重

| 文件 | 已確認範圍 | 根因分類 | 去重處理 |
|---|---|---|---|
| F-222 | linked JSON 無效來源可能被綁定並覆寫；非同步寫入可能重疊 | 來源驗證、寫入序列 | 保留兩個不同子問題 |
| F-223 | 一般 JSON 匯入可將未知 object 清理成空 Box；native hydrate parse 成功即視為成功 | 來源驗證、讀取保護 | 與 F-226 同屬 schema gate，不重複計數 |
| F-224 | localStorage parse/型別錯誤後退回空物件；後續保存或 hydrate 可能寫回空狀態 | 損壞資料保護 | 與 F-223 的回寫風險交叉 |
| F-225 | Box-only 備份定位、完整 payload 欄位範圍、portrait 容量與 debounce 風險 | 備份範圍、寫入一致性 | Box-only 介面定位不是 Bug；容量需實機 |
| F-226 | payload 寫出 version v70，但 hydrate 不檢查 version/schema version | 來源驗證、版本遷移 | 與 F-223 合併為同一修正控制點 |
| F-227 | localStorage 先載入、native 逐欄覆蓋、finally 將混合狀態回寫；linked JSON 是獨立路徑 | 多來源仲裁 | 跨路徑矩陣，不另計一個資料遺失 Bug |
| F-228 | 搬遷備份、原子替換、hash/state 驗證；replace 後 hash mismatch 無自動回復 | 搬遷回復、schema gate | F-228-A 為獨立回復缺口；B 為操作風險；C/D 與 F-223/F-226 去重 |

## 四、修正依賴與不可顛倒的順序

### P0｜先定義資料契約（schema/version）

- 定義明確的 payload schema version，與產品顯示版本分開。
- 分別定義完整桌面存檔、Box-only 備份、分享快照及 linked JSON 的資料契約；不可把不同用途的格式混為一談。
- 每個欄位定義型別、必要性、預設值、合法範圍及未知欄位策略。
- 未知未來版本不得自動降級、清空或覆寫原始資料。
- 搬遷、JSON 匯入、native hydrate、linked JSON 讀取共用相同驗證規則。

### P0｜讀取、驗證、遷移、套用、回寫分離

- JSON.parse 成功只代表語法有效，不代表 schema 有效。
- 驗證完成前不得設定「讀取成功」旗標。
- 驗證失敗時保留原始 bytes／檔案，禁止以空物件替代後自動回寫。
- 舊格式須先轉成目前 schema 的暫存結果，通過驗證後才套用。
- 套用前保留可還原快照；回寫不得放在不區分成功／失敗的 finally 分支。

### P1｜搬遷原子性與回復

- 覆蓋前備份需驗證；備份失敗不得開始替換。
- replace 後 hash mismatch：有舊目的檔時自動驗證並還原備份；首次搬遷則隔離未驗證目的檔，保留來源。
- migration-state 寫入失敗需能在下次啟動辨識「目的檔已複製且 hash 驗證成功」，避免反覆要求覆蓋。
- 不刪除來源，除非未來另有正式決策與獨立確認流程。

### P1｜多來源一致性寫入

- linked JSON 寫入與 native save 寫入需各自序列化，且以共同 revision／generation 防止舊快照晚到覆蓋新資料。
- 每次寫入需區分 pending、success、failure；失敗不得被 UI 顯示成保存成功。
- 多來源衝突需有明確優先序，並保留衝突前快照；不能默默拼接後整包回寫。
- localStorage 也需納入版本與損壞保護，不可當作無條件可信的 fallback。

### P2｜玩家資料範圍決策

- 手動面板 `state.values` 是否屬於完整玩家存檔。
- W0 custom 是否保存，若保存，需以 agent／variant／engine 等識別隔離。
- teamSlots、notes、portraits、prefs、語言等欄位各自的匯出／匯入／同步範圍。
- 以上先形成產品決策，不可由稽核者擅自改變。

## 五、修正完成的驗收矩陣（未執行）

| 驗收案例 | 操作 | 必須成立的結果 |
|---|---|---|
| 合法完整存檔 | 匯入目前 schema 的完整 payload | 所有定義欄位正確還原；往返後資料等價 |
| 未知未來版本 | 匯入較新 schema version | 拒絕套用；原檔不變；不觸發自動回寫 |
| 舊版存檔 | 匯入已支援舊 schema | 經明確 migration 後完整驗證；原始備份保留 |
| JSON 語法錯誤 | 匯入截斷／錯誤 JSON | 顯示錯誤；現有玩家資料與來源檔不變 |
| 空物件／零有效角色 | 匯入 `{}` 或未知欄位 object | 不可靜默清空；若允許清空，須明確確認並顯示影響範圍 |
| localStorage 損壞 | 以錯誤 JSON 啟動 | 隔離損壞值；不以空資料自動覆寫原始內容 |
| native payload 缺欄位 | 載入部分 payload | 依正式契約拒絕或明確 migration；不得默默混合後回寫 |
| native load 失敗／逾時 | 模擬拒絕與晚到結果 | 保留現有資料；晚到結果不可越過狀態機寫回 |
| linked JSON 無效來源 | 選擇格式錯誤或不相容檔案 | 不綁定為有效來源、不寫入、不改動原檔 |
| linked JSON 快速連續保存 | 第一筆延遲、第二筆較新 | 最終檔案必須是最新 revision |
| native 與 linked 同時保存 | 兩來源同時寫入不同 revision | 有確定仲裁結果；舊 revision 不可覆蓋新資料 |
| 搬遷覆蓋成功 | 目的檔存在並確認覆蓋 | 備份 hash 正確；目的檔 hash 正確；來源保留 |
| 搬遷 replace 後 hash 失敗 | 在替換後注入讀回不符 | 自動還原並驗證備份；首次搬遷隔離目的檔；來源保留 |
| migration-state 寫入失敗 | 目的檔成功、state 失敗 | 下次啟動可辨識已驗證目的檔，不要求盲目覆蓋 |
| 保存容量／權限失敗 | 模擬磁碟滿、唯讀、權限拒絕 | UI 明確報失敗；不宣稱保存成功；舊檔保留 |
| 關閉前 debounce | 輸入後立即關閉 | 有明確 flush／完成保證，或提示尚未保存 |

## 六、實作前的停止條件

下列事項未完成前，不應開始大範圍修改產品程式：

1. schema/version 規格未定稿。
2. 完整存檔、Box 備份、分享快照的界線未定義。
3. 未知版本與損壞資料的保留策略未定義。
4. native／linked JSON 衝突時的權威來源與 revision 規則未定義。
5. 回復策略未定義，且沒有匿名化測試資料與故障注入計畫。

## 七、驗證界線與本輪狀態

- **已完成：** 重新核對 Repository compare、主程式 SHA、Builder SHA，並閱讀 F-227、F-228；將 F-222～F-228 合併為共同根因與驗收矩陣。
- **靜態確認：** 本文件的去重分類與修正依賴以既有稽核紀錄為基礎。
- **未執行：** 尚未修改產品 HTML／Builder／BAT；尚未執行瀏覽器、Windows、pywebview、linked JSON、故障注入或真實舊版備份測試。
- **未發布：** 未操作 Google Sites，未發布網站，未產生 EXE。
- **正式決策：** 本文件只提出修正依賴及驗收要求，不代表已批准任何產品行為變更。
