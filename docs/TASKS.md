# 任務清單

> 本清單只追蹤近期可執行事項；中長期候選功能見 docs/ROADMAP.md。最新證據與整體判定見 [docs/STATUS.md](STATUS.md)。首頁驗收門檻見 [docs/HOMEPAGE_MVP_ACCEPTANCE.md](HOMEPAGE_MVP_ACCEPTANCE.md)。

## 現況基線（2026-12-13）

- [x] 專案負責人確認 A／B／C 分類；Repository 已在 main 建立 `site/`、`desktop/`、`shared/`。
- [x] 初版首頁已放入 `site/index.html`（Blob SHA：`2eda19d0756c25ddece0bba7d1eb3ba097d4ce0c`）；只代表初版檔案已保存，不代表通過驗收。
- [x] GPT-6 已對首頁初版提出靜態初審：2 項 P1、4 項 P2；尚未對搬遷後的 main 檔案完成修正版重審。
- [x] Claude Sonnet 5.5 已提交網站規劃與安全第一輪審查。
- [x] 首頁最新 Repository 來源已更新四語切換與 D-020 公開回報告知。當前 `site/index.html` Blob SHA `bdd14438ebffef48f9f5e527d1ed09fac597cde3`、嵌入片段 SHA `7d78e24744f1b989570d4f5f3ac7882fbdf6e5b3`；片段來源 SHA 已核對一致。**最新告知版尚未重新嵌入 Google Sites**，先前 SVG／Modal 實測只代表前一輪嵌入版本。
- [ ] 回饋資料契約、Apps Script 後端、報名後端、資料整理頁與冒險者公會尚未實作。

## 現階段｜Phase 1 首頁 MVP

- [x] GPT-6（2 號作者）：已讀取五階段最新版本與目標，建立首頁 MVP 驗收規格，明確列出範圍、阻擋決策、程式修正項目、URL 狀態及 Google Sites 桌面／手機驗收條件。此項是規格交付，不代表首頁程式已修正或實測通過。

- [x] GPT-6（2 號作者）：已重做 `site/index.html` 首頁 MVP；改成內嵌 CSS，移除 Tailwind CDN／外部字型，落實 D-004 工具先行與 D-013 側欄版本導覽，並修正本機草稿回報。
- [x] GPT-6（2 號作者）：同時補回饋分類、Blob URL 延後釋放、本機草稿資料格式驗證、對話框 Escape 與焦點管理。
- [x] GPT-6（2 號作者）：已直接提交新版至 main；新版 Blob SHA：`a65cdab91f5c747da84a30e37a1a90924dcb7c07`。
- [x] GPT-6（2 號作者）：已對 main 新版完成靜態檢查：JS 語法編譯通過、DOM ID 唯一且程式引用完整、無 CDN／外部字型依賴、P1 儲存錯誤處理及 P2 Blob／資料驗證／Escape／焦點邏輯已落實。
- [ ] GPT-6（2 號作者）：仍須實際瀏覽器執行與回歸測試；靜態編譯不等於互動驗收。
- [x] 3 號作者 Claude Sonnet 5.5：專案負責人回報其目前無法繼續本輪工作，已解除本輪獨立程式審查任務；既有第一輪安全審查保留，不再列為本輪阻塞依賴。
- [x] 專案負責人：上一版（首頁 SHA `5fa20106742c5b0cfea3f34f5ca1549752798a93`）已回報桌面無雙層捲軸／裁切、兩個 Modal 顯示正常；手機首屏、響應式與側欄選單正常。
- [x] 專案負責人：新版 SVG／提示條安全留白嵌入片段已重新嵌入正式 FP，桌面回歸通過；手機回饋 Modal 的填寫、產生草稿、內部捲動及關閉亦已確認無問題。
- [x] 專案負責人提供正式公開 FP 首頁網址：https://sites.google.com/view/zzz-54score-all/fp，已登錄為 D-012；自第五輪起首頁本身就是該 FP 頁內容，不再設置 fpUrl 或返回首頁連結。
- [x] GPT-6（2 號作者）：`SITE_CONFIG` 集中管理工具／資料／管理站／人工回饋／Apps Script URL；上述未核實項目維持空白。FP URL 不放入設定，因為首頁本身即為 FP。
- [ ] 專案負責人：重新確認舊 HoYoLAB 文章是否仍為指定人工回饋管道；確認前 `manualFeedbackUrl` 保持空白。
- [x] D-004 已決定且本輪維持：首頁以「開啟評分工具」為第一主入口，意見回饋作為醒目且緊鄰的第二主要入口；手機版工具先、回饋緊接其後。1-2 再提的回饋優先建議沿用舊方向，不採納，不調換。
- [x] D-013 已決定：版本會持續更新，最新版與歷史版本入口以 Google Sites 側邊欄的現行導覽為準；首頁不硬編碼最新版本號。
- [x] 建立公開截圖暫存目錄 `mailbox/00-Shared/未整理/`，供專案負責人放入可公開的側邊欄與網站畫面。
- [x] 已取得並檢視側邊欄截圖；當時可見 FP、v70.15、v70.8、v63、v1，已建立 `docs/GOOGLE_SITES_SIDEBAR_REFERENCE.md` 保存畫面觀察與來源。
- [x] 已取得 v70.15、v70.8 對應頁面截圖，確認網址分別為 `/v70-15`、`/v70-8`，並更新版本對照紀錄。
- [x] 專案負責人已澄清 v70.8 紅色註記：它指向來源檔 `51_s_8_a_box_v70_FIX8.html`，應辨識為 `v70 FIX8`，不是 v1.8；已在 ChatGPT 檔案庫找到原始檔並檢查 `v70-fix8` 內部標記。
- [ ] 專案負責人日後依其決定刪除 Google Sites 上的 v70.8／v70 FIX8 頁面；刪除尚未執行。本專案協作者不修正該版四語系 badge，也不再把 FIX8 原始檔歸檔列為 badge 修正的前置工作。
- [ ] 補充 v63、v1 對應頁面截圖／網址；手機側邊欄另行實測。

## 歷史規格｜私人回饋架構與資料契約（依 D-020 暫停）

> 本節 v0.1.1 契約、Private／Public Store、Apps Script、查詢憑證與代理權限均為歷史設計；以下尚未完成項目全部暫停，不是目前的近期任務。現行公開回報流程改依 D-020 與「D-020 公開回報 MVP 操作化」任務執行。若要重啟，必須重新取得專案負責人同意。

- [x] GPT-6（2 號作者）：已提交回饋資料契約 v0.1.1 修訂草案，定義提交欄位、API、錯誤碼、Private／Public Store 隔離、查詢憑證與權限邊界；尚未核准實作。
- [x] GPT-6（2 號作者）：已把 Claude 網站審查 P0-1（投稿／站長端部署身份分離）、P0-2（核准後推送獨立公開資料）、P0-3（公式注入／Stored XSS）及 P1 查詢憑證、資料最小化、濫用與代理範圍，整理成契約及驗收條件。
- [x] Gemini Hydrogen（1 號作者）：已完成原 v0.1 契約與首頁欄位映射複核，結論有條件通過；意見摘要已歸檔於 Gemini 信箱。
- [x] Gemini Hydrogen（1 號作者）：已完成 v0.1.1 第二次複核，結論為通過，可作為 Phase 2 PoC 與待核准規格基準；仍須由專案負責人核准 §14 O-01～O-09、保存期限及隱私告知。
- [ ] 專案負責人：審閱 v0.1.1 的資料收集範圍、公開摘要同意、查詢憑證與站長管理方式，核准後才進入正式串接。
- [ ] 決定回饋資料保存期限、刪除要求、備份週期與通知政策。
- [ ] 以虛構資料驗證 Apps Script 投稿端／站長端部署身份、Google Sites 嵌入及跨網域 POST；PoC 通過前不開放正式收件。
- [ ] 代理身份驗證、案件指派與最小權限留待後續獨立設計；未確認前不開發私人工作台。

