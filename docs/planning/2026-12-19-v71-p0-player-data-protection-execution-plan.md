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


## 9. 完整桌面 payload 欄位級盤點（依目前實際 builder／hydrate 靜態抽查）

本節是**實作前候選規格**，用來讓 WP-15 能逐欄核定；不是已批准 schema，也不授權改變既有存檔行為。依據 audit branch 主程式 `buildFullDesktopPayload()`、`sanitizeBoxData()`、`sanitizeNotesData()`、`sanitizePortraitsData()` 及 `hydrateFromPywebview()`，並對照 Python `_is_valid_player_save_dict()`、`load_save()`、`write_save()`。

### 9.1 根節點與版本欄位

| 欄位 | 目前 builder 輸出 | 候選驗證要求 | 目前缺口／決策 |
|---|---|---|---|
| root | 一般 JS object | 必須為 JSON object；拒絕 null、array、scalar | Python writer 只要求 dict + box dict；HTML hydrate parse 成功即標成功 |
| version | 固定字串 `v70` | 保留舊產品格式識別；不可單獨充當 schema version | 是否改名／保留待核定 |
| schemaVersion | 無 | 新增獨立格式版本；明確定義舊版 mapping | 整數或字串格式、起始版本待核定 |
| savedAt | `toISOString()` | 若存在必須是可解析且標準化的時間字串 | 舊檔缺失時是否接受待核定 |
| lang | zh-TW／zh-CN／en／ja 其中之一 | 限定四個目前支援值；未知值可否 fallback 待核定 | hydrate 會忽略未知值，但沒有整份 schema gate |

### 9.2 完整 payload 主要資料欄位

| 欄位 | 目前 builder／sanitizer 行為 | 候選驗證要求 | 風險與注意 |
|---|---|---|---|
| box | 角色 ID 對應角色資料物件；sanitize 只保留已知 AGENTS | root 必須是 object；每個角色 ID 必須有效；每筆值必須 object；owned 必須依核定規則為 boolean；pct 為有限數字 0–105；m 為有限整數 0–6；w 為有限整數 0–5 | 現有 sanitizer 使用 Boolean()／Number() coercion，空字串、null、布林等可能被轉成數值，不適合直接當嚴格 schema gate |
| notes | 已知角色 ID 對應非空字串，截至 500 字元 | root object；key 為有效角色 ID；value 為字串且長度上限 500 | 現有 sanitizer 會丟棄無效項目；嚴格 gate 應先回報不相容，不應靜默清空 |
| portraits | 已知角色 ID 對應 data:image/ 字串，單筆長度小於 2,200,000 | root object；key 有效；value 符合允許的 image data URI 格式與單筆容量；總容量另訂 | localStorage 保存另有約 3,500,000 字元總量檢查；完整 payload／native 的總量限制需核定，不能把單筆與總量混為一談 |
| prefs | builder 固定輸出以下子欄位 | prefs 必須為 object；各子欄位依 9.3 驗證 | Python writer 目前不驗證 prefs；HTML hydrate 只逐欄寬鬆讀取 |
| 未知欄位 | JSON 可能帶有額外欄位 | 未知欄位採 reject、preserve 或 ignore 必須明確決定；未知未來 schema 不可降級寫回 | 不得因忽略未知欄位而把較新版本存檔重寫成舊格式 |

### 9.3 prefs 子欄位

| 欄位 | builder 現況／hydrate 接受條件 | 候選驗證要求 | 備註 |
|---|---|---|---|
| view | rater／team／box／tier／team-tier | 僅接受列舉值 | 目前未知值沿用既有 state.view |
| agent | builder 預設 sunbringer；hydrate 僅在 AGENTS 存在時採用 | 必須為已知 agent ID | 不存在時目前 fallback，不代表完整 payload 有效 |
| variantIdx | builder 輸出整數；hydrate 夾在該角色 variant 範圍 | 必須為有限整數，且在指定 agent 的有效 variant 範圍 | 先驗證 agent，再驗證 variantIdx；不得跨角色沿用錯誤索引 |
| raterM | 0 | 有限整數 0–6 | hydrate 目前 Number() coercion + clamp |
| raterW | 1 | 有限整數 0–5 | hydrate 目前 Number() coercion + clamp |
| raterStage | starter／mid／extreme | 僅接受列舉值 | 未知值目前忽略 |
| teamSlots | state.teamSlots | 依第 4 節共用 sanitizer | 目前僅三格與 agent ID 檢查；pct/m/w 未完整驗證 |
| desktopLocMode | localappdata／portable | 僅接受列舉值 | UI 設定值；需核定 web-only 環境缺省策略 |
| uiFontScale | builder fallback 1.0；hydrate 接受 0.85–1.4 | 有限數字 0.85–1.4 | 目前只檢 typeof number 與範圍 |
| miniFontScale | builder fallback 1.15；hydrate 接受 0.85–1.6 | 有限數字 0.85–1.6 | 目前只檢 typeof number 與範圍 |

