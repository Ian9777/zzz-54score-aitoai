# v71 一次性整批收斂總登錄（執行主控表）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
分支：`audit/w0-custom-state-flow-2026-12-18`  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
本文件用途：把既有稽核結果、待修問題、驗收門檻集中為單一執行主控表；不取代各專題證據，不代表任何尚未執行項目已完成。

## 1. 本輪重新核對的 Repository 基線

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit HEAD（本文件提交前）：`383cbf9fe6b8557218c124976c6ac4f795e30742`
- audit 相對 main：ahead 269、behind 2
- main...audit 差異檔：92（截至本次 compare）；包含本輪產品 HTML 與 Builder 修正，不能再視為純 docs 差異
- v71 唯一主程式 Blob：`d4a01ceae43be18177aaf2e8d2febcbccc1e7e7f`
- Builder Blob：`6a7bffbd7e2ecb4630e253112a3dbd23766fd0d1`
- WP-27 C0–C4 政策 Blob：`b6cb906d51d30cf786d96436913ddc5258c2afec`
- WP-15 執行紀錄 Blob：`6051f2b797a2653bb9cbb9e40fcd08ac318ae0c6`
- testing 資料夾：78 個檔案（截至本輪查詢）；其中包含 2026-12-18 評分／提示／W0 稽核、2026-12-19 存檔／資料持久性／手動面板稽核與測試工具。

## 2. 整批工作包與完成條件

| 工作包 | 已有證據／已知問題 | 必須完成的修正與驗收 | 當前狀態 |
|---|---|---|---|
| WP-00 基準與版本線 | FIX8 唯讀；main v71 source 唯一；audit branch 落後 main 2 commits | 鎖定來源、版本／資料／存檔 schema、manifest；比對正式基準；保留回退點 | 進行中 |
| WP-01 評分公式 | 已盤點強攻、異常、支援、防護等公式與固定加成疑點 | 逐角色／variant 公式卡、外部依據、邊界與獨立複核 | 進行中 |
| WP-02 暴率與溢出 | 已識別有效暴率封頂、超額不應直接扣分、低於封頂有未暴擊風險、raw/display clamp 混用 | 已修正通用強攻、Miyabi/Yixuan 多變體、命破、葉瞬光、洛克茜的100%提示；鋒御二次銳暴200%改精確門檻；超額警告分類修正。raw/display clamp與完整角色公式仍待核對 | 進行中 |
| WP-03 notes／門檻提示 | 多份角色稽核指出只檢單一條件卻宣稱多條全達標；支援隊伍門檻與個人分數不同 | 已將相關暴率提示改為精確短缺／精確溢出／剛好達標三態，洛克茜暴率與回能拆開判斷；其他角色複合門檻仍待逐一核對 | 進行中 |
| WP-04 54 詞合法性 | 已有 roll、槽位、主副詞條與算術稽核 | 可重現 validator、合法／非法／邊界／缺資料 fixture；不可改寫正式基準 | 進行中 |
| WP-05 W0 custom | 已盤點 tier、preset、apply、delta 與 benchmark 的交互；有跨角色洩漏、零差值範圍及分數／顯示一致性疑點 | 已新增 `w0ByVariant`，以 agentId::variantId 隔離 tier/preset/delta，納入 prefs 完整存檔並驗證 delta key 對應精確 variant；preset delta 也只保存 active variant 支援的欄位，避免角色共用 preset 污染整份 prefs schema。V8隔離／preset相容 fixture 通過。delta基準／音擎個別保存／benchmarks與notes仍待核對 | 進行中 |
| WP-06 手動面板相容 | `selectAgent` 共 16 命中（含定義），15 個呼叫點；W／W0 同角色也會 max 重設；完整 AGENTS 執行期展開 60 Agent／62 Variant／245 欄位實例；`er` 有 17 個 `/s` 與 3 個空 unit | 解析完整 agent/variant schema；同角色 W/W0 C0 與 Miyabi/Yixuan M variant C1 已實作；跨角色不沿用；ER 單位與其他相容邊界仍需核對及回歸 | 進行中 |
| WP-07 存檔匯入／匯出 | 已記錄 F-222～F-234：linked JSON 寫入競態、無效來源覆寫、localStorage 損壞覆蓋、schema/version gate 不足、teamSlots 數值污染、分享快照契約差異 | 已實作 Box record / notes / portraits / prefs validators、localStorage 損壞封鎖、native/linked 寫入保護、prefs hydrate/import、teamSlots驗證、close flush與W0 prefs持久化；來源revision仲裁、round-trip／瀏覽器故障注入仍待完成 | 進行中 |
| WP-08 桌面 Builder／遷移 | 原 Builder 只驗 root dict + box dict；Python JSON 接受 NaN/Infinity；LOCALAPPDATA／portable 搬遷回復不足 | 已實作 strict JSON、load error/not_found 區分、搬遷 SHA 失敗回復／隔離；新增完整結構 gate（root/version/Box records/notes/portraits/prefs/teamSlots/W0 map），但 agent/variant ID 語意仍由 HTML gate 核對；Windows writer／搬遷實測待完成 | 進行中 |
| WP-09 既有功能回歸 | v71 全功能尚無完整證據 | 單人／隊伍／Box／備註／頭像／分享／離線／重開／四語逐項回歸 | 未完成 |
| WP-10 Windows／桌寵 | R3 是診斷 Builder，不是正式 EXE；長時間無響應根因未定；透明／穿透／多螢幕需實機 | 正式建置、產物 SHA、Windows 實機矩陣、長時間與資料安全測試 | 未完成 |
| WP-11 發布／網站 | Repository 提交不等於 Google Sites 更新；目前無已核實完整穩定版 | 非實作者複核、負責人核准、完整 HTML／嵌入版／SHA／發布後驗收與回退 | 未完成 |

