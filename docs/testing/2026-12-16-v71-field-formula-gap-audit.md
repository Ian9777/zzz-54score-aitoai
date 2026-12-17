# v71 全角色公式欄位差集與屬性來源初步稽核（2026-12-16）

## 0. 稽核基準與保護範圍

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- PR #8 基準分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- PR #8 基準 HEAD：`158dec5727a26536f3e4070b328abe795e0ebc6e`
- 本稽核分支：`audit/v71-formula-field-gaps-2026-12-16`（由上述 HEAD 建立）
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 稽核來源 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 本次只新增診斷文件；沒有修改產品 HTML、正式分數、玩家資料、v70 FIX8、main、Google Sites 或 EXE。
- 本文件是程式碼靜態閱讀與風險分類，不代表遊戲內機制已核實，也不構成公式修正批准。

## 1. 已核對的結構事實

- `ORDER_KEYS` 有 60 個角色 ID。
- `AGENTS` 註冊覆蓋 60/60；先前「23 名缺少模型」的舊結論已撤回。
- 目前角色矩陣列出 62 個 variant（星見雅、儀玄各 2 個，其餘各 1 個）。
- 通用模型工廠包含 `makeAttackAgent`、`makeAnomalyAgent`、`makeRuptureAgent`、`makeSupportDefenseAgent`；另有手寫專屬公式。
- UI 的 `renderInputs()` 依 `variant.fields` 產生面板數值輸入；目前不是逐槽位主詞條選擇器。
- `applyLazyToValues()` 將 d4/d5/d6 選項先壓成單一 `mainBonus`，再用通用比例分配到該角色所有 fields；沒有把 4/5/6 號位映射到具體合法主詞條及面板增量。

## 2. 已確認的高優先差異

### F-101｜主詞條選擇沒有成為可追溯資料

**證據：** `renderInputs()` 只顯示 `fields`；`applyLazyToValues()` 只計算通用 `mainBonus`。d4/d5/d6 沒有各自對應到角色、variant、槽位及屬性。

**影響：** 同一個「主詞條正確／錯誤」選項會以抽象比例影響多個面板欄位，不能可靠回答換 4 號暴傷、5 號火傷／穿透率、6 號防禦／回能／掌控的實際收益。

**分類：** 跨角色資料模型與評分輸入缺口；不是單一角色公式 bug。

### F-102｜貫穿相關概念尚未形成一致且可追溯的模型

目前至少要分開處理：
- `pen`：公式中的固定穿透值輸入。
- `pen_p`：百分比穿透率欄位；目前靜態搜尋只在麗娜的角色欄位／公式找到明確使用。
- `cfg.isPen5`：通用攻擊模型用固定布林值 `0.76` 折算穿透率主詞條，不是玩家可切換的欄位。
- 盧西婭的 `+900 貫穿`、潘引壺的 `+720 貫穿`：角色支援效果／命破模型常數，不得直接等同 `pen` 或 `pen_p`。
- `imp`：衝擊力，與上述穿透概念不同。

**影響：** 只搜尋「穿透」或把所有數值塞進 `pen` 會混淆固定穿透值、穿透率、角色貫穿力增益及衝擊力；主詞條比較也會因此失真。

**分類：** 屬性字典、單位、來源及公式映射缺口。需逐角色／variant 核對，不得全角色一律套用。

### F-103｜挽晝與克拉蕾有暴傷輸入欄位，但 score 不讀取 cd

**證據：** 靜態抽取 40 個 `score(v)` 區塊並檢查其核心計算區（`calcP` 或直接分數表達式），兩個鋒御角色出現相同差集：
- 挽晝 fields：`def`、`cr`、`cd`、`pen`；核心 score 讀取 `def`、`cr`、`pen`，不讀取 `cd`。
- 克拉蕾 fields：`def`、`cr`、`cd`、`pen`；核心 score 讀取 `def`、`cr`、`pen`，不讀取 `cd`。

兩者說明均稱 0.35 暴傷轉暴率已反映在輸入暴率；`cd` 仍顯示在結果 bars，但不是公式輸入。這是核心計算讀取差集，不是單純欄位不存在。

**影響：** 玩家改動暴傷欄位不會改變兩名鋒御角色的分數。若暴傷只是用來展示已折算前的原始面板，UI 應明確標示其不參與分數；若上游面板暴率已含 0.35 轉換，需驗證轉換來源與倍率，避免重複折算或漏算。

**分類：** 輸入欄位與公式讀取差集；先確認設計意圖，不直接刪欄位或改公式。

### F-104｜命破模型把 +900 貫穿效果寫成無條件常數

**證據：** `makeRuptureAgent()` 的核心項為 `0.3 * atk + 0.1 * hp + 900`；欄位只有 `hp`、`atk`、`cr`、`cd`，沒有隊友／貫穿力開關或來源欄位。角色 reason 又明示以 0+1 盧西婭（+900 貫穿）為條件。

**影響：** +900 被固定納入所有使用此工廠的命破角色模型，無法分辨玩家是否有盧西婭、是否達到她的增益門檻，或改用其他支援。此常數可能是既有基準假設，但目前沒有成為可驗證的隊伍條件。

**分類：** 隊伍條件被硬編碼／公式輸入缺口。必須先確認 +900 的實際機制與各角色基準隊伍，不得直接把常數刪掉或改成玩家自由輸入。

### F-105｜通用攻擊模型以固定常數代表穿透率主詞條

**證據：** `makeAttackAgent()` 的防禦乘區使用 `cfg.isPen5 ? 0.76 : 1.0`；玩家輸入只有固定穿透值 `pen`，沒有穿透率欄位。

