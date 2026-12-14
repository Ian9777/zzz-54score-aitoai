# ZZZ 54 Score v71｜程式線整合計畫與驗收順序

- 建立日期：2026-12-14（Asia/Taipei）
- 狀態：整合計畫／靜態證據盤點；尚未把任何候選檔合併成 v71。
- 目的：把兩條分岔的 v70 FIX8 衍生線，以及 v71 實驗室，整理成可追溯、可回歸的單一工程路線。
- 本文件與 docs/V71_ACCEPTANCE_CHECKLIST.md、docs/FILE_AUDIT.md 一起使用。若有不同，以受保護基準與最新正式決策為準。

## 1. 先確定不能混淆的四種東西

1. **受保護歷史基準**：v70 FIX8 是既有 54 詞極限基準與公式的唯讀回歸參照；不能在整合時被覆寫、重算或直接改名成 v71。
2. **共用主線來源**：shared/app/ZZZ54Score_v70_Source.html（828,540 bytes，Git Blob 1923bfe9ea6e1d892a9ec2630f064ed207fd97db）。它是目前主線保存的 v70 共用來源，但不能只憑檔名或大小認定與 Library FIX8 是同一個逐位元版本。
3. **功能分岔候選**：邊際收益診斷 HTML 與 Hotfix 3 主程式是兩條不同衍生線；彼此都缺少另一邊的重要改動，不能挑一份直接上線。
4. **v71 實驗／保護包**：0.4.8 是局部跨職能實驗；0.4.9 是基準鎖定與實驗隔離包。兩者都不是完整 v71 主程式或正式發布包。

## 2. 已核實的來源清單

| 來源 | 大小／識別 | 已見內容 | 不可誤認 |
|---|---|---|---|
| v70 FIX8 Library 原件 | 735,315 bytes；SHA-256 26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a | 54 詞基準、角色專屬 100% 參照；Baseline Lock verifier 通過 | 不等於可直接取代共用主線 HTML |
| 主線共用來源 | 828,540 bytes；Blob 1923bfe9ea6e1d892a9ec2630f064ed207fd97db | 有理論測定清單及來源狀態分類的字串／結構錨點 | 未完成與 FIX8 的逐項來源、公式、資料差異比對 |
| 邊際診斷線 | 738,938 bytes；SHA-256 4a73c486fb70029d9b9b726e8f2de7bdcca2c766152cec5650813b6e0a64c882 | 4 態邊際診斷：仍有收益、平坦／封頂、增加後下降、無法判定；把差值定義為模型評分百分點 | 標題仍沿用 v70；105% 顯示上限議題仍待修；缺少 Hotfix 3 的資料狀態／下載介面整理 |
| Hotfix 3 主程式 | 748,942 bytes；SHA-256 7f57573cf82096490e8d16de93ac7235f8dda3f5d4d9286bdd0b38943afd50f0 | 5 個主要介面、44 個理論測定 ID／16 未測定的歷史標記、獨立來源狀態分類、下載 UI 改版 | 沒有診斷線的 4 態邊際收益；44 個 ID 的理論狀態及公式仍須逐角色重核 |
| Hotfix 3 離線單檔 | 766,450 bytes；SHA-256 7fc6a88867549916754ad1468b8be1ca4835aa86cdee4573d2debe17973f90ca | 與 Hotfix 3 主程式配套的離線版本 | 不是新的獨立 canonical source；不能與主程式視為同一檔 |
| v71 0.4.8 Cross-Archetype | 154,457 bytes；SHA-256 2eff4fa4ee2b9e2ca6b7f206aabdd644f91339b93536c32667e2b0b947fe8f5f | 朱鳶／簡・杜局部模型、48–54 詞合法副詞條搜尋及條件開關；37/37 Chromium 互動測試報告 | 僅局部實驗；技能派生值未納入 Pareto 排序，不是完整傷害／DPS，也不是全域最優證明 |
| v71 0.4.9 Baseline Lock | ZIP SHA-256 2f91da6a1de7024583148173f79d4164791a32af8b8a2903d16c2cded432eb7b | FIX8 原件＋0.4.8 實驗隔離；verifier 實際執行 PASS | 只證明基準未變與隔離包完整，不代表完整 v71 已整合 |
| Desktop Builder R3 | desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py，82,000 bytes；Blob a95ebc29c80dc1f88666efabe88109102c19c533 | Py3.15.3 Preview 診斷建置器；pywebview 6.2.1／pythonnet 3.2.1／PyInstaller 6.22.3 | 預設需要的 ZZZ54Score_v71_Hotfix4_Py315_Preview.html 不在 main；不是一般玩家 Builder 或正式 EXE |

