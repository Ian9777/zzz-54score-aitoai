# ZZZ 54 Score｜Repository 全檔盤點與清理紀錄

- 盤點日期：2026-12-14（Asia/Taipei）
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 基準：`main`；盤點時主分支 Commit `e01ddab471ef4b5a94b2b92b8546dbb60aa415d6`
- 性質：檔案樹與主要規格盤點、風險標註及後續工作清單；不是逐行完成所有程式碼審查或完整發版驗收。

## 1. 全倉庫總覽

- `main` 遞迴樹：116 個追蹤檔案、40 個資料夾。
- 檔案類型：75 份 Markdown、23 份 HTML、12 張 PNG；其餘為 YML、TXT、PY、GS、gitignore 及無副檔名檔案。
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
| `mailbox/00-Shared/未整理/` | 專案負責人暫存收件區 | 2026-12-16 整理後僅保留 README 與歷史搬遷紀錄；原 33 個檔案已分類移出，v63 原檔另歸檔至 owner-designated。
| `archive/` | 空白佔位檔等歷史留存 | 保留以便追溯，不代表有效回覆或現行功能 |

## 3. 版本定位（現行判斷）

| 項目 | 正確定位 | 一般玩家入口 |
|---|---|---|
| v63 | 專案負責人指定為最新正式及最穩定且完整版本；原始檔已歸檔於 `shared/releases/owner-designated/v63/`，Blob SHA 不變 | D-025 定位不變；Google Sites 對應頁 URL 由負責人提供，但頁面內容／發布 SHA 尚未重新核實 |
| v64–v70 | 品質不理想的過渡版本；不按版號推定品質 | 不逐一放入一般玩家版本入口 |
| v70 FIX8 | 受保護的 54 詞歷史基準，作公式回歸參照 | 不等同完整產品版本；不直接取代共用 HTML |
| v70.15 | 不完整留存快照，位於 `shared/releases/incomplete/v70.15/` | 頁面僅供追溯，不可標為完整穩定或推薦 |
| Preview 1.1–1.4 | 先行測試快照 | 不列正式發布入口 |
| v71 | 下一個整合工程目標 | 尚未完成驗收，不可宣稱正式發布 |

依 D-025，專案負責人已指定 v63 為版本中心的最新正式及最穩定且完整版本；其來源檔已於 2026-12-16 移至 `shared/releases/owner-designated/v63/`，不放入 `stable/`，避免將來源歸檔誤作本次重新完成完整驗收。v70.15 仍是不完整留存快照。正式回退／升級程序仍須依 D-023 另行核准，不因版本槽位指定而自動完成。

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

**更新（2026-12-14）：** `IMG_3739.png` 已依負責人指示從 main 刪除（commit `94d2645d2b43747a96dde821cbd7d7750c7d9364`），但沒有重寫 Git 歷史；舊 commit 仍可能存取原圖。本次不執行歷史重寫。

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
- D-025 已指定 v63 為最新正式及最穩定且完整版本；v70.15 仍是不完整留存版。D-023 的正式回退流程仍需另行核准，不得把版本槽位指定誤當成已完成資料遷移／回退機制。


## 附錄 A｜main 完整追蹤檔案清單（盤點時 Blob SHA）

- Git Tree SHA：`f13f0d4491f29685d1172941b354ebe775189d34`
- 以下列出 116 個追蹤檔案的完整路徑、bytes 與 Git Blob SHA；SHA 用於定位當時版本，不代表目前所有檔案都已逐行人工審閱。