**影響：** 穿透率主詞條被封裝在角色設定常數，無法比較主詞條切換、隊伍減防／無視防禦效果與其他穿透來源；也無法由玩家面板回推此值是否已包含。

**分類：** 固定配置假設與可變輸入缺口。先盤點所有 `isPen5` 角色，再核對槽位合法性及防禦乘區順序。

### F-107｜部分回能套裝被固定換算為 6% 評分權重

**證據：** `makeSupportDefenseAgent(cfg)` 先檢查角色欄位是否已有 `er`，再檢查套裝是否包含「搖擺爵士」或「月光騎士頌」。當角色穿戴其中一套、且原始欄位沒有 `er` 時，程式會新增回能欄位，基準值固定為 `1.44`；包裝後的分數再乘上 `0.94 + 0.06 * clamp(er / 1.44)`，並新增回能進度條。若角色已有 `er` 欄位，或未穿戴這兩套，則不套用這段 wrapper。

**已確認的程式行為：**
- 對 PR #8 候選版 canonical HTML 的 24 個 `makeSupportDefenseAgent()` 角色設定逐一檢查後，目前只有珂蕾妲（`koleda`，震星迪斯可＋搖擺爵士）同時符合「指定套裝命中」且「原始 fields 沒有 `er`」的條件，因此實際進入這段 wrapper。這是目前候選版的靜態盤點結果；角色／套裝資料日後變更時必須重跑。
- 其他具有相關套裝設定的角色，因原始 `fields` 已有 `er`，不會再套用這段 6% wrapper；未穿戴兩套指定套裝者也不適用。
- 回能比例低於 1.44 時，wrapper 會把原始角色分數按線性比例下修，最低可到原分數的 94%。
- 回能達到 1.44 時，wrapper 不再下修，倍率為 100%。
- 這段倍率作用於 `cfg.score(v)` 已算出的整體百分比分數，不是從角色技能循環、終結技施放頻率或實際隊伍輸出模擬推導。
- 這不是所有角色通用的回能模型；是否套用取決於工廠、角色欄位與套裝設定。

**影響與待核實：** 目前程式把「指定套裝的回能達標」視為最多 6% 的整體評分差異，但尚無證據證明 6% 對所有套用角色都合理，也未證明 1.44 是所有相關角色的共同功能門檻。回能的實際價值可能取決於角色技能能量消耗、產能、循環時間、隊伍供能、操作軸及套裝效果；固定線性比例可能高估或低估個別角色的收益。

**分類：** 已確認的固定權重／條件式 wrapper；實際遊戲收益尚待逐角色驗證。後續應列出所有會進入此 wrapper 的角色與套裝組合，核對其 ER 輸入來源、1.44 門檻、6% 權重及角色循環；在完成前不得直接刪除或改動此係數。

### F-108｜非 100% 養成階段目前以總分縮放處理，並非獨立目標面板

**證據：** canonical HTML 的評分基準選項為「開荒期（主詞條及格）」、「小畢業（70%標準）」及「54 詞極限」。`getStageFactor()` 將 starter 設為 0.68、mid 設為 0.84、extreme 設為 1.0。核心角色公式仍先以各 variant 的 `maxVal`／`cfg.*` 100% 極限面板計算 `modelPct`；`updateScore()` 再以 `displayPct = modelPct / sf`（starter 或 mid）換算階段顯示分數，並將顯示上限夾在 105%。例如同一份模型原始值 68%，在 starter 會顯示 100%；原始值 84%，在 mid 會顯示 100%。

輸入欄位旁仍顯示各自 100% 極限的 `maxVal`，單項進度條也仍用 `cur / maxVal` 計算；沒有因 starter／mid 而替換每個屬性的目標值。Box 同時保存顯示用 `pct` 與原始 `modelPct`，但主要顯示分數依階段而異。

**影響：** 現行「非 100%」不是逐屬性定義的非極限目標面板，也不是由主詞條合法性與實際副詞條預算推導出的階段目標。它是對同一個極限模型總分做 68%／84% 的整體縮放。這可作為粗略階段標籤，但不能解讀成每項屬性達成某個經過驗證的開荒／小畢業目標，也不能保證同一顯示分數代表相同的養成成本或實戰收益。

**分類：** 階段目標語意與計分實作不一致；需另建每角色／variant 的階段目標面板與可驗證的詞條預算模型。未經核實前不得直接把 68%／84% 改成其他常數。

### F-109｜多個傷害模型固定使用敵方防禦常數，沒有敵人條件輸入

**證據：** 候選 HTML 的一般攻擊模型以 `953 * (cfg.isPen5 ? 0.76 : 1.0)` 作為穿透前防禦基底，再扣除玩家固定穿透值；防禦乘區使用 `794 / (defEff + 794)`。異常模型亦使用 `794 / (max(1, 953 - pen) + 794)`。其他自訂模型也出現相同或近似的 953／794 常數組合。程式沒有提供敵人等級、敵方防禦、敵方抗性或減防／無視防禦隊伍條件的通用輸入結構。

**影響：** 分數是在固定防禦假設下計算，不是對所有敵人、等級或戰鬥條件都通用的絕對傷害預測。不同敵方防禦、減防／穿透來源及其計算順序，可能改變固定穿透值與穿透率的邊際收益，也可能改變角色或裝備之間的比較結果。

**分類：** 已確認的固定敵方條件假設；953、794 的遊戲機制對應、適用敵人等級與公式順序尚未獨立核實。應先查明兩個常數的來源、版本與目標敵人，再建立可追溯的敵方條件模型；不得直接把常數視為錯誤或自行換值。

## 3. 公式家族的限制與風險

