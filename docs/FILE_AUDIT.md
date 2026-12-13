# ZZZ 54 Score｜Repository 全檔盤點與清理紀錄

- 盤點日期：2026-12-14（Asia/Taipei）
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 基準：`main`；盤點時主分支 Commit `e01ddab471ef4b5a94b2b92b8546dbb60aa415d6`
- 性質：檔案樹與主要規格盤點、風險標註及後續工作清單；不是逐行完成所有程式碼審查或完整發版驗收。

## 1. 全倉庫總覽

- `main` 遞迴樹：113 個追蹤檔案、40 個資料夾。
- 檔案類型：72 份 Markdown、23 份 HTML、12 張 PNG；其餘為 YML、TXT、PY、GS、gitignore 及無副檔名檔案。
- 分支：11 條（`main` 加 10 條歷史／開發分支）。
- 開啟中的 Pull Request：0。
- 本次沒有刪除任何檔案、合併分支、刪除分支或改寫 Git 歷史。

## 2. 目錄用途與現況

| 目錄 | 用途 | 現況／處理原則 |
|---|---|---|
| `.github/` | Issue template 與 Repository 設定 | 保留；公開 Issue 為 D-020 現行回報入口 |
| `site/` | Google Sites 首頁、版本索引、網站頁與資產 | 首頁及版本索引有完整 HTML 與 Embed Code；Google Sites 不會自動跟 GitHub 同步，需人工重新嵌入 |
| `desktop/` | Windows Builder、BAT 檢查副本、桌面版說明 | BAT `.txt` 只供檢查、不得改名或執行；尚無已核實的正式 EXE Release |
| `shared/app/` | 共用評分工具來源 HTML | `ZZZ54Score_v70_Source.html` 保留；不可在未比對前用 FIX8 覆蓋 |
| `shared/data/` | 共用角色／資料抽離的預留區 | 仍為規格／預留，不代表已建立完整獨立資料庫 |
| `shared/releases/stable/` | 完整驗收後的穩定快照 | 目前沒有可宣稱完整穩定的正式工具版本 |
| `shared/releases/incomplete/` | 不完整留存快照 | v70.15 位於此處；非穩定版、非完整替代版 |
| `shared/releases/previews/` | Preview 1.x 歷史快照 | 原版各自保留，不列一般玩家正式入口 |
| `shared/releases/diagnostics/` | 特定測試副本 | 卡芙卡解除前瞻標記專用副本；不可作正式評分依據 |
| `shared/releases/legacy/` | 舊來源與來源驗證紀錄 | v70 FIX8 的來源登錄在此；原始 HTML 正本仍留在使用者 Library |
| `docs/` | 正式決策、需求、驗收、狀態與任務 | 已修正本輪確認的 D-004／D-020 矛盾；仍保留歷史紀錄 |
| `feedback/` | 公開回報操作、分級、人工摘要歸檔 | 不存放私人原文或聯絡方式；只有核准去識別摘要才歸檔 |
| `mailbox/` | Gemini／GPT-6／Claude 作者交接 | 公開 Repository，禁止放密碼、Token、私人資料 |
| `mailbox/00-Shared/未整理/` | 專案負責人暫存的公開截圖與舊版本 | 12 張 PNG 已實際逐張檢視；v63 舊版留在此處，不是推薦或回退版 |
| `archive/` | 空白佔位檔等歷史留存 | 保留以便追溯，不代表有效回覆或現行功能 |

## 3. 版本定位（現行判斷）

| 項目 | 正確定位 | 一般玩家入口 |
|---|---|---|
| v63 | 專案負責人放在 `mailbox/00-Shared/未整理/` 的舊版本 | 不列為推薦版、穩定版、正式備援或自動回退目標 |
| v64–v70 | 品質不理想的過渡版本；不按版號推定品質 | 不逐一放入一般玩家版本入口 |
| v70 FIX8 | 受保護的 54 詞歷史基準，作公式回歸參照 | 不等同完整產品版本；不直接取代共用 HTML |
| v70.15 | 不完整留存快照，位於 `shared/releases/incomplete/v70.15/` | 頁面僅供追溯，不可標為完整穩定或推薦 |
| Preview 1.1–1.4 | 先行測試快照 | 不列正式發布入口 |
| v71 | 下一個整合工程目標 | 尚未完成驗收，不可宣稱正式發布 |

