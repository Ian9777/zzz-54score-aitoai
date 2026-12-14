# 2026-12-15｜交接 1-2（Gemini Hydrogen）：v71 Google Sites LocalStorage 持久化診斷

## 目的與優先級
- 類型：v71 Candidate 保存功能驗收缺陷診斷。
- 初步等級：S2 / P1（依目前使用者提供的實機結果；根因尚未確認）。
- 目標：確認 Google Sites iframe 中 Box／單人面板資料在同一瀏覽器重新載入後消失的根因，並提出可行且不違反正式決策的修正方案。
- 不得先把此問題定義成 Google Sites 的正常限制，也不得只加警告就結案。

## 目標與基準
- Google Sites 候選頁：https://sites.google.com/view/zzz-54score/v71_candidate
- Repository：https://github.com/SRVSZiwei/zzz-54score-aitoai
- PR #8：Draft／Open，未合併：https://github.com/SRVSZiwei/zzz-54score-aitoai/pull/8
- 工作分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- 本次交接時 HEAD：`f6a11876c3c695d20efa18c5a2eb853901494619`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- canonical HTML Blob SHA：`239d95e7244ecfda3f68b6a319d623ab1dd4a45e`
- v70 FIX8 唯讀；main 不得修改；不得合併或發布。

## 已知證據（專案負責人提供）
- 測試時間：2026-12-15 01:06:15（Asia/Taipei）。
- 測試身分：登出／一般訪客；桌面瀏覽器代理；viewport 1280×937；Google Sites iframe 1030×880。
- 測試者以虛構資料修改單人面板與 Box，頁面內即時顯示更新；重新整理整個頁面後，兩者都回到預設值。
- 其餘 v71 候選功能多項通過；未提供瀏覽器儲存空間 DevTools 證據，亦未確認是 localStorage 寫入失敗、iframe origin 改變、儲存分區／清除，或啟動流程覆寫。
- 這是已回報的真實候選環境失敗；不可用 GitHub Actions 的本機 HTTP Chromium reload PASS 抵銷。

## 靜態程式核對（GPT-6）
- `STORAGE_KEY` = `zzz_v34_box_v1`；`PREFS_KEY` = `zzz_v34_prefs_v1`；另有 notes／portraits keys。
- 主程式啟動時直接從 `localStorage.getItem(...)` 讀取 Box／prefs／notes／portraits。
- `saveStorage()` 與 `savePrefs()` 直接寫入 `localStorage.setItem(...)`，沒有看到網站模式／桌面模式的條件分流。
- `syncDesktopDiskSave()` 另外檢查 `window.pywebview.api.write_save`，屬桌面原生磁碟保存的額外路徑；不能因此把共用 LocalStorage 保存說成桌面專屬。
- D-001 規定模式切換不得自行改變存檔格式或存檔位置。
- v71 Acceptance Checklist 將「重新開啟、關閉瀏覽器／程式再啟動、存檔自動回復」列為必要項目，尚未通過前不可勾選。

## 請執行的診斷（僅虛構測試資料）
1. 記錄候選頁最外層頁面及實際工具 iframe 的 origin、frame URL、sandbox／allow 屬性（若可見），不得只記 Google Sites 外層 URL。
2. 在 iframe 執行唯讀／可清理的 LocalStorage round-trip：寫入唯一虛構診斷值、立即讀回、重新整理後再讀回；記錄是否拋 SecurityError／QuotaExceededError。
3. 分別測試 iframe 內部重新整理、Google Sites 外層重新整理、關閉該分頁再開、同一瀏覽器完全關閉後重開；每一步都記錄 origin 是否改變及測試 key 是否仍存在。
4. 比較同一候選 HTML 若能以穩定 HTTP URL 獨立開啟時的結果；不得猜測或自行建立新部署 URL。
5. 若可用 DevTools，檢查 Application → Storage 中對應 iframe origin 的 Local Storage 是否在 reload 後仍存在；只查看診斷 key，不讀取或匯出其他玩家資料。
6. 檢查是否有啟動程式碼、預設 Box 初始化、桌面 hydration 或 JSON restore 流程在 reload 後覆寫 LocalStorage；提供具體函式／呼叫順序證據。
7. 結論須區分：A. localStorage 寫入即失敗；B. 寫入成功但 reload 後儲存區消失；C. origin／partition 改變導致讀取不同區；D. 儲存仍在但程式啟動時覆寫／未還原；E. 其他，並附證據。

## 修正方案評估要求
- 優先評估能在同一瀏覽器、同一 Google Sites 訪客使用流程下持續保存的修正；不可只提供提示文字作為解決方案。
- 可評估 IndexedDB 或其他瀏覽器儲存 API，但必須先在同一 Sites iframe 實測可跨 reload／browser restart，不能只因 API 存在就宣稱可用。
- 不可自行新增私人 Google Sheets、Apps Script、遠端資料庫、帳號登入或收集玩家個資；這些不在目前核准範圍。
- 若 Google Sites 嵌入環境確實無法提供可靠持久化，請提出可驗證的替代交付路徑與明確限制，並說明為何在現有決策下無法修復；不得把這種限制當成已通過原需求。
- 不得修改 v70 FIX8、main、Google Sites 權限或發布內容；不得合併 PR #8。

## 回報格式
- 測試日期時間（台灣時間）、瀏覽器／OS、登入狀態、viewport。
- 每項步驟、實際 origin／frame URL、結果、錯誤訊息與必要截圖（請遮蔽無關帳號資訊）。
- 根因分類 A–E、可重現步驟、最小修正建議、風險與尚未驗證項目。
- 僅使用虛構資料；測試後清除自己建立的診斷 key，不清除既有使用者資料。