### 一般攻擊模型
- 使用攻擊、暴率、暴傷、可選回能轉攻擊、固定穿透值及防禦乘區。
- 暴率封頂 100%；暴傷不設公式內上限。
- 沒有通用元素傷害／屬性傷害輸入，也沒有通用隊伍 Buff／敵方抗性資料結構。
- `isPen5` 以固定設定代表穿透率主詞條。

### 異常模型
- 使用攻擊、異常精通、可選異常掌控及固定穿透值。
- 異常精通最低按 100 計；掌控比值限制在 0.65–1.0。
- 目前是簡化品質模型，不能視為完整異常積蓄、異常傷害、紊亂及隊伍輪轉模擬。

### 命破模型
- 使用 `0.3 * atk + 0.1 * hp + 900`，再乘暴擊相關項。
- 生命／攻擊固定係數及 +900 條件尚未證明適用所有角色、隊伍與版本。
- 公式未直接呈現敵方防禦、抗性或隊伍增益來源。

### 支援／防護／擊破模型
- 多數角色使用手寫固定權重加總；不同角色的權重不等於統一傷害公式的邊際收益。
- 若角色帶指定回能套裝且沒有 ER 欄位，通用 wrapper 會加上 `0.94 + 0.06 * clamp(er / 1.44)` 的回能係數；這是固定模型假設，需逐角色核實適用性。
- 需把「隊伍功能門檻」、「角色自身傷害」、「生存能力」分開，不能把它們都解讀成同一種輸出收益。

## 4. 挽晝火傷議題的目前定位

- 挽晝欄位沒有火傷輸入；專屬 score 也沒有明示火傷乘區。
- 這足以確認現行模型不能直接比較火傷兩件套與防禦兩件套。
- 不能因此直接宣稱火傷 +10% 必然優於防禦 +16%；需分開確認 Sharp DMG、Fire DMG、Fire Sharp DMG、Laceration、Maim、Emberburst 及隊友傷害歸屬。
- 既有敏感度文件曾修正 DEF +16% 的基底，撤回舊的 +70.56 DEF 與 3.30–4.52 倍結果；目前條件式初步估算約 1.78–2.24 倍仍不是遊戲內實測，也不是正式權重。
- 下一步應先建立可歸屬輸出模型與隊伍條件，再決定是否能把火傷加入挽晝評分。

## 5. 靜態測試覆蓋邊界

既有 v71 static QA 33/33、inline JS 語法、角色／公式 inventory 及 Python unit tests 通過，證明既定靜態檢查項目通過；不證明：
- 每個 variant 的所有 fields 都被 score 讀取；
- 每個 score 讀取的欄位都有 UI 輸入；
- 4／5／6 號位主詞條合法且收益正確；
- 穿透、貫穿力、減防、無視防禦已正確拆分；
- 固定隊伍 Buff 假設對每名角色都成立；
- 傷害乘區與遊戲內結果一致。

## 6. 後續執行順序（不改產品公式）

1. 產生 60 角色 × 62 variants 的機器可讀矩陣：fields、score 讀取 key、未讀取欄位、未提供欄位、常數及條件。
2. 建立正式屬性字典：單位、主／副詞條資格、取得來源、角色技能／隊伍增益、敵方防禦效果。
3. 逐角色建立 4／5／6 號位合法主詞條矩陣及詞條預算，標註互斥與版本來源。
4. 逐一檢查公式門檻、封頂、零值、門檻前後斜率及基準面板。
5. 針對命破 +900、攻擊模型 isPen5、麗娜 pen_p、挽晝 cd／火傷等高優先項建立獨立測試向量。
6. 完成獨立來源核實與數值實驗後，才提出公式／UI／資料 schema 修改方案；修改前先備份並保留回退路徑。
7. 任何 Google Sites 線上實機測試依 D-026 先交接 1-2（Gemini Hydrogen）並通知專案負責人。

## 7. 本次狀態

- [x] 重新核對 PR #8 最新 HEAD 與唯一 canonical HTML Blob SHA。
- [x] 重新讀取通用模型工廠、挽晝／克拉蕾專屬公式、盧西婭支援公式及主詞條 UI／懶人模式。
- [x] 以 40 個 score(v) 核心計算區作初步欄位差集掃描，確認挽晝／克拉蕾 cd 未進入核心分數計算；異常工廠需按動態 fields 規則另行處理。
- [x] 登錄主詞條映射、穿透概念、鋒御 cd、命破 +900、isPen5 等差異。
- [x] 核對非 100% 階段：starter／mid 目前只是總分除以 0.68／0.84，並未替換逐屬性目標面板。
- [x] 建立獨立稽核分支與本紀錄。
- [ ] 完成所有 62 variants 的機器可讀欄位讀取差集。
- [ ] 完成主詞條／副詞條合法性及屬性來源矩陣。
- [ ] 完成遊戲內機制核實與獨立傷害實驗。
- [ ] 尚未修改產品 HTML、角色正式分數或玩家存檔 schema。

**結論：目前已找到多個跨角色資料模型與公式假設缺口；這些是待驗證問題，不應直接以人工權重補洞。**

## 2026-12-16 追加核實（穿透率與防禦乘區）

