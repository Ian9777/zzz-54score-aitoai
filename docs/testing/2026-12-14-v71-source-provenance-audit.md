# v71 產品主程式來源與 QA 管線核對紀錄

日期：2026-12-14（台灣時間）
工作分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
PR：#8（Draft / Open / 未合併）

## 本輪核對目的

確認 v71 目前 QA、公式盤點與瀏覽器測試是否以使用者指定的 v70.15 為唯一開發基準，避免測試成功但實際測錯產品 HTML。

## 已核對檔案與 Blob SHA

| 檔案 | Blob SHA | 本輪觀察 |
|---|---|---|
| `shared/releases/incomplete/v70.15/ZZZ54Score_v70.15.html` | `9f40b138b9bafe8986edc6a2883aba28865593c1` | 原始參考檔，唯讀 |
| `shared/app/ZZZ54Score_v70_Source.html` | `239d95e7244ecfda3f68b6a319d623ab1dd4a45e` | 現有 v71 candidate；不可直接視為已證明由 v70.15 派生 |

兩份 HTML 全文不同：
- v70.15：704,319 字元、8,904 行。
- 現有 candidate：712,177 字元、8,972 行。
- 第一個不同處在第 7 行（頁面標題／後續內容）。
- 兩者尾端有 209 行連續相同。
- 現有 candidate 含 `v71-candidate`、`schemaVersion: 2`、`lastModelPct`、`displayPct`、`modelPct` 等 v71 標記；v70.15 原始檔不含這些標記。
- 兩者皆含 `restoreRaterOptions`、`buildFactionSearchPresets` 等功能字串。這些字串相同本身不足以證明 candidate 的來源是 v70.15。

## 已確認的 QA 基準錯置

以下檔案仍把 `shared/app/ZZZ54Score_v70_Source.html` 寫死為測試／產物來源：

1. `.github/workflows/v71-static-qa.yml`
   - 執行 `tools/qa/v71-static-audit.mjs`
   - 執行 `tools/qa/v71-formula-inventory.mjs`
   - artifact 上傳 `shared/app/ZZZ54Score_v70_Source.html`

2. `.github/workflows/v71-pretest.yml`
   - paths filter 監看 `shared/app/ZZZ54Score_v70_Source.html`
   - 呼叫 `tools/validate_v71.mjs`

3. `tools/qa/v71-static-audit.mjs`
   - TARGET 寫死為 `shared/app/ZZZ54Score_v70_Source.html`
   - EXPECTED_GIT_BLOB_SHA 寫死為現有 candidate 的 Blob SHA

4. `tools/qa/v71-formula-inventory.mjs`
   - 直接讀取 `shared/app/ZZZ54Score_v70_Source.html`

5. `tools/validate_v71.mjs`
   - 直接讀取 `shared/app/ZZZ54Score_v70_Source.html`

因此，現行 workflow 即使成功，也只能證明「現有 candidate 通過其自身測試」，不能證明「從 v70.15 建立的 v71 主程式通過測試」。

## 本輪處理決定

- 不修改、不覆寫 v70.15。
- 不把現有 candidate 假定為 v70.15 派生版本。
- 不直接把 v70.15 原始檔當成 v71 測試目標，因為現行 v71 測試包含 model/display score 分離、schema v2、完整 JSON 與分享相容性等 v71 專屬斷言。
- 不建立第二份未經來源核對的產品 HTML。
- 暫不修改 workflow 指向不存在的新檔案，避免製造必然失敗或假綠燈的管線。

## 必須先完成的後續工作

1. 以 v70.15 Blob SHA 為唯讀根基，逐項盤點 PR #5、PR #8 及相關提交的實際差異。
2. 產生可審閱的 v70.15 → v71 移植清單與逐檔 diff，確認每項改動有來源、理由及回退點。
3. 建立唯一 v71 主程式檔案（新檔名須在工作線中統一決定），由 v70.15 派生並逐項移植已核准的 v71 功能。
4. 只有在新主程式與移植清單完成對照後，才將 static audit、formula inventory、browser pretest、workflow artifact 全部切換到該唯一 v71 檔案。
5. 新管線須額外驗證 v70.15 原始 Blob SHA 未變，並驗證 v71 主程式符合預期移植清單。
6. 重跑 GitHub Actions；未有成功 run 前，不宣稱 CI 通過。

## 驗證狀態

- [x] Repository 工作分支存在。
- [x] PR #8 為 Draft / Open / 未合併。
- [x] v70.15 與現有 candidate 的 Blob SHA 已核對。
- [x] 五個 QA／workflow 檔案已讀取並定位硬編碼路徑。
- [x] 已確認兩份 HTML 全文不同且現有 QA 指向 candidate。
- [ ] v71 新唯一主程式由 v70.15 正式派生。
- [ ] workflow／audit／inventory／browser test 全面切換至新主程式。
- [ ] GitHub Actions 最新 head 全綠。
- [ ] 瀏覽器實機與 Windows／WebView2 驗收。

本紀錄是來源稽核，不代表 v71 已完成，也不授權合併、發布或部署。
