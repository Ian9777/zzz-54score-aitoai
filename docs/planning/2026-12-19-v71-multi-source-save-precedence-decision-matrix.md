# v71 多來源玩家存檔優先序與衝突決策矩陣

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
範圍：localStorage、pywebview native save、File System Access API linked JSON  
性質：唯讀靜態追查＋待核定決策建議；未修改產品程式。

## 1. 本輪基準

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit HEAD（追查時）：`9b665d5ae2a543a9ea58dcc9a1c9e0cb479407d2`
- audit 相對 main：ahead 104、behind 2；merge base：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- v71 唯一主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- 產品程式與 Builder 本輪均唯讀。

## 2. 實際程式行為（靜態確認）

### 2.1 啟動與 localStorage

主程式初始化時先讀 localStorage：
- Box：`JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}')`；parse 失敗或 root 不是 object／為 array，直接改成記憶體空物件。
- prefs：同樣以 `'{}'` fallback；parse 失敗或 root 不合格，直接改成空 prefs。
- notes、portraits 亦有類似 parse fallback。
- 原始損壞字串沒有在這段流程隔離保存；之後一般保存可把空狀態寫回對應 key。
- `saveStorage()` 寫 Box 到 localStorage，再呼叫 `savePrefs()`；`savePrefs()` 寫 prefs 後呼叫 `syncDesktopDiskSave()`。

### 2.2 Native hydrate

HTML 的 `hydrateFromPywebview()`：
1. 呼叫 `load_save()`，以 6 秒 timeout 包裝。
2. 收到 falsy raw（包含空字串）就設 `nativeSaveReadOk = true` 並 return。
3. 非空 raw 只做 `JSON.parse`；parse 成功立即設成功旗標，沒有檢查 version/schema。
4. 有效型別的 native 欄位逐項覆蓋目前記憶體；缺欄位沿用 localStorage 已載入的值，形成混合狀態。
5. `finally` 不論成功或失敗都把目前 Box/prefs 寫回 localStorage；若成功旗標為 true，便把目前混合狀態寫回 native。
6. Builder 的 `load_save()` 對「檔案不存在」及「讀取例外」都回傳空字串，HTML 無法區分 not_found 與 error。

### 2.3 Native writer 與佇列

- Builder `_is_valid_player_save_dict()` 只檢查 root 是 dict 且 `box` 是 dict。
- `write_save()` 再檢查字串 JSON 可解析，通過最低 gate 後使用暫存檔、flush/fsync、`os.replace`。
- HTML 的 native 寫入使用 `desktopDiskSaveChain` Promise chain，單一 native 目的地的呼叫順序已序列化。
- 但 chain 的 catch 會吞掉錯誤，只顯示一次 toast；呼叫端沒有可 await 的完成／flush 結果。這不能解決 native 與 linked JSON 的跨目的地競態。

### 2.4 Linked JSON 綁定與寫入

- 使用者選取檔案後，程式先把 `linkedFileHandle` 設為該 handle，再讀取與解析檔案。
- 若內容可解析且符合部分條件，便套用 Box/部分 prefs/notes，再呼叫 `saveStorage()`。
- 若內容空白、parse 失敗、格式不符或沒有可辨識 Box，內層讀取流程可能不套用資料；外層 catch 被吞掉後，仍繼續呼叫 `syncDesktopDiskSave()` 並顯示已綁定。handle 已先設置，因此後續保存會把目前應用 payload 寫入該檔。
- linked JSON 只在 250ms debounce timer 到期後才執行 `createWritable/write/close`；沒有共用 Promise chain、revision 比較或呼叫端可等待的 flush。
- 因此「讀取失敗／不相容」不等於「不會寫入」；相反地，無效來源仍可能被設為寫入目的地。

## 3. 多來源衝突矩陣

以下「允許」是安全設計建議，不代表現行程式已實作。現行行為欄另列。