## 3. 已有測試證據，不可過度解讀

### WP-15
- 13 個 Python 合成測試：13 PASS、0 FAIL、0 ERROR。
- 驗證的是測試檔本身描述的 JSON／writer gate 行為。
- **不是**正式 Builder 的 `write_save()` 執行，不是 Windows 實測，也不是完整存檔流程通過。

### WP-27
- 靜態確認 `selectAgent` 預設 max 會逐欄把 `state.values` 設為目標 `maxVal`。
- 已確認 W 音擎、W0 tier、W0 preset、W0 apply 等同角色入口可觸發重設。
- 完整 AGENTS 執行期展開已完成：60 Agent／62 Variant／245 欄位實例；只有 Miyabi m0/m2 與 Yixuan m0/m1 兩組多 variant。
- 同角色 W/W0 C0 與兩組 M variant C1 保留修正已實作；跨角色不沿用。
- ER 單位 17 筆為 `/s`、3 筆為空，仍待官方欄位契約核實。
- V8 inline script compile 2/2、teamSlots 9/9、Box／notes／portraits／prefs 19/19、C1 pair 4/4；W0 per-agent/variant隔離與prefs schema fixture通過；瀏覽器互動及 Windows／pywebview 未測。

## 4. 整批實作順序（不可跳關）

1. **基準鎖定：** 重新確認 main/audit、FIX8、唯一 source、Builder、版本與 schema 版本。
2. **公式與資料規格：** 完成 raw score、display score、有效封頂、提示門檻、54 詞 validator 的明確契約。
3. **純函式測試：** 建立角色／variant fixtures，涵蓋公式端點、門檻、NaN／Infinity、缺欄、超限與未知欄位。
4. **資料安全修正：** 先實作讀取驗證、來源仲裁、寫入佇列、錯誤回報、flush 與備份／回復。
5. **面板／W0 修正：** 依 schema 相容性保留手動值，W0 不得意外重設；跨角色隔離。
6. **產品主程式整合：** 僅修改唯一主程式；每個工作包分開 commit，保留可回退點。
7. **瀏覽器與桌面驗證：** 靜態／fixture／瀏覽器／Windows／pywebview 分層記錄。
8. **交付與發布：** 完整 HTML、適用的嵌入版、來源 SHA、產物 SHA-256、測試紀錄；網站發布另行驗收。

