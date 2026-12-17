# v71 能量自動回復（ER）模型逐角色核對（2026-12-17）

## 範圍與保護

- 候選程式：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 只新增稽核文件；未修改產品 HTML、公式、玩家資料、v70 FIX8、main 或 Google Sites。

## 一、程式現況

`ATTACK_CONFIGS` 中只有兩個角色設置 `erReq: 3.74`：
- 奧菲絲&「鬼火」（`orphie`）
- 希希芙（`cissia`）

兩者共用 `makeAttackAgent()`。此工廠把 ER 換算為攻擊力：
`erBonus = min(700, max(0, ((ER - 1.56) / (3.68 - 1.56)) × 700))`
然後 `atkIn = max(0, ATK) + 1000 + erBonus`。
這代表兩人 ER 都被當成「增加最多 +700 攻擊力」，而不是各自角色技能效果。

程式實測（其他欄位維持 maxVal）：

| 角色 | ER | 候選分數 |
|---|---:|---:|
| 希希芙 | 1.56 | 85.33% |
| 希希芙 | 3.68 | 100.00% |
| 希希芙 | 3.74 | 100.00% |
| 奧菲絲&鬼火 | 1.56 | 83.84% |
| 奧菲絲&鬼火 | 3.68 | 100.00% |
| 奧菲絲&鬼火 | 3.74 | 100.00% |

兩名角色的 ER 分數曲線完全共用同一個 +700 ATK 轉換及 3.68 門檻。

## 二、外部機制交叉核實

### 希希芙（Cissia）

Pity.gg 的角色建議明確列出：
- ER 超過 1.4 後，每額外 0.12 ER 增加 1% 敵方 DEF 無視，最高 25%。
- 達到 25% DEF 無視的 ER 目標是 3.68。
- 主詞條建議：4 號暴率／暴傷，5 號電傷／攻擊，6 號回能。
- 副詞條順序包含 ER、暴率、暴傷、攻擊、穿透。

來源：
- Pity.gg Cissia Build：https://pity.gg/zenless-zone-zero/characters/cissia/guide
- Prydwen Cissia：https://www.prydwen.gg/zenless/characters/cissia

**差異：** 希希芙的 ER 應影響敵方 DEF 無視，不是直接增加 +700 ATK。候選程式沒有把 ER 對應到 DEF ignore／PEN Ratio；其固定 DEF 計算仍是 `953 × (isPen5 ? 0.76 : 1) - pen`，也沒有 6% 基礎值至 25% 的 ER 轉換。這是已確認的公式模型錯置，不只是 ER 門檻差 0.06。

### 奧菲絲&「鬼火」（Orphie & Magus）

Prydwen 角色頁指出：
- Zeroed In 使全隊 ATK 增加 280。
- 初始 ER 達 1.6 以上後，每增加 0.1 ER 再增加 20 ATK，最高 +700。
- 頁面列出的滿額 ER 約為 3.744。

來源：
- Prydwen Orphie & Magus：https://www.prydwen.gg/zenless/characters/orphie-and-magus
- Icy Veins Orphie & Magus：https://www.icy-veins.com/zenless-zone-zero/orphie-and-magus-profile-skills-mindscapes

**差異：** 把 ER 轉成攻擊力的方向與角色機制相符，但候選工廠使用 1.56 起點、3.68 終點，並把 3.68 當作 +700 的封頂點；外部角色資料列初始 ER 1.6、滿額約 3.744。需要以正式遊戲面板與核心技能等級確認小數精度與實際轉換式。此角色的 +700 是全隊增益，不只是自身攻擊；目前單角計分只將其併入個人 ATK，沒有表達隊伍收益與 Buff 覆蓋率。

## 三、問題分類

### F-112｜共用 ER→ATK 工廠把希希芙的 DEF ignore 機制錯算為 ATK

- **狀態：已確認模型錯置。**
- 希希芙的 ER 欄位使候選分數從 85.33% 上升至 100%，但上升完全來自虛構的 +700 ATK；真正的遊戲收益是逐步增加電屬性傷害的敵方 DEF ignore，最高 25%。
- 這會改變 5 號主詞條（電傷／攻擊）與 ER 副詞條的相對收益，也會錯估敵方 DEF、穿透與減防互動。
- 修正方向：希希芙需有獨立 DEF ignore／ER 曲線與電傷歸屬模型；不能繼續共用 Orphie 的 +700 ATK 轉換。

### F-113｜奧菲絲 ER→ATK 封頂值與外部機制精度不一致

- **狀態：待精確數值核實。**
- 程式在 ER=3.68 已吃滿 +700；外部資料列約 3.744。程式設定欄位 maxVal 3.74，benchmark 亦顯示 3.74，但內部公式在 3.68 已封頂。
- 這使輸入欄位顯示的目標與實際分數封頂位置不一致；且目前模型只呈現個人攻擊力，未計入此 Buff 對全隊的價值。
- 修正前需核對角色技能等級、初始 ER 的計算定義、3.744 的來源與實際面板四捨五入規則。

## 四、不得直接修改的原因