### 9.4 嚴格驗證與資料正規化必須分成兩階段

建議未來讀取管線固定為：

1. **原始來源檢查：** 保留原始 bytes／字串及來源識別，不修改來源。
2. **語法解析：** 僅判斷 JSON 語法是否有效。
3. **格式辨識：** 區分完整桌面 payload、Box-only JSON、分享快照、legacy 舊版及未知格式。
4. **schema 驗證：** 嚴格檢查型別、必要欄位、範圍、版本；不得先用現有寬鬆 sanitizer 把非法值轉成看似合法的預設值。
5. **migration：** 僅對明確支援的舊版執行純轉換，保留原始來源。
6. **轉換結果再次驗證：** migration 輸出必須通過目前 schema。
7. **套用：** 將完整驗證結果一次性套用到記憶體；不得逐欄混入另一個來源。
8. **回寫授權：** 只有明確選定的有效來源才可成為寫入目標；失敗／不相容來源永不自動覆寫。

現有 `sanitizeBoxData()`、`sanitizeNotesData()`、`sanitizePortraitsData()` 可作「清理／轉換」參考，但不能直接取代嚴格 validator。否則可能出現「驗證前先丟棄無效欄位，最後把殘缺資料當成合法資料」的假通過。

### 9.5 WP-15 可重現的欄位級測試向量（尚未執行）

以匿名化 fixture 為準，不使用真實玩家資料。每個拒絕案例都需確認來源原始 SHA-256 不變、沒有觸發任何自動寫入。

| 向量 | 輸入變化 | 預期 |
|---|---|---|
| S-01 | 完整目前版本 payload，所有欄位合法 | schema 通過；往返後資料等價 |
| S-02 | root 為 array／null／string | 拒絕；不得 hydrate 或 write |
| S-03 | box 為 array／null／string | 拒絕；不得把它清成空 Box |
| S-04 | box 角色 ID 未知，或角色值不是 object | 依未知角色欄位政策拒絕或明確隔離；不可靜默丟棄後當完整成功 |
| S-05 | pct 為 null／true／""／"85"／NaN／Infinity／-1／105.5／106 | 嚴格拒絕非法型別或超界；不可 Number() coercion 後通過 |
| S-06 | m/w 為小數、字串、布林、負數或超界 | 拒絕；不得 round／clamp 假裝有效 |
| S-07 | notes 有未知角色 key、非字串或超過 500 字元 | 依核定的 reject/preserve 規則處理；不得未提示丟棄 |
| S-08 | portraits 非 data:image、單筆超限或總量超限 | 拒絕或進入明確容量處理；原始來源保留 |
| S-09 | prefs.teamSlots 缺少、不是三格或 slot 欄位非法 | 依舊版 migration mapping 或拒絕；不可直接把非法值放進 state |
| S-10 | variantIdx 小於 0、超出角色 variant 數、非整數 | 僅由明確舊版 mapping 修復；未知格式拒絕 |
| S-11 | uiFontScale／miniFontScale 為 NaN、Infinity、字串或超範圍 | 拒絕或按核定舊版規則遷移；不可直接套用 |
| S-12 | schemaVersion 大於程式支援版本 | incompatible；唯讀保留／匯出；禁止降版覆寫 |
| S-13 | version 是 v70 但缺 schemaVersion | 僅可套用明確定義的 legacy mapping；不得推測等於目前 schema |
| S-14 | 合法空 Box 的正式備份 | 只有格式辨識成功後，交由 WP-16 的清空確認政策處理 |

### 9.6 實作前決策清單（負責人核定）

- [ ] schemaVersion 的表示法、第一個正式版本值及與 `version:'v70'` 的關係。
- [ ] 舊版 v70 完整 payload 的必要／可選欄位與 migration mapping。
- [ ] box／notes／portraits 的未知角色 ID、未知欄位採拒絕、保留或隔離。
- [ ] teamSlots 非法資料採拒絕整組或隔離單格；重複 agent 沿用何種既有規則。
- [ ] portrait 單筆／總量容量限制與 native、linked JSON、localStorage 的一致性。
- [ ] 完整 payload 缺少 savedAt、lang、prefs 子欄位時是否屬可遷移舊檔。
- [ ] 未知未來版本的唯讀、匯出及復原介面。
- [ ] JSON writer 是否必須保留未知欄位，或明確拒絕寫入未知 schema。

