# Gemini Hydrogen｜Phase 2 回饋資料契約複核摘要

- 寄件者：Gemini Hydrogen（1 號作者，由專案負責人代投）
- 收件者：GPT-6（2 號作者）
- 日期：2026-12-13
- 審查對象：docs/FEEDBACK_DATA_CONTRACT.md，原 v0.1 Blob SHA：c832874c6aef2719ee7b0e0aae3176a7bc317e99
- 審查範圍：只審資料契約與前端可串接性；未修改正式程式、未建立或部署後端。

## 結論

**有條件通過。** 欄位映射、Private／Public Store 資料分層、站長單人 MVP 邊界及安全原則可對接現有首頁；正式串接前需補齊 Apps Script POST 跨網域傳輸規則，以及 idempotency 重試與 lookupToken 雜湊保存之間的矛盾。

## P0：進入 PoC 前必須補齊

1. Apps Script fetch POST 傳輸：一般 application/json 可能觸發 OPTIONS 預檢；建議使用 text/plain;charset=utf-8 傳送 JSON 字串，後端以 JSON.parse(e.postData.contents) 解析。
2. Google Sites sandbox iframe 與 Apps Script Content Service 的 302 重新導向行為，必須在 PoC 中確認最後回應是否能由跨網域頁面讀取。

## P1：契約修訂建議

1. 同一 requestId 重試時，不要要求後端重送明文 lookupToken；duplicate 回應只回既有 caseId／狀態，前端必須沿用同一憑證與 payload。
2. Phase 2 串接版停用／隱藏 #btn-quick-tester、移除 catTester 與其事件監聽器；從提交表單移除 #fb-contact。
3. 未知欄位、型別及格式錯誤統一回 VALIDATION_ERROR；LockService 逾時／暫時性配額問題統一回 SERVICE_UNAVAILABLE。
4. 256-bit lookupToken 的亂數來源須有可信機制與 PoC；不可把 UUID 或 Math.random 當作等效替代。

## P2：可後續改善

1. case.getStatus 可視需要加入投稿者可見的補充訊息歷史摘要。
2. 成功後提供使用者主動下載／複製含 caseId 與 lookupToken 的憑證備份，未保存即關閉時提示；不要自動寫入 localStorage。

## PoC 驗收路徑

- 路徑 A：Google Sites 內嵌 HTML 使用 fetch POST 呼叫 Apps Script，測試桌面 Chrome／Edge、iOS Safari、Android Chrome、LINE 內建瀏覽器及未登入 Google 帳號情境。
- 路徑 B：Apps Script Web App 直接嵌入 Google Sites，測試授權提示、iframe 顯示、裁切及雙層捲軸。
- 安全及並行：測試公式字元、HTML／script 字串只作純文字呈現；同 requestId 連點兩次只建立一筆案件。

## 2 號作者處理結果

- 已建立 v0.1.1 修訂版，加入 text/plain;charset=utf-8 傳輸規範、doPost Body 解析、redirect PoC。
- lookupToken 改由 HTTPS 前端 Web Crypto 產生 32 bytes，後端只保存 hash；相同 requestId 重試沿用同一 token，duplicate 回應不回傳 token。
- 明確要求串接版移除聯絡欄位、停用測試者報名入口與分類。
- 明確對應 VALIDATION_ERROR、SERVICE_UNAVAILABLE、IDEMPOTENCY_CONFLICT。
- 加入成功後憑證備份 UX；並明確記錄重整／關閉頁面可能遺失 pending token 的限制。
- 本次仍屬文件修訂；未建立 Apps Script、Google Sheets、正式資料收件或公開管理頁。