- F-109 修訂：953／794 已找到合理來源對應，分別約為特定 Lv70 Boss DEF 952.8（程式取 953）及 Lv60 攻擊者 Level Factor 794。這是固定目標基準，不是所有敵人的通用常數；候選程式仍缺少敵方 DEF、減防、PEN Ratio、隊伍 Buff 的可調條件。
- 新增 F-110：PEN Ratio 沒有跨角色一致建模。62 個變體中只有麗娜有 `pen_p` 輸入；月城柳推薦 5 號 PEN Ratio，但 `makeAnomalyAgent()` 無 `pen_p`；葉瞬光固定 24%、挽晝固定 20%、克拉蕾未建模 PEN Ratio，三者皆無可調欄位。
- 佩洛伊斯與希格莉德使用 `isPen5=true` 固定 24% PEN Ratio，但其推薦配置同時使用河豚 2 件套（+8% PEN Ratio），目前固定值未反映完整 32% 基準。
- 4／5／6 號主詞條合法池、PEN 與 PEN Ratio、異常精通與異常掌控、Impact／衝擊力應分開處理。詳見 `docs/testing/2026-12-16-v71-pen-ratio-model-audit.md`。
- 外部參考：Pity.gg 槽位主詞條池、Gachabase 河豚 2 件套、日文 ZZZ 傷害公式（Lv60 Level Factor 794、Lv70 Boss DEF 952.8）、Ether Core Labs 防禦乘區。

## 2026-12-16 追加核實（命破 Sheer Force 基準）

- 重新核對現行角色資料後，不能把 `0.1 × HP` 判為只適用儀玄：Prydwen 現行角色資料明確列出儀玄、伊德海莉、般岳、真斗、星徽·比利均以最大生命每 1 點轉換 0.1 Sheer Force，並共同使用 30% ATK 轉換。候選 `makeRuptureAgent()` 的 `0.3 × ATK + 0.1 × HP` 因此符合目前這五位角色的轉換規則。
- `+900` 是盧西婭的全隊 Sheer Force Buff（需達 24,000 初始 HP、Buff 生效），不是命破角色的基礎 Sheer Force。候選 `makeRuptureAgent()` 的 benchmarkText 與 reason 明確寫「配 0+1 盧西婭」，所以目前將其分類為固定隊伍基準假設，而非已證實的公式錯誤。
- 但此模型沒有隊友選擇／Buff 啟用條件；若玩家使用潘引壺而非盧西婭，固定 +900 不能代表潘引壺的 Buff。Prydwen 現行資料列潘引壺 M0–M5 上限 540，M6 上限 720，並依其攻擊力與核心等級決定實際值。後續需決定產品是否只提供固定 0+1 盧西婭基準，或增加隊伍 Buff 模式。
- 參考來源：Prydwen 儀玄、伊德海莉、般岳、真斗、星徽·比利角色頁；Prydwen 盧西婭與潘引壺角色頁。

## 2026-12-16 追加核實（F-103 重新分類）

- 挽晝與克拉蕾的 `cd` 欄位雖不直接進入核心分數，但 UI 標籤明確說明 0.35 暴傷轉暴率已計入 `cr` 面板暴率；因此這不再列為已確認的計分 Bug。
- 待核對的是輸入契約：`cr` 是否要求輸入轉換後暴率。若玩家輸入未轉換暴率，才會造成低估。需改善標籤／提示或改由程式自行轉換。
- 原 F-103 改列「輸入契約待驗證／UI 容易誤解」，不再以 `cd` 欄位未直接讀取作為公式錯誤。

## 2026-12-17 追加核實（全欄位門檻測試與 ER 模型）

- 對 62 variants 的 245 個輸入欄位逐一執行 0%、50%、90%、99%、100%、101%、110%、125%、150%、200% maxVal 測試，另測負值輸入；共 2,695 次分數評估。
- 0%–100% 區間未發現欄位增加卻使分數下降；在超過基準後唯一觀察到明確下降的是蕾米埃爾 `atk`，於 maxVal=3,997 後觸發公式內 `overPenalty`，超過 4,000 後分數下降並封頂。此為程式明示機制，尚需遊戲來源核實，不直接定性為意外 Bug。
- 兩個 `cd` 無分數影響的欄位仍為挽晝／克拉蕾，因 0.35 暴傷轉暴率輸入契約而重新分類；其餘 243 欄位在目前模型中可觀察到分數敏感度。此測試不能證明各欄位的權重或機制正確。
- 另發現 F-112：希希芙（Cissia）與奧菲絲（Orphie）共用 `makeAttackAgent()` 的 ER→+700 ATK 換算。外部機制資料顯示希希芙 ER 實際增加電傷 DEF ignore（最高 25%，約 3.68 ER），不是 +700 ATK；候選公式沒有把此 DEF ignore 加入防禦乘區。這是已確認的模型錯置。
- 新增 F-113：奧菲絲 ER→ATK 的程式封頂點為 3.68，但外部資料列約 3.744；UI maxVal 為 3.74。屬門檻／顯示精度待核實，且全隊 +700 ATK Buff 的團隊收益與覆蓋率尚未建模。
- 完整證據、分數測試向量與來源見 `docs/testing/2026-12-17-v71-energy-regen-model-audit.md`。
- 4／5／6 號主詞條引用與輸入欄位矩陣見 `docs/testing/2026-12-17-v71-slot-mainstat-matrix.md`；矩陣覆蓋 62 個變體，辨識文字中有提及槽位的數量，但不是官方配裝正確性驗證。

## 2026-12-17 追加核實（ER 模型第二輪）

- F-112 補充：候選希希芙設定的 Core F 基礎回能為 1.56，但共用 ER→ATK 公式在 ER=1.56 時給予 0 ATK Bonus，且有效敵方 DEF 完全未使用 ER。Pity.gg Core F 技能資料列基礎電傷 DEF ignore 6%、每 0.12 ER 增加 1%、最高 25%；滿額目標 3.68。除了錯把 ER 當攻擊力，模型也漏掉基礎 DEF ignore。實際中間門檻的階梯／連續精度及各傷害類型適用範圍仍待核實。
- 新增 F-114：奧菲絲 Zeroed In 應有全隊基礎 +280 ATK，初始 ER 達 1.6 後每 0.1 增加 +20，總上限 +700。候選曲線卻在 ER=1.56 給 0、ER=3.68 才給 +700，漏掉基礎 +280；Prydwen 約 3.744 的滿額建議與文字公式推導的 3.7 仍需核實。此為程式差異已確認，最終計分口徑待核實。
- F-114 亦需區分單角與全隊價值；不能把全隊增益無條件灌入單角分數，亦不能把候選公式既有 +1000 常數假定為 Zeroed In +280。
- 完整技能資料、逐點測試向量與限制見 `docs/testing/2026-12-17-v71-energy-regen-model-audit.md`。