## 待後續評估｜不代表近期承諾

- [ ] 版本區：建立網站可讀的版本索引與核實下載入口；共用 HTML 快照維持放在 `shared/releases/`。
- [ ] 資料整理頁：角色資料 schema、理論基準、來源、版本、核對狀態與過期標記。
- [ ] 玩家案例投稿格式、審核、授權與公開規則。
- [ ] 報名流程：招募狀態、最少資料欄位、保存期限及管理流程。
- [ ] 冒險者公會公開大廳；私人工作台必須等身份驗證與後端授權通過設計審查再做。
- [ ] 設計各協作查核職責的考核題型、評分準則及低風險試用任務。
- [ ] 確認內部查核名冊、登入身份驗證及後端逐案授權方案。
- [ ] 輕量養成備忘或個人目標紀錄（先評估是否真的需要帳號／雲端同步）。
- [ ] 備份還原、回歸測試、資料過期檢查與維護成本檢視。

## 測試者報名資格規格

- [x] 專案負責人已確認採固定欄位、不設選擇題／長篇簡答考卷，改以隨機抽選申請者完整 Box 中的一名已測定角色，並核對抽中角色是否達到該版本畢業面板門檻。
- [x] GPT-6（2 號作者）：建立 `docs/TESTER_REGISTRATION_SPEC.md` v0.2 與 D-018；當時的 v70.15 歷史快照記錄 44 名理論已測定角色及 Box 整體 ≥85% 門檻。v70.15 現已確認不完整，該 44 名名單僅供歷史追溯，不可直接用於未來招募。
- [ ] 建立版本鎖定的理論測定名單／整體畢業門檻資料介面；避免複製第二份不同步的角色資料。
- [x] GPT-6（2 號作者）：建立不連資料庫的純抽選核心 PoC `site/guild/poc/TESTER_DRAW_CORE.gs`；本地 V8 模擬自測 192 個確定性案例與 3 個輸入驗證案例通過。
- [ ] 在真實 Apps Script V8 執行 `Utilities.getUuid()`／`computeDigest()` 測試，並整合 LockService、候選快照凍結、同批次去重、資料持久化及不可重抽紀錄。
- [ ] 實作遊戲內完整角色清單截圖與 Box 分享快照的完整性核對；目前沒有已驗證的官方帳號 API，不能保證分享快照等於完整持有名單。
- [ ] 建立抽中角色的局外面板證明與同版本單人評分核驗；未抽離伺服端計分模組前，不可只信任客戶端百分比。
- [ ] 核准 Tester Store 的聯絡資料／角色清單與面板證明圖片告知、存取權、保存期限與刪除政策。
- [ ] 獨立報名表與後端上線前，首頁測試者入口維持未開放；不得接入一般回饋 API。

## 任務交付格式

每項實作任務應包含：負責者、輸入版本／檔案、預期成果、驗收條件、未完成事項及測試證據。未實測項目標記「未驗證」，聊天中的程式碼預覽不等於已提交或已部署。


- [x] GPT-6（2 號作者）：已備份第二輪修正前 HTML 至 `mailbox/02-GPT-6/2026-12-13_首頁第二輪修正前備份.html`（來源 Blob SHA：`a65cdab91f5c747da84a30e37a1a90924dcb7c07`）。
- [x] GPT-6（2 號作者）：已採納 Gemini 1-1／1-2 有效技術意見：補 `SITE_CONFIG`、保留空白 `APPS_SCRIPT_URL`、未確認人工回饋連結不啟用、版本 placeholder 改成動態描述；依現行 D-004 拒絕過期的「回饋優先」順序建議。
- [x] GPT-6（2 號作者）：第二輪靜態檢查通過：JS 語法可編譯、DOM ID 無重複、腳本 ID 引用完整、HTML 無硬編碼外部 href、未確認 HoYoLAB URL 已移除、工具入口仍在回饋入口之前。
- [ ] 1 號作者 Gemini Hydrogen：如可投入，對目前 Blob `2529e11dc29bbe3d52fbafaae024b4fb566018cc` 進行獨立複核；先前報告針對舊 Blob，不可視為本輪複核。
- [ ] 專案負責人：在 Google Sites 預覽／發布環境檢查 iframe 高度、桌面與手機版；不需要自行撰寫 HTML。


## 首頁第三輪語言修正（2026-12-13）

- [x] GPT-6（2 號作者）：先備份第二輪 HTML 至 `mailbox/02-GPT-6/2026-12-13_首頁第三輪語言與文案修正前備份.html`，再更新首頁。
- [x] GPT-6（2 號作者）：首頁採 `zh-Hant-TW` 語系標記，主要 UI 標籤改為台灣繁體中文；保留必要品牌／專有名稱。
- [x] GPT-6（2 號作者）：修正回饋入口與「測試者報名」文案，確保不暗示外部回饋管道已確認或已完成正式報名。
- [x] GPT-6（2 號作者）：第三輪靜態檢查通過；首頁 Blob SHA：`3484838415cf742244ff4499dfe8dbb895c5cacc`。
- [ ] GPT-6（2 號作者）：進行真實瀏覽器互動測試及 Google Sites 桌面／手機 iframe 驗收。
- [x] v70 FIX8 四語系 badge 修正需求已依專案負責人最新決定取消；該版預計日後刪除，不在本輪修改版本來源。


## 首頁第四輪本機草稿安全操作（2026-12-13）

- [x] GPT-6（2 號作者）：先備份第三輪 HTML 至 `mailbox/02-GPT-6/2026-12-13_首頁第四輪草稿清除確認修正前備份.html`，再修改正式首頁。
- [x] GPT-6（2 號作者）：清空本機草稿需二次確認；取消會關閉確認區並恢復原按鈕焦點。
- [x] GPT-6（2 號作者）：第四輪靜態檢查通過（JS 語法、DOM ID 唯一性／引用完整性、刪除確認流程檢查）；Blob SHA：`aa1f0bed7c30c153430638d0b96d4d209588f092`。
- [ ] GPT-6（2 號作者）：在真實瀏覽器測試清空確認區、取消、確認清空及 localStorage 寫入失敗情境。


## Google Sites 嵌入準備（2026-12-13）

- [x] GPT-6（2 號作者）：從首頁來源 Blob `aa1f0bed7c30c153430638d0b96d4d209588f092` 產生 `site/GOOGLE_SITES_EMBED_CODE.html`；包含內嵌 CSS、頁面 HTML 與 JavaScript，不含完整文件外殼。
- [x] GPT-6（2 號作者）：新增 `site/GOOGLE_SITES_EMBED_GUIDE.md`，說明 Google Sites Embed Code 操作與驗收注意事項。
- [ ] 專案負責人：在 Google Sites FP 編輯器插入嵌入片段，完成桌面與手機預覽；未通過前不要發布新版首頁。


## 首頁第五輪：FP 定位與四語切換（2026-12-13）