## 5. 必須維持的安全原則

- 不覆寫 v70 FIX8。
- 不建立平行產品 HTML；v71 唯一主程式維持 `shared/app/ZZZ54Score_v70_Source.html`。
- 不把 `keep` 無差別套用所有切換；欄位 key 相同不是語意相容證明。
- 不把未知／損壞存檔清理成空資料後自動回寫。
- 不把不同來源的舊資料混合後直接覆蓋；先驗證、仲裁、備份、再寫入。
- 不以 13 項合成測試或靜態掃描宣稱存檔安全、Windows 穩定或產品驗收完成。
- 不 merge／rebase／force push，不部署 Google Sites，不發布未核准版本。
- 所有玩家資料測試使用合成資料，不讀取或外傳真實玩家存檔。

## 6. 本輪結論

目前已完成的是：Repository 基線重核、既有 78 份 testing 文件清點、WP-15／WP-27 證據邊界重核，以及整批工作包集中登錄。

目前尚未完成的是：產品 HTML 修正、Builder 修正、完整公式與 schema 驗證、瀏覽器／Windows 實測、正式交付與發布。

**不得填寫整體完成百分比。** 現有資料沒有經負責人核定的完整測試案例分母，也尚未完成所有工作包的執行；以文件數或已知問題數計算百分比會造成假進度。

## 7. 下一個實際交付目標

下一步優先完成 WP-07 剩餘來源仲裁、linked/native flush 與故障注入；同時將 60 Agent／62 Variant 欄位 schema 套入逐入口相容回歸。公式／提示工作包持續獨立處理，不把靜態盤點視為驗收。


## 8. 2026-12-19｜WP-07／WP-08 第一批實作更新

本輪實際修改（均在 audit branch，未發布）：

- Builder `load_save()`：讀檔例外改為記錄後拋出 RuntimeError；檔案不存在回傳 None，避免讀取錯誤被偽裝成空存檔。
- Builder 存檔相關 JSON 解析：改用嚴格 JSON parser，拒絕 NaN／Infinity／-Infinity。
- HTML `sanitizeTeamSlots()`：統一驗證 JSON import、localStorage、native hydrate、share restore 的三個 team slots；拒絕非有限數值與非法 m/w 範圍。
- linked JSON：root／Box 驗證通過才綁定寫入目標；驗證失敗顯示錯誤，不再繼續宣稱成功綁定。
- linked JSON autosave：新增 Promise chain 序列化實際寫入，降低舊 payload 晚完成覆蓋新 payload 的風險。
- 新增 AST production-method 測試檔：`docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py`；已擴充完整存檔結構、未知版本、非法 Box/prefs/teamSlots/W0 map 及拒絕覆寫案例。
- 新增實作紀錄：`docs/testing/2026-12-19-v71-wp07-wp08-save-guard-first-implementation.md`。

驗證：
- v71 HTML inline scripts：V8 編譯 2/2 通過。
- teamSlots sanitizer：7 組合成案例 7/7 通過。
- Builder save guard 隔離方法鏡像測試：8/8 通過；此結果不是 AST production-method 測試，也不是 Windows 實機驗收。
- AST production-method 測試檔已提交，尚未在本執行環境直接執行。
- pagehide／關閉 flush、localStorage 損壞保護、完整存檔 schema、Windows／pywebview 實機仍未完成。

本更新不改變 WP-07／WP-08 整體狀態：仍為進行中。


### WP-07／WP-08 追加收斂（2026-12-19）