## 2026-12-17 追加核實（F-110、F-115、F-116 與穿透模型）

- F-110 深入核實：候選 ATTACK_CONFIGS 中只有佩洛伊斯與希格莉德設 isPen5=true，兩者均使用河豚電音 2 件套並以 5 號位穿透率為推薦條件。一般攻擊模型以 953 × 0.76 − pen 計算，只包含 24% PEN Ratio；河豚 2 件另有 +8%，兩者合計應為 32%。在候選固定常數 953／794、Flat PEN 27 下，DEF Multiplier 由約 0.53243 變為 0.56111（約 +5.39% 相對變化）；此為模型常數下的乘區差，不是實戰總傷害增幅。
- F-116 麗娜：72% 自身 PEN Ratio 配裝總量可由 Core 節點 14.4%、5 號位 24%、Weeping Cradle 24%、河豚 2 件 8%、Potential 1.6% 組成。現有 pen_p/72 線性權重可作支援指標代理，但沒有明示換算後全隊 30% PEN Ratio 與 Bangboo 部署期間；若分數要代表隊伍傷害，仍需 Buff uptime 與隊伍輸出模型。此項列待驗證，不直接判定為數學錯誤。
- PEN Ratio、Flat PEN 與 DEF Reduction／DEF ignore 應分開建模；一般有效 DEF 可表示為 Enemy DEF × (1 − DEF Reduction) × (1 − PEN Ratio) − Flat PEN。
- 詳見 docs/testing/2026-12-17-v71-penetration-model-audit.md。

## 2026-12-17 追加核實（挽晝 Sharp／Fire DMG）

- F-106 範圍擴大並確認：挽晝目前輸入只有 DEF、CR、CD、Flat PEN，沒有 Fire DMG／Fire Sharp DMG 欄位；score 沒有 DMG%／SharpDMG% 等獨立乘區。專武 Dragonfire Mirage R1 同時提供 Fire DMG +20% 與 Fire Sharp DMG +10%，兩者不可合併。
- F-117：挽晝 Core F Eternal Day 有 20% DEF ignore；Monument of the Star 4 件套另對 Fire Sharp DMG 提供 20% DEF ignore。候選只出現一個 0.80，沒有分別表達兩個來源。兩個效果的實際堆疊方式及不同傷害段適用範圍仍待實測，不得擅自把整體公式改成 0.60 或 0.64。
- F-118：effDef = s.def × 1.15 沒有來源註解；既有敏感度腳本使用 DEF 3023 與 Lucia／Robin 類固定 DEF 假設，與產品公式不一致。需先查明 1.15 的來源。
- 現有 sunbringer_affinity_sensitivity.py CI 在 Python 3.14 與 3.15.3 均成功，但只驗證腳本自身的假設與數值，不是產品 HTML 回歸或遊戲內實測。腳本的 +10% Fire DMG 8.333% 只在既有 Fire DMG Bonus +20% 且未計入 5 號 Fire DMG 主詞條等條件下成立。
- 完整差異與回歸向量見 docs/testing/2026-12-17-v71-sunbringer-sharp-fire-audit.md。

## 2026-12-17 追加核實（命破 Sheer Force 更正）

- 更正早期 F-104 文件術語：Lucia 的 +900 是 Darkbreaker 全隊 Sheer Force，不是 PEN Ratio／Flat PEN，也不是降低敵方 DEF 的穿透。Rupture Sheer DMG 不套用一般敵方 DEF 乘區。
- 候選 makeRuptureAgent() 的 0.3 × ATK + 0.1 × HP + 900 將 Lucia +900 固定寫入所有命破角色，且 reason 指定配 0+1 Lucia。這只能代表固定 Lucia +900 Sheer Force 的隊伍假設；其條件為 Lucia 初始 HP 約 24,000、Core F 並且 Darkbreaker 已啟動。
- Lucia 另有全隊 Max HP +5% Ether Veil；這個戰鬥 HP 增益會轉化為 Rupture Sheer Force。候選 HP 欄位是否輸入 Buff 前或 Buff 後數值不明。候選亦有 cd + 100 固定暴傷來源未註明。
- Pan Yinhu 是不同的 Sheer Force 支援：Core F M0–M5 上限 +540；M6 上限 +720，依其初始 ATK、Mindscape、Quick Assist／Chain Attack 入場條件與 25 秒 Buff 計算。候選目前沒有替代隊伍模式。
- F-104 更正與 F-119 詳見 docs/testing/2026-12-17-v71-rupture-sheer-force-support-audit.md。

## 2026-12-17 追加核實（F-109 與 F-115）

- F-109：953／794 已找到合理對應：Lv.60 攻擊者 Level Factor 794；Lv.70 標準 Boss DEF 952.8（程式取 953）。常數本身不直接判錯，但產品應標示固定比較基準；特殊敵人可能有更高 DEF（例如 Lv.70 DEF 1590），目前不能切換敵人條件。詳見 docs/testing/2026-12-17-v71-defense-baseline-audit.md。
- F-115：PR #8 workflow run 49623279532 中 CPython 3.14 與 3.15.3 Preflight 均成功，但兩個 Hashed dependency lock jobs 均因 pip-tools 7.5.2 與升級後 pip 私有 API 不相容而失敗，錯誤為找不到 pip._internal.utils.compat.stdlib_pkgs。pip-tools 7.7.0 的 changelog 已列出 Python 3.15 支援及 pip 26.2.2 相容性；建議更新後重跑，尚未修改 PR #8 workflow。
- 完整來源、根因與建議見 docs/testing/2026-12-17-v71-er-model-correction-and-ci-blocker.md。