**本節結論：** 現有程式可以提供欄位現況與候選邊界，但尚不足以直接宣告完整 schema。負責人核定上述決策前，WP-15 仍是規格未完成，不應開始會改變存檔格式的產品程式修改。


## 10. WP-19 Native load status：介面契約與失敗保護

依目前 Python `ApiController.load_save()` 與 HTML `hydrateFromPywebview()` 靜態追查，這兩端的問題不是單純缺少錯誤訊息，而是 API 回傳值無法表達來源狀態。

### 10.1 現況路徑

| Native 實際狀態 | Python 現況回傳 | HTML 現況解讀 | 風險 |
|---|---|---|---|
| 檔案不存在 | `""` | falsy → `nativeSaveReadOk=true` | 可能以 browser 記憶體資料初始化 native |
| 檔案存在且正常、有內容 | JSON 字串 | JSON.parse 成功即成功 | 未通過完整 schema/version gate |
| 檔案存在但零位元組 | `""` | 與不存在相同 | 損壞檔可能被當首次啟動 |
| 檔案存在但 JSON malformed | JSON 字串 | JSON.parse throw；成功旗標維持 false | finally 仍寫 localStorage Box/prefs |
| 讀取權限／I/O 例外 | `""` | falsy → `nativeSaveReadOk=true` | 可能把 browser 狀態回寫覆蓋原 native |
| 等待超過 6 秒 | Promise timeout reject | catch；成功旗標 false | finally 仍寫 localStorage Box/prefs；native 不寫 |

### 10.2 建議 API 回傳 envelope（待核定介面）

建議成功與失敗均回傳明確 object，而不是以空字串代表多種狀態：

- `{status:"ok", data:"...", exists:true}`：檔案可讀、JSON 語法及 schema/version gate 通過。
- `{status:"not_found", data:null, exists:false}`：確定路徑不存在。
- `{status:"error", data:null, exists:null, errorCode:"..."}`：權限、I/O、鎖定或其他讀取失敗。
- `{status:"corrupt", data:null, exists:true, errorCode:"empty_or_invalid_json"}`：零位元組或 JSON 語法損壞。
- `{status:"incompatible", data:"...", exists:true, schemaVersion:"..."}`：可讀可解析，但格式或 schema 不受支援。

實際欄位命名及 errorCode enum 待核定；以上是語意契約，不是已實作 API。

### 10.3 Hydrate 的原子套用與寫入規則

1. 先讀取並保存原始結果；不得在驗證完成前修改 userBox、userNotes、userPortraits、state 或 localStorage。
2. 只有 `status:"ok"` 才能把完整 payload 一次性套用；不得逐欄與 localStorage 混合。
3. `not_found` 僅進入首次初始化／建立新存檔政策；不得把它與空字串、error 或 corrupt 混為一談。
4. `error`、`corrupt`、`incompatible` 一律禁止 native write；也不得由 hydrate finally 自動把預設／混合資料寫回 localStorage。
5. timeout 必須等同 error 保護狀態；不能在 timeout 後假設檔案不存在。
6. Native 讀取失敗時，可考慮以 browser 資料提供唯讀檢視及匯出，但在來源衝突／恢復政策完成前不可啟動跨目的地自動同步。
7. 每個目的地都要保留獨立狀態；native 讀取成功不等於 localStorage 寫入成功，反之亦然。

### 10.4 WP-19 回歸測試向量

| ID | 測試輸入／故障 | 預期 API 狀態 | 不可發生的副作用 |
|---|---|---|---|
| N-01 | 路徑確定不存在 | not_found | 不可標記為讀取 ok；不可略過首次初始化政策直接覆寫 |
| N-02 | 合法且支援版本完整 payload | ok | 套用前不得先寫任何目的地 |
| N-03 | 零位元組檔案 | corrupt | 原檔 SHA 不變；native/local/linked 均不自動寫入 |
| N-04 | malformed JSON | corrupt | 同 N-03 |
| N-05 | JSON root 為 null、array 或 scalar | incompatible／corrupt，依正式分類核定 | 不得因 JSON.parse 成功而標記 ok |
| N-06 | JSON 合法但缺少必要欄位或未知未來版本 | incompatible | 不得降級後覆寫原檔 |
| N-07 | read_text 權限拒絕 | error | 不得轉成 not_found；原檔不變 |
| N-08 | 檔案鎖定／I/O error | error | 不得以 browser 舊資料回寫 native |
| N-09 | 讀取超過 6 秒 timeout | error | timeout 後遲到的舊結果不得改變已進入的保護狀態 |
| N-10 | hydrate 中途欄位驗證失敗 | incompatible | 記憶體狀態不得留下半套用 payload |
| N-11 | Native ok、localStorage 寫入失敗 | native=ok、local=failed | 不得顯示全部保存成功；不得重試時覆蓋 native 較新版本 |
| N-12 | Native error、browser 有有效舊資料 | native=error、browser=ok | browser 可唯讀檢視／匯出；不得自動寫 native |