## 3. 兩條功能線的合併矩陣

| 領域 | 邊際診斷線 | Hotfix 3 線 | v71 整合要求 |
|---|---|---|---|
| 邊際收益 | 已有 4 態；錯誤不再偽裝成 0 | 缺少 4 態 | 以診斷線邏輯為候選，逐角色測公式拋錯、非有限值、平坦、上升、下降 |
| 顯示上限 | 105% cap 仍可能使診斷結果假平坦 | 未具同等診斷保護 | 將顯示值與原始計分值分開；診斷不得使用已截斷的 UI 數字 |
| 理論測定狀態 | 缺少 Hotfix 3 對應分類 | 有 44 ID 清單、16 未測定標記 | 保留兩種狀態分離，但逐個重核 ID；不得因存在清單就宣稱已完成理論推導 |
| 資料來源狀態 | 缺少完整來源分類 UI | 有獨立來源狀態分類；歷史稽核記錄 60 位來源未核實 | benchmarkStatus 與 sourceStatus 永遠分開；社群參考、來源未核實不得自動升格為「理論已測定」 |
| 角色公式 | 4 類共用建模器，仍需逐角色 variant／條件稽核 | 有 44 個標記 ID，但不代表公式已重新證明 | 逐角色列門檻、封頂、Buff、隊伍條件、音擎／套裝與主副詞條互斥 |
| 54 詞合法性 | 不可只依欄位 maxVal 判斷 | Hotfix 3 主線沒有完整的槽位求解驗證 | 用六槽主詞條、每槽副詞條互斥、3／4 線起始、升級次數與 48–54 詞合法組合驗證 |
| 下載／介面 | 舊有下載入口需要核對 | 有較新的五主視圖與下載 UI | 以較完整的 UI 為候選，但逐項確認所有下載檔案存在、版本匹配、行動裝置與四語 |
| 存檔 | 未證明完整 roundtrip | 有 JSON／Box 回歸紀錄；Windows 遷移未驗 | 本機寫入→關閉→重開→還原；失敗不覆蓋舊檔；遷移需備份／校驗／可回退 |
| 離線／桌面 | 尚未證明 Windows 實機 | Hotfix 3 部分 Chromium／封裝測試，不等於 Windows | 網站 HTML、離線單檔、BAT、EXE 必須由同一版本來源產生並附 manifest；Windows 10／11 實機分開驗 |

## 4. 已知高優先風險（不得因合併而消失）

1. **邊際收益與 105% 顯示上限**：診斷差值須使用未截斷的模型結果；顯示上限不能影響診斷。
2. **固定溢出權重**：65/35、70/30、75/25 等比例是經驗設定／描述，不可展示成每個角色當前公式的精確邊際收益。
3. **角色專屬條件**：暴率轉換、異常掌控門檻、能量轉攻擊、生命／攻擊門檻、穿透上限、命破條件、套裝與隊伍 Buff 依賴都需要逐角色抽取。
4. **合法 54 詞**：不得只靠單一欄位上限或任意分配來宣稱 54 詞極限；需驗證六槽主詞條、不同副詞條、主副詞條互斥、初始三線／四線與強化次數。
5. **資料可信度**：benchmarkStatus、sourceStatus、遊戲版本及資料包版本是不同欄位；不能把「來源未核實」寫成已驗證，也不能把社群建議寫成理論極限。
6. **玩家存檔**：需驗證 localStorage 真實 roundtrip、JSON 匯入驗證、原子寫入、備份與失敗回復；未驗證前不可勾選保存功能完成。
7. **桌面版本**：R3 Builder 只支援 Python 3.15.3 Preview，預設 HTML 在 main 不存在；不得先要求使用者改名 BAT 或自行建置。
8. **Windows 實測**：Hotfix 3 的 Chromium 報告不能取代 Windows 10／11、WebView2、離線、長時間與桌寵測試。

## 5. 建議的整合策略

**先做差異與契約，再做合併；不要直接將整份 HTML 相互覆蓋。**

