# 回饋中心資料契約 v0.1

- 狀態：**設計草案，待專案負責人審核；未核准實作**
- 建立日期：2026-12-13
- 所屬工作：Phase 2｜回饋中心 MVP 的前置資料與 API 契約
- 對應規格：docs/FEEDBACK_SYSTEM.md、docs/DECISIONS.md D-008～D-011、docs/ROADMAP.md
- 安全審查依據：Claude Sonnet 5.5《網站專案第一輪獨立審查》P0-1～P0-3、P1-4～P1-9

> 本文件先定義資料形狀、信任邊界與驗收條件，不代表已建立 Apps Script、Google Sheets、管理站或公開資料庫。任何真實資料收件、OAuth 授權、部署與權限開放，都必須等專案負責人核准並完成技術驗證。

## 1. Phase 2 MVP 目標與範圍

第一版只完成一條可驗收的回饋流程：

1. 玩家不必建立專案會員帳號即可提交回饋。
2. 後端驗證欄位、限制濫用、建立真正案件編號。
3. 玩家取得一次性查詢憑證，之後可查詢自己案件的公開狀態，必要時補充資料。
4. 站長單人初篩、處理案件並決定是否發布去識別化摘要。
5. 一般訪客只能讀取已核准、已複製到獨立公開資料區的摘要。

### 本版明確不做

- 不開放代理／志願查核員存取私人案件；代理身份、指派及撤權留待後續階段與獨立安全驗證。
- 不收附件、截圖、遊戲 UID、遊戲登入資料、密碼、Cookie 或其他憑證。
- 不建立一般玩家會員系統、即時聊天或複雜客服工作流。
- 不把尚未收到後端確認的前端草稿顯示成「已送出」或產生假案件編號。
- 不把私人原始資料表直接公開，也不讓公開頁從私人原始資料表讀取後再依欄位過濾。

## 2. 角色與信任邊界

| 角色 | Phase 2 能做的事 | 不可做的事 |
|---|---|---|
| 公開投稿者 | 提交回饋；使用自己的查詢憑證查詢案件；在案件要求補充時追加文字 | 列出其他案件、讀取私人備註或公開資料庫以外的內容 |
| 公開閱覽者 | 讀取公開資料區內已核准的案件摘要 | 讀取私人原始案件、查詢憑證或內部處理紀錄 |
| 站長 | 檢視全部私人案件、分類、改變狀態、撰寫公開摘要、核准發布 | 不得將未核准或未取得必要同意的內容直接發布 |
| 未來受邀代理 | **不屬於 v0.1 可用角色**；未來只可處理被指派的去識別化資料副本 | 不得直接取得私人試算表或預設讀取全部案件 |

案件編號不是密碼，也不構成讀取權限。所有投稿者案件查詢都必須同時驗證案件編號與秘密查詢憑證。

## 3. 資料分級與儲存邊界

### 3.1 私人原始資料區（Private Store）

建議使用一份**不公開分享**的 Google Spreadsheet，僅由站長帳號及經核准的後端存取。試算表工作表名稱只是資料整理方式，不是權限邊界。

| 工作表／資料集 | 用途 | 主要欄位 |
|---|---|---|
| Cases | 私人原始案件與最新處理狀態 | case_id、created_at、category、module、target、related_version、detail、internal_status、public_status、public_message、lookup_token_hash、lookup_token_revoked_at、publish_consent、notice_version |
| CaseMessages | 投稿者補充及站長對外回覆；只保存必要文字 | message_id、case_id、sender_type、message_text、created_at |
| CaseEvents | 追蹤狀態、核准、撤銷憑證等操作 | event_id、case_id、actor_id、action、from_status、to_status、created_at、result_code |
| Idempotency | 防止重複提交 | request_id、case_id、created_at |

稽核紀錄採只新增、不覆寫的應用程式規則；這不等於 Google Sheets 本身具有不可竄改保證。檔案分享權限、後端寫入限制、備份與必要的人工檢查仍須保留。

### 3.2 獨立公開資料區（Public Store）

另使用一份獨立的公開資料檔案，內容只包含已核准發布的摘要快照。公開 Google Sites B 只讀取這份資料，不可連線或讀取 Private Store。