| 情境 | 現行可觀察行為 | 安全建議：可讀／可套用 | 安全建議：可寫入 | 明確禁止 |
|---|---|---|---|---|
| localStorage 合法、native not_found | localStorage 先載入；native 空字串被當成功，最後以目前狀態初始化 native | localStorage 可作候選；not_found 必須明確回報 | 只有確認首次初始化政策後，才可建立 native | 把 not_found 與讀取 error 混為一談 |
| localStorage 合法、native 合法且內容不同 | native 逐欄覆蓋 localStorage，缺欄沿用 browser，形成混合 payload | 兩份各自驗證；以核定的整份來源優先序選一份，或進入衝突選擇 | 選定來源前不得回寫任一方 | 不得逐欄默默拼接後覆蓋原始來源 |
| localStorage 合法、native error／timeout | hydrate catch 後 finally 仍寫 localStorage；成功旗標 false 時不寫 native；但空字串錯誤會被誤判成功 | localStorage 可暫時唯讀顯示；native 保持未知狀態 | native error 時禁止任何 native write；localStorage 也不應因 hydrate 自動重寫 | 不得把 error 當 not_found 或以空資料初始化 |
| localStorage corrupt、native 合法 | browser 初始空值；native parse/schema 不足仍可能套用；finally 回寫 localStorage | native 通過完整 schema/version 後可候選；localStorage 原始損壞值隔離 | 只可在 native 驗證成功且選定後更新 localStorage | 不得先把 corrupt localStorage 轉空再當正常來源 |
| localStorage 合法、native corrupt／incompatible | JSON parse error 會進 catch；但 finally 仍重寫 localStorage；native 不寫。可解析的未知格式卻可能被標成功並回寫 | native corrupt/incompatible 保留原檔；localStorage可暫時唯讀 | 不寫 native；不得自動把 localStorage 回寫成「修復」native | 不得把 parse 成功當 schema 相容 |
| localStorage corrupt、native error | localStorage 退成空；native 讀取失敗；最終 localStorage 空狀態可能被寫回 | 兩者皆不得自動套用；進保護／復原介面 | 全部自動寫入暫停 | 不得以空 Box 初始化任一目的地 |
| linked JSON 合法、與 local/native 相同 | 綁定後成為另一個自動寫入目標；每次保存 debounce 寫檔 | 完整驗證後可作候選；需記錄來源身分與 revision | 僅在仲裁完成後寫入，三個目的地需共用 generation | 不得只因使用者選檔就視為最新權威 |
| linked JSON 合法、與 local/native 不同 | 綁定時部分欄位覆蓋現有記憶體，缺欄保留舊值；saveStorage 將混合結果寫出 | 整份驗證；顯示衝突摘要並依核定策略選擇 | 使用者確認選定來源後才可同步 | 不得靜默混合後覆蓋原 linked 檔 |
| linked JSON 空白新檔 | handle 已設；之後 sync 會把目前 payload 寫入 | 可辨識為「空白新目的地」，需明確初始化確認 | 確認後才可初始化 | 不得與空白但原本有內容卻讀取異常混為一類 |
| linked JSON parse error／未知 object／缺 Box | handle 先設，錯誤可能被吞；後續 sync 仍可寫入目前 payload | 判為 corrupt/incompatible；不套用、不綁定 | 不得排入任何自動寫入 | 不得在讀取失敗後繼續以該 handle 寫入 |
| linked JSON 第一筆較舊、第二筆較新，第一筆寫入較慢 | 250ms timer 可重設，但已開始的非同步 createWritable/write/close 沒有 revision chain；完成順序未受保證 | 只接受目前 generation | 寫入須序列化；寫前再次檢查 generation，舊代取消 | 舊 revision 不得在新 revision 後完成並覆蓋 |
| native 與 linked 同時保存不同 revision | native 有自己的 chain；linked 是獨立 timer；兩者沒有共同仲裁 | 以共同 revision 決定目前狀態 | 各目的地寫入需帶同一 generation，並回報逐目的地狀態 | 不得把其中一方成功當成全部保存成功 |
| 任一目的地 write failure | native catch 吞錯並 toast；linked catch toast；沒有統一保存狀態 | 保留未成功目的地的舊資料與待重試狀態 | 只重試同一 generation 或更新 generation | 不得顯示整體保存成功或回退覆寫另一個較新來源 |
| 關閉時 native queue／linked debounce pending | 未找到統一 flush；linked timer 尚未觸發可能未開始寫 | 關閉前需查詢所有 pending 狀態 | await native chain 與 linked write 完成，或明確阻止關閉／提示未保存 | 不得靜默丟棄 pending write |

