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