建議公開欄位：

- public_case_id：獨立的公開識別碼，不直接使用私人 case_id。
- category、affected_area：經確認的分類與受影響範圍。
- public_summary：站長重寫、去識別化後的簡短摘要。
- opened_month：案件建立月份，不公開不必要的精確時間。
- public_status：公開狀態。
- resolution_summary、released_version：經核准的處理結果與修正版本。
- published_at、updated_at：發布與更新日期。

公開資料檔案不得包含私人 case_id、原始描述、提交者聯絡方式、查詢憑證雜湊、內部備註、代理資料或原始附件。私人資料中的對應關係只留在 Private Store。

### 3.3 不收集清單

v0.1 建議不收集：

- 遊戲 UID、HoYoverse 帳號、密碼、驗證碼、Cookie、Token。
- 截圖、附件、外部雲端檔案連結。
- 預設聯絡方式、Email、社群帳號或真實姓名。
- 為了追蹤使用者而收集的 IP、裝置指紋或不必要的瀏覽器識別資訊。

「不要求登入／聯絡資料」不應被宣稱為絕對匿名；第三方平台仍可能依其服務條款處理技術資料。本專案只承諾不在此回饋流程中主動要求或保存上述資料。

## 4. 提交資料契約

### 4.1 穩定分類代碼

前端顯示文字可依四語切換，但 API 必須傳送穩定代碼，不可把目前畫面上的翻譯字串當作資料值。

| 現有首頁選項 | API 代碼 |
|---|---|
| 資料錯誤／勘誤 | data_error |
| 評分問題 | scoring_issue |
| 面板／詞條基準建議 | baseline_suggestion |
| 功能建議 | feature_request |
| 介面建議 | ui_suggestion |
| 其他 | other |

受影響項目：

| 現有首頁選項 | API 代碼 |
|---|---|
| 54 詞條評分器（網頁版） | web_scorer |
| 54 詞條評分器（桌面版） | desktop_scorer |
| 角色面板／Box 規劃 | box_planning |
| Google Sites 首頁／版本導覽 | sites_homepage |
| 資料核對 | data_review |

**測試者報名必須拆成另一種表單／資料契約。** 現有首頁的「測試者報名」選項不可直接當作一般回饋送入本 API；在獨立報名欄位與隱私告知完成前，正式串接時應停用該選項或明確導向未開放狀態。

### 4.2 投稿請求

方法：POST。秘密、案件查詢憑證及完整內容不得放在 URL query string。

~~~json
{
  "contractVersion": "0.1",
  "action": "feedback.submit",
  "requestId": "client-generated-uuid",
  "privacyNoticeVersion": "feedback-notice-v1",
  "acceptedPrivacyNotice": true,
  "allowPublicSummary": false,
  "data": {
    "category": "data_error",
    "module": "data_review",
    "target": "角色或頁面（選填）",
    "relatedVersion": "相關版本（選填）",
    "detail": "問題、重現方式、計算依據或建議內容"
  }
}
~~~

欄位規則：

| 欄位 | 必填 | 限制／來源 |
|---|---:|---|
| contractVersion | 是 | 固定 0.1；不支援時拒絕並回報版本錯誤 |
| action | 是 | 固定 feedback.submit |
| requestId | 是 | 前端每次新提交產生；同一提交重試時必須沿用，用於冪等去重，不是身份憑證 |
| privacyNoticeVersion | 是 | 必須是後端目前接受的告知版本 |
| acceptedPrivacyNotice | 是 | 必須為 true |
| allowPublicSummary | 是 | 預設 false；只有投稿者主動勾選才可為 true |
| data.category | 是 | 僅接受上表六種代碼 |
| data.module | 是 | 僅接受上表五種代碼 |
| data.target | 否 | 純文字，最多 80 字 |
| data.relatedVersion | 否 | 純文字，最多 60 字 |
| data.detail | 是 | 純文字，去除首尾空白後不可為空，最多 2,000 字 |

伺服器自行產生 case_id、created_at、初始狀態及查詢憑證。不得信任前端提供的時間、狀態、公開 ID、操作者、指派人或權限欄位。