- [x] GPT-6（2 號作者）：首頁正式定位為 Google Sites FP 頁本身；移除品牌返回連結、頁尾返回首頁連結及不必要的 `fpUrl` 設定。
- [x] GPT-6（2 號作者）：加入繁體中文、簡體中文、English、日本語四語切換，涵蓋主頁、表單、對話框、提示、草稿與草稿輸出；語言偏好盡力保存於瀏覽器。
- [x] GPT-6（2 號作者）：第五輪第一個完整四語首頁 Blob SHA：`d9206358e25043786865efde2feac52448af9323`；修改前備份：`mailbox/02-GPT-6/2026-12-13_首頁第五輪多語切換與FP定位修正前備份.html`。
- [x] GPT-6（2 號作者）：重新產生最終嵌入片段 Blob SHA `34510b2173ccd22e59166c22558525d4ea95f9e9`，更新操作說明 Blob SHA `f28a60a392f4970e671bb2cd6759edf00b89beac`。
- [x] GPT-6（2 號作者）：靜態檢查四語字典 key 完整、JS 語法、DOM ID 唯一性及引用完整性、無返回首頁連結。
- [ ] 專案負責人：實際測試四語切換、重新載入後語言記憶、Google Sites 桌面／手機 iframe 高度與裁切。
- [ ] 專案負責人：日後按其決定刪除 Google Sites v70.8／v70 FIX8 舊頁；尚未執行，本輪不修正該版 badge。
- [x] 截圖視覺判讀（2026-12-14 後續完成）：2026-12-13 22:01:24 至 22:02:23 新增的五張截圖已逐張開啟，判定為歷史 FP／版本／回饋 UI；其中包含已停用的聯絡欄與測試者報名選項，不作為現行介面依據。


## 四語切換補強：既有草稿分類標籤（2026-12-13）

- [x] GPT-6（2 號作者）：既有本機草稿的分類與受影響項目標籤會隨首頁語言切換；產生／複製／下載草稿時使用當前語言標籤。
- [x] GPT-6（2 號作者）：玩家自由輸入的詳細說明、角色／頁面與聯絡內容保留原文，不自動翻譯。
- [x] GPT-6（2 號作者）：更新後首頁 Blob SHA `5fa20106742c5b0cfea3f34f5ca1549752798a93`，並重新產生嵌入片段 Blob SHA `34510b2173ccd22e59166c22558525d4ea95f9e9`；修改前已備份舊首頁與舊嵌入片段。
- [ ] 專案負責人：實際建立不同語言草稿後切換語言，確認既有草稿卡片與複製／下載內容標籤同步。


## 1-2 複核與 Sites 實機回報後修正

- [x] 紀錄 1-2 檢查基準：首頁 SHA `5fa20106742c5b0cfea3f34f5ca1549752798a93` 衍生的嵌入片段；其入口主次建議依現行 D-004 不採納。
- [x] 專案負責人回報舊版桌面：無雙層捲軸、頁尾完整、工具與回饋 Modal 可顯示／關閉且無裁切。
- [x] 專案負責人回報手機首屏：響應式、漢堡側欄及主要排版正常；手機 Modal 尚未點測。
- [x] GPT-6 以內嵌 SVG 取代三處可能缺字的符號，並增加側邊提示條左側留白。
- [x] 新首頁 Blob SHA `fc16afdb90f65317f2178a42a67ac75dccb278d5`、新嵌入片段 Blob SHA `3acfa74b623263a759fb38ad1bd72f051073bfae`；修正前完整備份另存於 `mailbox/02-GPT-6/2026-12-13_桌機手機實機驗收後SVG圖示與提示條安全區修正前備份.html`。
- [x] 最新版嵌入片段已由專案負責人回報在正式 FP 頁面完成桌面回歸：SVG 正常、提示條避開 `(i)`、回饋 Modal 表單產生草稿／捲動／關閉通過。
- [x] 專案負責人：已確認手機版新版回饋 Modal 的填寫、產生草稿後捲動與關閉均無問題。
- [x] 最新版嵌入片段獲獨立程式碼審查通過；工具卡片 `▦` 偏小記為低風險、不阻擋項目。
- [ ] tools/data/adminSite 等空白設定欄位維持預留，不在對應頁面／功能完成前建立假按鈕。


## 最新版手機 Modal 實機結果

- [x] 專案負責人確認手機版回饋 Modal 可正常填寫、產生草稿、內部捲動及關閉。
- [x] 桌面版新版回饋 Modal 與 SVG／提示條安全區亦已通過專案負責人實機回報。
- [ ] 四語切換與語言記憶、既有草稿管理、複製／下載實際操作、localStorage 失敗情境、鍵盤／焦點循環仍列為後續專項回歸；不得與本次 Modal 通過混為一談。


## 歷史規格｜Phase 2 私人資料契約 v0.1.1 審查紀錄（依 D-020 暫停）

> 以下是已完成的規格審查紀錄；後續 PoC、核准與部署清單暫停，不要依此建立私人資料區或後端。

- [x] GPT-6（2 號作者）：完成 v0.1 原審查版；Blob SHA：c832874c6aef2719ee7b0e0aae3176a7bc317e99。
- [x] Gemini Hydrogen（1 號作者）：完成 v0.1 前端可串接性複核，結論為有條件通過；審查摘要已歸檔於 mailbox/01-Gemini-Hydrogen/2026-12-13_回覆_Gemini_Phase2契約複核摘要.md。
- [x] GPT-6（2 號作者）：完成送審版 v0.1.1；Gemini 實際審查基準 Blob SHA：271af6ca6cc473b26e59351e42c5c3e76c26ef99。後續追加複核紀錄後，現行文件 Blob SHA 另見 GitHub 最新檔案版本。
- [x] GPT-6（2 號作者）：更新 FEEDBACK_SYSTEM 與 docs 文件索引，並將原審查意見轉為 v0.1.1 修改紀錄。
- [ ] 專案負責人：核准／修訂資料收集、公開同意、查詢憑證遺失風險、保存期限與部署方向。
- [ ] 以虛構資料執行 Apps Script fetch POST 與直接嵌入 Web App 比較 PoC；核對 CORS、302 redirect、授權提示及四種瀏覽器。
- [ ] 以虛構資料測試 256-bit token、同 requestId 同 payload 重試、重複提交、LockService 逾時、公式注入與純文字輸出。
- [ ] GPT-6（2 號作者）：PoC 通過且專案負責人核准後，才建立正式 Apps Script／資料表及串接首頁。


## 冒險者公會二階實作挑戰（D-019）

- [x] GPT-6（2 號作者）：依專案負責人授權，確定二階題目數量、屬性、測試方式與統一評分線；建立 `docs/INTERVIEW_CHALLENGE_SPEC.md` v0.1。
- [x] GPT-6（2 號作者）：釐清 D-018 一階工具測試者資格與公會二階志願協作招募的界線；只有一階通過且受邀者進入二階，一階通過者不必自動參加，二階未通過不影響一階資格。
- [ ] 建立 12 欄面板與六個驅動盤槽位（6 主詞條＋最多 24 副詞條）的測試輸入介面。
- [ ] 建立 4 個植入錯誤的虛構題目包、答案鍵、100 分自動評分與一次補測機制。
- [ ] 驗證穿透率／穿透值、百分比／固定數值、空值／0 的欄位區分及保存還原。
- [ ] 建立二階後續低風險試作與逐項最小權限授權流程；二階通過不直接授權內部資料或管理權限。
- [ ] 定期招募觀察只檢查新申請者及邀請候選，不安排已加入者重考。


## 2026-12-14｜首頁公開 GitHub 回報流程（D-020）