- 希希芙需要把 DEF ignore 放進有效敵方防禦乘區，並與 PEN Ratio、固定 PEN、隊伍減防分開；不能只把 ER 權重改成任意分數。
- 奧菲絲的全隊 +700 ATK 需要決定單角色分數是否納入隊友增益，以及是否以固定 100% Buff uptime 作為基準。
- 這兩個角色雖然都使用 ER 欄位，遊戲機制不同，應拆成角色專屬計算模型。
- 本輪不修改候選程式；先將此差異列入 P0 修正清單。

**結論：F-112 是目前找到的高優先、可由程式與外部機制交叉確認的實質模型錯置。**


## 五、第二輪精度核對（2026-12-17）

### F-112 補充：希希芙的基準 DEF ignore 也被漏掉

本輪再次核對候選 HTML 的實際角色設定：

- `cissia.erReq = 3.74`，欄位說明為「能量自動回復（功能門檻 3.68）」。
- 角色 reason 寫明「核心技 F 基礎回能 1.56」及「3.74 吃滿電傷無視防禦」。
- 但共用公式在 ER=1.56 時 `erBonus=0`，且 `defEff` 完全沒有使用 ER 或 DEF ignore。
- Pity.gg 的角色技能資料列出 Core F 基礎電傷 DEF ignore 6%、每 0.12 ER 增加 1%、最高 25%；Build Guide 列出滿額 ER 3.68。
- 因此除「把 ER 錯轉成 ATK」外，程式也漏掉了 Core F 基礎 6% 電傷 DEF ignore。候選模型在 1.56 的 ER 基準點並非「已計入基礎效果」。

來源：
- Pity.gg 技能與 Core F 數值：https://pity.gg/zenless-zone-zero/characters/cissia
- Pity.gg Build Guide：https://pity.gg/zenless-zone-zero/characters/cissia/guide
- Gachabase 2.7.1 Core F 技能資料：https://zzz.gachabase.net/agents/1521/1521/beta/2.7.1/13902116?lang=en

待回歸測試向量（以 Core F、初始 ER、技能效果有效期間為前提）：
- ER 1.40：基礎 6%。
- ER 1.52：跨過第一個 +0.12 門檻，應核對是否為 7%。
- ER 1.56：候選角色設定的 Core F 基礎回能；應核對對應 DEF ignore，不可當作 0%。
- ER 3.68：滿額 25%。
- ER 高於 3.68：維持 25%，不可再增加。
- 非電屬性傷害不得套用希希芙的電傷 DEF ignore；需另核對被動是否對特定標記敵人的物理傷害有獨立適用條件。

注意：技能文字是「每 0.12」，以上中間門檻用於確認遊戲實際採階梯或連續計算；在沒有實測前，不將 floor／rounding 寫死為已驗證公式。希希芙的整體傷害構成（個人電傷、Corrode Bone、隊伍電傷及標記條件）也尚未建模，因此不能只把 25% 直接乘到所有傷害。

### F-114｜奧菲絲 ER→ATK 模型漏掉 Zeroed In 基礎 +280 ATK

- **狀態：程式差異已確認；最終計分口徑待核實。**
- 候選程式實際共用公式：ER=1.56 時增加 0 ATK，ER=3.68 時增加 +700 ATK。
- 角色技能資料指出 Zeroed In 基礎使全隊 ATK +280；初始 ER 達 1.6 後，超出部分每 0.1 增加 +20 ATK，總增益上限 +700。
- 因此現有曲線不僅把 +700 的終點設為 3.68，亦未呈現 ER 達 1.6 時應有的基礎 +280；這是另一個與 F-113 封頂精度不同的缺口。
- Prydwen 目前頁面同時描述「+280 基礎、最高 +700」及約 3.744 的滿額目標。舊版 Gachabase 技能資料也描述 +280 基礎、每 0.1 +20、總上限 +700。
- 候選模型的 `+1000` 是原有共通常數，不能逕自視為 Zeroed In 的 +280；需保留原公式項目並獨立列出隊伍增益，確認是否重複計算。
- 此增益作用於全隊，單角色評分若只計自身，必須明示只採自身受益；若評估隊伍價值，需另建隊友增益與覆蓋率，不可直接把隊伍增益全部灌入單角分數。

來源：
- Prydwen Orphie & Magus：https://www.prydwen.gg/zenless/characters/orphie-and-magus
- Gachabase Orphie & Magus 技能資料：https://zzz.gachabase.net/agents/1301/orphie-magus/release/2.2.0/9787792

待回歸測試向量：
- ER 低於 1.6：確認 Zeroed In 基礎 +280 是否仍生效（技能文字為基礎 +280，ER 條件只控制額外增益）。
- ER 1.6：基礎 +280。
- ER 1.7：基礎 +280，額外 +20，合計 +300。
- ER 3.7：依「1.6 起每 0.1 +20、總上限 +700」的文字推導應達 +700；與 Prydwen 約 3.744 的推薦門檻存在精度差異，需核對遊戲顯示／內部取值。
- ER 3.744：核對是否已達 +700；超過滿額後不可繼續增長。

本節僅追加稽核證據與測試向量；未修改產品 HTML、角色公式、main、v70 FIX8 或 Google Sites。