v0.1 不接受 contact、attachment、uid、email、userAgent、ip 等額外欄位；出現未知欄位時應拒絕整筆請求，只記錄錯誤代碼與必要的診斷資訊，不記錄未知欄位內容，不得默默擴大保存範圍。現有首頁的聯絡方式欄位尚屬本機草稿 UI，正式接入後端前須移除其伺服器送出用途，或另行取得專案負責人核准及清楚的獨立告知。

### 4.3 成功回應

只有後端確實完成驗證及保存後，才可回傳成功：

~~~json
{
  "ok": true,
  "caseId": "FB-202612-random",
  "lookupToken": "one-time-secret-value",
  "status": "received",
  "createdAt": "2026-12-13T00:00:00Z",
  "tokenDisplay": "one_time_only"
}
~~~

- caseId 是案件參照，不是秘密。
- lookupToken 是投稿者唯一的案件查詢憑證，只能在成功建立案件時顯示一次；不能寫入前端草稿、自動化日誌、URL 或公開資料。
- 後端只保存高熵查詢憑證的雜湊／HMAC，不保存明文。
- 若使用者遺失查詢憑證，v0.1 不提供自動找回；撤銷與重發須走站長人工核驗流程，無法核實時不得重發。
- 未收到 ok: true 前，前端不得顯示已送達、案件編號或查詢憑證。

### 4.4 查詢案件狀態

方法：POST，請求內容：

~~~json
{
  "contractVersion": "0.1",
  "action": "case.getStatus",
  "caseId": "FB-202612-random",
  "lookupToken": "one-time-secret-value"
}
~~~

成功回應只包含投稿者可見欄位：

~~~json
{
  "ok": true,
  "caseId": "FB-202612-random",
  "status": "in_progress",
  "publicMessage": "案件已進入核對流程。",
  "createdAt": "2026-12-13T00:00:00Z",
  "updatedAt": "2026-12-14T00:00:00Z",
  "canReply": false
}
~~~

不得回傳完整原始描述、內部備註、代理身份、其他案件、查詢憑證雜湊或私人資料。案件不存在與憑證錯誤應使用相同的外部錯誤訊息，避免探測案件是否存在。

### 4.5 投稿者補充資料

僅當案件狀態為 need_info 時接受：

~~~json
{
  "contractVersion": "0.1",
  "action": "case.reply",
  "caseId": "FB-202612-random",
  "lookupToken": "one-time-secret-value",
  "message": "補充的重現步驟或資料"
}
~~~

- message 純文字，最多 1,000 字。
- 每次補充均新增一筆 CaseMessages 與稽核事件，不覆寫原始描述。
- 其他狀態不可任意新增訊息；後端回應 ACTION_NOT_ALLOWED。
- 回覆成功只代表補充文字已保存，不代表案件已完成處理。

## 5. 案件狀態

建議對投稿者公開的狀態代碼：

| 代碼 | 顯示文字 | 說明 |
|---|---|---|
| received | 已收到 | 後端已建立案件 |
| reviewing | 初步檢視中 | 站長正在分類或確認內容 |
| in_progress | 處理中 | 已開始查核或處理 |
| need_info | 需要補充 | 投稿者可使用查詢憑證追加資料 |
| resolved | 已處理 | 已完成處理或提出答覆 |
| not_planned | 暫不處理 | 有記錄但目前不排入處理 |
| duplicate | 重複案件 | 與另一案件合併處理；不可在公開頁洩露私人案件編號 |
| closed | 已結案 | 案件流程結束 |

內部備註、優先級、指派狀態與公開狀態分開保存。任何公開訊息都必須由站長撰寫或核准，不可直接將內部備註回傳。

## 6. 管理 API 與權限設計

### 6.1 部署分離（P0-1）

至少分成兩個獨立部署邊界：

1. **Public API**：投稿、持查詢憑證查詢、補充資料。以站長授權執行，公開使用者不需要取得私人試算表權限；所有投稿者查詢以查詢憑證授權，不依賴 Google 帳號身份。
2. **Owner Admin API**：站長檢視私人案件、更新狀態、寫入內部備註、核准摘要發布。必須採獨立的存取限制與伺服器端身份驗證，不可與匿名投稿端共用「知道網址即可操作」的權限。