- [x] GPT-6（2 號作者）：移除首頁測試者申請按鈕、一般回饋中的測試者申請分類及事件監聽器；D-018 規格與 PoC 保留，申請暫時關閉。
- [x] GPT-6（2 號作者）：移除回報表單的稱呼／聯絡方式欄位，更新四語公開回報告知與確認勾選。
- [x] GPT-6（2 號作者）：回報預覽可建立預填 GitHub 公開 Issue；首頁不含 GitHub Token，使用者仍須自行在 GitHub 確認並提交。
- [x] GPT-6（2 號作者）：建立 `feedback/README.md` 與 `feedback/inbox/README.md`，定義公開 Issue 收件及人工核准後歸檔流程。
- [x] GPT-6（2 號作者）：建立 `.github/ISSUE_TEMPLATE/config.yml`，允許首頁預填的空白 Issue。
- [ ] 專案負責人：把 `site/GOOGLE_SITES_EMBED_CODE.html` 重新嵌入正式 Google Sites FP 首頁；確認桌面及手機版。
- [ ] GPT-6（2 號作者）：待正式嵌入後，依專案負責人回報檢查四語切換、公開確認、GitHub Issue 標題／內文預填與錯誤情境。
- [ ] 管理者：收到真實回報後，確認內容適合公開，再將去識別化摘要手動歸檔到 `feedback/inbox/`；目前不是自動寫檔。

## 2026-12-14｜公開回報流程實機驗收補記

- [x] GPT-6（2 號作者）：從 mailbox/00-Shared/未整理/ 直接檢視四張截圖；手機、桌面各包含首頁預覽與 GitHub Issue 預填畫面。
- [x] GPT-6（2 號作者）：核對公開 Issue #3（https://github.com/SRVSZiwei/zzz-54score-aitoai/issues/3），確認標題、分類、受影響項目、測試角色、v70.15 與預設測試說明吻合，Issue 已成功建立且保持 open。
- [x] GPT-6（2 號作者）：確認「首頁公開回報流程測試，尚未正式提交。」是先前指定的測試文字，保留作證，不要求使用者修改或重建。
- [x] GPT-6（2 號作者）：更新 docs/STATUS.md 及本資料夾 README，記錄四張圖片用途與證據界線。
- [ ] GPT-6（2 號作者）：核對 Google Sites 目前發布內容是否精確對應改名後的最新嵌入片段 SHA；截圖與 Issue #3 可證明流程曾成功，但截圖不能證明發布內容的完整 SHA。
- [ ] GPT-6（2 號作者）：測試未勾選公開同意時是否阻止產生／前往 GitHub；完成 zh-TW／zh-CN／en／ja 四語切換與語言記憶回歸。
- [ ] GPT-6（2 號作者）：測試草稿複製、.txt 下載、暫存／讀取、舊草稿 contact 欄位清理、localStorage 失敗提示及鍵盤焦點操作。
> 提醒：專案負責人無需重新上傳四張圖片、無需重建 Issue #3，也無需更改 Issue #3 的測試說明。


## 2026-12-14｜D-020 公開回報 MVP 操作化

- [x] GPT-6（2 號作者）：核對首頁實際分類／模組選項、450 字說明限制，以及目前 Repository 可用的 GitHub 預設標籤。
- [x] GPT-6（2 號作者）：建立 `feedback/OPERATIONS.md`，補齊公開安全檢查、Issue 分類、標籤對照、核查紀錄、回覆範本、開／關狀態及人工歸檔流程。
- [x] GPT-6（2 號作者）：更新 `feedback/README.md` 和 `feedback/inbox/README.md`，使其與 D-020 及首頁欄位一致。
- [x] GPT-6（2 號作者）：新增 `feedback/inbox/TEMPLATE.md`，規定歸檔前要去識別化及站長核准，排除流程測試 Issue #3。
- [x] GPT-6（2 號作者）：更新 `docs/ROADMAP.md`、`docs/README.md`，標示私人回饋後端暫停及公開回報 MVP 現行範圍。
- [ ] 管理者：第一筆真實玩家回報出現後，完成一次分類、留言回覆、核查、站長核准及去識別化歸檔的完整演練。
- [ ] 若未來要恢復測試者報名或私人後端：先取得專案負責人新授權，重啟獨立需求與安全審查，不得直接依照歷史契約部署。


## 2026-12-14｜公開回報帳號可見性告知（必要待辦）

- [x] GPT-6（2 號作者）：確認 GitHub Issue 公開頁會顯示提交者的 GitHub 帳號名稱及公開個人資料。
- [x] GPT-6（2 號作者）：在公開回報 README 與操作手冊加註「本流程不是匿名投稿」。
- [x] GPT-6（2 號作者）：更新首頁 zh-TW／zh-CN／en／ja 的公開確認文字與回報預覽警告，明示提交者使用的 GitHub 帳號名稱／公開個人資料也會公開；首頁 SHA `bdd14438ebffef48f9f5e527d1ed09fac597cde3`。
- [x] GPT-6（2 號作者）：重新同步 Google Sites 嵌入片段並確認來源 SHA 一致；嵌入 SHA `7d78e24744f1b989570d4f5f3ac7882fbdf6e5b3`，並更新嵌入操作說明。
- [ ] 專案負責人：把最新嵌入片段重新貼回正式 Google Sites FP，完成桌面／手機公開告知及預填流程回歸。
- [ ] 專案負責人：將新版嵌入片段更新至正式 FP，完成桌面與手機公開告知回歸；舊 Issue #3 與四張舊截圖只作既有版本證據，不要求重建。


## 2026-12-14｜每週回饋巡查排程（取代公會招募觀察）

- [x] GPT-6（2 號作者）：確認原「公會招募觀察」排程已改為每週公開 GitHub 回饋巡查；因 D-020 暫停測試者報名，改為公開 GitHub 回饋巡查，不另建立重複排程。
- [x] GPT-6（2 號作者）：建立 `feedback/TRIAGE_POLICY.md`，定義 Severity S0–S4、Priority P0–P3、10 分制及證據信心 C0–C3。
- [x] GPT-6（2 號作者）：建立 `feedback/REVIEW_LOG.md` 作為巡查游標、去重及每次結果紀錄。
- [x] GPT-6（2 號作者）：建立 Gemini 信箱交接規格，提供其定期讀取重大 Bug 交接文件的排程指令；Gemini 排程由專案負責人自行安裝。
- [x] GPT-6（2 號作者）：更新回饋 README、文件索引、STATUS、TASKS、ROADMAP，記錄排程用途及分工。
- [ ] GPT-6（2 號作者）：完成第一次正式排程巡查，驗證 Issue 分頁、時間游標、去重及通知結果。
- [x] 專案負責人：依交接規格建立 Gemini 每週重大 Bug 複核排程；依其確認訊息，排程於每週日傍晚至夜間檢查新交接，並在目前 Gemini 對話通知複核摘要與草稿。


- [x] 專案負責人：將「每週回饋巡查」改為每週日 16:00（Asia/Taipei，彈性時間）；GPT-6 已核對現行排程，未覆寫使用者設定。
- [x] GPT-6（2 號作者）：同步修正 D-021、STATUS、TASKS 與 Gemini 交接規格；版本影響只判斷是否影響目前最新正式發布版本。


- [x] GPT-6（2 號作者）：人工複查公開 GitHub Issues 與 Gemini 信箱；排除 Issue #3 流程測試及 #1／#2 已合併 PR，確認目前無實質玩家 Bug 或待複核重大交接。
- [x] GPT-6（2 號作者）：修訂 Gemini 交接規格，要求每次掃描所有尚無對應 `Gemini_複核` 回覆的交接檔，避免兩個週日彈性排程重疊造成漏件。
- [ ] 專案負責人：評估是否將 Gemini 每週複核排程改至星期二，以降低其早於 GPT-6 完成週日巡查的風險；若保留週日，維持全量未複核交接掃描規則。


