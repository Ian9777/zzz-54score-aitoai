# v71 桌面存檔版本標記與跨版本 hydrate 相容性稽核（F-226）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：唯讀靜態追查；只新增稽核文件，不修改產品程式。

## 一、結論

桌面完整 payload 目前固定寫入 `version: 'v70'`，但 hydrate 讀取時沒有檢查 `data.version`，也沒有獨立的 schema version 或 migration 分流。這代表版本標記目前只是輸出欄位，沒有成為讀取端的相容性保護。

這不等於已證明舊版存檔一定不能讀取；實際上部分欄位採寬鬆讀取，未知欄位也會被忽略。真正缺口是：程式無法明確區分已知舊格式、目前格式、未來格式及不相容格式，且無法依格式版本選擇安全遷移策略。

## 二、靜態程式證據

1. `buildFullDesktopPayload()` 回傳：
   - `version: 'v70'`
   - `savedAt`
   - `lang`
   - `box`、`notes`、`portraits`
   - `prefs`（含 view、agent、variantIdx、raterM、raterW、raterStage、teamSlots、desktopLocMode、字體比例）。
2. 全檔未找到 `schemaVersion` 欄位。
3. `hydrateFromPywebview()` 對 native raw 執行 `JSON.parse(raw)` 後，立即將 `nativeSaveReadOk = true`；沒有先驗證頂層必須為 object、`version` 必須受支援，或 `box`／其他欄位是否符合完整 payload schema。
4. hydrate 只在欄位存在且型別符合部分條件時更新記憶體；缺少欄位通常沿用當前記憶體值。若沒有 prefs，則走另一個顯示分支；finally 仍會寫入目前 Box 與 prefs，且只要 `nativeSaveReadOk` 為 true 就呼叫 `syncDesktopDiskSave()`。
5. 因此 `{}`、`[]`、`null`、JSON 字串或其他可成功 parse、但不是本產品完整存檔格式的內容，可能被標記為讀取成功並觸發目前記憶體狀態回寫。這與 F-223「native schema 驗證不足」同根，F-226補充的是版本標記未參與相容性判斷，不另計一個獨立資料遺失 Bug。
6. 前端另有舊版 LOCALAPPDATA → portable 的搬遷 UI，會先呼叫 native `migrate_legacy_save(false)`，目的檔存在時要求確認，並提示先建立可驗證備份；成功後再呼叫 hydrate。前端可見來源 JSON 無效時會回報停止，但後端實際檢查細節尚未由本輪可讀程式碼驗證，不能推定所有格式均有完整 schema 驗證。

## 三、風險與判定

- **已確認的設計缺口：** `version: 'v70'` 沒有被 hydrate 讀取端使用；沒有獨立 schema version／migration gate。
- **與 F-223 的交集：** parse 成功不代表結構相容，native hydrate 可能把不相容內容當成功讀取並回寫。F-226不重複計算此覆寫風險。
- **尚未證實：** 現有實際 v70／v71存檔是否有欄位不相容、舊版資料是否在目前程式下造成具體錯誤；須用代表性真實備份做隔離測試。
- **產品決策待定：** 是否將 `version` 改為產品版本、另增 `schemaVersion`，以及對未知未來版本採拒絕讀取、唯讀匯出或允許降級。不可在稽核階段自行決定。

## 四、建議測試矩陣（未執行）

| 輸入類型 | 預期安全行為 | 本輪狀態 |
|---|---|---|
| 目前完整 payload（合法 box／prefs） | 完整讀取並可回寫 | 待實機 |
| 舊版合法 payload（缺少新欄位） | 明確套用對應 migration，缺欄位語意固定 | 待取得樣本 |
| 未來版本 payload | 不可靜默降級後覆寫來源 | 待實機 |
| `version` 缺失但結構合法 | 依明確舊版規則處理或提示，不可猜測 | 待實機 |
| `{}`、`[]`、`null`、JSON scalar | 拒絕當成完整存檔，不觸發成功回寫 | 靜態確認目前缺少頂層 schema gate |
| 格式錯誤 JSON | 保留原存檔及瀏覽器資料，不回寫空狀態 | F-224／F-223交叉 |
| 部分欄位缺失／型別錯誤 | 逐欄驗證並報告，不混用未標記來源狀態 | 待實機 |
| migration 中斷／寫入失敗 | 原始來源保留，可重試且不重複覆蓋 | 待後端與實機 |

## 五、修正依賴建議（未執行）

1. 先定義 payload schema 與獨立 `schemaVersion`；產品版本字串與資料格式版本不可混為一談。
2. 建立頂層型別及必要欄位驗證，再依 schema version 執行明確 migration。
3. 將「讀取成功」改為「schema 驗證及 migration 成功」後才允許 hydrate finally 寫回。
4. 對未知未來版本採保護策略，先保留原始檔與匯出能力，不自動降級覆寫。
5. 將 localStorage、native save、linked JSON、Box JSON 匯入共用相容性測試案例，但各入口保留不同的使用者確認與備份策略。

## 六、驗證界線

- **已完成：** 重新核對 audit branch 最新主程式；定位 `buildFullDesktopPayload`、`syncDesktopDiskSave`、`hydrateFromPywebview` 與舊版搬遷 UI。
- **靜態可確認：** payload 固定寫 `version: 'v70'`；未找到 schemaVersion；hydrate 不檢查 version，JSON.parse 成功即設讀取成功；finally 會在成功旗標下同步 native save。
- **尚未驗證：** Python/native 後端 migration 的完整 schema 規則、真實舊版備份相容性、跨版本實機回復、migration 中斷與磁碟寫入失敗。
- **未執行：** 未修改產品 HTML、未修改 v70 FIX8、未操作 Google Sites、未發布網站、未產生離線版／BAT／EXE。