## 本輪新增文件與 Git 狀態

以下文件均新增於 audit/v71-formula-field-gaps-2026-12-16，只含稽核紀錄，未修改產品 HTML：
- docs/testing/2026-12-17-v71-er-model-correction-and-ci-blocker.md
- docs/testing/2026-12-17-v71-penetration-model-audit.md
- docs/testing/2026-12-17-v71-sunbringer-sharp-fire-audit.md
- docs/testing/2026-12-17-v71-rupture-sheer-force-support-audit.md
- docs/testing/2026-12-17-v71-defense-baseline-audit.md

本輪文件提交依序：
- 452f2d27b6eb5c62896e36aab9a6053923c1f871
- 409605bfaff8e978a3343b925ffe0c0d574494af
- 98a70eab281a605432c4c29356a695adb46379d3
- 7f898fd270cc29444fe6d1a8c1b0cae4d941ac8f
- 5b0610667a818a801e258725a4fe8c72c8066998

最新稽核分支 HEAD：5b0610667a818a801e258725a4fe8c72c8066998。最新文件提交沒有 workflow runs 或 combined status；不可宣稱 CI 通過。


## 2026-12-17 追加核實（F-120、F-121 異常公式）

- F-120：確認 makeAnomalyAgent() 將 AM 作為通用直接傷害倍率。法厄同角色使用 0.88 + 0.12 × clamp(AM/164,0.65,1)；菲歐妮使用 clamp(AM/255,0.65,1)。AM 一般影響異常積蓄效率，不是通用直接傷害倍率。
- 菲歐妮確有角色專屬 AM→異常暴擊率：基礎 30% CR、12.5% CD；初始 AM 超過 155 後，每點增加 0.7% CR，255 達 100%。候選未實作 Sear、異常暴擊、Core AP +43，卻將 AM/255 當成直接傷害乘數。
- 普羅米婭 AM>150 後每點轉為自身 +1.5 AP、全隊 Abloom DMG +0.35%；候選只給通用 12% AM 權重，沒有 AP 轉換及團隊增益。
- 愛芮的 Abloom 係數依屬性、原始異常來源 AM、重擊觸發與 Stun 條件而變；候選只給通用 12% AM 權重，無法模擬其專屬 Abloom。
- F-121：異常模型沒有元素 DMG Bonus、Attribute Anomaly／Abloom DMG Bonus、目標 RES／DMG Taken／Stun 等區段，也無法比較 5 號元素傷害主詞條與 ATK% 主詞條。固定同敵人時部分乘區可能相消，但角色專屬被動與配裝差異不會自動相消。
- 詳見 `docs/testing/2026-12-17-v71-anomaly-mastery-formula-audit.md`。
- 本輪只新增文件，未修改產品 HTML、main、v70 FIX8、Google Sites 或玩家資料。

## 本輪新增文件

- `docs/testing/2026-12-17-v71-anomaly-mastery-formula-audit.md`
- 新增文件 Commit：`f0dc173b0ca53f854091f909b14b7aca335e4715`


## 2026-12-17 追加核實（F-107、F-122～F-124 支援／防禦模型）

- 24 個 makeSupportDefenseAgent() 呼叫點的 fields 與 score(v) 靜態比對：24/24 欄位皆有被 score 讀取；15 名角色將 ER 放入 score。欄位接線存在不代表權重或遊戲收益已驗證。
- F-107 更正：ER wrapper 的 1.44/s 有數值依據。珂蕾妲 Lv.60 基礎 ER 1.2/s，搖擺爵士 2 件 +20%，因此 1.44/s。24 個呼叫點中只有珂蕾妲符合「無原始 ER 欄位 + 指定套裝」wrapper 條件。
- F-122：珂蕾妲原始 score 為 Impact 50%、ATK 20%、CR 15%、CD 15%；wrapper 再乘 0.94 + 0.06 × clamp(ER/1.44)。ER=0、0.72、1.44 時分別乘 0.94、0.97、1.00。ER 影響被動能量恢復與 EX Special／Daze 循環，並非固定 6% 直接傷害或失衡加成。6% 是未見技能依據的 heuristic 權重，需確認分數語義。
- 珂蕾妲 M2 另有 EX Special 命中回復 60 Energy、每 45 秒一次；候選無 M2 開關或循環模型。她的 3.2 Potential Awakening 另按 Armorer／非 Armorer 提供 Laceration DMG／CRIT DMG，與 ER wrapper 不同。
- F-123：多名支援角色把 ER 以不同權重計入分數（例如妮可 72%、露西 36%、耀嘉音 22%、麗娜 10%）；程式沒有共同戰鬥時間／技能成本／能量來源／Buff uptime 模型。這是模型可解釋性缺口，不能逕稱每個權重均錯。
- F-124：多名支援角色的分數以隊伍 Buff 門檻（ATK、HP、PEN Ratio、Sheer Force、DMG 等）作個人分數，但未輸入隊伍主 C、屬性、Buff 覆蓋時間與傷害佔比。分數語義需界定為養成門檻完成度或隊伍收益，避免混為一談。
- 詳見 `docs/testing/2026-12-17-v71-support-defense-energy-model-audit.md`。
- 本輪只新增稽核文件，未修改產品 HTML、main、v70 FIX8、Google Sites 或玩家資料。新增文件 Commit：`c92697f7672a0a9c4b7f84c2ca432c4c2933b68a`。


