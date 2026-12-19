# v71 P0 玩家資料保護執行順序與驗收細化

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
依據：docs/planning/2026-12-19-v71-correction-work-package-register.md  
性質：唯讀規劃文件；不授權修改產品程式。

## 1. 目的與範圍

本文件把修正總表中的 9 個 P0 工作包（WP-15～WP-22、WP-24）拆成可執行順序、前置決策、受影響流程與驗收案例。這是實作前規格細化，不代表已修正或已通過測試。

目前主要風險是多種來源狀態被混為一談：語法正確但 schema 不相容；檔案不存在與讀取失敗共用空字串；損壞資料被替換成空物件；未驗證的 linked JSON handle 已進入寫入路徑；多個來源各自寫入且缺少共同 revision；teamSlots 非數值欄位進入計分並傳播 NaN；關閉前沒有可等待的全目的地 flush。

## 2. P0 工作包與依賴關係

| 順序 | 工作包 | 主要控制點 | 前置條件 | 完成定義 |
|---|---|---|---|---|
| 1 | WP-15 完整 payload schema／schemaVersion | HTML payload builder/hydrate、Python load/write、migration validator | 核定格式用途及欄位契約 | 各讀寫端採同一 schema；未知版本不會被當成目前版本 |
| 2 | WP-19 native load 狀態區分 | Python ApiController.load_save()、HTML hydrateFromPywebview() | WP-15 驗證結果介面 | ok/not_found/error/corrupt 不再共用空字串；error/corrupt 不觸發自動回寫 |
| 3 | WP-17 localStorage 損壞隔離 | Box/prefs/notes/portraits 初始化及保存路徑 | 資料損壞狀態與恢復策略 | 原始字串保留；未確認恢復前不得以空物件覆寫 |
| 4 | WP-16 一般 JSON 匯入保護 | btn-io-confirm、sanitizeBoxData()、匯入確認流程 | WP-15 格式辨識；空 Box 政策 | 未知 object 不再默默變成空 Box 並取代現有資料 |
| 5 | WP-20 linked JSON 綁定前驗證 | btn-bind-local-save、linkedFileHandle、linked read/bind | WP-15 格式契約 | 驗證成功前不啟用正式 handle、不排程寫入 |
| 6 | WP-22 teamSlots 共用 sanitizer | localStorage prefs、native hydrate、linked bind、share decoder | WP-15 欄位契約；舊格式相容規則 | 所有入口得到一致、有限且範圍正確的 teamSlots |
| 7 | WP-18 多來源 revision 仲裁 | localStorage、native、linked JSON hydrate/save | WP-15 schema；WP-19 狀態模型 | 不再逐欄混合不同來源後無條件整包回寫；衝突結果可追溯 |
| 8 | WP-21 linked JSON 寫入序列 | linked JSON async write callback | WP-18 revision/generation 定義 | 最後落盤內容是最新成功 revision；錯誤可見且可重試 |
| 9 | WP-24 全目的地保存狀態與關閉 flush | native Promise chain、linked timer、pywebview lifecycle | WP-18/21 revision 與結果模型 | 可等待 native、linked JSON 寫入完成；正常關閉有明確 flush handshake |

WP-15 必須先於大範圍資料保存修改。WP-18 的權威來源／衝突政策未決前，不應做自動跨來源覆寫。WP-16 的空 Box 清空政策未決前，不應把合法空備份直接拒絕或自動套用。

## 3. 建議共用資料契約（待負責人核定）

### 3.1 格式必須分開

| 格式 | 已知現況 | 不可混淆之處 |
|---|---|---|
| 完整桌面 payload | version/savedAt/lang/box/notes/portraits/prefs | 現有 version:'v70' 沒有成為讀取 gate；未見獨立 schemaVersion |
| Box-only JSON | 只序列化 userBox | 不含 teamSlots、notes、portraits、prefs，不是完整備份 |
| 分享快照 | v/view/box/team，Box 縮減欄位 | 不是完整桌面 payload；decoder 目前有寬鬆 Number coercion |
| linked JSON | 可綁定完整 payload，也可能遇到非預期 JSON | 必須先辨識格式及驗證，才可成為寫入目的地 |
| legacy migration source | Python 目前至少檢查 root dict 與 dict box | 最小結構檢查不等於完整 schema 相容 |

### 3.2 完整 payload 欄位驗證表（草案）