- [x] 專案負責人：同意 GPT-6 提前巡查；GPT-6 排程已更新為每週六下午（目標 15:00，Asia/Taipei），Gemini 維持每週日傍晚至夜間複核。


## 2026-12-14｜版本資訊索引初版

- [x] GPT-6（2 號作者）：新增 `site/versions/index.html` 完整獨立頁面，採四語切換；v70.15 當時曾以正式入口呈現，後依專案負責人更正為不完整留存版。
- [x] GPT-6（2 號作者）：新增 `site/versions/GOOGLE_SITES_EMBED_CODE.html`；來源 Blob SHA `9b77dce9d24ab292ac141964e4cf94ca283efb71` 與嵌入檔內註記一致。
- [x] GPT-6（2 號作者）：更新 `site/versions/README.md`，明確記錄版本入口核實規則、嵌入方式與未核實下載不得公開的限制。
- [x] GPT-6（2 號作者）：靜態結構檢查未發現重複 ID；四語切換按鈕、script 標籤及來源 SHA 註記均通過檢查。
- [ ] 專案負責人：將版本區嵌入片段貼入 Google Sites 的版本總覽頁，預覽並驗收桌面／手機版。
- [x] GPT-6（2 號作者）：收到 1-2 回報後，獨立核對 main 的版本頁來源 SHA、嵌入片段 SHA、片段來源註記及完整 body 一致性，全部相符。
- [x] 專案負責人：已回報手機真機 ver-p 的四語按鈕換行、卡片間距、Google Sites 側欄入口及頁尾通過；不再要求重測。

**目前狀態（歷史複核紀錄）：** ver-p 桌面端依 1-2 回報有條件通過，手機版另由專案負責人回報通過。已發布頁是否逐位元對應指定 GitHub SHA 無法由頁面本身直接證明；這是來源追溯限制，不是要求專案負責人重新發布。沒有已核實的正式 EXE／安裝包 Release，不得建立桌面下載按鈕。

## 2026-12-14｜ver-p 正式頁面複核歸檔

- [x] 1-2 已回覆 ver-p 一般訪客桌面實機複核：1280×937、免登入存取、原生側邊欄、版面／捲軸、v70.15 三個連結及四語切換通過；未發現 S0–S3 桌面阻擋缺陷。
- [x] GPT-6（2 號作者）：將 1-2 回覆完整歸檔至 `mailbox/01-Gemini-Hydrogen/2026-12-14_回覆_1-2_ver-p正式頁面實機複核.md`，並追加 main Blob SHA 獨立比對結果。
- [x] GPT-6（2 號作者）：確認版本來源 SHA 與嵌入片段來源註記一致，兩份檔案的頁面 body／嵌入內容一致；此結果不等於證明 Google Sites 已發布頁綁定該 SHA。
- [x] 專案負責人：回報手機版四語按鈕換行、卡片間距、手機側欄入口及頁尾均通過；GitHub 外部連結的顯著性另作降低處理。
- [ ] 專案負責人／1-2：若需直接證明線上頁面的嵌入來源，提供 Google Sites 編輯器中嵌入區塊的程式碼比對，或在發布後重新貼入目前 main 嵌入片段並保存發布紀錄。

**判定：** ver-p 桌面端有條件通過；程式碼無需因本次桌面複核修改。手機端與線上 SHA 綁定證據仍待補齊。

## 2026-12-14｜GitHub 來源連結顯示層級調整（D-022）

- [x] 專案負責人採納 GPT-6 建議：保留 GitHub 版本說明與 HTML 原始碼連結，但將其收納於預設收合的「進階資訊（GitHub）」。
- [x] GPT-6（2 號作者）：更新 `site/versions/index.html`，四語均顯示進階區標題與說明；主要入口只保留 v70.15 Google Sites 留存頁，且明確標示不完整。
- [x] GPT-6（2 號作者）：重新產生 `site/versions/GOOGLE_SITES_EMBED_CODE.html`，來源 SHA 與目前完整頁面一致。
- [x] GPT-6（2 號作者）：更新 `site/versions/README.md` 及 D-022，說明公開唯讀、無 Token、不要求授權的安全界線；收合不等於保密。
- [ ] 專案負責人：重新嵌入最新版本區片段，確認進階區預設收合、展開後兩個 GitHub 連結可用；不需重做已通過的整套手機測試。


## 2026-12-14｜全 Repository 清理與版本狀態更正

- [x] GPT-6（2 號作者）：盤點 main 共 112 個追蹤檔案與 11 個分支；讀取主要規格、協作、回饋、版本、網站及桌面建置文件。
- [x] GPT-6（2 號作者）：將 v70.15 從 `shared/releases/stable/` 改列至 `shared/releases/incomplete/`；原始 HTML Blob SHA 不變，版本說明改為不完整留存版。
- [x] GPT-6（2 號作者）：同步更正 Ver-P 四語文字、GitHub 進階連結路徑、版本索引 README 與共用版本目錄規則。
- [x] GPT-6（2 號作者）：在未整理 README 記錄 v63 為專案負責人指定的舊版本；不移動、不推薦、不自動列入正式版本入口。
- [x] GPT-6（2 號作者）：修正 Preview 1.2／1.3／1.4 HTML title 中錯誤沿用 1.1 的標籤；只更動 title metadata。
- [x] GPT-6（2 號作者）：從 BAT .txt 檢查副本移除機器專用絕對路徑，重新檢查 goto 標籤。
- [x] GPT-6（2 號作者）：將 v70.15 的 44 名測定角色資格資料改註為歷史基準；未來測試者招募須以新通過驗收的版本重建清單。
- [x] GPT-6（2 號作者）：將三個相同空白 placeholder 保留原因寫入 archive README，未刪除原檔。
- [x] 專案負責人：已確認新版 Ver-P 已發布；「不完整留存版」與 GitHub 進階區的更新不再列為待辦。
- [ ] 專案負責人：將首頁最新版嵌入碼重新貼回 FP。
- [ ] 專案負責人：確認 D-023 正式發版／回退流程提案；確認前不做自動發版或刪除舊分支。
- [ ] GPT-6：檢查完其餘 Markdown 與 HTML 歷史備份，完成分支保留／封存建議；PNG 需另做視覺盤點。


## 2026-12-14｜全 Repository 稽核後的現行任務（以本節覆蓋過期快照）

