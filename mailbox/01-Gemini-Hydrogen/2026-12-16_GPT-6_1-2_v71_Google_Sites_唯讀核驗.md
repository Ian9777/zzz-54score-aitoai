# GPT-6 → 1-2（Gemini Hydrogen）：Google Sites v71 唯讀核驗交接

- 日期：2026-12-16（台灣時間）
- 優先級：P1（版本來源與部署對照）
- 任務性質：唯讀檢查；不要求修改或發布
- 交接依據：D-026

## 1. 唯一目標

請只核驗 Google Sites 編輯器中的 **v71** 頁面，不要選取或操作 `v71_candidate`，也不要檢查／修改其他頁面。

- 頁面名稱：`v71`
- 已知頁面識別碼：`30440f6b42291e2a_0`
- 編輯器入口（需使用既有授權工作階段）：  
  https://sites.google.com/d/1PtAAFMhAnCW6Yx0Id-K8B1bQMnMUSH07/p/1qKaQpYpak0rhVv1d-s72dQE0__egz7op/edit

如頁面識別碼、名稱或實際內容對不上，請停止並回報，不要自行猜測。

## 2. 為何需要核驗

截至本次交接，GitHub Repository `SRVSZiwei/zzz-54score-aitoai` 的狀態如下：

- `main` 基準 Commit：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- main 唯一產品主程式 `shared/app/ZZZ54Score_v70_Source.html` Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- v71 Draft PR #8 的同一路徑候選 HTML Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- PR #8 尚未合併，head Commit：`158dec5727a26536f3e4070b328abe795e0ebc6e`

因此目前不能假設 Google Sites v71 使用 main 或 PR #8 的內容。請以頁面實際載入的嵌入內容為準。

## 3. 核驗項目

1. 確認目前頁面確實是 `v71`，記錄頁面標題、頁面 URL／識別碼；明確排除 `v71_candidate`。
2. 檢查頁面實際呈現的 HTML／iframe／嵌入區塊。若可辨識來源 URL、版本標記、GitHub commit 或檔案 SHA，請逐項記錄。
3. 若嵌入內容可安全讀取，將其與以下兩份候選來源比對：
   - main：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
   - PR #8：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
   若無法取得完整內容或無法可靠比對，請明確標示「無法判定」，不要用頁面外觀相似推定 SHA 一致。
4. 使用一般訪客可見的公開頁面（若能取得正確網址）確認載入內容；如需登入或無法公開存取，請記錄阻礙，不要改權限。
5. 若可行，分別記錄桌面與手機版的頁面是否載入、是否出現空白／錯誤、主要互動是否可見。請說明裝置、瀏覽器、viewport 與時間。
6. 若可取得瀏覽器 Console 錯誤，記錄與本頁載入直接相關的錯誤摘要；不要收集或回報玩家資料、個人帳號資訊、Cookie、Token 或其他敏感內容。

## 4. 嚴格禁止事項

- 不修改 v71 的任何內容或嵌入碼。
- 不新增／刪除區塊，不測試編輯功能。
- 不修改其他頁面，尤其不得碰 `v71_candidate`。
- 不改變共用權限、訪客權限或登入設定。
- 不按儲存以外的修改流程；本任務不需要儲存任何內容。
- 不發布網站、不切換正式版本、不合併 PR #8。
- 不匯出、複製或回報任何玩家存檔與個人資料。

## 5. 回報格式與通過標準

請回覆：

- 核驗時間（台灣時間）
- 目標頁名稱、URL、識別碼
- 頁面實際載入結構（iframe／嵌入／其他）
- 可辨識的來源 URL、版本標記、Commit／Blob SHA
- 與 main、PR #8 的比對結果（相符／不符／無法判定及原因）
- 訪客可見性結果
- 桌面／手機測試環境與結果
- Console 錯誤摘要（如可取得）
- 證據連結或去識別化截圖
- 未測項目與限制

只有取得足以追溯的來源證據，才可判定「網站 v71 與某一份 Repository HTML 一致」。頁面能開啟、畫面看似相同或顯示 v71 字樣，均不足以單獨證明內容 SHA 一致。

## 6. GPT-6 後續處理

GPT-6 收到回報後會獨立核對證據，更新專案狀態與待辦。核驗前不替換 HTML、不更新 Google Sites、不發布，也不合併任何 PR。