## 2026-12-17 追加核實（F-125～F-128：支援角色隊伍 Buff 條件）

- F-125 麗娜：72% PEN Ratio 封頂 30% 團隊 PEN Buff 的門檻有依據；但 Potential Awakening 另提供最高 +576 ATK／+468 DEF，且只在 Drusilla／Anastella 部署、Core Passive Buff 生效時提供。候選提示只列 30% PEN，未呈現額外 ATK／DEF 與部署 uptime。M1、Spotless 會影響維持時間。
- F-126 照：27,000 初始 HP 對應最高 40% 全隊 DMG Bonus 的門檻有依據，但 Additional Ability 還要求隊伍有 Attack／Anomaly／Support 角色，且照需處於任意 Ether Veil。候選只看 HP 就宣告 40% Buff 達標，未表達隊伍資格及 Ether Veil uptime。Ether Veil 的 +5% Max HP（40s）及 +100 ATK（50s）也應與 40% DMG Bonus 分開。
- F-127 蒼角：2,500 ATK 是消耗 Vortex 時達 +1,000 ATK 上限的面板門檻，但該 ATK Buff 經 Fly the Flag 觸發的 Quick Assist／Chain Attack 傳給切入角色，不是全隊每名角色同時獲得。冰傷 Additional Ability 另有隊伍同屬性／同陣營及 Vortex／展旗條件。
- F-128 橘福福：3,400 ATK 的 Core Tiger's Roar 與 50% CR 的 King of the Summit 4pc 是兩個不同 Buff 事件。Core 需累積 Might、Hu Wei 命中且橘福福不在前台的 Aftershock Chain Attack 才啟動，持續 30s；山大王 4pc 需 Stun 角色使用 EX Special／Chain Attack，50% CR 才額外 +15% 團隊暴傷，持續 15s。同名套裝被動不疊加。候選目前只顯示門檻，未表達觸發與 uptime。
- 來源及逐項說明見 `docs/testing/2026-12-17-v71-team-buff-condition-audit.md`。
- 本輪只新增稽核文件，產品 HTML、main、v70 FIX8、Google Sites、玩家資料均未修改。新增文件 Commit：`4a57fc6c7f3269a3089b8e3b190a108ad660395a`。


## 2026-12-17 P0 進度估算更新

- P0 全面稽核估算：**62%**（前次 60%，增加 2 個百分點）。
- 估算依據：本輪完成 4 個支援角色隊伍 Buff 的觸發／受益對象／持續時間／隊伍資格核對，新增 F-125～F-128 並完成主報告與專項文件回讀；前述公式家族與異常模型成果持續計入。
- 這是「已完成稽核範圍／待查範圍」的工作量估算，不是 Bug 修復率、公式正確率、CI 通過率或實機驗收率。尚未完成其餘支援角色與所有角色家族、完整測試向量及遊戲內實測。
- 本輪候選 HTML SHA 仍為 `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`；main HTML SHA 仍為 `1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。產品未修改。


## 2026-12-17 追加核實（F-129～F-134：支援角色技能等級與 Mindscape 假設）

- F-129 潘引壺：候選將 3,000 ATK +720 Sheer Force 當作「A級 0金」門檻，但 +720 需要 M6；M0–M5 最高 540。Buff 只給 EX Special 觸發 Quick Assist 後，透過 Quick Assist／Chain Attack 進場的下一位角色，持續 25 秒。沒有 M6 輸入會讓低 Mindscape 使用者誤認 +720 已達標。
- F-130 賽斯：候選把 2,850 ATK 當護盾上限門檻。Prydwen 評論的滿級 Core 為 80% 初始 ATK、護盾上限 3,000，因此需 3,750 初始 ATK 才封頂；2,850×0.8=2,280，未滿盾。+100 AP 只給實際持盾的賽斯與隊伍排序中前一位指定隊友，不是全隊。另有同屬性／同陣營資格及 20 秒敵方異常積蓄抗性 Debuff。
- F-131 妮可：滿級 40% DEF Shred 僅 3.5 秒；Additional Ability 需隊友同屬性／同陣營，另給該敵人 25% Ether DMG、同樣 3.5 秒。M2 每 15 秒一次回 5 Energy。候選把 2.88 ER 當成門檻，卻沒有減防 uptime／敵人命中／隊伍資格模型。
- F-132 露西：+600 ATK 需對應技能等級倍率；EX Special 後守衛豬爆炸才施加 Cheer On!，Line Drive 10 秒、Fly Ball 15 秒。M2 允許 Chain／Ultimate 施加，M6 可延長至最多 30 秒。候選沒有技能等級／M2／M6欄位，2,500 ATK 門檻的技能倍率前提不透明。
- F-133 盧西婭：24,000 初始 HP 對應 +900 Sheer Force 上限，但 Darkbreaker 由 Harmony 觸發、持續 20 秒刷新；技能等級、Harmony uptime 與 ER 輪轉沒有獨立欄位。
- F-134 浮波柚葉：3,000 ATK 與 200 AM 的目標可對應 Core／Additional Ability 門檻；但 Buff 由 EX／Ultimate 命中觸發、持續 40 秒，Additional Ability 還要求異常隊友或同陣營及 Sweet Scare 條件。Prydwen 頁記載 +600 ATK，而 Gachabase 3.4.3 beta 記載 +1,200 ATK，版本差異未釐清，候選未鎖定資料版本。
- 詳見 `docs/testing/2026-12-17-v71-support-buff-skill-mindscape-audit.md`。
- 本輪只新增稽核文件；產品 HTML、main、v70 FIX8、Google Sites 與玩家資料均未修改。專項文件 Commit：`5a310d0d3fb0e2d1160f044c80e562413650099e`。


## 2026-12-17 追加核實（F-135～F-136：耀嘉音／知更鳥）

- F-135 耀嘉音：3,429 ATK × Core Passive Lv.7 的 35% ≈ 1,200，門檻有依據，但隱含 Core Skill Lv.7。Buff 在 Idyllic Cadenza 中，透過 Quick Assist／Chain／Defensive Assist／Evasive Assist 進場且耀嘉音消耗 Energy 釋放 Tremolo 時，給耀嘉音與該名進場角色；20 秒、重複觸發最多延長至 30 秒。Additional Ability 要求隊伍有 Attack／Anomaly／Rupture。候選沒有技能等級、隊伍資格、進場事件或受益對象欄位。
- F-136 知更鳥：26,000 初始 HP 對應 Guardian Aria +800 DEF 上限，並非直接傷害 Buff。全隊 DEF 增益只在 Backstage Concerto 狀態中，該狀態 80 秒，離開後 DEF Buff 延續 15 秒。候選未表達狀態、觸發及延續時間，應避免把 HP 門檻直接描述成全隊傷害滿拐。
- 詳見 `docs/testing/2026-12-17-v71-astra-robin-buff-condition-audit.md`。
- 本輪新增文件 Commit：`965fdc2cab165979430fb8fff31d0f1b4167a1ce`。產品 HTML、main、v70 FIX8、Google Sites、玩家資料均未修改。


## 2026-12-17 P0 進度估算更新

- P0 全面稽核估算：**65%**（前次 62%，增加 3 個百分點）。
- 估算依據：本輪完成六名支援角色（潘引壺、賽斯、妮可、露西、盧西婭、浮波柚葉）及耀嘉音、知更鳥的技能等級／Mindscape／Buff 受益對象／持續時間核查，新增 F-129～F-136，並完成主報告追加；候選 24 個支援／防禦角色的靜態定義清單亦已重新盤點。
- 這是已完成稽核工作範圍的估算，不是 Bug 修復率、公式正確率、CI 通過率或實機驗收率。尚未完成其餘角色與所有配裝／技能條件的逐一核查，也未進行遊戲內實測。
- 本輪候選 HTML SHA 仍為 `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`；main HTML SHA 仍為 `1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。產品未修改。


