# v71 穿透模型第二輪核對（2026-12-17）

## 範圍與保護

- 候選 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- PR #8 head：`43a19eddda002c9af56676b39a98e3bacd2437ad`（Draft／Open）
- 本輪只新增稽核文件；未修改產品 HTML、評分公式、玩家資料、main、v70 FIX8 或 Google Sites。

## 一、PEN Ratio 與固定 PEN 的現行模型

一般攻擊角色共用 `makeAttackAgent()`：

```js
const defEff = Math.max(
  1,
  953 * (cfg.isPen5 ? 0.76 : 1.0) - Math.max(0, s.pen)
);
return atkIn * (1 + crEff * cdEff) * (794 / (defEff + 794));
```

目前 `ATTACK_CONFIGS` 只有兩個角色設 `isPen5: true`：

- 佩洛伊斯（Pelois）：拂曉生花 4 + 河豚電音 2；reason 明確寫 5 號穿透率。
- 希格莉德（Sigrid）：拂曉生花 4 + 河豚電音 2；reason 明確寫 5 號穿透率。

兩者的程式固定乘數 `0.76` 只代表 24% PEN Ratio，未納入河豚電音 2 件套 +8%。

## 二、遊戲數值交叉核實

ZZZ 3.4.0 Release 的 Gachabase 驅動盤資料列出河豚電音 2 件套 PEN Ratio +8%。

Pity.gg 的通用驅動盤數值表列出 S 級 +15 的 5 號位 PEN Ratio 主詞條為 24%。

因此佩洛伊斯與希格莉德的已記錄配裝，若同時採用 5 號 PEN Ratio 與河豚 2 件，應有：
- 5 號位 PEN Ratio：24%
- 河豚 2 件：8%
- 合計：32% PEN Ratio
- 固定 PEN：仍獨立以 `s.pen` 扣除

來源：
- Gachabase Puffer Electro 3.4.0 Release：https://zzz.gachabase.net/drive-discs/31100/puffer-electro/release/3.4.0/21075041?lang=en
- Pity.gg 通用驅動盤主詞條數值：https://pity.gg/zenless-zone-zero/drive-discs/puffer-electro
- PEN Ratio 效果列表：https://zenless-zone-zero.fandom.com/wiki/PEN_Ratio

傷害計算的結構應區分百分比穿透與固定穿透值：
`Effective DEF = max(Enemy DEF × (1 − PEN Ratio) − Flat PEN, 0)`。
參考社群計算器程式與公式說明：https://github.com/vidanj/ZZZ_DMG_OPT/blob/master/zzz_dmg_calc/formulas.py

## 三、F-110｜兩名角色漏算河豚 2 件套 +8% PEN Ratio

- **狀態：程式差異已確認；影響方向與數值可重現。**
- 候選公式使用 24% PEN Ratio（`0.76`），而兩名角色的配裝同時具有河豚 2 件套 +8%。
- 若其他條件保持候選公式常數（敵方 DEF 953、攻擊者等級係數 794、固定 PEN 27），現行模型：
  - Effective DEF = 953 × 0.76 − 27 = 697.28
  - DEF Multiplier = 794 ÷ (697.28 + 794) = 0.53243
- 納入 32% PEN Ratio 後：
  - Effective DEF = 953 × 0.68 − 27 = 621.04
  - DEF Multiplier = 794 ÷ (621.04 + 794) = 0.56111
  - 相對現行 DEF Multiplier 約增加 5.39%。

以上 5.39% 是在候選公式固定常數下的相對乘區差，不是實戰總傷害增幅，也不代表 953／794 已經完成敵人等級驗證。

### 修正方向

- 將攻擊模型穿透輸入明確拆為 `penRatio` 與 `penFlat`，不要只用 `isPen5` 布林值。
- Pelois／Sigrid 的基準 PEN Ratio 應能表達 32%，固定 PEN 27 保持獨立。
- 需要讓其他角色的 PEN Ratio、敵方 DEF 減少、角色 DEF ignore 等不同機制可以分別建模；不得把 DEF ignore、PEN Ratio、固定 PEN 混成同一欄。
- 先以單元測試驗證 0%、24%、32% PEN Ratio 與固定 PEN 0／27 的組合，再跑角色分數回歸。
- 不因本項發現就更動所有角色的 `953`／`794` 常數；這兩個基準仍是獨立待核實項目。

## 四、Rina（麗娜）穿透支援模型：新增 F-116 待驗證

候選 Rina 使用自訂模型，不走一般攻擊工廠：
- 欄位 `pen_p` maxVal = 72.0。
- PEN Ratio 欄位在 score 中占 55% 權重。
- 配裝標示月光 4 + 河豚 2；reason 指定 3.1 潛能 +1.6%，並稱 72% 可吃滿 30% 全隊穿透拐。
- 其餘欄位為異常精通 396、攻擊 2,559、回能 2.16。

外部角色資料顯示，Rina Core F 的全隊 PEN Ratio 增益由自身 PEN Ratio 轉換，並有 30% 上限；該效果只在 Drusilla／Anastella 仍部署時生效。72% 本人 PEN Ratio 的常見配置組成為：
- Core Skill 節點：14.4%
- 5 號位 PEN Ratio：24%
- Weeping Cradle：24%
- 河豚 2 件：8%
- Potential：1.6%
- 合計：72.0%

來源：
- Prydwen Rina（Core Passive、Potential、72% 配裝說明）：https://www.prydwen.gg/zenless/characters/rina
- HoyoBuild Rina（72% PEN Ratio 組成與 Bangboo 有效期間）：https://hoyobuild.com/en/zzz/characters/rina
- Pity.gg Rina M0／Potential I／Core F 配裝：https://pity.gg/zenless-zone-zero/characters/alexandrina-sebastiane/guide

### F-116 待驗證事項

- 72% PEN Ratio 的靜態目標有配裝依據，不是把河豚 8% 漏掉；它已納入 Rina 自身總 PEN Ratio。
- 但目前 score 只把 `pen_p / 72` 作為線性權重，沒有呈現換算後的全隊 30% PEN Ratio、Potential 提供的 ATK／DEF 增益，或 Bangboo 部署期間的 Buff uptime。
- 若 Rina 分數定位是「支援能力指標」，必須明確說明 55% 權重是代理指標而非實際隊伍傷害。
- 若定位是隊伍傷害評分，則需另建隊友傷害、DEF、PEN Ratio 與部署時間模型；不能直接把 72% 本人 PEN Ratio 當成全隊傷害乘區。
- 需確認 Core Passive F 的精確轉換係數及 Potential 效果，避免把 Core Base 的 +6% 常數與 Core F 的 +12% 常數混用。

## 五、本輪判定

- F-110：佩洛伊斯、希格莉德的 PEN Ratio 固定值漏算河豚 2 件 +8%，確認。
- F-116：Rina 72% 自身 PEN Ratio 的配裝組成有依據；分數權重、全隊 Buff 與 uptime 的對應關係尚待定義，列待驗證，不直接判定為 Bug。
- 本輪未修改候選產品 HTML、評分公式、main、v70 FIX8 或 Google Sites。