- `.github/ISSUE_TEMPLATE/config.yml` — 27 bytes — `0086358db1eb971c0cfa8739c27518bbc18a5ff4`
- `archive/legacy-placeholders/2026-12-13_專案負責人_確認啟用AI作者信箱.md` — 1 bytes — `8b137891791fe96927ad78e64b0aad7bded08bdc`
- `archive/legacy-placeholders/2026-12-13_確認啟用信箱.md` — 1 bytes — `8b137891791fe96927ad78e64b0aad7bded08bdc`
- `archive/legacy-placeholders/最新2612131549` — 1 bytes — `8b137891791fe96927ad78e64b0aad7bded08bdc`
- `archive/README.md` — 759 bytes — `72f601b3d36869416bf54c3d443b85d128a789da`
- `desktop/.gitignore` — 355 bytes — `7aedd9269c98e3c66debc43c4f5f597c31629217`
- `desktop/build/bat-review-only/README.md` — 650 bytes — `6ab09f1a382273923f0ac4b7f02f116b1c0158fa`
- `desktop/build/bat-review-only/Zzz_54score_Build_Exe_Hotfix4_Py315_Diag_R3_Bat.txt` — 161072 bytes — `1bb1192d408a8a403c21c1c0f23f282d7dcdf4b3`
- `desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py` — 82000 bytes — `a95ebc29c80dc1f88666efabe88109102c19c533`
- `desktop/build/README.md` — 669 bytes — `be2fbd082471667820eb08844bd4d3c86159321f`
- `desktop/README.md` — 595 bytes — `7e42299a160488e035834454eb600d3c5e592e10`
- `desktop/releases/README.md` — 377 bytes — `0cf6e2b1d7064dfe5c1c5e93c3c9ebea768d470a`
- `docs/DECISIONS.md` — 26769 bytes — `4cdf43ad10c204066e76e0b14779e5740f282334`
- `docs/FEEDBACK_DATA_CONTRACT.md` — 35024 bytes — `dd07fe2aa1c5518ab1ff59be070c6de4d800754e`
- `docs/FEEDBACK_SYSTEM.md` — 5688 bytes — `a348fed99b30e4892ae37e40991728e5a94821b9`
- `docs/FILE_AUDIT.md` — 10192 bytes — `5a78356f5f251729ca67d64ce419b529ba93e718`
- `docs/GOOGLE_SITES_SIDEBAR_REFERENCE.md` — 10406 bytes — `263975564ae820eaf7a702ef024cebc5231686af`
- `docs/HOMEPAGE_MVP_ACCEPTANCE.md` — 27294 bytes — `962b950d96fab51fbf16275a9f31771eed985973`
- `docs/INTERVIEW_CHALLENGE_SPEC.md` — 8593 bytes — `32ee33bb66b0a754aab55b938b5a6e54d7f1c430`
- `docs/PROJECT_BRIEF.md` — 6377 bytes — `f0f12218cd9879fdb41d1fea728a554bac5f6d86`
- `docs/PROJECT_CONTEXT.md` — 13681 bytes — `f6fc0f8817d9bff29f2fe939b339cddd876afd34`
- `docs/README.md` — 2012 bytes — `969d7d0a373329a333ec2d0568f1a3b1b28cdf41`
- `docs/REPOSITORY_STRUCTURE.md` — 7468 bytes — `f8d6df1d562a3b21ac53e811b322c205df6cb383`
- `docs/ROADMAP.md` — 17424 bytes — `99829ba88dacdf38a1492be85bf3e6a1574c5b54`
- `docs/STATUS.md` — 78897 bytes — `4421e80ba95f55b05a8073d674dc91f603d3b2b9`
- `docs/TASKS.md` — 33782 bytes — `4fc373ce392b2b0b1c493a530d5bfae334605c0a`
- `docs/TESTER_REGISTRATION_SPEC.md` — 15615 bytes — `fdab007d6a6fa8c6a3a63764eb66d66820f2c16d`
- `docs/V71_ACCEPTANCE_CHECKLIST.md` — 14055 bytes — `6d1089e18ffb685fbf25821751be500519413e38`
- `docs/WORKFLOW.md` — 4523 bytes — `1576b397a7909533072e0792ae7bbb8bff8fa221`
- `feedback/inbox/README.md` — 1535 bytes — `7c87bec9f041531c04459f0282ef3a16e01e18e5`
- `feedback/inbox/TEMPLATE.md` — 1139 bytes — `916e8bb8541b6d488e59cb4cc459e8dd7191ede4`
- `feedback/OPERATIONS.md` — 7327 bytes — `a96f6d7d547b994705ad9bc63316704bfacf4159`
- `feedback/README.md` — 2573 bytes — `f9d6725a52387f6ebee6caac92471116f8ecaa31`
- `feedback/REVIEW_LOG.md` — 4354 bytes — `1a01ee417d4886424cf2fcde1defa4d56b09c6d4`
- `feedback/TRIAGE_POLICY.md` — 5632 bytes — `ad95b4ef8276838b124f68129c3f4e64e2107473`
- `mailbox/00-Shared/2026-12-13_啟用AI作者信箱通知.md` — 1599 bytes — `88789c66b615ae3da5b6786bd8a7b31507dfd8cd`
- `mailbox/00-Shared/README.md` — 1473 bytes — `4734069e002a4151145e3fa6590f8f34d0a9e880`
- `mailbox/00-Shared/未整理/IMG_3738.png` — 362136 bytes — `d8c4131643e551c7afbd8f23d4ad6eb63f62ea31`
- `IMG_3739.png`：曾存在於 `mailbox/00-Shared/未整理/`，Blob SHA `06778ce9f15fffcacc42b21bf70ac9ad67769cff`；已於 2026-12-14 從 main 刪除，僅舊 commit 可能保留。
- `mailbox/00-Shared/未整理/README.md` — 7192 bytes — `a9149832ddc157fc46fbacaef46c769e8e49231e`
- `mailbox/00-Shared/未整理/zzz-54score-v63-offline.html` — 714400 bytes — `0a8f95cb815580f8d2f1cd7df63bc759e6747c65`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 205600.png` — 502778 bytes — `c21e54a0b1c6384a72ddd564c8f2358557d86e34`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 210029.png` — 379609 bytes — `95e1d6cac0465a1d4076d7496611cbc83d235c13`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 210100.png` — 388675 bytes — `c939ada5f28d30d0d0e365eda3186aeea9a2e4eb`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 220124.png` — 517588 bytes — `a0b1e259b2e9ecc8ca6cc09c1af15c1237dd85e2`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 220135.png` — 380529 bytes — `2d14c45e4f53cc02ac046e43122a23b40adc998f`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 220143.png` — 360267 bytes — `45ff27ec70cc12e1183bb8890e5fe507a2da43a0`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 220152.png` — 359357 bytes — `516adaa1dd34350c42301fe898f1e1e47caa1314`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-13 220223.png` — 278284 bytes — `30edde0e8858c37f8953ac30c6fc5833f2a7b25b`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-14 012555.png` — 136254 bytes — `6e9e08b8c6f27b6aecca532aedf9f22ba641a294`
- `mailbox/00-Shared/未整理/螢幕擷取畫面 2026-12-14 012711.png` — 102850 bytes — `cead81a9ec5e4e61bda69746cdc3ef03acbc5e3e`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_1-1_技術交接與記憶備份.md` — 4120 bytes — `188130d974164b9edd7624dc26dd975aa4e97d93`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_1-1_確認啟用信箱.md` — 1210 bytes — `7fb5c02f0cd6ab6ee57948672558eaa59409b426`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_1-2_確認啟用信箱.md` — 1157 bytes — `56246d356f40fe4b083a78732373f9b1d1afb1b2`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_GPT-6_1-2_Phase1首頁交付初審.md` — 7010 bytes — `47d14d50635c12baf1efb10fe74cd5b621f4d9c7`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_GPT-6_Phase2回饋資料契約v0.1前端可串接性複核.md` — 3381 bytes — `21c84c75ae9955ff70dd1c8523cb7115c1663980`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_回覆_Gemini_Phase2契約v0.1.1第二次複核.md` — 1934 bytes — `d14f6632b763542e89a5ae5cdf7a598759917765`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_回覆_Gemini_Phase2契約複核摘要.md` — 3129 bytes — `86b43639a77c410a168dbb94f7e194beaefede00`
- `mailbox/01-Gemini-Hydrogen/2026-12-13_回覆1-2_首頁改版規格對齊.md` — 7873 bytes — `ba3f8ddc5de72639b1b0a2fb3fa71ada608497ea`
- `mailbox/01-Gemini-Hydrogen/2026-12-14_GPT-6_回饋巡查與重大Bug交接規格.md` — 6600 bytes — `20b791258c91d2b6327dac823d37a4f8450428e6`
- `mailbox/01-Gemini-Hydrogen/2026-12-14_GPT-6_致1-2_ver-p正式頁面實機複核請求.md` — 5643 bytes — `a816505e8d2421ab16e52129b29599613acf3756`
- `mailbox/01-Gemini-Hydrogen/2026-12-14_回覆_1-2_ver-p正式頁面實機複核.md` — 5905 bytes — `d9adf4b406fc21f1c59238ad7e54ab9b6e511330`
- `mailbox/01-Gemini-Hydrogen/README.md` — 834 bytes — `5f28ffca83dd29857d709365c2e23017bb0cd01d`
- `mailbox/02-GPT-6/2026-12-13_GPT-6_首頁改版計畫與規格對齊詢問.md` — 2413 bytes — `cbb01e951df521994d5f76cd218ce0eff249d92f`
- `mailbox/02-GPT-6/2026-12-13_ZZZ54Score_桌面版_v70.15_v71_接力備份.md` — 28037 bytes — `cb5b3829397313795477f01583f63c6ce35296a9`
- `mailbox/02-GPT-6/2026-12-13_桌機手機實機驗收後SVG修正前嵌入片段備份.html` — 56959 bytes — `34510b2173ccd22e59166c22558525d4ea95f9e9`
- `mailbox/02-GPT-6/2026-12-13_桌機手機實機驗收後SVG圖示與提示條安全區修正前備份.html` — 57088 bytes — `5fa20106742c5b0cfea3f34f5ca1549752798a93`
- `mailbox/02-GPT-6/2026-12-13_首頁多語切換補齊前備份.html` — 56527 bytes — `a6f0be189c60938ed29723f989c0496a78c1b4b4`
- `mailbox/02-GPT-6/2026-12-13_首頁第三輪語言與文案修正前備份.html` — 25609 bytes — `2529e11dc29bbe3d52fbafaae024b4fb566018cc`
- `mailbox/02-GPT-6/2026-12-13_首頁第二輪修正前備份.html` — 24113 bytes — `a65cdab91f5c747da84a30e37a1a90924dcb7c07`
- `mailbox/02-GPT-6/2026-12-13_首頁第二輪接手與記憶備份.md` — 5693 bytes — `3437df0e690350fae5b0e3130540e3c6cb3c44a3`
- `mailbox/02-GPT-6/2026-12-13_首頁第五輪多語切換與FP定位修正前備份.html` — 26201 bytes — `aa1f0bed7c30c153430638d0b96d4d209588f092`
- `mailbox/02-GPT-6/2026-12-13_首頁第五輪多語嵌入片段修正前備份.html` — 26089 bytes — `b143f3c9ed789f6282dcb2d7b03f0c3ada8c44b9`
- `mailbox/02-GPT-6/2026-12-13_首頁第五輪草稿分類多語嵌入片段修正前備份.html` — 56452 bytes — `d09f8cfba83a3fa7d81d8c3a21b76c7f4eb382c3`
- `mailbox/02-GPT-6/2026-12-13_首頁第五輪草稿分類多語相容修正前備份.html` — 56581 bytes — `d9206358e25043786865efde2feac52448af9323`
- `mailbox/02-GPT-6/2026-12-13_首頁第四輪草稿清除確認修正前備份.html` — 25551 bytes — `3484838415cf742244ff4499dfe8dbb895c5cacc`
- `mailbox/02-GPT-6/README.md` — 881 bytes — `a7732c443a9cbf38814c0aaf92ad43172fd2b875`
- `mailbox/03-Claude-Sonnet-5.5/2026-12-13_GPT-6_桌面工具BUG-SCORE-01與接力備份獨立審查.md` — 9757 bytes — `c571dbbd54d0cc9f17c2304999267e3609234db3`
- `mailbox/03-Claude-Sonnet-5.5/2026-12-13_全體_網站專案第一輪獨立審查.md` — 16865 bytes — `5815f9da3a478618921c2c409bf8dc994dc7b76f`
- `mailbox/03-Claude-Sonnet-5.5/README.md` — 890 bytes — `9f97fd05689e8721685116d6c53c1724c7d86a88`
- `mailbox/README.md` — 712 bytes — `26fda93fa97e9626402939511e8c7cfa992805b8`
- `README.md` — 3438 bytes — `f83d985189a1405fbb6da1d436e5c03ed6376c20`
- `shared/app/README.md` — 504 bytes — `10e943e653cc5d5109d0703986cddf1f68c24278`
- `shared/app/ZZZ54Score_v70_Source.html` — 828540 bytes — `1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- `shared/data/README.md` — 324 bytes — `4725590980adfd9ccc4411bfa2ae6964eb580b0b`
- `shared/README.md` — 868 bytes — `34aa0eb5db20d6dba69d7219fca12fce73d4495d`
- `shared/releases/diagnostics/v70x-early-1-4-recovery-test/ZZZ54Score_v70x_Preview1_4_卡芙卡解除前瞻測試專用.html` — 829147 bytes — `0bbcb01dfaf2569c643590b9c3510402e29d32f9`
- `shared/releases/diagnostics/v70x-early-1-4-recovery-test/測試步驟.md` — 1430 bytes — `b745a2b7092c6f85419221db385fbb3756d5eecb`
- `shared/releases/incomplete/v70.15/ZZZ54Score_v70.15.html` — 828766 bytes — `9f40b138b9bafe8986edc6a2883aba28865593c1`
- `shared/releases/incomplete/v70.15/版本說明.md` — 2044 bytes — `0be65765cc901a1c6f91a939234d4225c49265b1`
- `shared/releases/legacy/v70-fix8/README.md` — 2435 bytes — `e99b84b2bae37a41404df56524cd7e29445d8568`
- `shared/releases/previews/v70x-early-1-1/ZZZ54Score_v70x_Preview1_1.html` — 833142 bytes — `ccd6130e0faeff9230c079d624820456eee347bd`
- `shared/releases/previews/v70x-early-1-1/先行版說明.md` — 2397 bytes — `d7501838ba524be72866c38c7bf148de4f07de8d`
- `shared/releases/previews/v70x-early-1-2/ZZZ54Score_v70x_Preview1_2.html` — 829819 bytes — `66d94bd1805482eb311f24432293ad03c4bf74ca`
- `shared/releases/previews/v70x-early-1-2/先行版說明.md` — 1726 bytes — `5cd5938d47e254a929cd8a06995e60d29cdd661c`
- `shared/releases/previews/v70x-early-1-3/ZZZ54Score_v70x_Preview1_3.html` — 829919 bytes — `94796544b0904079f0d809edfcb8d0908f6eed4d`
- `shared/releases/previews/v70x-early-1-3/先行版說明.md` — 825 bytes — `c3311047ee3add42d12f38cce096bcd219834ee9`
- `shared/releases/previews/v70x-early-1-4/ZZZ54Score_v70x_Preview1_4.html` — 828847 bytes — `285a16a9182f860faa589036304a4e181828b1d5`
- `shared/releases/previews/v70x-early-1-4/先行版說明.md` — 1184 bytes — `ad7d8a63b57d3eadd8ea62d40256445ba228411e`
- `shared/releases/previews/v70x-early-1/ZZZ54Score_v70x_Preview1.html` — 828387 bytes — `02050ccefd4550338fbbcd0f700826813a948c1e`
- `shared/releases/previews/v70x-early-1/先行版說明.md` — 2724 bytes — `17d5fcbac45f78a0ace415a1ecab03f8f9f84d42`
- `shared/releases/README.md` — 1457 bytes — `12777560a2be63a0737e423cc733b054f3a78304`
- `site/assets/README.md` — 233 bytes — `e77ea85ba7f44dd3ae913635959c79952ff5d6a5`
- `site/GOOGLE_SITES_EMBED_CODE.html` — 59746 bytes — `7d78e24744f1b989570d4f5f3ac7882fbdf6e5b3`
- `site/GOOGLE_SITES_EMBED_GUIDE.md` — 3003 bytes — `0b0078e2e79423101f112a3c7bd43d09a7c515f0`
- `site/guild/poc/README.md` — 2506 bytes — `04db0d958fb10b6e30ddfe41ebf5d8776b0d320d`
- `site/guild/poc/TESTER_DRAW_CORE.gs` — 7684 bytes — `e430727212b772c714da402b4d00b4942eeac74e`
- `site/guild/README.md` — 753 bytes — `0b1508a912d4699ccca3d69645e02d7a0dedd8e8`
- `site/index.html` — 59875 bytes — `bdd14438ebffef48f9f5e527d1ed09fac597cde3`
- `site/pages/README.md` — 300 bytes — `f4c29b351568ad38f82c0b3db67dedcae5e53871`
- `site/README.md` — 626 bytes — `48fa1079950d3efbdf9f7d7d2b7dfd86fde4757e`
- `site/versions/GOOGLE_SITES_EMBED_CODE.html` — 16575 bytes — `78c42a8a09f6a33f698e0f109e7a9535d9cb9357`
- `site/versions/index.html` — 16751 bytes — `8dc647a782608ca63a6095df9f072b739413b3cd`
- `site/versions/README.md` — 2950 bytes — `cf11c5528f672eb5cb2864bede708172e209de89`


## 附錄 B｜新增的 v71 整合文件（2026-12-14 最後補充盤點）

- 最後補充盤點 main HEAD：96ae94f7ebb8f1382d51a592d2bdc946841fe985
- main 現況：116 個追蹤檔案、40 個資料夾、75 份 Markdown、23 份 HTML、12 張 PNG，其餘 6 個檔案為 YML、gitignore、TXT、PY、GS 與無副檔名檔案。
- docs/V71_INTEGRATION_PLAN.md — 11,765 bytes — 1b749ce5f53ebde8f28716a82a02ad1f6be82b8b
- docs/V71_CODE_DIFF_REPORT.md — 6,685 bytes — 930ca15d0ab195a28b4eb294b5e2970c59942b46


## 2026-12-14｜IMG_3739.png 刪除狀態更正

- 目前 main 已不包含 `mailbox/00-Shared/未整理/IMG_3739.png`。
- 刪除 commit：`94d2645d2b43747a96dde821cbd7d7750c7d9364`；刪除後重新查詢 main tree，確認路徑不存在。
- 未重寫 Git 歷史；舊 commit 仍可能存取原圖。歷史重寫未獲授權，維持不執行。
- 現行 main 檔案數應比本報告原始盤點少 1；本報告中「12 張 PNG」是刪除前盤點時的歷史數字。

## 11. 2026-12-14｜D-025 版本歷史與槽位定位更正（覆蓋舊判斷）

- 專案負責人明確確認 Ver-P 槽位：最新正式 v63、最新半成 v70.15、最穩定且完整 v63、最初 v1、正在趕工中 TRUE。
- v63 當初放在 `mailbox/00-Shared/未整理/`，只是因專案負責人不確定應放哪個資料夾，先暫放並交給 GPT-6 檢視。這不是品質、完整性或正式程度的判斷。GPT-6 曾自行推論 v63 有特殊意義、並與 v64–v70 品質連結，該推論已撤回。
- v63 原始 HTML：`mailbox/00-Shared/未整理/zzz-54score-v63-offline.html`；Blob SHA `0a8f95cb815580f8d2f1cd7df63bc759e6747c65`；714,400 bytes。本輪不移動、不改寫。
- v70.15 原始 HTML：`shared/releases/incomplete/v70.15/ZZZ54Score_v70.15.html`；Blob SHA `9f40b138b9bafe8986edc6a2883aba28865593c1`；維持不完整留存快照狀態。站長指定它為最新半成，不代表完整或穩定。
- v1 為站長確認的最初版本；目前只有側邊欄項目證據，原始檔與頁面 URL 尚未核實，不猜測連結。
- 「正在趕工中」由站長明確指定 TRUE，前端採 `owner-override` 顯示 v71 整合與驗收中。v63 正式發布日期與 v70.15 快照更新時間未核實，因此不宣稱通過 D-024 日期比較。
- D-025 與完整歷史說明見 `docs/DECISIONS.md`、`docs/VERSION_CENTER_SPEC.md` 及 `mailbox/02-GPT-6/2026-12-14_GPT-6_記憶備份_版本沿革與版本中心更正.md`。
- 以上更正覆蓋本檔較早段落中「v63 不推薦／不穩定／不是正式版本」以及「因 v64–v70 品質不佳而放進未整理」等錯誤敘述；它們不得繼續作為現行判斷。
- 最新 Ver-P source Blob SHA：`31bbf7f767eccd3beb89d34a505a7a3500ec6047`；Google Sites embed Blob SHA：`02798e9bbea959ec07e2509fb2f3b58097608b81`。已通過 JavaScript 語法解析、五個槽位 ID、四語鍵、來源 SHA 註記與 embed 主體一致性檢查；未做本輪真實瀏覽器／Google Sites 實機驗收，未重新發布線上頁面。

## 12. 2026-12-14｜D-026 Google Sites 五頁網址與檢驗委派規則

- 專案負責人直接提供目前五個正式頁面網址：FP `/fp`、ver-p `/ver-p`、v70.15 `/v70-15`、v63 `/v63`、v1 `/v1`；完整 HTTPS URL 已記錄於 `docs/GOOGLE_SITES_SIDEBAR_REFERENCE.md`。
- v63 與 v1 的頁面網址現在已有負責人提供的依據；此前檔案中「尚未取得 URL」的內容均屬當時歷史狀態，由 D-026 補充更新。
- Ver-P source：`31bbf7f767eccd3beb89d34a505a7a3500ec6047`；embed：`02798e9bbea959ec07e2509fb2f3b58097608b81`。目前前端已為 v63 的兩個槽位與 v1 槽位提供已確認的站點頁面連結。
- 未來如 GPT-6 需要測試 Google Sites 線上網站，必須先投遞具體測試交接信給 1-2，並立即告知專案負責人；1-2 回覆後再由 GPT-6 複核，不能靜默安排或把未測項目標為通過。
- 本次沒有執行線上頁面檢驗，也沒有向 1-2 寄出測試請求；本輪靜態檢查結果不代表網站實機驗收。


## 9. 2026-12-16｜未整理收件區搬遷後核查

- 核查時間：2026-12-16 01:21（Asia/Taipei）。
- 核查起始 main Commit：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`；當時追蹤檔案數：139。
- 原 `mailbox/00-Shared/未整理/` 共 34 個檔案，合計 7,441,636 bytes；其中 33 個已搬遷與改名，README 留在原處作歷史索引。搬遷前後的原始 Blob SHA 全數相同。
- v63 歸檔於 `shared/releases/owner-designated/v63/ZZZ54Score_v63_Source_Snapshot.html`，Blob SHA `0a8f95cb815580f8d2f1cd7df63bc759e6747c65`、714,400 bytes。D-025 的版本槽位定位不變；本次不將它放入 `stable/`，也不宣稱重新完成離線或 Google Sites 驗收。
- 3 個 JS 腳本、1 份 Claude 審查報告及 1 個 ZIP 附件已移入 3 號作者信箱；ZIP 內兩份 Markdown 僅盤點檔名，原包保留未解壓。
- 27 張 PNG 依日期／用途歸檔至 `mailbox/00-Shared/evidence/pending-privacy-review/`。部分截圖顯示瀏覽器個人化介面、玩家 Box 資料與 AI 對話；因 Repository 公開，需後續決定遮蔽或移除公開副本。此資料夾名稱不構成隱私保護。
- 本次無刪除原始資料、無歷史改寫、無產品程式修改、無版本發布；僅新增索引與稽核說明。
- 搬遷對照與逐檔 Blob SHA 見 `mailbox/00-Shared/未整理/README.md`。
