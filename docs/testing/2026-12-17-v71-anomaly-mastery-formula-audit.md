# v71 異常公式與 Anomaly Mastery 機制核對（2026-12-17）

## 範圍與保護

- 候選 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 本輪只新增稽核文件；未修改產品 HTML、評分公式、main、v70 FIX8、Google Sites 或玩家資料。

## 一、候選異常公式原文

`makeAnomalyAgent(cfg)` 目前採用：

```js
const atkIn = Math.max(0, s.atk) + 1000;
const apIn = Math.max(100, s.ap);
const defMult = 794 / (Math.max(1, 953 - Math.max(0, s.pen)) + 794);
let amMult = 1;
if (hasAm) {
  const amRatio = Math.min(1, Math.max(0.65, (s.am || 0) / amTarget));
  amMult = cfg.amReq > 0 ? amRatio : (0.88 + 0.12 * amRatio);
}
return atkIn * apIn * defMult * amMult;
```

`hasAm` 在兩種情況成立：
- cfg.amReq > 0；
- 驅動盤包含「法厄同之歌」。

一般法厄同 AM 目標固定 164；菲歐妮 cfg.amReq=255。其他異常角色沒有 AM 輸入欄位。

## 二、機制基礎：AM 與 AP 不可視為同一乘區

Anomaly Mastery（AM）影響異常積蓄效率／Buildup Rate；Anomaly Proficiency（AP）才直接提高屬性異常傷害。Prydwen 的異常機制說明也將兩者分開：AM 影響積蓄速度，AP 是異常傷害的主要倍率之一。

一般屬性異常傷害公式還包含：
- Anomaly Base DMG（異常倍率 × 最終 ATK）
- AP Multiplier
- Anomaly Level Multiplier
- DMG Bonus Multiplier
- 目標 DEF、RES、DMG Taken 與 Stunned Multiplier

候選公式只取 ATK、AP、DEF 及額外 AM 權重；沒有明示角色等級／敵人／元素傷害與敵方狀態基準。固定相同敵人時部分乘區可能相消，但角色專屬被動、元素傷害與套裝效果不會因此自動相消。

來源：
- Prydwen Anomalies and Disorders：https://www.prydwen.gg/zenless/guides/anomalies-and-disorders
- ZZZ Damage（Attribute Anomaly DMG）：https://zenless-zone-zero.fandom.com/wiki/Damage
- Prydwen Attributes & Specialties：https://www.prydwen.gg/zenless/guides/agents-attributes

## 三、F-120：異常公式將 AM 當成通用直接傷害倍率

**狀態：確認模型錯置。**

候選程式把 AM 轉成直接傷害倍率：
- 一般法厄同角色：`0.88 + 0.12 × clamp(AM / 164, 0.65, 1)`。
- 菲歐妮：`clamp(AM / 255, 0.65, 1)`。

這不是通用遊戲傷害公式。AM 本身主要影響異常積蓄速度，不是每點直接提高相同比例的異常傷害。AM 是否能轉成傷害，必須依角色 Core Passive、Abloom／特殊異常機制個別建模。

### 數值重現

- 一般法厄同角色 AM=164 時 AM 權重為 1.000；AM=106.6（目標 65%）時為 0.958。候選公式因此把這段 AM 差異表達為約 4.2% 的直接傷害差。
- 菲歐妮 AM=255 時權重為 1.000；AM=164 時權重約 0.643。候選公式因此把 AM=164 與 255 的差距表達為約 35.7% 的直接傷害差。
- 這兩個權重都不是通用 AM→傷害機制。菲歐妮確有 AM 影響異常暴擊率的角色專屬被動，但應按被動的暴擊率曲線與暴傷計算，不應直接把 AM/255 當成傷害倍率。

## 四、角色專屬機制證明：通用 AM 權重無法涵蓋

### 1. 菲歐妮 Phoenix

Prydwen 3.4 角色資料：
- Core Passive 本身增加 43 AP。
- Sear 狀態下的 Attribute Anomaly DMG 有基礎 30% 暴擊率、12.5% 暴擊傷害。
- 初始 AM 超過 155 後，每點額外 AM 增加 0.7% 該效果暴擊率；AM=255 時達 100%。
- 這是特定 Sear 狀態下的異常傷害暴擊，不是所有異常角色通用的 AM 傷害倍率。

候選設定：
- `amReq:255`；
- `ap:518`；
- 異常公式仍然沒有 CR／CD 欄位，也沒有 Sear 狀態與異常暴擊計算；
- 反而把 AM 直接當成 0.65–1.0 的線性傷害倍率。

因此菲歐妮的 AM 門檻雖有技能依據，現行計分轉換卻不符合技能實際效果。