---

## 11. WP-17 localStorage 損壞隔離：逐 key 狀態與保留要求

### 11.1 目前四個 key 的啟動行為（靜態確認）

| Key | 記憶體變數 | JSON parse／型別不符現況 | 後續可能寫入點 |
|---|---|---|---|
| `zzz_v34_box_v1` | `userBox` | catch 或非 object／array → `{}` | `saveStorage()`、native hydrate finally |
| `zzz_v34_prefs_v1` | `savedPrefs` | catch 或非 object／array → `{}` | `savePrefs()`、native hydrate finally |
| `zzz_v34_notes_v1` | `userNotes` | catch 或非 object／array → `{}` | `saveNotes()`、native hydrate |
| `zzz_v34_portraits_v1` | `userPortraits` | catch 或非 object／array → `{}` | `savePortraits()`、native hydrate |

目前流程沒有記錄原始 raw value、parse error、key 是否存在或讀取是否遭 SecurityError 阻擋。空字串與 key 不存在也會因 `getItem(...) || '{}'` 被當成空資料。

### 11.2 建議的逐 key 讀取狀態

每個 key 都要獨立記錄下列狀態，且狀態物件與原始 raw value 在 hydrate／保存期間保持可用：

- `not_found`：getItem 明確回傳 null；代表尚無該 key，不代表讀取失敗。
- `ok`：raw 非空、JSON 可解析且通過該 key 對應 schema。
- `corrupt`：raw 為空字串、JSON malformed、root 型別錯誤或資料結構損壞。
- `error`：getItem 本身拋出例外，例如儲存區被瀏覽器封鎖。

Box-only key、prefs key、notes key、portraits key 必須分別驗證；不能只用「JSON 可解析」當成完整資料有效。

### 11.3 安全隔離規則（不依賴來源權威政策）

1. 啟動時先取得 raw value，再解析；任何 `corrupt` 都必須保留該 key 的原始 raw value，不能只保留解析後的空物件。
2. `error` 代表儲存區讀取狀態未知；不得初始化成空資料，也不得呼叫任何 localStorage setItem。
3. `corrupt` key 不得被一般 autosave、prefs autosave、notes／portrait save 或 hydrate finally 覆寫。
4. 如果損壞的是 Box 或 prefs，因完整桌面 payload 會把多個 key 合併成同一份 native／linked payload，在資料來源尚未恢復前應暫停跨目的地自動同步；不能只保護 localStorage key、卻把空值寫到 native／linked。
5. 若只有 notes 或 portraits 損壞，也不能在未確認其原始資料保留方式前，將空集合包進完整 payload 寫到 native／linked；需使用逐欄完整性標記或整體保護模式。
6. `not_found` 可按首次使用預設值處理，但要與 `corrupt`、`error` 分開記錄；不得因一個 key 不存在就推論其他 key 也不存在。
7. 使用者明確選擇「以另一份有效備份取代」時，先保留舊 raw（例如由使用者下載 recovery export），確認後才允許替換；不要把原始損壞 raw 存回同一個可能已滿／被封鎖的 localStorage。
8. 若 localStorage 整體不可讀／不可寫，提供明確錯誤狀態及可用的匯出／復原路徑；不得顯示已保存。

### 11.4 WP-17 回歸測試向量

| ID | 測試輸入／故障 | 預期狀態 | 不可發生的副作用 |
|---|---|---|---|
| L-01 | 四個 key 全部不存在 | 各自 not_found | 不得把缺 key 記錄為 parse error |
| L-02 | Box key malformed JSON | Box=corrupt | 原始字串保留；saveStorage 不得覆寫 Box key |
| L-03 | prefs key 為空字串 | prefs=corrupt | 不得將空 prefs 回寫 |
| L-04 | notes key root 是 array／string | notes=corrupt | 不得 sanitize 成空物件後保存 |
| L-05 | portraits key malformed／非 object | portraits=corrupt | 不得丟棄原始 data URI 字串 |
| L-06 | Box 合法、prefs corrupt | Box=ok、prefs=corrupt | 不得將混合 payload 自動寫到 native／linked |
| L-07 | notes corrupt、其他三 key 合法 | notes=corrupt、其餘 ok | 不得以空 notes 覆蓋完整桌面 payload 中舊 notes |
| L-08 | getItem 拋 SecurityError | 該 key=error；若全域存取阻擋則整體 error | 不得 setItem 或初始化空資料 |
| L-09 | setItem 拋 QuotaExceededError | 該目的地 write=failed | 不得把記憶體更新誤報為持久化成功 |
| L-10 | 只有 portraits 超過容量限制 | portraits write=failed | 不得宣稱完整 payload 已完整保存 |
| L-11 | 啟動讀取 corrupt 後立即關閉 | corrupt 保護狀態持續 | 不得由 finally／unload 自動覆寫原始 key |
| L-12 | 使用者取消復原／匯入 | 原始 key 與目前畫面狀態不變 | 不得提前清除、覆蓋或解除保護 |