## 4. 來源權威策略選項（待負責人核定）

### A. 使用者明確選擇權威來源（最保守）
- 啟動時各來源獨立驗證；多份有效但內容不同時顯示來源、時間、資料摘要。
- 使用者選擇要載入哪一份；未選擇前唯讀，不回寫。
- 優點：避免猜測造成覆蓋；缺點：流程較繁複，玩家需理解來源差異。

### B. 明確設定單一主要來源（適合桌面／瀏覽器分流）
- 使用者設定主要存檔位置，例如 native 或 linked JSON；其他來源作備份／匯入來源。
- 主要來源通過驗證才載入；主要來源缺失與讀取失敗必須分開處理。
- 優點：日常行為清楚；缺點：跨裝置／跨執行環境需處理來源不可用。

### C. revision + generation 自動仲裁（需先完成格式升級）
- 每次有效保存生成單調遞增 revision，附 sourceId、schemaVersion、savedAt。
- 載入時只比較通過 schema 驗證的 revision；相同 revision 內容 hash 不同則視為衝突。
- 所有目的地寫入同一 generation；寫入前及完成回報時檢查 generation，禁止舊代覆蓋新代。
- 優點：自動化程度高；缺點：需處理舊檔無 revision、時鐘不準、跨裝置分叉與回復語意。

**本稽核不選定 A/B/C。** 可先採取共同安全底線：讀取狀態分為 ok/not_found/error/corrupt/incompatible；只有完整驗證的 ok 可成為候選；任何 error/corrupt/incompatible 都禁止自動覆寫該來源；多份有效但不同時禁止默默合併。

## 5. 建議的寫入狀態模型

每個目的地分開追蹤：
- `idle`：沒有待寫入。
- `pending(generation)`：等待排程／debounce。
- `writing(generation)`：正在寫入。
- `saved(generation, hash)`：已完成且可驗證。
- `failed(generation, reason)`：失敗，保留舊檔與重試入口。
- `stale(generation)`：該代已過期，不得再提交。

整體狀態不能只用單一「已保存」布林值；native、linked、localStorage 各自回報，部分成功需明確呈現。

## 6. 既有工作包對應與去重

- WP-15／WP-19：schema/version gate、讀取狀態區分、未知格式保護（F-223/F-226/F-232）。
- WP-16／WP-17：localStorage 損壞保留、JSON／linked JSON 來源驗證（F-222/F-224）。
- WP-18／WP-21／WP-24：跨來源仲裁、revision、寫入序列與 flush（F-222/F-227/F-231）。
- F-228 搬遷 replace 後回復缺口維持原項。
- F-233/F-234 teamSlots 正規化及不同匯入入口語意維持原項。
- 本文件是來源決策矩陣，不新增獨立 Bug 數，也不改寫既有工作包總數。

## 7. 驗證界線

- **靜態確認：** localStorage 啟動 parse fallback；native load_save 空字串同時代表不存在與錯誤；hydrate 欄位混合與 finally 回寫；native writer 最低 schema gate；native Promise chain；linked handle 先綁定、失敗後仍可能進入同步寫入；linked debounce 無共同 revision chain。
- **語意推導：** 各來源有效／失敗組合的允許與禁止寫入矩陣；舊 revision 晚到覆蓋風險；多目的地部分成功狀態需求。
- **尚未實機驗證：** 瀏覽器 File System Access API 寫入時序、快速連續保存競態、關閉時 timer 行為、Windows pywebview 權限／I/O 失敗、真實玩家檔案 SHA 前後一致性。
- **未執行：** 未修改 HTML、Builder、BAT、EXE、v70 FIX8；未操作 Google Sites；未發布網站；未執行瀏覽器或 Windows 實機測試。
- **正式決策待核定：** schemaVersion、來源權威策略、空白 linked 檔初始化確認、衝突 UI、跨裝置 revision 規則及保存失敗時的關閉政策。

## 8. Repository 保護

本文件只新增於 audit branch。不得據此推定產品程式已修正或網站已上線；不 merge、不 rebase、不 force push。