在第一批實作後追加：
- localStorage Box parse/root/record 異常時啟用 recovery block，阻止 browser／native autosave 覆蓋原始 Box；有效匯入或合法 native hydrate 才解除。
- native hydrate 嚴格要求 root object + Box object，完整 hydrate 成功後才標記讀取成功；invalid native payload 不觸發 native writeback。
- 一般 JSON import 拒絕未知 root object、錯誤 Box 型別及非空但無法辨識的 Box。
- linked full payload 匯入補上 portraits 還原。
- 最新 inline script V8 syntax compile 2/2 成功。
- 本追加仍未覆蓋 prefs/notes/portraits 各自損壞保護、close/pagehide flush、完整 schema、Windows／pywebview 實機。


## 2026-12-19 第二輪執行追加（WP-07 / WP-08）

- 已完成：Builder 對存檔 JSON 使用 strict parser，拒絕 NaN / Infinity；native read I/O error 不再偽裝成空存檔。
- 已完成：唯一產品 HTML 增加 notes / portraits / prefs 損壞讀取封鎖；任何區塊無法安全讀取時，暫停完整 native / linked payload 寫入。
- 已完成：完整匯入及 linked JSON 綁定對明確存在但型別錯誤的 notes / portraits / prefs 欄位拒絕處理。
- 已完成：teamSlots 嚴格數值驗證。
- 已完成：AGENTS 執行期 schema 展開，60 Agent／62 Variant／245 欄位實例；只有 Miyabi m0/m2、Yixuan m0/m1 兩組多 variant，四方向 key/label/unit/step 相同。已加入 C1 保留白名單及超新上限保留原值警示。
- 已確認：ER 欄位 unit 17 筆為 `/s`、3 筆為空，暫列待核定；`pen` 與 `pen_p` 不混用。
- 已完成：同角色同 variant 的 W 變更、W0 tier、W0 custom preset 與 apply 四個操作改採 `keep`，符合 C0 欄位定義不變原則；不再將手動面板值重設成 max。跨角色不沿用；兩組已知 M variant pair 已有欄位逐欄比對與 C1 保留。
- 靜態驗證：產品 HTML 兩個 inline script 均可編譯；抽取正式 sanitizeTeamSlots 執行 9 組合成案例，9/9 通過。
- 已新增可重跑測試：`docs/testing/2026-12-19-v71-wp07-html-save-guard-static-tests.mjs`、`docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py`。
- 已完成：Node 測試檔語法編譯檢查，並在 V8 重跑核心邏輯（inline scripts 2/2、teamSlots fixtures 9/9、Box/notes/portraits/prefs section schema fixtures 24/24、C1 變體 pair 4/4、same-variant keep 呼叫點 5）。
- 尚未實測：Node CLI 在 Repository 工作目錄執行、Builder AST 測試實際執行、瀏覽器 localStorage 故障注入、linked JSON 真實寫入競速、pywebview / Windows、關閉 flush、Google Sites。
- 執行紀錄：`docs/testing/2026-12-19-v71-wp07-save-protection-second-pass-result.md`。
- 產品 HTML Blob SHA：`aa35eb6596859d568702870928ca42e8cc2f4d46`；Builder Blob SHA：`f564865e5bbf68e3ced55860520abd02db6f0003`。
- 本次追加不代表整批結案；其餘 WP 仍依原登錄逐項關閉，不宣稱整體百分比。


## 2026-12-19｜WP-08 搬遷回復保護追加

- 已修正：舊存檔搬遷目的檔 SHA-256 驗證失敗時，若原目的檔有備份，先驗證備份 SHA 再原子還原。
- 已修正：備份還原失敗時，嘗試隔離 active destination；首次搬遷無舊目的檔時，隔離未驗證目的檔，不讓下次啟動直接讀取。
- 新增正式 Builder AST 回歸測試：`docs/testing/2026-12-19-v71-wp08-migration-rollback-tests.py`，涵蓋既有目的檔還原、首次搬遷隔離、還原失敗隔離、正常搬遷。
- 尚未執行該 Python 測試檔；Windows／portable／LOCALAPPDATA 實機搬遷尚未驗收。
- Builder Blob SHA：`f564865e5bbf68e3ced55860520abd02db6f0003`。
- 執行紀錄：`docs/testing/2026-12-19-v71-wp08-migration-rollback-implementation.md`。