### 11.5 WP-17／WP-19 共同驗收紀錄格式

每次故障注入使用匿名化測試 fixture，不讀取或上傳真實玩家資料。至少記錄：
- 測試 fixture ID、來源類型、原始 key／檔案 SHA-256。
- 讀取狀態（ok/not_found/error/corrupt/incompatible）。
- 套用前後的記憶體摘要 hash；不記錄玩家敏感內容。
- localStorage、native、linked JSON 各目的地是否有寫入嘗試、結果及前後 SHA-256。
- 是否出現 toast／保護模式／復原操作；取消操作是否保持原始資料。
- 測試環境、瀏覽器版本、Windows／pywebview 版本及測試時間。

### 11.6 可先實作而不改變產品資料政策的工程候選（僅列候選）

下列工作可在正式核定 schemaVersion、來源權威、空 Box 清空政策之前先做隔離分支驗證；本輪未修改產品程式：

- **候選 A：讀取結果封套與狀態記錄。** 將 Python 檔案讀取的存在性、成功文字、例外分開回報；不決定誰是權威來源。
- **候選 B：localStorage raw-first reader。** 讀取時保留每個 key 的 raw／狀態；不改變任何合法資料內容。
- **候選 C：寫入保護閘。** 若任何必要來源狀態為 error/corrupt/incompatible，阻止自動覆寫該來源及其依賴的完整 payload 目的地；只回報 failed/protected，不自行選擇替代來源。
- **候選 D：純測試 fixture 與故障注入 harness。** 使用臨時目錄、獨立 browser profile 和匿名化 JSON，驗證 error/not_found/corrupt 分流；不得對玩家正式存檔測試。

候選 A～D 的「不改變政策」是指只實作狀態辨識、保留及阻止破壞性寫入；任何自動復原、來源優先順序、資料合併、清空確認及 schema migration 仍須負責人核定。

**本輪驗證界線：** 本節所有現況是程式靜態確認；測試向量與安全規則是規格推導，尚未執行瀏覽器或 Windows／pywebview 故障注入。沒有修改 HTML、Python Builder、BAT、EXE、v70 FIX8 或 Google Sites。


## 12. WP-16 一般 JSON 匯入：格式辨識、整批驗證與空 Box 保護

依目前 `btn-io-confirm`、`sanitizeBoxData()`、`sanitizeNotesData()`、`sanitizePortraitsData()` 與保存函式的靜態追查，現行匯入不是「完整資料驗證後一次套用」，而是「只確認 JSON root 是 object，再猜測資料格式、清理並逐段寫入」。

### 12.1 現行程式路徑（靜態確認）

1. 文字經 `JSON.parse(raw)` 後，只拒絕 null、非 object、array；沒有明確區分 Box-only JSON、完整桌面 payload、分享快照或未知 object。
2. 若 `parsed.box` 是 object 且非 array，就取 `parsed.box`；否則直接把整個 root 當 Box 資料。
3. 呼叫 `sanitizeBoxData()`；它只保留已知 AGENTS key 且值為 object 的項目，並用 Boolean／Number coercion、夾限建立新物件。
4. 無論清理後是否為空物件，都直接執行 `userBox = cleaned`。因此 `{}`、`{"foo":1}`、錯誤格式的完整 payload、未知 key 集合等，都可能把目前 Box 換成空物件。
5. 若 notes／portraits 存在且 typeof 為 object，分別呼叫寬鬆 sanitizer，並各自立即保存；array 也會進入分支，再由 sanitizer 回傳空物件。
6. 接著 `saveStorage()` 寫 Box 與 prefs；`saveNotes()`／`savePortraits()` 及 `savePrefs()` 會各自呼叫 `syncDesktopDiskSave()`，linked handle 存在時也會排程 linked JSON 寫入。
7. 匯入流程沒有先驗證所有欄位、沒有整批暫存結果、沒有合法空 Box 的二次確認，也沒有取消後全目的地不變的保證。