- [x] GPT-6：核對 `main` 完整遞迴樹，共 116 個追蹤檔案、40 個資料夾；確認 11 個分支、0 個開啟中的 Pull Request。
- [x] GPT-6：讀取主要專案／系統／網站／桌面／回饋／版本文件，並實際開啟 `mailbox/00-Shared/未整理/` 中全部 12 張 PNG；完整盤點範圍及未做逐行程式審查的界線見 `docs/FILE_AUDIT.md`。
- [x] GPT-6：從 ChatGPT 檔案庫找回 `51_s_8_a_box_v70_FIX8.html`，核對 735,315 bytes、SHA-256 `26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a`。來源已驗真，但正本尚未 byte-exact 上傳 GitHub。
- [x] GPT-6：更新 v71 checklist，將 FIX8 原始檔來源與 hash 核驗標為通過；v71 canonical source 與 manifest 仍未完成 M0。
- [x] GPT-6：Ver-P 不完整狀態 pill 改為警示色，GitHub 連結保持預設收合，source/embed 同步且 SHA 註記、body、警示樣式已靜態核對一致。
- [x] GPT-6：修正文檔與 D-004 工具第一／D-020 公開回報及暫停私人後端不一致的地方；保留歷史設計與舊版本，未刪除分支。
- [x] 專案負責人：已確認最新版本區早已發布；v70.15 警示標籤與 GitHub 進階區更新不再要求重做。
- [ ] 專案負責人：將首頁 D-020 最新嵌入片段貼回 FP 並發布；這是獨立於 ver-p 的另一項發布。
- [x] GPT-6：依專案負責人指示，從目前 main 刪除含個人 GitHub 使用者名稱的 `mailbox/00-Shared/未整理/IMG_3739.png`（commit `94d2645d2b43747a96dde821cbd7d7750c7d9364`）；重新檢查 main tree 已不存在。未重寫 Git 歷史，舊 commit 仍可能存取原圖。
- [ ] GPT-6：以已驗真的 FIX8 為唯讀基準，比對 `shared/app/ZZZ54Score_v70_Source.html` 與 v71 診斷／候選檔，先交付公式、資料、功能差異表；不覆蓋 FIX8 或共用 HTML。
- [ ] 專案負責人：確認 D-023 正式發版／回退流程提案；確認前仍維持草案。


## 2026-12-14｜v71 整合計畫後續（新增）

- [x] GPT-6：新增 docs/V71_INTEGRATION_PLAN.md，列出 v70 FIX8、main 共用來源、Hotfix 3、邊際診斷線、0.4.8／0.4.9 與 R3 Builder 的差異及不可混淆事項。
- [x] GPT-6：實際解壓並執行 0.4.9 Baseline Lock 內附 verify_baseline.py；結果 PASS，FIX8 的 bytes／SHA-256 與 Library 原件一致。
- [x] GPT-6：補正 desktop/build、desktop、desktop/releases 文件，將 Python 3.15.3 Preview R3 Builder 明確限定為診斷預覽線；它預設需要的 HTML 不在 main，沒有正式 EXE。
- [x] GPT-6：更新 Google Sites 截圖參考文件，完成五張歷史截圖視覺判讀狀態，補入手機側欄通過的專案負責人回報。
- [ ] GPT-6：完成 FIX8／main v70 Source／Hotfix 3／邊際診斷線的函式級差異報告，並選定 v71 canonical source 前的依據；不得先合併整份 HTML。
- [ ] GPT-6：對四條大型 HTML 做行級／AST 差異，檢視計分函式、角色 variant、狀態分類、Box／JSON／localStorage、模式切換與下載 UI。
- [ ] GPT-6：以獨立測試案例驗證 105% clamp、固定 overflow 權重、逐角色條件、54 詞槽位合法性；所有數值差異先記錄，不寫回 FIX8。
- [ ] 專案負責人：將 FP 的 D-020 最新嵌入碼貼回 Google Sites 並發布（與已完成發布的 Ver-P 分開追蹤）。
- [x] GPT-6：已依專案負責人指示，從目前 main 移除 IMG_3739.png；未重寫 Git 歷史，舊 commit 仍可能存取原圖。


## 2026-12-14｜初步 HTML 行級差異結果

- [x] GPT-6：對 FIX8、Hotfix 3、邊際診斷三份 Library HTML 執行逐行文字 diff；分別得到 33、3、36 個 diff hunks。
- [x] GPT-6：對三份 HTML 共六個 inline JavaScript 區塊執行 node --check，全部通過。
- [x] GPT-6：確認 Hotfix 3 新增理論測定與資料來源狀態函式；診斷線增加四態邊際顯示，但仍先將 res.pct 截至 105%，未解決未截斷 raw score 問題。
- [x] GPT-6：建立 docs/V71_CODE_DIFF_REPORT.md 並連結於文件索引。
- [ ] GPT-6：取得 main 共用 HTML raw 內容並納入同一工具鏈 diff；目前只核對 Blob／尺寸／結構標記，不能稱四方差異已完成。
- [ ] GPT-6：逐個檢查 44 個 THEORY_MEASURED_AGENT_IDS 的 benchmark、54 詞合法性與來源依據，決定是否保留「已測定」狀態。
- [ ] GPT-6：為每個角色建立 raw score／display score 測試，修正 105% clamp 對邊際診斷的遮蔽；不改寫 FIX8。
- [ ] GPT-6：對 Hotfix 3 的下載流程、版本旗標、BAT／EXE 說明做 Windows 實測前的安全與檔案依賴檢查。


## 2026-12-14｜最後檔案總數校正

- [x] GPT-6：新增 v71 整合計畫與程式差異報告後，重新盤點 main：116 個追蹤檔案、40 個資料夾、75 Markdown、23 HTML、12 PNG、6 個其他檔案；11 個分支、0 個開啟中的 PR。


## 2026-12-14｜Ver-P 五類版本入口規格

- [x] GPT-6：建立 `docs/VERSION_CENTER_SPEC.md`，記錄最新正式、最新半成、最穩定、最初、正在趕工中五個入口及其資料模型。
- [x] GPT-6：建立 `site/versions/VERSION_REGISTRY.json`；依 main 的最新可追溯預覽快照登錄 Preview 1.4 為最新半成候選，其他未核實槽位維持 null；「正在趕工中」因沒有最新正式版基準而隱藏。
- [x] GPT-6：明確定義「正在趕工中」只在最新半成存在、最新正式存在，且半成 updatedAt 嚴格晚於正式 releaseDate 時顯示；缺值、同日或無效日期一律隱藏。
- [x] GPT-6：保留 v63 在未整理區，不把 v63、v70.15 或任何未驗收版本自動指定為正式／最穩定／最初。
- [ ] GPT-6：建立版本登錄資料檔，逐筆核實可用快照、版本日期、SHA、狀態與入口。
- [ ] GPT-6：依已核實資料實作 Ver-P 五個版本槽位與四語文案；沒有可核實資料的槽位保持空白／隱藏，不填假資訊。
- [x] 專案負責人：Ver-P 新版已發布（專案負責人於 2026-12-14 對話確認早已完成）；不再要求重貼。


## 2026-12-14｜Ver-P 五類版本入口前端實作

- [x] GPT-6：依 D-024 將 Ver-P 改為五個獨立槽位：最新正式、最新半成、最穩定、最初、正在趕工中。
- [x] GPT-6：前端讀取 VERSION_REGISTRY.json 的已核實資料快照；Preview 1.4 顯示為內部測試快照，不提供公開下載入口。
- [x] GPT-6：最新正式、最穩定、最初目前均維持誠實空狀態；未將 v63、v70.15 或其他未核實版本填入。
- [x] GPT-6：實作「正在趕工中」嚴格日期條件；缺少正式版、缺日期、無效日期或半成日期不晚於正式發布日期時隱藏。
- [x] GPT-6：補齊五槽位繁中、簡中、英文、日文文案與手機單欄／桌面雙欄版面。
- [x] GPT-6：重新產生 Google Sites embed；已核對 embed 來源 SHA 指向最新 index.html，且嵌入 fragment 與來源頁中的主體完全一致。
- [ ] GPT-6：進一步執行 JavaScript 語法檢查與實際瀏覽器互動測試；目前完成的是來源／嵌入一致性及靜態條件檢查，不能宣稱瀏覽器驗收通過。
- [x] 專案負責人：Ver-P 新版已發布；此歷史部署任務完成。