來源：
- Prydwen Phoenix：https://www.prydwen.gg/zenless/characters/phoenix
- Gachabase Phoenix 3.4 資料：https://zzz.gachabase.net/agents/1641/phoenix/creator?lang=en

### 2. 普羅米婭 Promeia

Prydwen 3.4 Core Passive：
- 初始 AM 超過 150 後，每多 1 AM，普羅米婭自身 AP +1.5。
- 同時全隊 Abloom DMG +0.35%／每點 AM。
- 因此 AM 對她不是一般固定 12% 傷害權重，而是有明確轉換率的 AP 增益及全隊 Abloom 增益。

候選設定：
- `ap:578`；
- `amReq:0`，但因配備法厄同之歌而建立 AM 欄位，目標 164；
- 公式沒有依 AM 超過 150 的部分增加 AP，也沒有全隊 Abloom 增益模型；
- 公式只套用一般 12% AM 權重。

例如初始 AM 164，Core Passive 會提供 21 AP 與 4.9% 全隊 Abloom DMG 增益；候選沒有把這兩個效果分別表達。

來源：
- Prydwen Promeia：https://www.prydwen.gg/zenless/characters/promeia
- Icy Veins Promeia：https://www.icy-veins.com/zenless-zone-zero/promeia-guide-best-builds

### 3. 愛芮 Aria

Prydwen 3.4 Core Passive：
- 愛芮本身有固定 AP 增益。
- Basic Attack: Perfect Pitch 的特定重擊命中異常敵人時，會觸發 Abloom；額外傷害比例依「原始異常來源的初始 AM」計算，且不同屬性有不同係數。
- 目標 Stunned 時還會再提高該比例。

候選設定：
- `ap:608`；
- 配備法厄同之歌，因此只使用一般 AM 權重；
- 沒有原始異常來源、屬性、重擊觸發、Stun 或 Abloom 係數輸入。

因此目前的單一異常公式不能精確代表愛芮的 Abloom 產出或隊伍收益。

來源：
- Prydwen Aria：https://www.prydwen.gg/zenless/characters/aria

## 五、F-121：異常傷害乘區及主詞條能力缺口

**狀態：確認模型能力缺口；角色／裝備適用條件待逐一核實。**

候選異常公式沒有：
1. 元素 DMG Bonus（Fire／Ice／Electric／Ether／Physical／Wind）。
2. 對應角色／武器／驅動盤的 Attribute Anomaly DMG 與 Abloom DMG Bonus。
3. 目標 RES、DMG Taken、Stunned Multiplier。
4. 角色專屬 AM→AP、AM→Abloom、AM→異常暴擊轉換。
5. 異常積蓄速度、觸發頻率、異常持續時間及 Disorder／Abloom 觸發次數模型。

其中前 3 項若固定同一戰鬥情境，可能部分相消；但對於 5 號位元素傷害與攻擊力的比較、不同套裝及角色被動比較，不能假設全部相消。

## 六、修正前置條件與測試向量

1. 移除「AM 對所有異常角色直接乘 12%」的通用權重；先保留 AM 作為獨立積蓄／機制欄位，不把它當直接傷害倍率。
2. 菲歐妮獨立實作：Sear 狀態、初始 AM 155–255 的異常暴擊率曲線、Core AP +43、異常暴傷 12.5%；另核對 3.4 版本正式資料。
3. 普羅米婭獨立實作：AM>150 的自身 AP +1.5／點、全隊 Abloom DMG +0.35%／點，並避免把隊伍收益混成單角分數。
4. 愛芮獨立實作：不同屬性的 Abloom 係數、原始異常來源 AM、Stun 條件。
5. 對其他角色逐一核對 AM 是否只影響積蓄速度，或另有 Core／武器／套裝轉換。
6. 加入 5 號元素 DMG 主詞條與 ATK% 主詞條比較；不允許以不含 DMG Bonus 的公式作出兩者收益結論。
7. 先建立純公式向量：AM 150／155／164／200／255；AP 固定與 AM 變動分離；再測角色專屬轉換。
8. 完成機制核實後，才在獨立分支修改產品公式；本輪不改產品。

## 七、本輪結論

- F-120：確認異常公式把 AM 當成通用直接傷害倍率，並漏掉 Phoenix、Promeia、Aria 的角色專屬 AM 機制。
- F-121：確認異常模型缺少元素 DMG／異常傷害、目標 RES／Stun 及 Abloom 等乘區，且不能可靠比較 5 號元素傷害主詞條。
- 本輪只新增稽核紀錄；未修改候選產品 HTML、main、v70 FIX8、Google Sites 或玩家資料。