## 2026-12-19｜WP-07 Box schema 與 WP-08 rollback 再追加

- Box record validator 已套用至 localStorage、native hydrate、JSON import、linked JSON；驗證 agent id、record object、owned/pct/m/w 型別與範圍、拒絕未知 record 欄位。
- native hydrate 的 PREFS_KEY 直接寫入已受 `prefsStorageReadBlocked` 保護；損壞 prefs 不會在 finally 被預設值覆蓋。
- 完整玩家存檔匯入會套用經驗證的 prefs；notes／portraits／prefs 各自通過對應 validator 才解除封鎖。
- 合成資料驗證：Box／notes／portraits／prefs／full-payload schema fixtures 24/24；teamSlots 9/9；C1 變體 pair 4/4；inline script compile 2/2；prefs 寫入守門 2/2。
- WP-08 搬遷 SHA 核對失敗時，有備份則先核對備份再還原；無舊目的檔或還原失敗時隔離未驗證 destination。
- 新增 `docs/testing/2026-12-19-v71-wp08-migration-rollback-tests.py`，尚未實際執行；Windows / portable / LOCALAPPDATA 實機搬遷仍未驗收。
- 最新產品 HTML Blob SHA：`aa35eb6596859d568702870928ca42e8cc2f4d46`；Builder Blob SHA：`f564865e5bbf68e3ced55860520abd02db6f0003`。


## 2026-12-19｜完整 native payload schema 再追加

- 新增 `isValidDesktopPayload`：完整驗證 root keys、Box records、notes、portraits、prefs、lang 等欄位；native hydrate、完整 JSON import、linked full JSON bind 共用此 gate。
- 未知 root 欄位或任何已知區塊格式錯誤時，拒絕整份 full payload；避免只還原可辨識部分後把未知資料靜默丟棄。
- Native hydrate 的 PREFS_KEY finally write 只有在 `prefsStorageReadBlocked === false` 時執行；不再繞過 prefs corruption guard。
- V8 合成驗證：Box／notes／portraits／prefs／full payload schema 24/24；兩個 inline scripts compile 2/2；prefs direct-write guard 2/2。
- 最新產品 HTML Blob SHA：`aa35eb6596859d568702870928ca42e8cc2f4d46`；Node regression script Blob SHA：`461fb85b331f91d491f69d303960a186d1921753`。


## 2026-12-19｜WP-07 / WP-10 close-time flush 追加

- HTML 新增 `flushPendingSaves()`，關閉前排入最新 native / linked JSON payload，等待 native write chain 與 linked write chain 完成並檢查結果；pagehide 另做 best-effort。
- Builder 新增 `flush_window_saves_before_close()`，接入 pywebview `window.events.closing`；等 JS flush callback，最多 12 秒，未確認成功即取消關閉，避免未寫完就退出。
- V8 抽取並執行正式 flush 函式 mock：成功、native write fail、linked write fail、資料封鎖、shared snapshot 共 5/5 通過。
- Node regression script 全部測項在 V8 mock host 執行通過；Python AST close helper 測試已新增但未實際執行。
- 尚未驗證：真實 Chromium／pywebview callback、Windows 關閉流程、WebView2、實際檔案系統權限與關閉競速。
- HTML Blob SHA：`aa35eb6596859d568702870928ca42e8cc2f4d46`；Builder Blob SHA：`f564865e5bbf68e3ced55860520abd02db6f0003`。
- Node test Blob SHA：`50571cc2c9b73381f7eb673fc4cc9be49035a17a`；Python test Blob SHA：`8bea71973d3251b13a169893c088f5202df4dbec`。