### M0｜鎖定來源與基準（未整體通過）
- [x] 找回 FIX8 原件並核對 735,315 bytes／SHA-256。
- [x] 0.4.9 Baseline Lock ZIP verifier 實際執行 PASS。
- [ ] 明確選定 v71 canonical source 的起點；比對 FIX8、main v70 Source、Hotfix 3、診斷線的函式／資料／UI 差異。
- [ ] 建立 v71 source manifest：核心來源、資料 schema、使用者存檔 schema、網站 HTML、離線 HTML、Builder HTML、每個產物 SHA-256。
- [ ] 鎖定回歸測試資料集與已知 Bug，所有測試輸出不得寫回 baseline。

### M1｜核心計分與狀態模型
- [ ] 先定義逐角色的輸入／輸出與模型介面；既有 54 詞 benchmark 保持唯讀。
- [ ] 導入診斷線 4 態邊際結果，改用未截斷分數計算。
- [ ] 把溢出權重明確標為 heuristic／經驗配置，不顯示成精確收益。
- [ ] 分離理論測定狀態、資料來源狀態與遊戲版本。
- [ ] 逐角色檢查條件 Buff／門檻／主副詞條限制；資料不足的角色維持「未測定」。

### M2｜54 詞與實驗室隔離
- [ ] 建立六槽合法詞條求解器與獨立測試：48–54 詞、每件四種不同副詞條、主副詞條不重複、三線／四線起始與升級機率分開呈現。
- [ ] 將 0.4.8 朱鳶／簡・杜局部模型保持在隔離實驗區；技能派生值納入搜尋／Pareto 前，必須先補足公式與條件。
- [ ] 實驗結果只形成候選推導，不直接寫回 54 詞正式基準。

### M3｜UI、資料與存檔
- [ ] 整合 Hotfix 3 的介面／下載改善與診斷線功能，四語逐一核對。
- [ ] 驗證玩家資料與 benchmark／gamedata 分離；資料包匯入先驗 schema／hash，再預覽、備份、原子替換。
- [ ] 完成瀏覽器 localStorage 寫入→重開→還原、JSON 匯入錯誤處理與不破壞舊檔的測試。
- [ ] 驗證 Kafka／卡媽處於前瞻預估時不顯示、不計入未測定／來源未核實／陣營統計；正式實裝後才恢復一般身份。

### M4｜離線與 Windows 桌面
- [ ] 從同一 canonical source 產出網頁與離線單檔，產物標記版本並產 SHA manifest。
- [ ] 另行建立經審查的穩定 Python Builder；不沿用只支援 Py3.15.3 Preview 的 R3 作正式建置器。
- [ ] 進行 Windows 10／11、WebView2、斷網、存檔遷移、單一實例、長時間、視窗縮放／透明度與桌寵測試。
- [ ] 未通過前沒有正式 EXE 下載入口。

### M5｜發布／回退
- [ ] 完成 docs/V71_ACCEPTANCE_CHECKLIST.md M0–M10。
- [ ] 完成版本說明、變更紀錄、已知限制、來源／產物 SHA、測試證據及回退方案。
- [ ] 由專案負責人明確核准後才建立 stable 快照與玩家入口；D-023 仍待核准。

## 6. 本輪已做與未做

**已做：**
- 靜態盤點 main 所有追蹤檔案路徑與 11 個分支。
- 讀取主要決策、需求、驗收、版本、回饋與桌面建置文件。
- 逐張檢視 12 張歷史 PNG。
- 核對 FIX8 正本與 0.4.9 包的基準 verifier。
- 對 main v70 Source、診斷線、Preview／恢復測試頁執行標記與結構抽樣比對。
- 建立此整合矩陣，沒有覆寫或合併任何產品 HTML。

**尚未做：**
- 尚未逐行審閱全部 23 個 HTML 與 Builder Python。
- 尚未完成四條大型 HTML 的行級／AST 差異報告。
- 尚未重算全部角色公式、54 詞合法性或用遊戲實測任何角色。
- 尚未做真實 localStorage roundtrip、Windows 建置／啟動、EXE 或桌寵測試。
- 尚未將任何 v71 候選公開部署或標示為正式版。

## 7. 下一個最小、可驗收的工程交付

先交一份「v70 FIX8 → main v70 Source → Hotfix 3 → 邊際診斷線」函式級差異表，至少包含：
- 角色資料／ID／benchmark 欄位；
- score() 與四類建模器；
- 角色 variant、門檻、Buff 與 overflow；
- 54 詞／主副詞條合法性；
- benchmarkStatus／sourceStatus；
- Box／JSON／localStorage；
- 五大 UI／下載／離線／模式開關；
- Builder／BAT／EXE 的版本與檔案依賴。

