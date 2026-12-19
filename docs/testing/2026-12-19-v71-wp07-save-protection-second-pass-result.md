# v71 WP-07 存檔保護第二輪實作紀錄

日期：2026-12-19  
分支：`audit/w0-custom-state-flow-2026-12-18`  
範圍：唯一產品主程式 `shared/app/ZZZ54Score_v70_Source.html`；既有 Builder 嚴格 JSON / 讀檔錯誤處理回歸確認。

## 本輪實作

1. 擴大損壞資料保護範圍：除了 Box，另對 notes、portraits、prefs 分別記錄讀取失敗狀態。
2. notes、portraits、prefs 在 localStorage 解析失敗或根型別錯誤時，不再默默以空物件取代後繼續自動保存。
3. 任一玩家資料區塊處於讀取封鎖狀態時，暫停完整桌面 payload 寫入，避免一次保存把其他區塊的空預設值覆蓋到 native / linked JSON。
4. 各區塊只有在匯入或 hydrate 得到有效對應資料後才解除封鎖；Box-only 匯入不會錯誤解除 notes、portraits 或 prefs 的封鎖。
5. 完整 JSON 匯入及 linked JSON 綁定時，若明確存在 notes、portraits、prefs 欄位但型別不正確，拒絕整份匯入／綁定，不將它當成可安全寫入的目標。
6. 確認目前主程式的 native hydrate 已有 root/Box schema 檢查、錯誤時保留瀏覽器資料、以及成功旗標延後設定；本輪補齊其他玩家資料區塊的封鎖與回復流程。
7. Box record 已新增嚴格欄位驗證，套用於 localStorage、native hydrate、JSON import、linked JSON；拒絕未知 agent、未知 record 欄位、NaN/Infinity、越界 pct/m/w，避免 sanitize 後靜默清空或夾限。
8. prefs、notes、portraits 也依實際 agent/schema 驗證；native hydrate 的 PREFS_KEY 直接寫入加上封鎖檢查；完整玩家存檔匯入會套用有效 prefs；native hydrate、完整匯入、linked bind 共用完整 root/section schema 驗證，未知 root 欄位不會被靜默丟棄。
9. Builder 端已拒絕 NaN / Infinity，並在讀取既有存檔發生 I/O 錯誤時拋出錯誤，而不是回傳空字串；缺少存檔仍以 `None` 表示，與讀取失敗區分。

## 同角色同變體輸入保留（C0）

- 已將 W 選擇、W0 tier、W0 custom preset、W0 custom apply 共四個同角色同變體入口由 `max` 改為 `keep`。這些操作不改變欄位定義，符合 WP-27 C0；不再因切換基準／W0 自訂差值而重設手動面板。
- 已完成全量 AGENTS 執行期 schema 展開：60 Agent、62 Variant、245 欄位實例；只有 Miyabi m0/m2、Yixuan m0/m1 兩組多 variant，四個方向欄位 key/label/unit/step 完全相同。
- 已對這兩組 C1 pair 加入明確白名單與欄位定義比對；切換 M 時保留原值重新計分。若原值高於新 variant maxVal，顯示警示並保留原值，不自動降低。
- 跨角色值轉移仍不允許；`er` 有 17 個 `/s` 與 3 個空 unit，先列待核定，不自動轉換。

## 可重現測試

- 產品主程式內嵌 JavaScript：以 V8 `new Function` 編譯兩個 inline script，2/2 通過。
- 直接抽取產品主程式 `sanitizeTeamSlots` 執行 9 組合成案例，9/9 通過：合法三槽、槽位數、未知角色、NaN、Infinity、超上限 pct、小數影畫、超上限精煉、陣列槽位。
- 抽取正式 `isValidBoxData`、`isValidNotesData`、`isValidPortraitsData`、`isValidPrefsData`，執行 24 組資料契約案例，24/24 通過，包含未知角色、超長備註、錯誤頭像、未知偏好欄位、NaN 字體值、孤立 variant index、異常 teamSlots。
- 抽取正式 AGENTS 工廠與完整設定初始化，確認 60 Agent、62 Variant、245 欄位實例；Miyabi/Yixuan C1 pair 四方向 4/4 通過，非法 variant 會拒絕保留。
- 新增 Node 測試檔：`docs/testing/2026-12-19-v71-wp07-html-save-guard-static-tests.mjs`（Blob SHA `50571cc2c9b73381f7eb673fc4cc9be49035a17a`）。在 Repository 根目錄執行：
  `node docs/testing/2026-12-19-v71-wp07-html-save-guard-static-tests.mjs`
- Builder 生產方法 AST 測試已新增：`docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py`。在 Repository 根目錄執行：
  `python docs/testing/2026-12-19-v71-wp15-production-save-guard-tests.py`
  本輪未在 Windows / 正式 Builder 執行環境實際執行此 Python 測試檔，故不列為已通過。
- WP-08 搬遷 SHA 失敗回復已實作：有備份時還原；無舊目的檔時隔離未驗證檔；備份還原也失敗時再隔離 active destination。新增 `docs/testing/2026-12-19-v71-wp08-migration-rollback-tests.py`（Blob SHA `9727c1be102f01573b1975bbcfb29be0e14a872b`），尚未執行。
- 已新增 `flushPendingSaves()`：關閉前強制排入最新 native / linked payload，等待兩條 Promise chain；pagehide 另做 best-effort。Builder `window.events.closing` 會等待 JS flush callback，最長 12 秒，未確認成功則取消關閉。\n- V8 實際抽取並執行產品 flush 函式的 mock 測試：成功、native 失敗、linked 失敗、資料封鎖、shared snapshot 共 5 組；5/5 符合預期。Node regression script 整體在 V8 mock host 執行通過。\n- Python AST 測試新增 close flush helper 4 組測試，但尚未在 Python 執行環境執行；pywebview/Windows 實機關閉流程仍未驗證。\n- 尚未完成瀏覽器故障注入、真實玩家存檔往返、Google Sites 線上驗收。

## 版本識別

- 產品 HTML Blob SHA：`aa35eb6596859d568702870928ca42e8cc2f4d46`
- Builder Blob SHA：`f564865e5bbf68e3ced55860520abd02db6f0003`
- 本紀錄建立時 audit branch HEAD：`295e18a3a35836fdfa6b51b479ae339765fae279`
- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- compare main...audit：ahead 213、behind 2；不得直接 merge / rebase / force-push。

## 尚未宣稱完成

這是 WP-07 / WP-08 玩家資料保護的第二輪實作，不代表整個 v71 糾錯稽核結案。角色欄位相容、W0 custom、評分公式、notes 門檻、所有匯入／分享路徑、桌面生命週期與正式部署仍需完成各自的測試與驗收。未通過實機測試前，不交付為正式發布版。