Apps Script 官方文件指出，網頁應用程式可選擇以部署者或存取者身分執行；以部署者身分執行時，Session.getActiveUser().getEmail() 在某些情境會回傳空字串，不能把它當作匿名投稿端識別投稿者的可靠方法。以存取者身分執行則會以該使用者身份執行並要求授權。故 Owner Admin API 的實際部署模式、帳號白名單及資料檔存取方式必須先做小型 PoC，且身份不明時一律拒絕。參考：
- https://developers.google.com/apps-script/guides/web
- https://developers.google.com/apps-script/reference/base/session

### 6.2 Phase 2 僅站長管理

- v0.1 只實作站長本人管理，不開放代理。
- 管理 API 每次呼叫都要重新驗證身份與允許動作；不可相信前端傳入的 role、actorId 或 isAdmin。
- 身份取得為空、驗證服務失敗、白名單未設定、案件狀態不符時，採 fail-closed（拒絕執行）。
- 不得把站長 OAuth Token、Script OAuth Token 或任何秘密傳到瀏覽器。
- 管理介面可放在第二個 Google Sites 的受限入口旁，但 Google Sites 隱藏頁／未列入導覽的 URL 不是權限控制。
- 未完成身份驗證 PoC 前，不建立可操作的私人管理 API。

### 6.3 代理延後

代理身份、案件指派、可見欄位、利益衝突、撤權及稽核需另立規格；通過考核不代表自動取得權限。未來代理只能取得被指派案件的去識別化必要副本，不直接分享 Private Store。這與 D-008～D-011 的原則一致。

## 7. 發布公開摘要（P0-2）

採「核准後推送」：

1. 私人案件只存在 Private Store。
2. 站長確認 allowPublicSummary = true，並重新檢查摘要中沒有 UID、姓名、帳號、聯絡資料、可識別原文或其他敏感資訊。
3. 站長重新撰寫 public_summary 與 resolution_summary，不直接複製原始投稿全文。
4. 站長明確核准後，後端將白名單欄位複製到獨立 Public Store。
5. Google Sites B 只讀 Public Store。撤回發布時，由站長從 Public Store 移除或標示下架，並留下私人稽核紀錄。

若投稿者沒有主動同意公開去識別化摘要，案件仍可私人處理，但不得發布單筆案件摘要。是否允許不含個案內容的整體統計，另行定義。

## 8. 儲存安全與輸出安全（P0-3）

### 8.1 Google Sheets 寫入

- 所有玩家輸入欄位一律當純文字寫入，不允許文字被試算表解讀為公式。
- 不可將未驗證輸入直接交給公式欄位、setFormula 或其他可執行欄位。
- 實作時選擇明確的文字寫入方法，並以測試確認儲存格沒有形成公式；不能只依前端驗證。
- 測試資料至少涵蓋以 =、+、-、@、Tab、換行開頭的內容。

### 8.2 所有顯示端

- 公開頁、投稿者查詢頁、站長端均以純文字呈現玩家輸入。
- DOM 使用 textContent 或等效的安全文字節點；不得把未信任內容串接到 innerHTML、HTML 模板或屬性。
- 如未來確實需要富文字，必須另有白名單式消毒與獨立安全審查；v0.1 不接受 HTML／Markdown 主動格式化。
- 不在 log、Email 通知或錯誤訊息中寫入完整原始描述、查詢憑證或私人資料。

### 8.3 查詢憑證

- 由後端使用經驗證的安全亂數來源產生至少 256-bit 高熵憑證；若 Apps Script 可用亂數來源無法通過 PoC，不可自行降低標準。
- 私人資料只保存雜湊／HMAC；明文只在建立案件成功回應中顯示一次。
- 查詢時使用 POST body，不放在 URL、瀏覽器歷史或公開連結。
- 支援撤銷；驗證失敗不得透露案件是否存在。

## 9. 防垃圾、並行與額度