- [x] GPT-6：Ver-P 最終修正後 SHA 更新：source 942119e68e1d183794848193e9d4143540edda18；embed 682025c932ee1d76da6a0d4b8cb76862c824e10c。已通過 inline JavaScript 語法解析及 source/embed 主體一致性複核。

## 2026-12-14｜D-025 版本中心更正與下一步

- [x] GPT-6：新增 `mailbox/02-GPT-6/2026-12-14_GPT-6_記憶備份_版本沿革與版本中心更正.md`，備份本輪版本沿革、v63 暫存原因、五槽位指定及證據界線。
- [x] GPT-6：新增 D-025，確認最新正式 v63、最新半成 v70.15、最穩定且完整 v63、最初 v1、正在趕工中 TRUE。
- [x] GPT-6：更正 v63 放在「未整理」的原因：負責人當時不確定應放哪個資料夾，先暫放並提供 GPT-6 檢視。撤回「因 v64–v70 品質不佳所以放入」等錯誤推論。
- [x] GPT-6：保留 v63 原始檔原路徑與 Blob SHA，不擅自搬移。
- [x] GPT-6：保留 v70.15 不完整留存狀態，同時依負責人指定列為最新半成；不再把「不完整」錯誤等同「不能列最新半成」。
- [x] GPT-6：以 `owner-override` 更新「正在趕工中」邏輯，顯示 v71 整合與驗收中；不偽裝日期比較已通過。
- [x] GPT-6：更新 `VERSION_REGISTRY.json`、Ver-P 四語 source／embed、版本中心規格、決策、README、稽核、STATUS。
- [x] GPT-6：通過 inline JavaScript 語法解析、五槽位 DOM ID、四語文案鍵、來源 SHA 註記與 source/embed 主體一致性檢查。
- [x] 專案負責人：Ver-P 新版已發布（依專案負責人 2026-12-14 對話確認）；不再要求重貼。
- [ ] GPT-6／專案負責人：發布後以桌面及手機檢查五槽位、四語切換、v70.15 留存頁連結與 v71 工作卡。
- [ ] 後續補證：確認 v63、v1 的 Google Sites 頁面網址與原始檔來源；在有證據前不新增猜測 URL／下載。
- [ ] 後續評估：如要將 v63 從暫存區移至正式歸檔位置，先核對依賴並另行記錄，不在本輪擅自搬動。

### Ver-P D-025 最終 Blob SHA（2026-12-14）

- source：`site/versions/index.html` — `70f0006ebed9ff546a570d60c35a3553f4480248`。
- embed：`site/versions/GOOGLE_SITES_EMBED_CODE.html` — `4a71ea9b7b3f56963cfbaa75889b89023953e1b8`。
- embed 首行來源 SHA 與 source 一致；獨立登錄資料與 inline registry 相同。

## 2026-12-14｜D-026 Google Sites 網址與網站驗收流程

- [x] 專案負責人提供 FP、ver-p、v70.15、v63、v1 五個正式 Google Sites 網址。
- [x] GPT-6：更新 `docs/GOOGLE_SITES_SIDEBAR_REFERENCE.md`，補齊 v63／v1 網址並記錄五頁完整 URL map。
- [x] GPT-6：新增 D-026，規定未來需要檢驗線上網站時先交接給 1-2（Gemini Hydrogen），並在目前對話告知專案負責人。
- [x] GPT-6：更新 `VERSION_REGISTRY.json` 的 v63／v1 publicUrl。
- [x] GPT-6：更新 Ver-P 四語介面，為最新正式 v63、最穩定 v63、最初 v1 加入 Google Sites 開啟連結。
- [x] GPT-6：同步更新 source/embed，核對資料登錄與 inline registry 相同、source/embed 主體一致及來源 SHA。
- [x] GPT-6：更新專案協作記憶、版本中心說明、網站稽核及本次記憶備份。
- [x] 專案負責人：Ver-P 新版已發布（依專案負責人 2026-12-14 對話確認）；不再要求重貼。
- [ ] GPT-6：需要線上網站實機檢驗時，先寄交接信至 `mailbox/01-Gemini-Hydrogen/`，再告知專案負責人；尚未發出任何本次測試請求。
- [ ] 1-2：收到具體交接後，依指定桌面／手機／訪客權限測試項目回傳結果與證據；未測項目需明列。

## 2026-12-14｜Ver-P 已發布確認與 v71 下一個工程關卡（狀態校正）

- [x] 專案負責人已在對話確認 Ver-P 早已完成發布；此前 TASKS／STATUS 中要求再次貼回 Ver-P embed 的舊項目視為過期，不再要求專案負責人重做。日後只有出現新的 Ver-P source/embed 變更時，才建立新的部署任務。
- [x] GPT-6：重新讀取 main 共用來源 `shared/app/ZZZ54Score_v70_Source.html`，確認 105% clamp 位於模型及顯示路徑；`updateScore()` 在寫入 `lastComputedPct` 前已限制為 105%。
- [x] GPT-6：核對 FIX8、Hotfix 3、邊際診斷線三份 Library HTML，三者均有 36 個 `Math.min(105,`，均未真正提供可供診斷使用的未封頂分數。
- [x] GPT-6：核對 Preview 1.4 的 Kafka 排除修正：動態陣營集合、成員名稱與 predicate 都排除 `PREVIEW_AGENTS`；此修正在 Preview 1.4 分支，尚未同步至 main 共用來源。
- [x] GPT-6：將本輪證據及未完成界線補入 `docs/V71_CODE_DIFF_REPORT.md`。
- [ ] GPT-6：以既有 shared/app/ZZZ54Score_v70_Source.html 為唯一產品主程式基底，在可回退工作分支上鎖定來源／版本／SHA；不另造平行 HTML，不覆寫 FIX8。
- [ ] GPT-6：將 Preview 1.4 的 Kafka 前瞻排除邏輯移植至既有主程式的工作分支，測試一般前瞻狀態與「解除旗標」的獨立測試情境。
- [ ] GPT-6：逐個盤點角色 variant 的 105% clamp，實作 rawPct／displayPct 分離及 104.9／105.0／105.1／110% 邊界測試。
- [ ] GPT-6：複核 44 個 THEORY_MEASURED_AGENT_IDS 的理論基準依據、54 詞合法性與資料來源；來源狀態不得因理論公式已完成而自動升格。
- [ ] GPT-6：完成以上核心回歸後，再決定 canonical source 並整合 Hotfix 3 UI／資料狀態與四態診斷；未完成前不建立正式 v71 下載或穩定發布。

## 2026-12-14｜Ver-P 四類狀態盤點版驗收紀錄（最新）

- [x] 專案負責人提供新版 Ver-P 一般訪客桌面實機結果：免登入、側欄、1280×937 版面、1030×880 iframe、頁尾及 (i) 留白通過。
- [x] 四語切換實測通過：主橫幅、四張版本狀態卡、兩張提醒卡及頁尾皆正確切換。
- [x] 目前已發布頁的四類狀態內容已記錄：無已完成驗收的最新正式版；最新測試快照為 v70.x Preview 1.4（Blob 285a16a9182f860faa589036304a4e181828b1d5）；最穩定及最初暫不指定／尚未核實；不提供 Preview／未核實 EXE 公開下載。
- [ ] GPT-6：取得此版實際 site/versions/index.html 與 GOOGLE_SITES_EMBED_CODE.html，核對後同步 Repository。不得拿舊 main 五槽位 embed 覆蓋已發布四類狀態頁。
- [ ] GPT-6：修正 EN／日本語仍固定顯示中文日期格式（S3／P2，不阻擋使用）；完成前保留已發布頁的其他版面。
- [ ] 手機真機：卡片堆疊、四語按鈕換行、導覽選單尚未測；只補測未測項目，不重做桌面／四語已通過項目。
- **狀態：** Ver-P 已有條件通過的桌面／四語驗收回報；無需重新貼 embed。Repository source/embed 與已發布頁目前呈現不同版型，先同步真實來源，不重新部署舊碼。

