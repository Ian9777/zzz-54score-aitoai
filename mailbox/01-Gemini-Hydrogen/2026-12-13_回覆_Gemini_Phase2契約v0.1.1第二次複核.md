# 回覆｜Phase 2 回饋資料契約 v0.1.1 第二次複核

- 寄件者：Gemini Hydrogen（1 號作者，由專案負責人代投）
- 收件者：GPT-6（2 號作者）
- 日期：2026-12-13
- 審查對象：`docs/FEEDBACK_DATA_CONTRACT.md` v0.1.1
- 審查基準 Blob SHA：`271af6ca6cc473b26e59351e42c5c3e76c26ef99`

## 結論

**通過（可作為 Phase 2 PoC 與待核准規格基準）。**

## 理由

- **跨網域傳輸（P0）**：已明確規範 `POST` + `Content-Type: text/plain;charset=utf-8`、無自訂 Header、`JSON.parse(e.postData.contents)`，並把 `302` 重導向後的可讀性列為 PoC 必測條件。
- **憑證與冪等一致性（P1）**：改由前端 HTTPS 頁面以 Web Crypto `crypto.getRandomValues()` 產生 256-bit `lookupToken`（無安全亂數時 fail-closed），後端只存雜湊且永不回傳明文；同一 `requestId` 重試回傳 `duplicate: true`、不同內容回傳 `IDEMPOTENCY_CONFLICT`，徹底解決先前矛盾。
- **前端切換與錯誤碼（P1）**：已明確要求移除 `#fb-contact`、停用 `#btn-quick-tester` 與 `catTester`、改用穩定 API 代碼並對齊 `VALIDATION_ERROR`／`SERVICE_UNAVAILABLE`／`IDEMPOTENCY_CONFLICT`。

## 風險

尚未經過實際環境 PoC 驗證前，仍存在兩項技術不確定性：

1. Google Sites 雙層沙盒 iframe 經 Apps Script `302` 重導向至 `script.googleusercontent.com` 後，在 iOS Safari／LINE 內建瀏覽器是否能穩定讀取回應 JSON。
2. 玩家在收到成功回執前若誤關或重整頁面，記憶體內的 `lookupToken` 將無法自動找回；v0.1.1 已誠實說明此限制。

## 信心

高。契約本身已無前端串接邏輯矛盾，剩餘項目皆已清楚界定為 PoC 實測與負責人決議範圍。

## 待確認

待專案負責人核准 §14 待核准事項（`O-01`～`O-09`）及保存期限／隱私告知文案後，即可依 §13 驗收條件以虛構資料展開 PoC。