- 後端設定每筆 Body 大小、欄位長度、每日總量及短時間全域節流上限；超限時停止新收件並清楚顯示暫停通知。
- 寫入與冪等檢查使用 Apps Script LockService 或經驗證的等效鎖，避免同時提交產生重複或覆寫。
- 不把 IP 限流當唯一或主要防線；不得因無法取得 IP 而失去全部濫用防護。
- 不逐筆寄通知信；優先每日彙整或由站長查看管理清單，並設通知失敗時的降級方案。
- Apps Script 有執行時間、同時執行數及每日服務配額限制；官方指出配額可能調整，超限會使執行失敗。上線前須設定上限、監控及失敗提示，不能把目前配額數字寫死為永久保證。參考：https://developers.google.com/apps-script/guides/services/quotas

## 10. 前端對接原則

目前首頁 site/index.html 的回饋介面仍是本機草稿，欄位為分類、受影響項目、角色／頁面、相關版本、詳細說明、選填聯絡方式；目前不會建立正式案件。

正式串接前需調整：

- 以穩定 API 代碼取代直接送出四語畫面文字。
- 新增隱私告知版本與必要確認；公開摘要同意預設不勾選。
- 移除聯絡方式的後端送出用途；若專案負責人決定保留，需另行核准欄位、用途、保存期限與同意文案。
- 分離測試者報名，不可混入一般回饋提交端點。
- 後端回傳成功後才顯示正式案件編號及一次性查詢憑證。
- 清楚提示玩家保存查詢憑證；遺失可能無法自行找回。
- 不可在 API URL、GitHub 公開 Repository 或瀏覽器 log 中放入私人資料與秘密。

Apps Script Web App 可透過 doPost(e) 收到 POST 內容，也可部署後嵌入 Google Sites；官方文件同時提醒嵌入 Web App 仍受部署權限影響，訪客可能遇到授權提示。因此「目前自製首頁以 fetch 呼叫跨網域 API」與「將 Apps Script Web App 直接嵌入 Sites」兩條路徑都必須用虛構資料做 PoC，未測前不選定。參考：https://developers.google.com/apps-script/guides/web

## 11. 錯誤回應代碼

Apps Script 傳輸層的 HTTP 狀態碼與跨網域行為需由 PoC 驗證；本契約先定義應用層 JSON 錯誤，不假設每種錯誤都能回傳特定 HTTP 狀態。

~~~json
{
  "ok": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "請檢查必填欄位與格式。"
  }
}
~~~

| 錯誤代碼 | 意義 | 前端處理 |
|---|---|---|
| VALIDATION_ERROR | 欄位或分類不合法 | 標出欄位，不清除玩家已輸入內容 |
| NOTICE_REQUIRED | 未接受目前隱私告知 | 提示閱讀並確認 |
| UNSUPPORTED_VERSION | 契約版本不支援 | 顯示需要更新，不重複盲目送出 |
| DUPLICATE_REQUEST | 同一 requestId 已處理 | 回傳既有結果，不建立第二筆 |
| RATE_LIMITED | 短時間操作過多 | 提示稍後再試 |
| DAILY_CAP_REACHED | 當日收件上限已達 | 明確告知暫停收件 |
| NOT_FOUND_OR_INVALID_CREDENTIAL | 案件不存在或憑證不正確 | 使用相同提示，不透露案件存在與否 |
| ACTION_NOT_ALLOWED | 目前案件狀態不允許該操作 | 顯示可採取的下一步 |
| UNAUTHENTICATED／FORBIDDEN | 管理身份或權限驗證失敗 | 不顯示私人資料，拒絕操作 |
| SERVICE_UNAVAILABLE | 後端或 Google 服務暫時不可用 | 保留玩家輸入草稿，不顯示送件成功 |

任何寫入失敗、鎖定失敗、配額耗盡或身份驗證失敗，都不可先產生案件成功畫面或假查詢憑證。

## 12. 備份、保存與刪除

上線前必須核准並對玩家公開說明：

- 私人原始案件及補充訊息的保存期限。
- 結案後何時刪除或去識別化原始內容。
- 公開摘要的下架／撤回流程及備份中副本的處理方式。
- 投稿者提出刪除要求時的身份核驗與處理程序。
- Private Store 的備份頻率、備份存放權限、還原演練及備份過期清除方式。
- 站長帳號失效、失聯或交接時如何安全移交管理權。