目前沒有可宣稱為完整穩定版的工具版本。正式發布必須通過 `docs/V71_ACCEPTANCE_CHECKLIST.md` 必要關卡並由專案負責人核准；v63 或 v70.15 不會因為「有舊版可用」而自動成為回退目標。

## 4. v70 FIX8 原始基準找回結果

- 檔案庫找到：`51_s_8_a_box_v70_FIX8.html`。
- 已用 raw-file 方式取回原始位元組並計算：735,315 bytes。
- SHA-256：`26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a`。
- 與 `shared/releases/legacy/v70-fix8/README.md` 登錄及 v71 Baseline Lock manifest 相符。
- 原檔仍在使用者的 ChatGPT Library，未 byte-exact 上傳至 GitHub，因此目前沒有該原始檔的 Git Blob SHA。
- 本次沒有修改原始檔、沒有把它覆蓋至 `shared/app/ZZZ54Score_v70_Source.html`，也沒有重算或改寫任何正式基準。
- `docs/V71_ACCEPTANCE_CHECKLIST.md` 的「來源檔找回與 SHA 核驗」已更新為完成；v71 canonical source、build manifest、產品／資料／存檔 schema 版本及其餘 M0 項目仍未完成，故 M0 整體仍未通過。

## 5. 12 張 PNG 實際檢視結論

12 張 PNG 已由 GPT-6 從 GitHub 取回並逐張實際開啟。全部都是歷史 Google Sites／回饋 UI 證據，不是適合直接搬入 `site/assets/` 的正式網站素材。

- `螢幕擷取畫面 2026-12-13 205600.png`：舊 FP 桌面頁與舊 HoYoLAB 連結。
- `螢幕擷取畫面 2026-12-13 210029.png`：v70.15 頁面與側欄。
- `螢幕擷取畫面 2026-12-13 210100.png`：v70.8 頁面，手寫註記指向 v70 FIX8。
- `螢幕擷取畫面 2026-12-13 220124.png`：FP 首頁桌面畫面。
- `螢幕擷取畫面 2026-12-13 220135.png`：舊「查看最新版」Modal。
- `螢幕擷取畫面 2026-12-13 220143.png`：舊回饋表單，仍含後來已移除的聯絡方式欄位。
- `螢幕擷取畫面 2026-12-13 220152.png`：舊測試者報名分類；該入口依 D-020 暫停。
- `螢幕擷取畫面 2026-12-13 220223.png`：舊首頁底部與舊測試者報名入口。
- `IMG_3738.png`：手機回饋預覽與公開告知。
- `IMG_3739.png`：手機 GitHub 預填 Issue 畫面；可辨識提交者個人 GitHub 使用者名稱，屬公開品牌去個人化風險。
- `螢幕擷取畫面 2026-12-14 012555.png`：桌面回饋 Modal、公開告知與預覽。
- `螢幕擷取畫面 2026-12-14 012711.png`：桌面 GitHub 預填 Issue 畫面。

**重要：** 原圖與 Git 歷史均保留。刪除 `IMG_3739.png` 的目前路徑，只會移除目前版本中的檔案，不會抹除舊 commit；若需徹底清除歷史曝光，必須評估歷史重寫／force-push 與協作者影響，且須專案負責人明確核准。本次未做遮蔽、刪檔或歷史改寫。

## 6. 已發現並已修正的文件／介面矛盾

