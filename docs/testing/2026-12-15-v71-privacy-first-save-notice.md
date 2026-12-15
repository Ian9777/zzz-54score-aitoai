# v71 網站版本機保存提示與隱私決策執行紀錄

- 日期：2026-12-15（台灣時間）
- 分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- PR：[#8](https://github.com/SRVSZiwei/zzz-54score-aitoai/pull/8)（Draft／Open）
- 本紀錄只涵蓋網站版保存驗收範圍調整及備份提示，不代表正式發版或 Google Sites 部署。

## 正式決策

依專案負責人同意新增 D-027：
- 網站版瀏覽器本機保存改列 best-effort，不要求 Google Sites iframe 跨重整／關閉瀏覽器後自動回復。
- 重要玩家資料由玩家自行匯出完整 JSON 並保管。
- 不新增雲端玩家資料庫、伺服端存檔、帳號綁定、背景同步或第三方追蹤。
- 不清空既有資料、不更動存檔 schema、不移除現有匯入／匯出。
- Windows EXE／桌面離線工具仍須獨立驗收關閉重開回復與 Portable／System 資料路徑。
- 固定 Origin GitHub Pages 僅為測試環境，不自動成為正式入口。

## 修改檔案

| 檔案 | 變更 | 最終 Blob SHA |
|---|---|---|
| `docs/DECISIONS.md` | 新增 D-027 與實作追蹤 | `6170017ff694d56bfeaabade6de7e0985906e569` |
| `docs/V71_ACCEPTANCE_CHECKLIST.md` | 網站版／桌面版存檔驗收分流；加入隱私檢查 | `449a0a2a23cdc4eda9cdb95aef58ea447a9c2643` |
| `shared/app/ZZZ54Score_v70_Source.html` | Box 區域新增四語精簡保存與 JSON 備份提示 | `a0749c9caadf4e1acdcff00ea109d5c0ca36933e` |
| `tools/qa/v71-static-audit.mjs` | 更新 canonical HTML SHA pin | `e0b327857c1fc918a9b5969f082e60adcf558fd1` |
| `desktop/build/python/ZZZ54Score_v71_Preflight.py` | 更新桌面 Preflight canonical SHA pin | `8309ce6c9b3c62ab4e8ff22df7a25644f1b7728f` |
| `docs/V71_VERSION_MANIFEST_DRAFT.md` | 更新候選來源 SHA（非正式 manifest） | `21881c100c6a673417fba797d68b60ddd919dd5e` |

## 靜態／CI 驗證

- GitHub Actions v71 static QA run #220：**成功**，run ID `49559860813`。
  - canonical Git Blob SHA pin：通過，實際與預期均為 `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`。
  - inline JavaScript：2/2 語法檢查通過。
  - v71 靜態稽核：33/33 通過。
  - 角色／公式盤點：9/9 assertions 通過。
  - Python unittest：19 tests，全部通過。
  - Python QA／Preflight 工具 py_compile：通過。
  - canonical HTML artifact：已上傳，artifact ID `16889805142`，名稱 `v71-pretest-html-14cb5d8bd0997a613d51e6bf437224e75652831d`。
- GitHub Actions v71 pretest run #136：成功（run ID `49559551221`）。
- GitHub Actions homepage static QA run #199：成功（run ID `49559860867`）。
- 曾有一次靜態 QA 32/33 失敗，原因是 audit 與 Preflight 仍鎖定修改前 SHA；已同步更新兩處 active pin，後續 v71 static QA 33/33 通過。不是忽略或隱藏該次失敗。

## 未完成／未驗證

- 尚未在實際瀏覽器驗證四語提示顯示、窄螢幕排版、JSON 下載／匯入操作。
- 尚未更新 GitHub Pages 測試部署站；先前通過的三項固定 Origin 測試仍對應舊 canonical SHA。
- Google Sites 尚未重新嵌入或發布；依 D-026，若要進行 Google Sites 線上實機檢驗，須先交接 1-2 並通知專案負責人。
- Windows EXE 尚未建置或實機驗收；本次 Preflight 僅更新來源 SHA pin 並通過 Python 編譯檢查，不代表 EXE 可用。
- CI 通過不等於瀏覽器、手機、Google Sites、Windows 實機驗收。

## 變更界線

- 未修改 v70 FIX8；未修改 main。
- 未修改 Google Sites；未更新正式網站。
- PR #8 維持 Draft／Open，未合併。
- 未建立雲端玩家資料保存服務；未提交真實玩家資料。
- 唯一產品主程式仍為 `shared/app/ZZZ54Score_v70_Source.html`。


## 固定 Origin 測試分支同步狀態

- 已將同一份 canonical HTML Blob SHA `a0749c9caadf4e1acdcff00ea109d5c0ca36933e` 同步到 `test/v71-stable-origin-pages`，commit `07fe6f33bf40e15ff7bdf5133bc0a048bbe3fc68`。
- 該測試分支原有 Pages workflow 只在 push 指定路徑或手動 workflow_dispatch 時執行；本次 connector 寫入後未觀察到新的 workflow run，因此**尚未部署到 GitHub Pages**，測試 URL 仍可能提供舊候選。
- 不把測試分支同步誤報為部署完成；需要由具備 Actions workflow_dispatch 能力的操作觸發部署後，才能驗收新提示的線上顯示。


## 2026-12-15 文案精簡追加紀錄

- 依專案負責人指示刪除「盡力」及多餘說明，繁體中文定稿：`網站資料僅保存在目前瀏覽器，請定期匯出 JSON 備份。`
- 簡體中文、英文、日文同步精簡，四語仍使用同一個 `box_save_note` key。
- 修改範圍僅限 Box 區域提示文字；未改儲存程式、JSON schema、匯入／匯出功能、評分公式或玩家資料。
- 新 canonical Git Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`。
- 本次僅完成 Repository 修改；固定 Origin 測試站須同步並重新部署後，才可進行瀏覽器驗收。Google Sites 未修改或發布。


## 2026-12-15 文案精簡後驗證追加紀錄（台灣時間約 22:32）

### Repository 與唯一來源
- canonical：`shared/app/ZZZ54Score_v70_Source.html`
- 最新 Git Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 繁中提示：`網站資料僅保存在目前瀏覽器，請定期匯出 JSON 備份。`
- 簡中、英文、日文同步精簡；四語共用 `box_save_note`，未改儲存程式或資料格式。
- 已更新 static audit、Windows Preflight、候選 manifest 的 canonical SHA pin。

### 自動驗證
- v71 static QA run #236（ID `49563857674`）：成功；canonical SHA pin 正確；inline JS 2/2；靜態稽核 33/33；inventory 9/9；Python unittest 19/19；py_compile 成功。Artifact ID `16892752023`。
- v71 pretest run #145（ID `49563867580`）：成功。Chromium 自動測試的單人保存重整、Box 保存、完整 JSON 匯出／匯入合併、錯誤 JSON 保護、分享連結、40 組角色變體顯示、五個頁面響應式檢查等均 PASS；`pageErrors` 為空。此為 CI 瀏覽器測試，不等於負責人自己的實機驗收。
- Windows Preflight run #44（ID `49563867616`）：CPython 3.15.3 x64 **READY**，完整檢查通過，artifact ID `16891517754`。CPython 3.14.11 x64 的 Python 版本、pywebview／pythonnet／PyInstaller 版本、imports 與 pip check 均通過；但該 runner 未找到 WebView2 Runtime，因此 `ready_for_windows_build=false`，工作失敗，artifact ID `16891447896`。這是 runner 的 WebView2 環境缺件，不可誤報為 Python 3.14 不相容；亦不可把此 Preflight 當作 EXE 建置或實機驗收。

### 固定 Origin 測試站
- 已同步相同 canonical SHA 到 `test/v71-stable-origin-pages`。
- 修正測試 workflow 的 redirect `printf` 換行格式，並採 run_id／run_attempt 唯一 artifact 名稱，避免重跑時重複 artifact。
- Pages workflow run #5（ID `49564022116`）：**completed / success**；部署 commit `262242ff1fda43971dbc6ab6394a3c7dab2c6363`；artifact ID `16890688465`。
- 測試網址：`https://srvsziwei.github.io/zzz-54score-aitoai/`。部署成功不等於本次精簡文案已由負責人完成瀏覽器目視驗收。

### 未完成／限制
- 待負責人確認測試站 Box 提示、語言切換後四語提示、完整 JSON 匯出仍可用。
- Google Sites 未修改、未重新嵌入、未發布；PR #8 仍 Draft／Open／未合併；v70 FIX8 唯讀。
- Windows EXE 未建置；3.14 runner WebView2 缺件待處理，3.15.3 Preflight 通過不代表 EXE 可交付。


## 2026-12-15 Windows Preflight 修正後追加紀錄

- 針對首次 CPython 3.14 runner 缺少 WebView2 Runtime 的環境性失敗，已修改 `.github/workflows/v71-windows-exe-preflight.yml`：在 GitHub-hosted runner 上先檢查 Evergreen Runtime，缺少時呼叫 Microsoft 官方 Bootstrapper `/silent /install`，安裝後再次確認登錄，再執行原本唯讀 Preflight。Preflight Python 腳本本身沒有安裝或修改系統的行為。
- 新增 work branch push trigger，讓桌面工具鏈變更可自動啟動 CI。
- Windows Preflight run `49564718885`：CPython 3.14.10 x64 **success / READY**，CPython 3.15.3 x64 **success / READY**；兩者均檢查相同 canonical Blob SHA `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`。
- 最新 push static QA run `49564718744`：success。最新 PR Chromium pretest run `49564727467`：success，pageErrors 為空。
- 此為 hosted CI runner 的工具鏈預檢與 Chromium 自動化測試，不是 EXE 編譯，不是 Windows 10／11 玩家實機測試；尚未交付 EXE。
- 最新工作分支 HEAD（本次文件更新前）：`47f135aee7096db3f63d347e326ea69ea7cb697c`；後續 README／Spec／本紀錄更新會再推進 HEAD。


## 2026-12-15 最終交付快照

- 本次來源／自動驗證結果對應的工作分支 HEAD：`47f135aee7096db3f63d347e326ea69ea7cb697c`；其後 README、Builder Spec、驗收報告為文件整理更新，canonical HTML 與 QA 程式未變。
- 完整 HTML 已從 static QA artifact 匯出為 `/mnt/data/ZZZ54Score_v71_Candidate.html`；838,388 bytes；Git Blob SHA `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`；SHA-256 `e04c63985ec979cd6c463634e107e2c227fc14ebbe7fe0ac7f77fadf739cff52`。已確認包含精簡繁中提示且不含「盡力」。
- 最新 static QA push run `49564718744`：success，33/33；artifact ID `16892837792`。
- 最新 Chromium pretest PR run `49564727467`：success，browser job 完成，`pageErrors=[]`。
- 最新 Windows Preflight push run `49564718885`：CPython 3.14.10 x64 與 3.15.3 x64 均 success／READY；artifact IDs `16892668103`、`16892868036`。
- 固定 Origin Pages test run `49564022116`：success，部署 commit `262242ff1fda43971dbc6ab6394a3c7dab2c6363`，測試網址 `https://srvsziwei.github.io/zzz-54score-aitoai/`。
- 完整 HTML 已交付；尚未部署 Google Sites、未合併 PR #8、未建置 EXE，也未完成 Windows 10／11 GUI／資料保存實機驗收。