在保存期限與刪除政策未核准前，不得正式開放收件。公開 GitHub Repository 只保存規格與虛構測試資料，不保存真實案件、查詢憑證、個資或私人截圖。

## 13. 上線前驗收條件

### A. 架構與身份
- [ ] 公開投稿端不要求一般玩家取得私人 Google Sheet 權限。
- [ ] 投稿端與站長管理端是分離部署／分離信任邊界。
- [ ] 以部署者身分執行時，不以可能為空的 Active User Email 識別投稿者或代理。
- [ ] 站長管理端已在專案負責人實際 Google 帳號與瀏覽器環境驗證；身份空白或未知時必須拒絕操作。
- [ ] 未完成身份 PoC 前，代理工作台及代理權限不啟用。

### B. 資料隔離
- [ ] Private Store 不公開分享；Public Store 為獨立檔案且只含核准快照。
- [ ] 公開頁完全不讀取 Private Store。
- [ ] 發布流程需站長核准；沒有同意的個案摘要不得發布。
- [ ] 公開資料內沒有私人 case_id、原文、聯絡方式、憑證、內部備註或代理資訊。

### C. 輸入／輸出安全
- [ ] =、+、-、@、Tab、換行等測試字串均以文字保存，沒有建立公式。
- [ ] <script>、<img onerror>、HTML 標籤、事件屬性及一般標記只作文字顯示，不執行。
- [ ] 所有端點驗證 schema、類型、長度、枚舉與必要同意，不相信前端驗證。
- [ ] 查詢憑證至少 256-bit、只顯示一次、只存雜湊／HMAC、不可出現在 URL／log。
- [ ] 重複送出、並行寫入、錯誤憑證、撤銷憑證及錯誤狀態都已測試。

### D. 可用性與維運
- [ ] 以虛構資料測試桌面、iOS Safari、Android Chrome、LINE 內建瀏覽器。
- [ ] Google Sites 嵌入／跨網域 POST、授權提示、成功回應與錯誤回應均通過實測。
- [ ] 超限、配額耗盡、鎖定失敗與後端暫時不可用時，前端不會顯示假成功，並保留使用者內容。
- [ ] 備份、還原、資料刪除及站長帳號交接流程有演練紀錄。

## 14. 尚待專案負責人核准的決策

以下是 GPT-6（2 號作者）的建議，不是已生效的正式決策：

| 編號 | 待核准事項 | 建議預設 |
|---|---|---|
| O-01 | 第一版是否完全不收聯絡方式 | **不收**；使用一次性查詢憑證追蹤 |
| O-02 | 第一版是否不收附件／截圖 | **不收** |
| O-03 | 是否將測試者報名拆成獨立表單 | **拆開**；報名資料另訂欄位與告知 |
| O-04 | 是否需要投稿者同意公開去識別化單筆摘要 | **需要明確自願勾選**，預設不同意 |
| O-05 | 案件查詢是否採一次性顯示的秘密憑證 | **採用**；遺失無法自動找回 |
| O-06 | Phase 2 是否先採站長單人審核 | **採用**；代理制度延後 |
| O-07 | 原始案件保存期限、刪除／備份週期 | **尚不設定數字**；須先依實際維護能力與適用規範核准 |
| O-08 | Apps Script 投稿端／站長端部署方式 | **先做 PoC，不預先認定單一部署可同時滿足匿名與管理身份** |
| O-09 | 新回饋通知方式 | **先採管理清單或每日彙整**；不逐筆寄信 |

## 15. 官方技術參考

- Google Apps Script Web Apps：部署者／存取者執行模式、doPost(e)、Sites 嵌入與授權提示。https://developers.google.com/apps-script/guides/web
- Google Apps Script Session：getActiveUser().getEmail() 在特定執行情境可能是空字串。https://developers.google.com/apps-script/reference/base/session
- Google Apps Script Quotas：服務配額、同時執行限制及其可能變動。https://developers.google.com/apps-script/guides/services/quotas

此 v0.1 完成後，下一步是 1 號作者 Gemini Hydrogen 進行前端可串接性複核，以及以虛構資料做 Apps Script 身份／嵌入 PoC；不是直接建立正式資料表或公開部署。