### 12.2 已確認的具體輸入與後果

| 輸入 | 現行處理 | 風險 |
|---|---|---|
| `{}` | root object 通過；boxSource=root；cleaned={}；userBox 被替換 | 合法空備份與未知空 object 無法區分，直接清空 Box |
| `{"foo":1}` | root object 通過；未知 key 被 sanitizer 丟棄；cleaned={} | 未知格式被當成空 Box |
| 完整 payload 但 `box` 缺失／型別錯誤 | root 被當 Box；version/lang/notes/prefs 等 key 全被忽略 | 可能把現有 Box 清空 |
| `{"box":[]}` | box array 不符合 boxSource 條件；root 被當 Box | box/version/notes/prefs 等全被當角色 key 忽略，可能清空 Box |
| `{"box":{}}` | box object 通過；cleaned={}；userBox 被替換 | 可能是合法空 Box，也可能是錯誤或不完整備份；目前沒有確認 |
| notes 為 array | typeof object 通過；sanitizeNotesData 回傳 {}；saveNotes() | 現有 notes 可能被清空 |
| portraits 為 array | typeof object 通過；sanitizePortraitsData 回傳 {}；savePortraits() | 現有 portraits 可能被清空 |
| notes／portraits 含未知角色 key 或錯誤值 | sanitizer 靜默丟棄非法項目後保存 | 原始內容遺失，沒有格式錯誤提示 |

### 12.3 WP-16 建議的兩階段匯入流程（待 WP-15 與空 Box 政策核定）

**階段 A：辨識與驗證，不修改任何狀態**

1. 保留使用者輸入 raw string，計算測試 fixture hash；parse 失敗即拒絕。
2. 依明確 discriminator／欄位組合辨識 Box-only、完整桌面 payload、分享快照及未知格式；不得只靠「root 是 object」猜格式。
3. Box-only 僅驗證 Box schema；完整 payload 必須先驗證 root、version/schemaVersion、box、notes、portraits、prefs 及所有必要子欄位。
4. 嚴格 validator 不可用 sanitizer 的 coercion／clamp／靜默丟棄結果作為通過依據。
5. 驗證結果放入暫存 candidate；任何一欄失敗都不得改動 userBox、userNotes、userPortraits、state、localStorage、native 或 linked JSON。
6. 未知 object、未知未來版本、分享快照及不完整 payload 不可默認當作 Box-only；格式不符需說明原因。

**階段 B：確認、套用與保存**

1. 驗證成功後才顯示匯入摘要：格式類型、角色資料筆數、notes／portraits 是否包含、將影響哪些資料範圍。
2. 若候選 Box 為空且目前 Box 非空，顯示明確清空確認；不得把空 Box 當格式錯誤，也不得未確認就套用。
3. 使用者取消時，所有記憶體資料及每個持久化目的地 SHA 必須不變。
4. 使用者確認後，將完整 candidate 一次套用；保存結果須逐目的地回報。WP-18 未核定來源仲裁前，不可因匯入成功就默認允許覆寫所有其他來源。
5. 保存部分失敗時，不得顯示整批匯入／保存全部成功；必須保留可重試或匯出候選的方式。
6. 匯入前原始 raw 與既有目的地備份必須保留到成功結果可驗證；不在本工作包擅自定義永久備份保留政策。

### 12.4 WP-16 回歸測試向量（尚未執行）

| ID | 輸入／操作 | 預期 | 不可發生的副作用 |
|---|---|---|---|
| I-01 | malformed JSON | parse reject | 記憶體及所有目的地不變 |
| I-02 | root null／array／scalar | 格式拒絕 | 不可呼叫 sanitizer 後保存 |
| I-03 | 空 object `{}` | unknown／ambiguous，依格式規格拒絕或要求明確辨識 | 不可直接清空 Box |
| I-04 | 未知 object `{"foo":1}` | unknown format | 原 Box、notes、portraits、prefs 不變 |
| I-05 | 合法 Box-only、非空 | Box schema pass | 只改 Box-only 明確涵蓋範圍；其他資料不被預設清空 |
| I-06 | 合法 Box-only、空 Box | empty Box candidate | 顯示清空確認；取消時全目的地不變 |
| I-07 | 完整 payload 缺 box／box 型別錯誤 | incompatible | 不可退回把 root 當 Box |
| I-08 | 完整 payload notes／portraits root 為 array | incompatible 或依正式 optional 欄位規格處理 | 不可 sanitizer 成空物件後保存 |
| I-09 | notes／portraits 有未知 key／錯誤 value | validator 回報欄位錯誤 | 不可靜默丟棄原始資料後宣告成功 |
| I-10 | Box 合法但 prefs/teamSlots 非法 | 完整 payload reject | 不可先寫 Box／notes 再報錯 |
| I-11 | 使用者在清空確認選取消 | cancelled | 記憶體、localStorage、native、linked SHA 均不變 |
| I-12 | 確認匯入後 localStorage 寫入失敗 | import applied／destination failed，狀態分離 | 不可顯示全部保存成功 |
| I-13 | 匯入時 linked handle 正在寫入 | 依 WP-18/21 序列化 | 舊匯入 payload 不得晚到覆蓋新資料 |
| I-14 | 分享快照格式貼入一般 JSON 匯入框 | unsupported format，導向正確用途說明 | 不可把 snapshot root 當 Box |