## 2026-12-17 追加核實（F-137～F-142：擊破／防護角色轉換與隊伍 Buff）

- F-137 諾姆：候選暴率滿額目標88%，但Core Lv.7的初始暴率超過50%後，每額外1%增加1.7%暴傷與0.8%特定技能Daze，兩者各需額外50%，即100%初始暴率才封頂。另缺Sheer Force→ATK（每點1.25、上限+1,200）、Tech Divide最多10層（每層+3% Stun DMG Multiplier）、En-Nah Barrage期間全隊+20% DMG與+870 ATK。
- F-138 琉音：候選100%暴率吃滿Impact轉換隱含高Core Skill等級；Core Lv.1每超過50%初始暴率增加1.4 Impact，100%只增加70，尚非+100上限。Additional Ability需Attack／Rupture／同陣營，EX／Ultimate啟動全隊+40% DMG 15秒，並可延長；候選未呈現隊伍Buff及Positive Reviews循環。
- F-139 凱撒：170 Impact可作配裝建議，但技能資料未支持「170即滿盾」；最高級護盾公式為1,400% Base Impact +1,400。護盾值全隊共享，但+1,000 ATK與抗打斷只給當前盾持有者。Additional Ability另需隊伍資格，觸發後對7m內敵人+25% DMG Taken 30秒。
- F-140 波可娜：Hunter's Gait由EX／Assist Follow-Up／Chain／Ultimate觸發，Daze +15%（Core Lv.1）／最高+30%、6秒；切出後狀態保留。Binding Trap需隊伍Attack／Rupture／同陣營，命中指定技能後使目標承受+30% Aftershock DMG、15秒；M6才擴展至所有傷害類型。候選未呈現技能等級、M6與觸發條件。
- F-141 南宮羽：候選只評AM／AP／ATK／PEN，漏掉Core命中後全隊DMG、異常積蓄率與Daze增益（Lv.1分別+13%／+17%／+11%，30秒），以及失衡期間Vibrato／Abloom觸發；Additional Ability需Anomaly／同陣營。M1另有RES -18% 40秒，不應默認0+1。
- F-142 洛克茜：候選3.12 ER與+960 ATK／+76.8 Impact隱含高Core Skill等級；Core Lv.1只到+480 ATK／+40 Impact。76%局外CR再加專武戰鬥+24%才可能達100%，有武器前提。Cleanse／Contamination觸發後的隊伍暴傷或Laceration增益、屬性／Armor分類與50秒持續均未建模。
- 詳見 `docs/testing/2026-12-17-v71-stun-defense-conversion-team-buff-audit.md`。
- 專項文件 Commit：`5d76fb67e653ba42e16b9025723b5c8caf14b00c`。本輪只新增稽核文件，產品 HTML、main、v70 FIX8、Google Sites與玩家資料均未修改。

## 2026-12-17 P0 進度估算更新

- P0 全面稽核估算：**68%**（前次65%，增加3個百分點）。
- 估算依據：完成六名擊破／防護角色的程式欄位與技能條件比對，新增F-137～F-142；包含角色面板門檻、技能等級、觸發、受益對象、持續時間與Mindscape差異。
- 這是稽核工作範圍估算，不是Bug修復率、公式正確率、CI通過率或實機驗收率。剩餘角色家族、完整配裝組合、數值測試向量與遊戲內實測尚未完成。
- 本輪候選HTML SHA仍為 `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`；main HTML SHA仍為 `1923bfe9ea6e1d892a9ec2630f064ed207fd97db`。產品未修改。
