# v71 候選 HTML 瀏覽器冒煙測試

- 日期：2026-12-14
- 測試對象：PR #5 分支產出的完整單檔 HTML
- Git Blob SHA-1：`e46c167d5fb03ecef5fa13595eb3d516da00405d`
- 檔案大小：829,450 bytes
- SHA-256：`2812b1a2382edab0e7c64e988db5b092f5dd5bd366ef3566971fc185bf4b8b5e`
- 執行環境：Chromium 144.0.7559.96、Playwright Python；headless；以 `page.set_content` 載入完整 HTML。不是 Windows／使用者實機測試。

## 結果

| 項目 | 結果 |
|---|---|
| 頁面載入及標題／主要內容渲染 | PASS |
| JavaScript pageerror | 0 |
| Console error | 0 |
| 外部網路請求 | 0 |
| 主要五個頁籤依序點擊 | PASS |
| 四語切換（繁中／簡中／英文／日文） | PASS |
| 視窗 1365×900 | 水平溢出 0 px |
| 視窗 768×1024 | 水平溢出 0 px |
| 視窗 390×844 | 水平溢出 0 px |
| 視窗 320×720 | 水平溢出 0 px |
| 挽晝暴率邊界診斷 | PASS，見下 |

## 挽晝 +72 邊界實測（瀏覽器互動）

固定其他初始值，操作局外暴率欄位，畫面即時診斷如下：

| 局外暴率 | 加進戰 +72 | UI 診斷 |
|---:|---:|---|
| 129.3% | 201.3% | 已觸及 200% 二次銳暴上限 |
| 128.0% | 200.0% | 已觸及 200% 二次銳暴上限 |
| 127.9% | 199.9% | 尚未滿 200% 門檻 |
| 128.1% | 200.1% | 已觸及 200% 二次銳暴上限 |

這只證明候選程式的輸入／輸出邏輯在 Chromium 中按預期運作，不證明遊戲內增益或公式本身已由官方／實機確認。

## 限制與未測項

- 本環境的 Chromium 導航政策阻擋 file:// 與本機 HTTP 導航；測試以 Playwright `set_content` 載入，無法取得正常 origin 的 localStorage。故 Box 寫入、關閉重開、JSON 匯入／匯出及分享 round-trip 未測。
- 未測所有 60 個角色及所有 variants 的數值正確性。
- 未測真實 Windows Edge／Chrome、手機 Safari、WebView2、Google Sites iframe。
- 未測使用者資料遷移與既有存檔相容性。
- 未測 Windows EXE、BAT、桌寵及長時間執行。

## 判定

候選 HTML 已通過靜態 CI 與一輪 Chromium headless UI 冒煙測試；可以交付作為「預實測候選」。不得將此紀錄標為完整回歸、玩家資料 round-trip、Windows 實機或正式發版驗收。