---

## 13. WP-20 linked JSON 綁定：先讀取、驗證，再啟用寫入 handle

依目前 `btn-bind-local-save` click handler 與 `syncDesktopDiskSave()` 靜態追查，現行流程在讀取及驗證檔案之前就將 `linkedFileHandle` 指向所選檔案；即使檔案讀取、JSON parse 或資料判斷失敗，catch 也會被吞掉，後續仍呼叫 `syncDesktopDiskSave()`。這會讓無效來源進入自動寫入路徑。

### 13.1 現行綁定流程（靜態確認）

1. 使用者透過 `showSaveFilePicker()` 選擇或建立 JSON 檔案。
2. 程式立即執行 `linkedFileHandle = handle`，此時尚未呼叫 `getFile()`，也尚未檢查來源內容。
3. 接著才呼叫 `handle.getFile()`、`f.text()` 及 `JSON.parse(txt)`。
4. 若內容非空，嘗試辨識 `parsed.box` 或把 root 當 Box，呼叫 `sanitizeBoxData()`；若清理後有角色或 `parsed.box` 為 truthy，就套用 Box。
5. linked bind 只還原部分欄位；目前此路徑沒有還原 portraits，也沒有完整套用所有 prefs 欄位。這與既有 F-225 的 linked prefs／portraits 遺漏紀錄一致，不在此重複計算根因。
6. 若檔案為空、parse 失敗、讀取失敗、未知 object 或清理後沒有角色，內層 catch 會吞掉錯誤，或略過套用。
7. 無論上述驗證是否成功，流程都會執行 `syncDesktopDiskSave()`，顯示「已綁定」並開啟設定視窗。
8. 因為 handle 已經啟用，`syncDesktopDiskSave()` 會排程 250ms 後 `createWritable()`／write／close；選取的空白或無效來源可能被目前畫面資料覆寫。

### 13.2 已確認的輸入與後果

| linked JSON 情境 | 現行結果 | 風險 |
|---|---|---|
| 合法且有已知角色的 Box／完整 payload | 清理後套用部分資料；handle 保留 | 未經完整 schema gate；可能遺漏 portraits／prefs |
| 合法完整 payload 但 Box 為空 | `parsed.box` truthy，套用空 Box | 空 Box 清空政策未核定 |
| 未知 object，無有效角色且無 `box` | 不套用；內層流程仍繼續 | 原檔可能被目前畫面 payload 覆寫 |
| malformed JSON | JSON.parse throw 被內層 catch 吞掉 | 原檔可能被目前畫面 payload 覆寫 |
| 零位元組／空白檔 | 略過讀取套用 | 無法區分新建空檔與既有損壞檔；可能直接初始化覆寫 |
| getFile／text 讀取失敗 | catch 吞掉 | 無效 handle 仍可觸發後續寫入 |
| root 為 array／scalar | parse 可成功；sanitize 後多半無有效角色 | handle 仍會啟用並進入寫入路徑 |
| box 是 object 但內容全無效 | `parsed.box` truthy，清理結果可能是空物件並套用 | 可能清空目前 Box，後續回寫原檔 |

### 13.3 WP-20 建議綁定狀態機（待 WP-15／WP-18 核定）

- `unselected`：尚未選檔。
- `selected_unverified`：拿到候選 handle，但尚未讀取；不可設定正式 `linkedFileHandle`，不可排程寫入。
- `read_ok`：取得原始 bytes/text；保留原始內容與來源 hash。
- `validated`：格式識別及 schema/version gate 通過；完整 candidate 已暫存，尚未套用。
- `needs_initialize_confirmation`：空白新檔或使用者選定的初始化目標；必須明確確認初始化，不得視為驗證成功的舊存檔。
- `needs_replace_confirmation`：既有檔案合法但與目前資料不同，若要以目前資料替換，須明確確認；不自動選來源。
- `bound`：只有完成驗證與必要確認後，才可將 handle 設為正式寫入目標。
- `rejected／cancelled／read_error／corrupt／incompatible`：正式 handle 保持 null 或沿用先前有效 handle；不得將候選 handle 加入寫入佇列；原始檔 SHA 不變。