| 欄位 | 現有用途／已知型別 | 必須明確核定的規則 |
|---|---|---|
| version | 目前固定字串 v70 | 是否保留為產品格式標記；不可取代 schemaVersion |
| schemaVersion | 現行 payload 未見 | 新增整數或明確版本字串；舊檔 migration mapping |
| savedAt | 時間資訊 | 必要性、格式及缺失舊檔策略 |
| lang | 語言設定 | 允許值與未知值 fallback |
| box | 角色資料物件 | agent ID、角色欄位、數值型別／範圍、未知欄位策略 |
| notes | 備註資料 | root 型別、每筆結構、容量限制 |
| portraits | 頭像資料 | 型別、容量限制、超限行為 |
| prefs | 偏好物件 | 必要欄位、可選欄位、各欄位範圍 |
| prefs.teamSlots | 三格隊伍資料 | 共用 sanitizer；見第 4 節 |
| prefs.agent／variantIdx 等 | 畫面與評分偏好 | ID 有效性、variant 相容性與 fallback |
| state.values | 未納入現行完整 payload | 是否納入屬產品決策，本 P0 不擅自新增 |
| W0 custom | 未納入現行完整 payload | 是否納入及 agent/variant/engine 隔離屬產品決策，本 P0 不擅自新增 |

以上不是已批准 schema。必須由負責人核定欄位必要性、舊版相容、未知欄位及未知未來版本策略後，才可形成正式契約。

### 3.3 讀取狀態模型（建議）

讀取端至少區分：
- ok：bytes 可讀、JSON 可解析、schema/version 驗證通過，必要 migration 完成。
- not_found：確定不存在；僅此狀態可進入首次初始化判斷。
- error：權限、I/O、鎖定、逾時等讀取失敗。
- corrupt：零位元組、JSON 語法錯誤或資料損壞。
- incompatible：未知未來版本或不支援格式。

只有 ok 可以套用並成為可回寫來源。其他狀態均保留原始來源並禁止自動覆寫；not_found 是否建立新檔也需走明確初始化政策。不得把空字串同時用於 not_found 與 error。

## 4. teamSlots 共用驗證規格（WP-22）

依 F-233/F-234 已確認的計分傳播與入口差異，所有還原入口應呼叫同一 sanitizer，至少檢查：

| 欄位 | 規格草案 | 邊界 |
|---|---|---|
| teamSlots | 必須為恰好 3 格陣列 | 2／4 格均不得直接套用 |
| slot | 必須為物件 | null、字串、陣列拒絕 |
| id | 必須存在於 AGENTS | 未知 ID 拒絕 |
| pct | 必須是有限數字；0～105 | 不接受 null、布林、空字串、數字字串或 NaN |
| m | 必須是有限整數；0～6 | 不接受字串、布林、小數 |
| w | 必須是有限整數；0～5 | 不接受字串、布林、小數 |

未核定前不決定「拒絕整組」或「隔離單格並提示」；但不可靜默把非法值轉成 0，也不可把 Number(null)、Number("")、Number(true) 當合法數值。重複 agent 是否允許沿用現有規則，不擅自限制。

入口一致性至少涵蓋：localStorage prefs 啟動還原、native hydrate、linked JSON bind、share snapshot decoder；若未來一般完整 JSON 匯入會還原 prefs，也必須使用同一 sanitizer。Box-only JSON 不含 teamSlots，不得假裝已驗證或還原隊伍資料。

## 5. P0 驗收案例清單

### A. schema/version 與來源讀取（WP-15、WP-19）
- [ ] 目前合法完整 payload：欄位完整還原，序列化往返等價。
- [ ] 已支援舊 schema：明確 migration 後通過目前 schema 驗證；原始備份保留。
- [ ] 未知未來 schema：拒絕套用與回寫；原始檔 SHA 不變。
- [ ] 缺少 schemaVersion：只依核定的舊版 mapping 處理，不猜測。
- [ ] {}、[]、null、JSON scalar：不得標記完整存檔成功。
- [ ] 檔案不存在：回傳 not_found；與權限/I/O error 完全區分。
- [ ] 零位元組檔、JSON malformed、讀取逾時、權限拒絕：回傳 corrupt/error；禁止自動 native write。
- [ ] hydrate 中途任一欄位失敗：不得先套用部分資料再以 finally 寫回混合 payload。

