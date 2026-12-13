# 回饋中心資料契約 v0.1.1（保留歷史規格；2026-12-14 起暫停採用）

- 狀態：**暫停採用。此文件保留為歷史設計稿，不授權建立 Private Store、Google Sheets、Apps Script 或公開資料庫；目前臨時流程依 D-020 改走 GitHub 公開 Issues，已核准摘要歸檔至 `feedback/inbox/`。**
- 修訂基準：原審查版 v0.1 Blob SHA `c832874c6aef2719ee7b0e0aae3176a7bc317e99`。
- 建立日期：2026-12-13
- 所屬工作：Phase 2｜回饋中心 MVP 的前置資料與 API 契約
- 對應規格：docs/FEEDBACK_SYSTEM.md、docs/DECISIONS.md D-008～D-011、docs/ROADMAP.md
- 安全審查依據：Claude Sonnet 5.5《網站專案第一輪獨立審查》P0-1～P0-3、P1-4～P1-9

> **2026-12-14 暫停聲明（D-020）：** 專案負責人決定暫時移除私人資料區，當前不建立或使用 Private Store，也不部署本文件描述的 API。此 v0.1.1 只保留供歷史追溯，當前首頁流程改用公開 GitHub Issues；玩家回報提交後可被所有人看見，不收集私人聯絡方式。只有核對通過的去識別化摘要可人工歸檔至 `feedback/inbox/`。若未來重啟私有資料設計，必須重新取得專案負責人同意並重新審查。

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
| Idempotency | 防止重複提交 | request_id、payload_digest、case_id、created_at |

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

#### 跨網域傳輸規範（P0 修訂）

- 前端以 `fetch` 呼叫 Apps Script Web App 時，請求方法固定為 `POST`，Body 為 `JSON.stringify(payload)`。
- 跨網域請求的 `Content-Type` 固定使用 `text/plain;charset=utf-8`，讓此請求符合 CORS safelisted Content-Type 條件，避免因 `application/json` 觸發瀏覽器 `OPTIONS` 預檢。
- 不加 `Authorization`、`X-Request-ID` 等自訂 Header；冪等鍵及查詢憑證都放在 JSON Body。不得使用 `mode: "no-cors"`，因為 opaque response 無法讀取案件結果。
- fetch 設定建議為 `mode: "cors"`、`credentials: "omit"`、`redirect: "follow"`；實際 CORS 回應可讀性仍必須以 PoC 驗證，不得因避開預檢就宣稱跨網域已成功。
- Apps Script `doPost(e)` 統一從 `e.postData.contents` 取出文字，再執行 `JSON.parse(...)`；檢查 `e.postData.type`、Body 大小與 JSON 格式，不接受格式錯誤或超長內容。
- Google Apps Script Content Service 會將回應重新導向一次性 `script.googleusercontent.com` URL；客戶端必須跟隨重新導向並確認最後回應的 CORS 權限允許頁面讀取 JSON。此行為列為 PoC 必測。
- Apps Script Web App 文件列出的 HTTP 入口為 `doGet(e)`／`doPost(e)`；本方案不依賴自訂 `OPTIONS` handler。若瀏覽器仍送出預檢或無法讀取重新導向後的回應，這條 fetch 路徑即判定 PoC 不通過，改評估直接嵌入 Web App 或其他受支援架構。