## 2026-12-19｜WP-02／WP-03／WP-05 連續修正追加

- W0 custom 新增 `w0ByVariant` prefs map，以 `agentId::variantId` 為 key，分別保存 tier、preset、presetName、delta；切換 agent／variant 時載入對應狀態，不再共用單一全域 custom state。
- W0 map validator 只接受實際存在的 agent/variant；delta key 必須存在於該 variant.fields，數值必須為有限數字且受長度／數量上限限制；native、linked、browser prefs hydrate 皆經共同 prefs validator。
- CRIT 提示新增共用狀態函式：低於100%明示未暴擊風險；超過100%列出溢出量並明示超額不加收益、不直接扣分；剛好100%才顯示精準滿百。
- 修正通用強攻、星見雅 M0/M2、儀玄 M0/M1、命破共用工廠、葉瞬光與洛克茜提示；洛克茜暴率與3.12回能拆開判斷，避免只滿一項卻宣稱全部達標。
- 鋒御挽晝／克拉蕾200%二次銳暴門檻由198%容忍判定改為精確200%，並明示差距／超額；超出／超額提示會觸發警告樣式。
- 修正葉瞬光與奧菲絲靜態描述：進戰100.6%／100.4%是溢出，不再稱「不溢出」；星見雅與儀玄描述亦改為符合加成後的實際數值。
- Regression harness 加入W0隔離、W0 schema、CRIT低於／剛好／超過100%、200%二次銳暴邊界、超額警告與靜態描述檢查；在V8 mock host執行通過，inline scripts compile 2/2。
- 本輪產品 HTML Blob SHA：`bdd68c504458e0b314320c9d77e0943708a9bd92`；Node regression test Blob SHA：`1da6ad66769f975771fc6c3f681bd5a8964d8cb5`。
- 本輪尚未完成：真實瀏覽器互動、玩家資料往返、Windows／pywebview實機；W0 delta依據、各角色公式外部依據及其他複合提示仍需整批核對。

- 追加發現並修正：W0 role presets 可能包含當前 agent/variant 不具備的欄位（例如防護 preset 的 imp、支援 preset 的 pen_p、強攻 preset 的 er）。原先全域欄位 allowlist 會把這些 key 寫入 prefs，與精確 variant validator 衝突。現改為保存前只保留 active variant.fields 的 delta keys，並新增「角色 preset 含不支援欄位」回歸案例。


## 2026-12-19｜WP-08 Builder 完整結構守門追加

- Builder 的 `_is_valid_player_save_dict()` 已由 root dict + box dict 最小 gate，擴充為結構驗證：root keys、v70 version、Box record欄位與數值、notes、portraits、prefs、teamSlots、W0 context map、delta型別與數值界線。
- Builder 不持有完整 AGENTS registry，因此只檢查 W0 context key 的結構與 delta 型別；agentId／variantId 是否存在、delta key 是否屬於該 variant，仍由 HTML `isValidDesktopPayload/isValidPrefsData/isValidW0ByVariant` 最後守門。
- Python regression test 已加入完整合法 payload、未知 root/version、非法 Box record、notes/portraits/prefs/teamSlots/W0 delta、invalid write 不覆蓋原檔等案例。
- 嚴格 JSON 仍拒絕 NaN／Infinity；`load_save()` 的 missing 與 read error 保持不同結果；atomic replace 流程未改。
- 本輪 Builder Blob SHA：`6a7bffbd7e2ecb4630e253112a3dbd23766fd0d1`；Python regression test Blob SHA：`b2f1155c02e5821cb5b897c29bd9dce2c09bad6d`。
- Node V8 regression harness（對最新 HTML）通過；Python AST production-method test 已擴充但尚未在實際 Python／Windows Builder 環境執行；不可把鏡像邏輯檢查當成正式測試通過。