### B. localStorage／一般 JSON／linked JSON（WP-16、WP-17、WP-20）
- [ ] localStorage Box malformed：原始字串先保留；一般操作不得覆寫它。
- [ ] localStorage 合法 JSON 但型別錯誤：不得靜默轉成空 Box。
- [ ] 一般匯入未知 object：現有 Box 不變；顯示格式不相容。
- [ ] 一般匯入合法空 Box：依核定的明確清空確認流程處理。
- [ ] linked JSON malformed／未知格式：handle 不成為正式寫入目的地，原檔 SHA 不變。
- [ ] linked JSON 合法完整 payload：通過驗證後才可綁定。
- [ ] linked JSON 空白新檔：與損壞舊檔分開識別，初始化需明確確認。
- [ ] 使用者取消綁定／匯入：所有來源 bytes 與現有畫面資料不變。

### C. teamSlots（WP-22）
- [ ] 正常合法三格：所有入口還原後完全一致。
- [ ] pct 為 null、字串、布林、空字串、NaN/Infinity、負值、超過 105、小數。
- [ ] m 為 null、字串、布林、小數、負值、超過 6。
- [ ] w 為 null、字串、布林、小數、負值、超過 5。
- [ ] slot null／缺欄／未知 agent／陣列不足或超過三格。
- [ ] 所有不合法案例不得產生 NaN；finalPct、投資倍率、DPS share 必須為有限數字。
- [ ] 重複 agent 結果符合既有規則。

### D. 多來源仲裁與寫入生命週期（WP-18、WP-21、WP-24）
- [ ] localStorage 與 native 有不同 revision：依正式優先序處理，不逐欄混合。
- [ ] linked JSON 與 native 同時更新：較舊 revision 永遠不能最後覆蓋較新 revision。
- [ ] linked JSON 第一筆延遲、第二筆較新：最終檔為最新 revision。
- [ ] 寫入失敗：UI 顯示目的地與 revision 的失敗狀態，保留重試能力。
- [ ] native write false／reject：不得顯示保存成功。
- [ ] linked debounce 尚未觸發即關閉：正常關閉流程執行 flush。
- [ ] native queue 有多筆待寫：flush 等待所有必要工作完成。
- [ ] 關閉 flush timeout：明確提示玩家保存尚未完成，不能靜默退出並宣稱成功。

## 6. 實作時不可跨越的安全邊界

1. 不直接在原檔上測試故障注入；使用匿名化副本及可重建測試資料。
2. 每個測試記錄來源檔案 SHA-256、寫入前後 SHA-256、payload revision、測試輸入與預期結果。
3. 未通過驗證的來源不可設成正式 linked handle，也不可進入任何自動保存佇列。
4. 讀取失敗、未知版本、損壞資料、使用者取消都必須是「不改動原始資料」的路徑。
5. 不以空物件、預設 Box 或另一個來源的部分欄位默默補齊後覆寫原始來源。
6. 不移除舊版 LOCALAPPDATA 來源；migration 回復與完整 schema gate 分開驗收。
7. 不將 Box-only JSON 或分享快照標示為完整玩家資料備份。
8. 不在本 P0 範圍內擅自決定 state.values／W0 custom 是否持久化。
9. 不修改 v70 FIX8；產品修改須另有明確核准，並保留可回退 branch、diff、commit、SHA 與測試紀錄。

## 7. 本輪完成狀態

- 已完成：重新核對 Repository 最新 audit commit、main/audit 比較、主程式與 Builder SHA；重讀 F-223～F-234 及 P0 相關文件；把 P0 工作包依賴順序與測試案例細化。
- 靜態確認：P0 根因均可回指既有文件；本文件沒有新增獨立 Bug 計數。
- 尚未完成：schema/version 欄位契約、來源權威優先序、空 Box 清空政策、非法 teamSlots 拒絕／隔離政策，均需正式核定。
- 尚未驗證：瀏覽器、Windows／pywebview、真實玩家存檔抽樣、磁碟故障注入、關閉 flush 實測。
- 未修改：v71 產品 HTML、Builder、BAT、EXE、v70 FIX8、Google Sites；未發布網站。

## 8. Repository 基準（本輪開始核對）

- main HEAD：8f1a43d76c5a8be6b35e49719de00e7ff359b645
- audit HEAD（本輪開始）：65212457f7b5cf6a44212f301ac58592dea95b39
- audit 相對 main：ahead 103、behind 2。
- merge base：cbe7fb3cc7103749773ecb3d8c2656efff41a042
- v71 主程式 Blob SHA：1923bfe9ea6e1d892a9ec2630f064ed207fd97db
- Builder Blob SHA：a95ebc29c80dc1f88666efabe88109102c19c533
- 本次只新增本規劃文件；不合併、不 rebase、不 force push。
