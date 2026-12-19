# v71 來源沿革補充稽核：PR #5／PR #8 與 v70.15 的實際關係

日期：2026-12-14（台灣時間）
分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
前置稽核：`docs/testing/2026-12-14-v71-source-provenance-audit.md`

## 本次補充目的

前一份稽核確認現有 QA 指向 `shared/app/ZZZ54Score_v70_Source.html`，但尚未釐清該 candidate 實際是從哪個 HTML 衍生。本次讀取 PR #5、PR #8 說明、工作進度紀錄、整合計畫、程式差異報告與分支實際檔案，補足來源沿革。

## 已確認的來源指紋

| 對象 | 路徑／來源 | Git Blob SHA | 觀察 |
|---|---|---|---|
| v70.15 唯讀參考 | `shared/releases/incomplete/v70.15/ZZZ54Score_v70.15.html` | `9f40b138b9bafe8986edc6a2883aba28865593c1` | 使用者指定的 v71 開發基礎 |
| main 原共用 HTML | `shared/app/ZZZ54Score_v70_Source.html`（main） | `1923bfe9ea6e1d892a9ec2630f064ed207fd97db` | PR #5／#8 整合前主線來源 |
| PR #5 工作線 HTML | 同路徑，分支 `work/v71-core-rawpct-kafka-20261214` | `2e8550768ae645914caf64c40305dcc164e86911` | 以 main 為基底的模型／顯示分離等修改 |
| PR #8 現有 candidate | 同路徑，v71 工作分支 | `239d95e7244ecfda3f68b6a319d623ab1dd4a45e` | 目前 QA／Builder spec 鎖定的候選檔 |

以上四份來源 Blob SHA 不同。PR #5 分支相對 main 為 7 個 commits；PR #8 工作分支相對 main 基準 commit `a1aab1144fb2a7f00af30675b1ef41aa36f1f85c` 為 107 個 commits。PR #8 修改的產品 HTML 路徑仍是原有 `shared/app/ZZZ54Score_v70_Source.html`，不是 v70.15 原始檔路徑。

## 來源沿革的關鍵判定

1. PR #8 的說明把 v70.15 描述為「功能參考」，並列出從 v70.15 移植的五個函式：`restoreRaterOptions`、`restoreRaterValues`、`schedulePrefsSave`、`flushScheduledPrefsSave`、`buildFactionSearchPresets`。
2. 同一份 PR #8 說明也明確把 `shared/app/ZZZ54Score_v70_Source.html` 定義為 canonical product HTML，並整合 PR #5 的 40 個角色評分函式、modelPct、schema v2 等變更。
3. PR #5 的說明與工作分支變更，都是修改 main 原有 `shared/app/ZZZ54Score_v70_Source.html`；不是從 v70.15 原始 HTML 開始。
4. `docs/V71_CODE_DIFF_REPORT.md` 與 `docs/V71_INTEGRATION_PLAN.md` 的既有工作脈絡也把 main 共用來源列為整合基底，並將 v70.15 列為功能／資料參考的一條來源。
5. 因此，現有 PR #8 candidate 的實際沿革是「main 原共用 HTML + 選擇性移植 v70.15 功能 + PR #5 等其他工作成果」，不是「以 v70.15 原始 HTML 為唯一檔案基底建立 v71」。

## 必須更正的結論

**目前 v71 candidate 尚未符合專案負責人後續明確要求的「以 v70.15 為唯一開發基礎」。**

先前文件若將現有 candidate 稱為「已由 v70.15 建立」或將 PR #8 標題中的 consolidate 說成已完成 v70.15-based rebuild，均超出目前證據，應以本補充稽核為準。

這不代表 PR #5 的 model/display score 分離、分享相容性、Kafka 前瞻角色閘門、54 詞 QA、BUG-SCORE-01 候選修正、JSON 備份／還原或首頁修正全部作廢。它們是可審查的功能／程式變更來源；但必須重新對照 v70.15，決定哪些要移植、如何移植及如何回歸，不能把目前整份 candidate 直接當成新基底。

## 下一階段實際工作順序

1. **凍結現有候選**：保留目前 PR #8、PR #5 分支、Blob SHA、Commit 與 CI 紀錄，不覆寫、不刪除。
2. **以 v70.15 建立唯一 v71 工作主程式**：先複製 v70.15 的原始內容到受控工作副本，再把該副本指定為唯一 v71 canonical source；v70.15 原檔保持唯讀。
3. **建立移植清單**：按功能群組列出 v70.15 原有能力、PR #5／#8 新增能力、差異、依賴、資料相容風險與測試案例。
4. **逐群組移植**：先移植必要的持久化／Box／JSON，再移植 modelPct／displayPct、分享相容性、前瞻角色閘門、54 詞工具與其他已核准功能；每一群組均有獨立 diff 和回歸測試。
5. **統一 QA 來源設定**：完成唯一 v71 HTML 後，再讓 workflow、static audit、formula inventory、browser pretest、Builder／Preflight、artifact 都指向該檔案；另設檢查確認 v70.15 原始 Blob SHA 不變。
6. **重新驗收**：最新 commit 的 GitHub Actions 全綠後，才進入需人工測試的瀏覽器／Google Sites／Windows WebView2／EXE 關卡。

## 目前不做的事

- 不把 PR #8 candidate 直接複製成新 v71 主程式。
- 不把 main 原共用 HTML 當作 v71 的新開發基底。
- 不覆寫 v70.15。
- 不合併 PR #5 或 PR #8。
- 不發布 Google Sites，不宣稱 EXE 已建置。
- 不因重新移植而丟棄 PR #5／#8 的功能成果；保留作為來源與回歸參考。

## 驗證狀態

- [x] 讀取 PR #5／PR #8 描述。
- [x] 讀取 v71 rebuild progress、integration plan、code diff report。
- [x] 核對 main、PR #5 分支、PR #8 分支的 HTML Blob SHA。
- [x] 確認 PR #8 的實際產品 HTML 修改路徑。
- [x] 判定目前 candidate 並非以 v70.15 原始 HTML 為唯一檔案基底。
- [ ] 建立 v70.15 派生的唯一 v71 主程式。
- [ ] 完成 PR #5／#8 功能逐項移植及 diff。
- [ ] 全部 QA／Builder 工具切換至唯一 v71 主程式。
- [ ] 新基準下 GitHub Actions 全綠。
- [ ] 瀏覽器、Google Sites、Windows／WebView2／EXE 實機驗收。

本文件只記錄來源沿革與工程處置，不授權合併、發布或部署。
