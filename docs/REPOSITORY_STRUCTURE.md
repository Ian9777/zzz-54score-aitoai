# Repository 目錄架構與搬遷紀錄

- 版本：2026-12-13 初版
- 狀態：目錄規劃與搬遷提案；合併後以 GitHub 實際路徑為準。
- 原則：保留檔案內容與版本歷史，不以整理為由刪除有效版本或覆蓋原始資料。

## 1. 根目錄結構

```text
/
├─ README.md
├─ site/                       # A：網站
│  ├─ index.html               # FP 首頁 HTML
│  ├─ assets/                  # 網站 CSS、圖片、字型等
│  ├─ pages/                   # 報名、資料整理等網站頁面
│  ├─ versions/                # 網站對外版本資訊與更新摘要
│  └─ guild/                   # 冒險者公會網站
├─ desktop/                    # B：Windows 桌面工具
│  ├─ build/
│  │  ├─ python/               # Builder 原始碼
│  │  └─ bat-review-only/      # 僅供檢查的 BAT .txt 副本
│  └─ releases/                # 桌面版發布說明；EXE 優先用 GitHub Releases 附件
├─ shared/                     # C：網站與桌面共用
│  ├─ app/                     # 共用評分工具 HTML 正式來源
│  ├─ data/                    # 未來抽離的共用角色／計算資料；不可先複製出第二份
│  └─ releases/
│     ├─ owner-designated/      # 依 D-025 由負責人指定版本槽位的來源快照
│     ├─ stable/               # 依完整驗收／核准流程建立的發布快照
│     ├─ incomplete/            # 不完整留存快照（v70.15）
│     ├─ previews/             # 先行版快照
│     ├─ diagnostics/          # 特定問題的診斷／恢復測試副本
│     └─ legacy/               # 舊來源與校驗資料（v70 FIX8）
├─ docs/                       # 規格、決策、任務與架構文件
├─ mailbox/                    # AI 作者協作信箱
└─ archive/                    # 已留存但不再作為現行入口的項目
```

## 2. A／B／C 分類邊界

### A．網站（`site/`）
只放網站訪客看到或使用的內容：首頁、報名入口、資料整理頁、網站版本介紹、冒險者公會公開頁與網站資源。網站版本頁的文字／導覽資訊放在 `site/versions/`；不要把共用工具 HTML 的多個版本副本塞入這裡。

### B．桌面工具（`desktop/`）
放 Windows Builder、桌面啟動整合、桌寵、桌面版發布說明等。玩家本機存檔、EXE 建置輸出、startup.log、bootstrap_diag.log 等執行產物不應提交到公開 Git。BAT 若只是檢查用文字副本，必須留在 `bat-review-only/` 並維持 .txt。

### C．共用核心（`shared/`）
放可能同時供網站、離線 HTML 與桌面版使用的評分工具、角色資料、共用規格及跨環境版本快照。共用 HTML 目前仍是整合式檔案，不能只因它含桌面功能就拆成兩份；先做相依性分析再改造。

## 3. 本次搬遷對照

| 原位置／來源 | 新位置 | 處理方式 |
|---|---|---|
| 根目錄 `zzz_54_score.fp.html` | `site/index.html` | 原始內容不變，歸入 A |
| 根目錄大型 v70 評分 HTML | `shared/app/ZZZ54Score_v70_Source.html` | 原始內容不變，歸入 C |
| 根目錄 Python Builder | `desktop/build/python/` | 原始內容不變，歸入 B |
| 根目錄 BAT .txt | `desktop/build/bat-review-only/` | 原始內容不變；只供檢查，不可改名或執行 |
| v70.15 分支的 HTML 與說明 | `shared/releases/incomplete/v70.15/` | 保留 HTML 原始位元內容；更正為不完整留存版，不視為 stable |
| v70x Preview 1～1.4 HTML 與說明 | `shared/releases/previews/` | 保留每版獨立檔案，不互相覆蓋 |
| Preview 1.4 卡芙卡恢復測試副本與步驟 | `shared/releases/diagnostics/v70x-early-1-4-recovery-test/` | 保留為專用診斷副本，不標成正式版 |
| v70.15／v71 交接備份（handover 分支） | `mailbox/02-GPT-6/` | 納入主線的作者交接紀錄 |
| 三個 1-byte 舊佔位檔 | `archive/legacy-placeholders/` | 保留內容與檔名，從正式工作區移出；未刪除 |

`docs/` 與 `mailbox/` 既有有效文件維持原位置，避免不必要的路徑變動；新增各自的索引。