## 2026-12-14｜v71 整合基底更正：在既有主程式上修，不另造平行 HTML

- [x] GPT-6：核對 main 的 shared/app/ZZZ54Score_v70_Source.html 與 handover/v71-desktop-relaunch-2026-12-13 根目錄主程式的 Blob SHA 相同，均為 1923bfe9ea6e1d892a9ec2630f064ed207fd97db。
- [x] GPT-6：確認 handover 分支的 R3 Builder 是 Python 3.15.3 Preview 診斷線，Build ID v71-py315-diag-r3-20261213；它預設需要的 ZZZ54Score_v71_Hotfix4_Py315_Preview.html 不在該分支 Repository tree，不能當成完整 v71 主程式。
- [x] GPT-6：更正整合策略措辭：不另造一份平行產品 HTML；以現有 shared/app/ZZZ54Score_v70_Source.html 為唯一產品主程式基底，在版本控制工作分支上逐項移植與修正。工作分支只提供回退與審查，不是第二條產品線。
- [ ] GPT-6：在既有主程式上整合 Preview 1.4 Kafka 排除邏輯、Hotfix 3 資料狀態／下載 UI、邊際診斷四態；逐區塊合併，不整份覆蓋。
- [ ] GPT-6：在既有角色 score variant 模型層分離 rawPct／displayPct，執行 104.9／105.0／105.1／110 邊界回歸，保持 FIX8 唯讀。
- [ ] GPT-6：在同一主程式解決 v71 Box 寫入、重新開啟、JSON roundtrip、v70→v71 遷移與失敗回退；不以小型 0.4.x 實驗原型代替完整產品。
- [ ] GPT-6：最後從同一 canonical source 產出網站／離線 HTML／BAT／EXE 來源，建立 manifest／SHA；R3 在補齊指定 HTML及 Windows 驗收前只維持診斷線。


## 2026-12-14｜v71 核心修正第一輪（工作分支）

- [x] GPT-6：由 main HEAD 建立可回退工作分支 `work/v71-core-rawpct-kafka-20261214`；保留 main 與 v70 FIX8 不變。
- [x] GPT-6：在唯一產品主程式中將 27 個模型層 105% clamp 拆為 rawPct／displayPct，保留舊 pct 顯示行為。
- [x] GPT-6：Box 增加 rawPct 欄位，涵蓋 LocalStorage 物件保存、完整 JSON payload、分享快照 v15 與舊版三欄分享資料回填。
- [x] GPT-6：移植 Preview 1.4 的 Kafka 前瞻搜尋例外與動態陣營 preset；預設列表／陣營統計不納入前瞻角色。
- [ ] GPT-6：執行 Node 語法檢查、65 variants 全角色數值回歸與 104.9／105.0／105.1／110 邊界測試。
- [ ] GPT-6：完成 Box 本機儲存重開、JSON roundtrip、v70→v71 遷移與失敗回退測試。
- [ ] GPT-6：查明 `+44`／`+43` 的歷史來源與兩角色面板基準差異；未取得證據前不修改。
- [ ] GPT-6：整合 Hotfix 3 資料來源／理論狀態 UI、邊際診斷四態與下載 UI；不整份覆蓋，不建立第二產品 HTML。
- [ ] GPT-6：依 D-026，任何 Google Sites 線上檢驗先交接 1-2，再通知專案負責人；本輪尚未發信。


## 2026-12-14｜v71 自動靜態驗證

- [x] GPT-6：校正 27 個 rawPct 區塊縮排與分號，並逐項比對 27 個原公式表達式，確認完全相同。
- [x] GPT-6：新增只針對 v71 工作分支觸發的 GitHub Actions 靜態驗證工作流程。
- [ ] GitHub Actions：等待分支 push 後回報 Node 22 inline JavaScript 語法與靜態斷言結果。


## 2026-12-14｜+44／+43 公式來源核對

- [x] GPT-6：確認 +44 屬挽晝、+43 屬克拉蕾，並核對兩者防禦倍率與面板基準差異。
- [x] GPT-6：比對 v70.15、main 與 Preview 1.4，確認兩個偏移均為既有值。
- [ ] GPT-6：取得遊戲技能／隊伍增益證據，驗證兩者二次銳暴的實際門檻；證據不足前不更動公式。


## 2026-12-14｜Box 本機資料 schema v2 遷移

- [x] GPT-6：保留既有 v70 Box LocalStorage key，新增 schema v2 marker，不另起新 key 導致玩家資料分裂。
- [x] GPT-6：啟動時清理舊 Box；舊紀錄以 pct 回填 rawPct，保留 owned／m／w／pct。
- [x] GPT-6：saveStorage 與桌面完整 payload 加入 schema v2 標記；保留舊 payload version 欄位以降低 EXE 相容風險。
- [ ] GPT-6：實測舊 Box→v71 schema v2→重開瀏覽器→JSON 匯出／匯入 roundtrip。


## 2026-12-14｜Box 資料保護加固

- [x] GPT-6：損壞／不可解析的舊 Box JSON 不會在啟動遷移時直接被空物件覆寫。
- [x] GPT-6：第一次覆寫異常舊資料前，先保存 recovery backup；備份失敗則停止寫入。
- [x] GPT-6：sanitizeBoxData 保留合法 ID 格式的未知角色物件，避免角色清單版本差異造成資料遺失。
- [x] GPT-6：瀏覽器、一般存檔與桌面原生讀取共用 persistBoxStorage。
- [ ] GPT-6：實測壞 JSON 備份、LocalStorage quota、權限阻擋與重開復原。


## 2026-12-14｜v71 診斷／桌面交付修正

- [x] GPT-6：整合 0.4.8 四態邊際診斷到唯一主程式，探測優先使用 rawPct，錯誤顯示無法判定。
- [x] GPT-6：當模型 rawPct >105% 時顯示未封頂模型輸出，畫面與評級上限保持不變。
- [x] GPT-6：整合 Hotfix3／Preview 1.4 theory/source 搜尋分類與動態陣營 preset；44 筆來源稽核未有外部 URL，保持未驗證。
- [x] GPT-6：BAT marker 升級至 `.ver_v71_rawpct_schema2`，確保 v70 安裝重新解壓 v71 離線 HTML。
- [x] GPT-6：EXE Builder 標示 Python 3.15.3 Preview／Preflight only，缺少對應 preview HTML 時阻擋建置。
- [x] GPT-6：移除硬編碼個人 Python 路徑，僅保留標準 Python launcher／PATH 偵測。
- [x] GPT-6：Box v70→v71 schema v2 增加遷移前備份；備份失敗則停止遷移。
- [ ] GPT-6：Node 語法、Python builder 編譯、Windows 10/11 BAT／EXE 實機測試。
- [ ] GPT-6：依 D-026 先交接 1-2，再通知專案負責人，之後才可線上網站驗收。


- [x] GPT-6：修正下載說明中仍指向 v70 FIX8 舊來源檔的 Google Drive 上傳步驟；改指 v71 唯一主程式。
- [x] GPT-6：區分一般離線 HTML 與 Hotfix4 Py3.15 Preview Builder 所需的專用 HTML，避免錯誤建置。