~~~json
{
  "contractVersion": "0.1.1",
  "action": "feedback.submit",
  "requestId": "client-generated-uuid",
  "lookupToken": "client-generated-256-bit-base64url-secret",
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
| contractVersion | 是 | 固定 0.1.1；不支援時拒絕並回報版本錯誤 |
| action | 是 | 固定 feedback.submit |
| requestId | 是 | 前端每次新提交產生；同一提交重試時必須沿用，用於冪等去重，不是身份憑證 |
| lookupToken | 是 | 前端用 Web Crypto `crypto.getRandomValues()` 產生 32 bytes（256-bit），轉成無 padding Base64URL；同一次提交重試必須沿用同一值。無安全亂數 API 時 fail-closed，不得降級 Math.random／UUID |
| privacyNoticeVersion | 是 | 必須是後端目前接受的告知版本 |
| acceptedPrivacyNotice | 是 | 必須為 true |
| allowPublicSummary | 是 | 預設 false；只有投稿者主動勾選才可為 true |
| data.category | 是 | 僅接受上表六種代碼 |
| data.module | 是 | 僅接受上表五種代碼 |
| data.target | 否 | 純文字，最多 80 字 |
| data.relatedVersion | 否 | 純文字，最多 60 字 |
| data.detail | 是 | 純文字，去除首尾空白後不可為空，最多 2,000 字 |

伺服器自行產生 case_id、created_at、初始狀態；查詢憑證由前端在 HTTPS 頁面使用 Web Crypto 產生 32 bytes（256-bit），隨 POST Body 傳送。後端驗證其 Base64URL 格式與解碼長度，計算 SHA-256／HMAC 後只保存雜湊，不保存明文。不得信任前端提供的時間、狀態、公開 ID、操作者、指派人或權限欄位。查詢憑證不是 requestId，二者用途不可混用。

v0.1.1 不接受 contact、attachment、uid、email、userAgent、ip 等額外欄位；出現未知欄位時應拒絕整筆請求，只記錄錯誤代碼與必要的診斷資訊，不記錄未知欄位內容，不得默默擴大保存範圍。現有首頁的聯絡方式欄位尚屬本機草稿 UI，正式接入後端前須移除其伺服器送出用途，或另行取得專案負責人核准及清楚的獨立告知。

### 4.3 成功回應

只有後端確實完成驗證及保存後，才可回傳成功：

~~~json
{
  "ok": true,
  "duplicate": false,
  "caseId": "FB-202612-random",
  "status": "received",
  "createdAt": "2026-12-13T00:00:00Z"
}
~~~

- caseId 是案件參照，不是秘密。
- lookupToken 由前端於送出前產生，暫存在目前頁面的記憶體中；API 成功後才顯示並提供使用者主動下載／複製憑證。後端永遠不回傳明文 lookupToken。
- 後端只保存 lookupToken 的 SHA-256／HMAC，不保存明文；此憑證只存於前端目前提交流程的記憶體，成功後由玩家自行下載／保存，不自動寫入 localStorage。
- 同一 requestId 的重試必須重送完全相同的 payload（包含同一 lookupToken）。若首次已建案但回應遺失，後端回傳既有 caseId 與 duplicate=true；前端仍持有原 lookupToken，可接續查詢。
- 若使用者重整／關閉頁面導致 pending requestId 與 lookupToken 的記憶體狀態遺失，該次提交結果可能無法自助查詢；不得假裝可以人工核驗或找回。v0.1.1 不收聯絡方式，故在沒有其他已核准驗證管道前，此情況只能明確告知憑證無法恢復。
- 未收到 ok: true 前，前端不得顯示已送達或案件編號；lookupToken 由前端持有，只有收到成功回應後才顯示給玩家。

### 4.3.1 同一 requestId 的冪等重試（P1 修訂）

同一 requestId 與同一完整請求內容（含 lookupToken）再次送達時，後端不得新增第二筆案件，回傳：

~~~json
{
  "ok": true,
  "duplicate": true,
  "caseId": "FB-202612-random",
  "status": "received",
  "createdAt": "2026-12-13T00:00:00Z"
}
~~~

- 重複回應不回傳 lookupToken；前端必須沿用仍在記憶體中的同一憑證。
- Idempotency 至少保存 requestId、payload_digest、caseId 與 created_at。若 requestId 已存在但 payload_digest 或 lookupToken hash 不同，回傳 IDEMPOTENCY_CONFLICT，不可覆寫舊案件或另建案件。
- 前端收到 duplicate=true 視為已建立案件；使用原 lookupToken 查詢。不可把 duplicate 當作失敗後改用新 requestId 重送。

### 4.4 查詢案件狀態

方法：POST，請求內容：

~~~json
{
  "contractVersion": "0.1.1",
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
  "contractVersion": "0.1.1",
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
- 如未來確實需要富文字，必須另有白名單式消毒與獨立安全審查；v0.1.1 不接受 HTML／Markdown 主動格式化。
- 不在 log、Email 通知或錯誤訊息中寫入完整原始描述、查詢憑證或私人資料。

### 8.3 查詢憑證

- 由 HTTPS 前端使用 Web Crypto `crypto.getRandomValues()` 產生 32 bytes（256-bit）高熵憑證，Base64URL 編碼後放在 POST Body。Web Crypto 可提供具密碼學強度的亂數；若 API 不可用，必須停止提交，不得退回 Math.random 或低熵 UUID。此能力仍須在 Google Sites iframe 與目標瀏覽器 PoC 實測。
- Apps Script 後端只保存 lookupToken 的 SHA-256／HMAC，不保存明文；後端不得在成功或重複回應中回傳 lookupToken。
- 查詢時使用 POST body，不放在 URL、瀏覽器歷史或公開連結。
- 支援撤銷；驗證失敗不得透露案件是否存在。

## 9. 防垃圾、並行與額度

- 後端設定每筆 Body 大小、欄位長度、每日總量及短時間全域節流上限；超限時停止新收件並清楚顯示暫停通知。
- 寫入與冪等檢查使用 Apps Script LockService 或經驗證的等效鎖，避免同時提交產生重複或覆寫。取得鎖逾時／失敗時回傳 SERVICE_UNAVAILABLE，標記可重試；前端保留同一 requestId 與完整 payload，採退避後重送，不得生成新的 requestId 或 lookupToken。
- 不把 IP 限流當唯一或主要防線；不得因無法取得 IP 而失去全部濫用防護。
- 不逐筆寄通知信；優先每日彙整或由站長查看管理清單，並設通知失敗時的降級方案。
- Apps Script 有執行時間、同時執行數及每日服務配額限制；官方指出配額可能調整，超限會使執行失敗。上線前須設定上限、監控及失敗提示，不能把目前配額數字寫死為永久保證。參考：https://developers.google.com/apps-script/guides/services/quotas

## 10. 前端對接原則

目前首頁 site/index.html 的回饋介面仍是本機草稿，欄位為分類、受影響項目、角色／頁面、相關版本、詳細說明、選填聯絡方式；目前不會建立正式案件。v0.1.1 的 Phase 2 串接版不得直接照搬所有現有欄位。

正式串接前需調整：

- 以穩定 API 代碼取代直接送出四語畫面文字；HTML option 的 value 必須是固定代碼，而不是翻譯後的文字。
- 新增隱私告知版本與必要確認；公開摘要同意預設不勾選。
- Phase 2 串接版從提交表單移除 `#fb-contact`，並從 request payload、表單狀態及後端 schema 移除 contact；不得先收集再默默丟棄。
- 隱藏／停用 `#btn-quick-tester`，移除其事件監聽器，並從一般回饋分類中移除 `catTester`；測試者報名未另立資料契約前，只能顯示四語一致的「尚未開放」提示，不可把第 7 個分類送進 feedback.submit。
- 新提交時由前端產生 requestId 與 lookupToken；同一筆提交若遇到網路錯誤／SERVICE_UNAVAILABLE，保留原始 payload 並提供「重試」，不可重新產生 ID 或 token。
- 後端回傳 ok:true 後才顯示正式案件編號及查詢憑證；成功後提供「下載 .txt 憑證備份」（包含 caseId 與 lookupToken）及複製功能，並在尚未保存就準備關閉時提示；不要自動寫入 localStorage。
- 在使用者尚未保存查詢憑證且準備關閉成功回執畫面時，顯示離開確認；說明憑證無法自動找回。
- 不可在 API URL、GitHub 公開 Repository 或瀏覽器 log 中放入私人資料與秘密。

Apps Script Web App 可透過 doPost(e) 收到 POST 內容；此契約指定以 text/plain;charset=utf-8 傳送 JSON 字串，後端讀取 e.postData.contents 再 JSON.parse。Google Content Service 會將回應重新導向 script.googleusercontent.com 一次性 URL，需跟隨 redirect；跨網域回應是否可由嵌入頁讀取仍要 PoC。Apps Script 亦可直接嵌入 Google Sites，但仍受部署權限影響。故 fetch 路徑與直接嵌入路徑都要以虛構資料比較測試，不可預設其中一條已可上線。參考：https://developers.google.com/apps-script/guides/web、https://developers.google.com/apps-script/guides/content、https://developer.mozilla.org/en-US/docs/Glossary/CORS-safelisted_request_header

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
| VALIDATION_ERROR | 未知欄位、欄位型別／長度／枚舉錯誤、格式錯誤或必要欄位缺漏 | 標出欄位，不清除玩家已輸入內容；後端只回傳穩定 error.code，不回顯未信任內容 |
| NOTICE_REQUIRED | 未接受目前隱私告知 | 提示閱讀並確認 |
| UNSUPPORTED_VERSION | 契約版本不支援 | 顯示需要更新，不重複盲目送出 |
| IDEMPOTENCY_CONFLICT | 同一 requestId 已存在，但 payload／憑證不一致 | 拒絕操作，不覆寫原案件；保留本機內容並顯示需人工處理的錯誤 |
| RATE_LIMITED | 短時間操作過多 | 提示稍後再試 |
| DAILY_CAP_REACHED | 當日收件上限已達 | 明確告知暫停收件 |
| NOT_FOUND_OR_INVALID_CREDENTIAL | 案件不存在或憑證不正確 | 使用相同提示，不透露案件存在與否 |
| ACTION_NOT_ALLOWED | 目前案件狀態不允許該操作 | 顯示可採取的下一步 |
| UNAUTHENTICATED／FORBIDDEN | 管理身份或權限驗證失敗 | 不顯示私人資料，拒絕操作 |
| SERVICE_UNAVAILABLE | LockService 取得鎖逾時／失敗、暫時性 Google 服務錯誤或配額造成的暫時不可用 | 保留原 requestId 與完整 payload，提供安全重試；不可顯示送件成功 |

任何寫入失敗、身份驗證失敗或明確配額上限觸發，都不可先產生案件成功畫面或假查詢憑證。明確設定的每日收件上限回 DAILY_CAP_REACHED；短時間全域限流回 RATE_LIMITED；LockService 逾時及暫時性配額／服務故障回 SERVICE_UNAVAILABLE。未知欄位、型別錯誤及格式錯誤統一回 VALIDATION_ERROR。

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
- [ ] 前端於 HTTPS 頁面以 Web Crypto 產生 32-byte（256-bit）lookupToken；無安全亂數功能時 fail-closed。
- [ ] 後端只保存 lookupToken hash；成功／duplicate 回應均不回傳 token；相同 requestId 重試需沿用原 token 與完全相同 payload。
- [ ] 成功後提供使用者主動下載／複製含 caseId、lookupToken 的憑證備份；不自動寫入 localStorage。
- [ ] 重複送出、並行寫入、錯誤憑證、撤銷憑證及錯誤狀態都已測試。

### D. 可用性與維運
- [ ] 以虛構資料測試桌面、iOS Safari、Android Chrome、LINE 內建瀏覽器。
- [ ] fetch POST 使用 text/plain;charset=utf-8，確認瀏覽器不送 OPTIONS 預檢；Apps Script doPost(e) 能解析 JSON Body。
- [ ] Content Service 302 至 script.googleusercontent.com 後，桌面 Chrome／Edge、iOS Safari、Android Chrome、LINE 內建瀏覽器仍可讀取成功與錯誤 JSON。
- [ ] Google Sites 嵌入／直接嵌入 Web App 的授權提示、回應、版面及錯誤處理比較測試通過。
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
- Google Apps Script Content Service：回應會重新導向一次性 script.googleusercontent.com URL，客戶端應跟隨重新導向。https://developers.google.com/apps-script/guides/content
- MDN CORS-safelisted request header：text/plain 是允許的 Content-Type MIME type，可在符合其他限制時避免預檢。https://developer.mozilla.org/en-US/docs/Glossary/CORS-safelisted_request_header
- MDN Crypto.getRandomValues()：可產生適用於密碼學用途的亂數值。https://developer.mozilla.org/en-US/docs/Web/API/Crypto/getRandomValues

此 v0.1.1 已納入 1 號作者的有條件複核意見；下一步是專案負責人審閱資料政策，並以虛構資料進行 Apps Script 身份／嵌入 PoC。未通過前不建立正式資料表或公開部署。


## 16. v0.1.1 複核修訂紀錄（2026-12-13）

### 1 號作者 Gemini Hydrogen 複核結論

- 審查對象：原 v0.1 Blob SHA `c832874c6aef2719ee7b0e0aae3176a7bc317e99`。
- 結論：**有條件通過**。欄位映射、Private／Public Store 分檔、站長單人 MVP 邊界與安全原則可對接現有首頁；正式串接前須修正 Apps Script POST 跨網域傳輸 P0，以及 idempotency／lookupToken P1。
- 本次複核未修改正式程式、未建立 Apps Script，也未部署後端。

### 已採納修訂

| Gemini 意見 | v0.1.1 處理 |
|---|---|
| P0：fetch POST Content-Type 與 CORS 預檢 | §4.2、§10、§13 增加 text/plain;charset=utf-8、JSON.stringify、doPost(e.postData.contents) 解析、避免自訂 Header／OPTIONS 預檢、redirect follow 與 CORS 回應可讀性 PoC |
| P1：duplicate 回應與 token hash 矛盾 | lookupToken 改由前端 Web Crypto 產生；後端只存 hash。重試沿用相同 requestId、token、payload；duplicate=true 回傳既有 caseId，不回傳 token |
| P1：測試者報名／聯絡欄位 | §10 明確要求串接版移除 #fb-contact、停用 #btn-quick-tester、移除 catTester 及其監聽器；報名另訂契約 |
| P1：錯誤碼對應 | 未知欄位／型別／格式錯誤 → VALIDATION_ERROR；LockService 逾時／暫時服務故障 → SERVICE_UNAVAILABLE；不同 payload 重用 requestId → IDEMPOTENCY_CONFLICT |
| P1：256-bit token 產生方式 | 改由前端 Web Crypto getRandomValues 產生 32 bytes；不可使用 Math.random 或 UUID 降級；無 API 時 fail-closed |
| P2：查詢訊息歷史 | 先維持最小回應；若 MVP 實際需要，再增加投稿者可見、去識別化的歷史訊息摘要 |
| P2：憑證保存 UX | 成功後提供下載 .txt／複製查詢憑證備份；未保存就關閉時提示。明文不自動寫入 localStorage |

### 剩餘限制與 PoC 阻擋項目

- 前端產生 lookupToken 後，在同一頁面記憶體內保留 pending payload，讓暫時網路失敗可以使用相同 requestId 與 token 重試。若玩家在收到成功回應前重整／關閉頁面，記憶體中的 token 可能遺失；v0.1.1 不收聯絡方式，因此無可靠人工找回保證，UI 必須明確告知此限制。
- CORS safelisted Content-Type 只表示可避免特定 OPTIONS 預檢；不保證 Apps Script Content Service 重新導向後的回應一定可供跨網域 JavaScript 讀取。四種瀏覽器與 Google Sites sandbox PoC 未通過前，不得採此方案上線。
- Apps Script 的 `Utilities.getUuid()` 官方文件只描述 UUID 用途，不能把它當作 256-bit 查詢秘密；本版改採瀏覽器 Web Crypto。官方依據：https://developers.google.com/apps-script/reference/utilities/utilities、https://developer.mozilla.org/en-US/docs/Web/API/Crypto/getRandomValues。
- 本項為 2026-12-13 第二次複核前的歷史狀態；後續複核結果與目前待核准項目見 §17。沒有建立 Apps Script、Google Sheets、真實資料庫或正式送件流程。


## 17. Gemini Hydrogen 對 v0.1.1 的第二次複核結果（2026-12-13）

- 審查者：Gemini Hydrogen（1 號作者，由專案負責人提供複核結果）。
- 審查原文歸檔：[Gemini v0.1.1 第二次複核](../mailbox/01-Gemini-Hydrogen/2026-12-13_回覆_Gemini_Phase2契約v0.1.1第二次複核.md)。
- 審查對象：本文件 v0.1.1，Blob SHA `271af6ca6cc473b26e59351e42c5c3e76c26ef99`。
- 結論：**通過（可作為 Phase 2 PoC 與待核准規格基準）**。
- 複核確認：P0 跨網域 POST／Content-Type／doPost 解析／302 redirect PoC 條件已具體化；P1 Web Crypto 256-bit lookupToken、只存雜湊、duplicate 冪等處理、首頁測試者／聯絡欄位切分及錯誤碼已對齊。
- 尚存技術風險：Google Sites iframe 經 Apps Script Content Service 302 後的跨瀏覽器 JSON 可讀性仍須實測；成功回執前若頁面關閉或重整，記憶體中的 lookupToken 可能遺失。這兩項已明列為 PoC／產品限制，不視為契約內部矛盾。
- 待核准：§14 O-01～O-09、保存期限、隱私告知文案及相關資料政策。此複核不等於專案負責人已核准所有選項，也不授權建立正式後端或接收真實玩家資料。
- 下一步：待專案負責人完成必要核准後，以虛構資料依 §13 執行 PoC；未通過前不部署正式服務。