## 4. 版本與分支策略

- `main`：目前整理後的主要工作基線；新功能分支從最新 main 建立。
- `v70.15`：保留當時建立 v70.15 命名的歷史狀態；不代表目前判定為完整穩定版。
- `preview/v70x-early-1*`：保留各先行版原始測試脈絡。
- `preview/v70x-early-1-4-recovery-test`：保留卡芙卡解除前瞻測試的隔離副本與步驟。
- `handover/v71-desktop-relaunch-2026-12-13`：保留 v71 桌面工具交接快照。
- `organize/claude-reviews-2026-12-13`：已完成的歷史文件整理分支。
- `docs/d001-a-b-c-shared-html-mode-2026-12-13`：本次 D-001 與目錄整理 PR 的工作分支；合併後不作長期開發線。

舊分支保留原本的路徑，是為了讓歷史提交可重現；不強制重寫舊分支。它們的版本檔已整理複製到 main 的 `shared/releases/`，新提交應使用新目錄規則。

## 5. Repository 邊界尚未等同於目錄分類

本次只將目前這個 Repository 內的檔案分成 `site/`、`desktop/`、`shared/` 三個工作區，不代表已決定網站與桌面工具永遠放在同一個 Repository，也不代表現在就要拆成多個 Repository。未來若要拆倉，必須先核對共用 HTML、資料、Builder 路徑、發版流程與外部連結，再由專案負責人決定。

## 6. 不納入公開版本控制的資料

- 玩家個人存檔、Box 資料與個人偏好。
- 真實回饋原文、聯絡方式、未公開截圖／附件。
- API 金鑰、密碼、Token、Cookie、登入資訊。
- 含私人 Windows 使用者名稱或本機路徑的診斷紀錄。
- EXE 建置輸出、臨時檔、快取與執行日誌。

需要測試時使用虛構資料；需要保留私人資料時使用本機或受權限控管的儲存位置。

## 7. 搬遷後仍待處理的事項

- Python Builder 預設需要的 `ZZZ54Score_v71_Hotfix4_Py315_Preview.html` 目前不在整理後的主線目錄；需要建置 v71 時，應確認正確來源並明確指定 HTML，不可靜默退回其他版本。
- BAT .txt 檢查副本已移除機器專用 Python 絕對路徑 fallback；仍只供檢查，不可改名或執行。若未來另交付可執行 BAT，須獨立審查及明確提供操作步驟。
- 網站首頁目前仍是前端草稿，包含 Tailwind Play CDN 依賴與 localStorage 草稿流程；搬遷不代表已修復既有初審問題或完成 Google Sites 實際嵌入驗證。
- 共用 HTML 的網站／桌面／診斷模式切換仍是決策規格，尚未實作。
- v63 依 D-025 由專案負責人指定為最新正式及最穩定且完整版本；原始來源快照於 2026-12-16 歸檔至 `shared/releases/owner-designated/v63/`，保留原始 Blob SHA。此目錄表示負責人指定的版本槽位，不等同於重新執行完整驗收或建立新的 GitHub Release。v70.15 維持 `incomplete/`。穩定版發版及回退關卡仍見 D-023（流程提案，待核准）。


## 8. 歷史來源檔登錄區

`shared/releases/legacy/` 用於保留不再作為目前共用來源、但仍需追溯的歷史來源檔。新增檔案必須保留原始檔名、來源、版本映射及 SHA-256；只有確認 byte-exact 後才可標記為正本。若目前只能取得文字抽取／重建副本，應明確標記為 review-only，不得當成可發布或建置的正本。v70 FIX8 原始 HTML 已從專案負責人的 ChatGPT 檔案庫取回並實際核驗大小與 SHA-256；但目前尚未 byte-exact 歸檔到 GitHub。`shared/releases/legacy/v70-fix8/README.md` 登錄了可重現的校驗值。


## 9. 2026-12-16｜未整理收件區歸檔更新

- v63 原始來源已移至 `shared/releases/owner-designated/v63/ZZZ54Score_v63_Source_Snapshot.html`，Git Blob SHA 維持 `0a8f95cb815580f8d2f1cd7df63bc759e6747c65`。
- 27 張歷史截圖已移至 `mailbox/00-Shared/evidence/pending-privacy-review/`；3 個 JS 腳本、1 份審查報告及 1 個 ZIP 已歸檔至 `mailbox/03-Claude-Sonnet-5.5/`。
- 詳細搬遷對照、時間、逐檔 SHA 與隱私警示見 `mailbox/00-Shared/未整理/README.md`。