- `docs/PROJECT_BRIEF.md`：首頁入口順序改為 D-004「工具第一，回饋緊鄰第二」。
- `docs/PROJECT_BRIEF.md`：私人回饋、Apps Script／Sheets、代理工作台與測試者招募明確註記為 D-020 暫停中的長期候選，不是現行可收件功能。
- `docs/README.md`：資料契約 v0.1.1 標示為歷史 PoC 草案、依 D-020 暫停；增加 v71 驗收清單及本稽核文件入口。
- `docs/WORKFLOW.md`：新增 D-020 公開 GitHub Issue 現行回報規則與私人後端暫停界線。
- `docs/PROJECT_CONTEXT.md`：前置現況摘要更新，提醒下文 2026-12-13 快照可能過時。
- `docs/REPOSITORY_STRUCTURE.md`：補上 incomplete／legacy 分類，修正 FIX8 正本來源狀態。
- `shared/releases/legacy/v70-fix8/README.md`：記錄 Library 原始檔找回與 SHA 核驗結果。
- `docs/V71_ACCEPTANCE_CHECKLIST.md`：更新 M0 的 FIX8 來源驗真狀態，其餘阻擋仍保留。
- `mailbox/00-Shared/未整理/README.md`：將可搜尋的個人帳號文字改為一般性隱私風險描述；沒有改動圖片。
- `site/versions/index.html`：v70.15 不完整狀態標籤由綠色成功色改為橘色警示色；GitHub 來源連結仍在預設收合進階區。

## 7. Google Sites 尚待人工發布的兩項更新

Repository 原始碼更新不會自動推送到 Google Sites。仍需分開處理：

1. Ver-P：重新嵌入 `site/versions/GOOGLE_SITES_EMBED_CODE.html`。最新來源 Blob SHA `8dc647a782608ca63a6095df9f072b739413b3cd`；最新 Embed Blob SHA `78c42a8a09f6a33f698e0f109e7a9535d9cb9357`。只需確認 v70.15 橘色警示及 GitHub 進階區預設收合。
2. FP：重新嵌入 `site/GOOGLE_SITES_EMBED_CODE.html`，更新 D-020 公開回報告知與身份可見性說明。此為另一個獨立嵌入片段，不可拿 Ver-P 的片段替代。

## 8. 分支與檔案清理原則

- 11 個分支均保留；0 個開啟中的 PR。
- 沒有執行合併、刪除或 force-push。
- Preview、diagnostics、incomplete、legacy、未整理圖片及空白 placeholder 都有不同追溯用途，不可只因檔名舊或看似重複就刪除。
- 歷史分支在未完成差異審查及負責人保留確認前不刪除；可先建立分支用途索引，必要時再選擇封存標記。

## 9. 尚未完成的程式審查界線

已完整盤點 `main` 所有追蹤檔案路徑，讀取主要規格、狀態、決策、流程、各目錄 README、版本說明、重要作者交接和 12 張 PNG。這不等於所有大型 HTML／Python 已逐行完成程式碼審查。下列工作仍待專項完成：

1. 對照 v70 FIX8、`shared/app/ZZZ54Score_v70_Source.html` 及目前 v71 診斷／候選檔，製作公式、角色資料、UI、存檔、桌面模式及缺陷差異表。
2. 對 v71 canonical source 做 JavaScript／HTML 靜態檢查、資料結構與功能回歸；不要把診斷分支的狀態誤當正式整合版。
3. 對 v71 執行 M0–M10 所需的瀏覽器、離線、存檔重開及 Windows 實機測試；未測情境維持「未驗證」。
4. 核對所有 HTML 中外部資源、模式開關、localStorage／檔案存取、桌面 WebView API 與下載行為，避免錯把網站 HTML 當成桌面完整交付。
5. 逐一比較 10 條非 main 分支差異並標示用途；在完成前不刪除或合併。

## 10. 現行決策底線

- D-004：工具第一、回饋緊鄰第二。
- D-020：公開 GitHub Issue 是現行回報入口；非匿名；測試者申請、私人資料庫與後端暫停。
- D-022：Ver-P 的 GitHub 來源連結保留在預設收合進階區；收合不是隱私控制。
- D-023：發版／回退制度仍是待負責人確認的提案。
- 無完整穩定版前，不得把 v63 或 v70.15 稱為正式回退目標。
