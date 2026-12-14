# 首頁草稿保留修正與靜態驗證紀錄

- 日期：2026-12-14（Asia/Taipei）
- 分支：`work/2026-12-14-homepage-draft-retention`
- 基準 main：`a1aab1144fb2a7f00af30675b1ef41aa36f1f85c`
- 目的：修正首頁本機回饋草稿超過 30 筆時的靜默資料遺失風險；同步完整 HTML 與 Google Sites 嵌入副本。
- 發布狀態：僅分支候選，尚未合併 main，也未更新 Google Sites。

## 修改

1. `site/index.html`：移除 load/save 對草稿陣列的 `.slice(0,30)`，避免讀取或儲存時自動捨棄第 31 筆以後的既有草稿。
2. 新增 `MAX_DRAFTS = 30`，只限制新增操作；達上限時以四語提示使用者先下載備份或刪除舊草稿。
3. 即使瀏覽器內既有資料已超過 30 筆，讀取與刪除仍保留全部項目；不會因使用者開啟草稿清單而清除超額項目。
4. `site/GOOGLE_SITES_EMBED_CODE.html` 同步相同程式邏輯，並將來源 Git Blob SHA 更新為首頁新 SHA。
5. 新增 `tools/qa/site-static-audit.mjs`，供本機 clone 後以 Node.js 執行首頁／嵌入／版本索引靜態檢查。

## 本輪已完成的靜態檢查

- 首頁與嵌入片段各自的 inline JavaScript 均以 V8 編譯檢查通過。
- 首頁與嵌入片段的 inline application script 完全一致。
- 首頁及嵌入片段不含 Tailwind Play CDN 依賴。
- 兩份檔案均不再使用 `.slice(0,30)` 截斷草稿。
- 新增 30 筆上限判斷發生在插入新草稿之前。
- 四語上限提示字串存在：繁中、簡中、英文、日文。
- 版本頁 JavaScript V8 語法編譯通過；版本登錄 JSON 可解析。
- 版本登錄仍以負責人指定的 v63 為最新正式／最穩定；v70.15 維持 incomplete；v71 工作卡仍是 owner override，未被標成正式發版。

## 識別資料

| 檔案 | Blob SHA |
|---|---|
| `site/index.html` | `e8b6f4b2e5d5ad0f8fcd3a5cdcce1602d8f01c5d` |
| `site/GOOGLE_SITES_EMBED_CODE.html` | `05f2467122eff8f21ffed97e6889f327d7b17a0b` |
| `site/versions/index.html`（未修改） | `31bbf7f767eccd3beb89d34a505a7a3500ec6047` |
| `site/versions/VERSION_REGISTRY.json`（未修改） | `8a509998b79448e501b6be8417d50d31c2a42a91` |

## 尚未驗證／需要人工操作

- 尚未在真實瀏覽器測試第 30／31 筆新增、超額舊資料載入、刪除及清空。
- 尚未模擬 localStorage quota exceeded、拒絕存取或 iframe 儲存限制。
- 尚未在 Google Sites 重新嵌入此分支的 HTML 片段；目前正式 Sites 頁面仍不應視為已更新。
- 尚未做手機／桌面鍵盤、焦點、下載及 GitHub Issue 預填實機回歸。

## 回退

此工作只在獨立分支。若不採用，關閉此分支 PR 即可；main 與 Google Sites 均未變更。原本首頁與嵌入版本仍可由 main 的既有 SHA 取回。