狀態機不決定來源權威優先序。若目前已有一個有效 linked handle，使用者改選另一個候選檔時，必須先驗證新 handle；新候選失敗不能清除或替換舊 handle。

### 13.4 WP-20 回歸測試向量（尚未執行）

| ID | 候選檔／操作 | 預期 | 不可發生的副作用 |
|---|---|---|---|
| B-01 | 合法且支援版本完整 payload | validated 後才可進入 bound | 驗證前不得 createWritable |
| B-02 | 合法 Box-only 格式 | 依明確格式用途驗證 | 不得誤稱完整玩家存檔 |
| B-03 | malformed JSON | rejected/corrupt | handle 不啟用；原檔 SHA 不變 |
| B-04 | root array／null／scalar | incompatible | 不得把 root 當 Box |
| B-05 | 未知 object `{"foo":1}` | incompatible | 不得綁定或覆寫 |
| B-06 | 完整 payload 缺 box／必要欄位 | incompatible | 不得以目前畫面資料修補後覆寫 |
| B-07 | 合法 JSON 但 schemaVersion 未知 | incompatible | 原始未來版本 bytes 保留 |
| B-08 | 既有零位元組／空白檔 | corrupt 或 needs explicit initialize confirmation | 無確認不得寫入 |
| B-09 | 新建立的空白檔 | needs_initialize_confirmation | 未確認不得自動初始化；取消後無寫入 |
| B-10 | getFile／text 權限或 I/O 失敗 | read_error | 不得吞錯後繼續綁定 |
| B-11 | 選檔後使用者取消／關閉確認 | cancelled | 候選 handle 不成為正式 handle；原檔不變 |
| B-12 | 原有有效 handle，再選擇 malformed 新檔 | 新候選 rejected；舊 handle 保留 | 不得以新候選取代舊 handle |
| B-13 | 驗證成功但套用前使用者取消 | cancelled | 不改記憶體、不寫任何目的地 |
| B-14 | 驗證通過後綁定，第一次 write 失敗 | bound/write_failed | 顯示目的地失敗；保留來源 bytes／SHA 與可重試能力 |
| B-15 | 綁定與其他 autosave 同時發生 | 依 WP-18/21 revision 協調 | 不得讓綁定前舊 payload 覆蓋新 revision |

### 13.5 WP-16／WP-20 共用格式辨識邊界

1. 兩個入口應共用 WP-15 的格式辨識器及 validator，不應各自以 `parsed.box` truthy 或 sanitizer 清理結果判斷是否為有效存檔。
2. Box-only JSON 與完整桌面 payload 必須分開識別；分享快照不應自動升格成完整存檔。
3. 空 Box 是合法資料的可能情境，不能直接當錯誤；但未知 object 也不能被當成合法空 Box。格式驗證通過後才進入清空／初始化確認。
4. 所有來源在驗證完成前均為唯讀候選；任何寫入都必須在明確綁定／匯入成功後才可發生。
5. WP-18 的來源權威政策未決前，不得自動把 linked JSON、localStorage、native 互相合併或以其中一方覆蓋另一方。

**本輪驗證界線：** WP-16、WP-20 現況為產品主程式靜態確認；測試向量、狀態機及安全流程是規格推導，尚未在瀏覽器 File System Access API 或真實檔案上故障注入。未修改產品 HTML、Builder、BAT、EXE、v70 FIX8 或 Google Sites。


## 14. WP-15 存檔格式盤點與共用 Validator 契約（2026-12-19）

已完成唯讀格式盤點與驗證契約草案，獨立稽核文件：

- `docs/testing/2026-12-19-v71-wp15-save-format-and-validator-contract-audit.md`
- 涵蓋完整桌面 payload、Box-only JSON、分享快照、四個 localStorage key、Python native save。
- 已整理各入口驗證差異、完整 payload 欄位候選表、teamSlots 子驗證、V-01～V-20跨入口測試矩陣。
- 已列出8項待負責人核定決策：schemaVersion/version、v70 legacy、空 Box、optional欄位、未知欄位、teamSlots非法處理、多來源權威、手動面板/W0 custom存檔範圍。

**狀態：** 格式盤點與契約草案完成；WP-15整體未完成。未建立可執行 Validator，未執行fixture自動化或實機故障注入。未修改產品HTML、Builder、BAT、EXE。所有未核定政策維持待決，不得由實作端自行選定。