每個差異都標記「保留基準」「可移植功能」「需重新推導」「未驗證／阻擋」。差異表通過後，才建立 v71 整合工作分支；在此之前不覆蓋 main 的共用 HTML、不動 FIX8 原件、不從 Preview 升格。


程式差異初步報告：docs/V71_CODE_DIFF_REPORT.md。三份可取得 Library HTML 已完成逐行文字 diff 與六個 inline JS block 的 Node 語法檢查；main 共用來源仍待 raw 檔比對。

## 8. 整合方式更正｜沿用既有主程式，不另造平行產品 HTML（2026-12-14）

### 8.1 已核實的既有工作線

- main 的既有共用主程式：shared/app/ZZZ54Score_v70_Source.html，Blob SHA 1923bfe9ea6e1d892a9ec2630f064ed207fd97db，828,540 bytes。
- handover/v71-desktop-relaunch-2026-12-13 分支中的根目錄主程式副本，Blob SHA 同為 1923bfe9ea6e1d892a9ec2630f064ed207fd97db；它不是另一份已整合完成的 v71 HTML，而是相同內容的既有主程式快照。
- 同一 handover 分支包含 Desktop Builder R3，Blob SHA a95ebc29c80dc1f88666efabe88109102c19c533，Build ID v71-py315-diag-r3-20261213。它預設要求 ZZZ54Score_v71_Hotfix4_Py315_Preview.html；該 HTML 不在該分支 Repository tree，因此 Builder 本身不能視為完整可建置的 v71 產品線。
- Preview 1.4 分支保存了 Kafka 前瞻排除修正；Hotfix 3 與邊際診斷 HTML 仍是可移植功能來源，不是要長期並存的兩份產品主程式。

### 8.2 正確工作方式

1. **唯一產品主程式仍沿用既有 shared/app/ZZZ54Score_v70_Source.html 作為整合基底。** 進行修改前先保留當前 Blob／SHA 與可回退快照；不另起一份來源不明的平行 HTML。
2. 在版本控制的工作分支中，直接修改這份既有主程式；工作分支只是保護驗收，不是第二條產品線。每次變更都保留 diff、測試輸出及回退 commit。
3. 從 Preview 1.4 移植 Kafka 排除邏輯；從 Hotfix 3 移植資料狀態／下載 UI；從邊際診斷線移植診斷區塊。逐區塊合併，不整份覆蓋。
4. 在主程式的角色模型回傳層實作 rawPct／displayPct 分離，保留既有 UI 上限；診斷使用未截斷模型值。FIX8 仍只作唯讀回歸基準，不直接修改。
5. 再於同一產品來源處理 v71 Box／localStorage／JSON／v70→v71 遷移與重新開啟問題；這些不是另做一個小型 0.4.x 新工具來代替完整產品。
6. 瀏覽器／離線 HTML／BAT／EXE 必須由同一產品來源產生並以 manifest／SHA 核對。R3 Builder 僅是診斷工作線，不能在其缺少指定 HTML、未經 Windows 驗收前當正式 Builder。

### 8.3 不可越過的驗收界線

- 不覆寫 FIX8 原件，不把 FIX8 的 100% 基準靜默改成新數值。
- 對每次模型變更比對鎖定角色的分數輸出；有差異須說明是公式修正、資料修正或顯示修正，不可混成一筆。
- 先完成 raw/display 分離、Kafka 分類排除、54 詞合法性、Box roundtrip／重新開啟及舊資料遷移，再判定 canonical v71 候選是否可供獨立審查。
- 不因使用工作分支而建立第二份長期維護 HTML；整合後仍維持一個 canonical HTML source。

**本節更正先前「建立隔離 v71 整合副本」的用語：** 隔離只表示在既有來源上使用可回退工作分支及基準保護，不是複製一套新產品主程式。

## 2026-12-14｜已整合到唯一主程式的模組

- [x] Hotfix3／Preview 1.4 theory/source 搜尋分類、前瞻角色例外搜尋與動態 faction preset。
- [x] 0.4.8 四態邊際診斷，改讀 rawPct，避免 105% 顯示 clamp 造成假平坦。
- [x] Box rawPct 保存與 schema v2 相容遷移；遷移前備份與損壞 JSON recovery guard。
- [x] BAT v71 marker 與 EXE Builder Preview 安全提示／缺檔阻擋。
- [ ] Windows／瀏覽器實機測試與 D-026 線上驗收交接。
