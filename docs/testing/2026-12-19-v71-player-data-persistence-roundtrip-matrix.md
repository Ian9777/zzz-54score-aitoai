# v71 玩家資料保存／匯出／匯入路徑矩陣（F-218～F-225 交叉整理）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：既有稽核交叉整理與路徑核對；不是產品修改。

## 一、資料類別與保存位置

| 資料 | 瀏覽器 localStorage | 完整桌面 payload | Box JSON 匯出 | 一般 Box JSON 匯入 |
|---|---|---|---|---|
| Box 角色持有／練度 | `STORAGE_KEY` | 有 | 有 | 有 |
| 角色備註 notes | `NOTES_KEY` | 有 | 不含 | 輸入 JSON 有 notes 才更新 |
| 自訂頭像 portraits | `PORTRAITS_KEY` | 有 | 不含 | 輸入 JSON 有 portraits 才更新 |
| 偏好 prefs | `PREFS_KEY` | 有 | 不含 | 不套用 |
| 隊伍 teamSlots | prefs | prefs | 不含 | 不套用 |
| 手動面板 state.values | 不保存 | 不保存 | 不含 | 不套用 |
| W0 custom／tier state | 不完整 | 不保存 | 不含 | 不套用 |

Box JSON 匯出介面明確稱為「Box 備份」，說明保存角色練度與影畫／音擎資料；因此它不是完整桌面資料備份。不能把它未包含 notes、portraits、prefs、teamSlots 直接當成匯出功能 Bug，但應避免使用者誤以為它能完整搬移所有設定。

## 二、匯入與回復行為

1. Box JSON 匯入成功後會替換 Box；若輸入 JSON 同時包含 notes 或 portraits，才會分別更新這兩類資料。未提供的欄位沿用目前記憶體值。
2. Box JSON 匯入不套用 prefs、teamSlots、語言等設定；與目前 Box-only 匯出定位一致。
3. 完整桌面 payload 包含 box、notes、portraits、prefs，但 F-219 已確認 linked-file hydration 路徑漏掉 portraits 還原。
4. pywebview native hydrate 會依欄位是否存在逐項還原 box、notes、portraits、prefs；若欄位缺失會沿用目前記憶體值，而非將缺欄位視為明確空值。這可能造成新舊狀態混合，應納入 schema/version migration 規格。
5. 手動面板 `state.values` 未納入完整桌面 payload，啟動時依選定角色／變體重新建立；目前視為持久化範圍待產品決策，不擅自升格為 Bug。
6. W0 custom 與 tier 設定未納入完整桌面 payload，已有 F-170/F-219/F-218 等紀錄，修正時應共用同一資料模型，不重複計數。

## 三、備註與頭像保存觀察

- notes 每次輸入以約 220ms debounce 後呼叫 `saveNotes()`；小窗備註輸入則每次 input 呼叫 `saveNotes()`。
- portraits 讀取後經 `sanitizePortraitsData`，只保留已知角色 ID、data:image 字串且長度小於 2,200,000 的項目。
- portraits 總 JSON 長度超過 3,500,000 時，`savePortraits()` 會提示容量過大並略過 localStorage 寫入，但仍呼叫 `syncDesktopDiskSave()`；因此桌面 native payload 可能仍保存較大的頭像集合，而瀏覽器 localStorage 沒有同步成功。此為跨儲存目標一致性差異，實際容量及 native 寫入成功需實機測試，不直接判資料遺失。
- notes／portraits 初始化 parse 失敗或型別不符時會靜默退回空物件；F-224 已記錄其與桌面 hydrate 回寫交會的風險。

## 四、修正依賴順序建議（未執行）

1. **先建立共同資料驗證與版本規格：** Box、notes、portraits、prefs、teamSlots 分別定義 schema、版本、空值語意與 migration。
2. **再修復所有讀取保護：** localStorage、native save、linked JSON、一般匯入；驗證失敗時保留原始資料，不得自動回寫空狀態。
3. **再修復寫入一致性：** linked JSON 寫入序列化、notes debounce 收尾、portrait quota 與 native/localStorage 雙目標一致性。
4. **再補齊資料搬移：** linked-file hydration 還原 portraits；明確區分 Box-only 匯出與完整備份匯出。
5. **最後才處理偏好與遊戲狀態：** W0 custom、teamSlots、state.values 是否跨工作階段保存需先有正式決策，不在稽核階段自行改變產品行為。

## 五、相關稽核索引

- F-218：W0 值 0 被 `Number(value)||1` 回退。
- F-219：linked-file hydration 漏 portraits；W0 custom／手動面板保存範圍。
- F-220：隊伍滑桿變更未保證存檔。
- F-221：角色／變體切換無提示覆蓋手動面板。
- F-222：linked JSON 無效來源覆寫及非序列化寫入。
- F-223：一般 JSON 匯入未知結構可能清空 Box；native schema 驗證不足。
- F-224：localStorage 損壞退回空資料及 native hydrate 回寫風險。

## 六、驗證界線

- **已完成：** 重新讀取主程式並核對 notes／portraits sanitizer、saveNotes/savePortraits、完整桌面 payload、Box-only 匯出與一般匯入欄位。
- **靜態可確認：** Box-only 匯出不包含 notes/portraits/prefs；完整桌面 payload 包含 box/notes/portraits/prefs；一般匯入只更新有提供的 notes/portraits，不套用 prefs；notes debounce 與 portrait quota 分支如上。
- **尚未驗證：** 不同瀏覽器／桌面環境下的實際儲存容量、寫入完成時序、頁面關閉時 debounce 是否完成、native 與 localStorage 資料一致性。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
