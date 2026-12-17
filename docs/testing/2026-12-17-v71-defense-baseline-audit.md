# v71 DEF 乘區基準常數核對（2026-12-17）

## 範圍與保護

- 候選 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 本輪只新增稽核文件；未修改產品 HTML、評分公式、main、v70 FIX8 或 Google Sites。

## 一、兩個常數的數學來源

候選一般攻擊模型使用：
- 攻擊者等級係數：794
- 目標 DEF：953

ZZZ 傷害公式參考資料指出：
- Lv.60 攻擊者的 Level Factor = 794。
- Lv.70 標準 Boss 的 DEF 常見值 = 953（由基礎 DEF 60 的敵人依敵人等級係數成長；日文資料列 Lv.70 = 952.8，四捨五入 953）。
- 因此 `794 / (794 + 953)` 是「Lv.60 攻擊者對 Lv.70 標準 Boss、沒有任何 DEF 降低／穿透」的合理基準乘區，不是任意常數。

來源：
- ZZZ damage formula / level factor / effective DEF：https://zenless-zone-zero.fandom.com/wiki/Damage
- 日文傷害公式與敵方 DEF 表（Lv.70 標準 Boss DEF 952.8）：https://wikiwiki.jp/zenless/%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F
- ZZZ_DMG_OPT 公式註解（Lv.60 attacker factor 794、DEF multiplier）：https://github.com/vidanj/ZZZ_DMG_OPT/blob/master/zzz_dmg_calc/formulas.py

## 二、F-109 狀態更新

**原判定：** 候選公式使用固定 953／794，沒有敵人等級、防禦、抗性或減防條件結構。

**新證據：**
- 794 與 Lv.60 攻擊者相符。
- 953 與常見 Lv.70 標準 Boss 相符。
- 所以兩個常數本身不應直接判定為錯誤；它們構成一個可解釋的預設比較基準。

**仍然存在的模型限制：**
1. UI／公式沒有標示「Lv.60 玩家角色 vs Lv.70 標準 Boss」。
2. 特殊敵人可能有不同 DEF；資料表已有 Lv.70 DEF 1590 的敵人案例，不能一律套用 953。
3. 沒有敵方 DEF 降低、屬性 RES、耐性無視、Stun、DMG Taken 等情境輸入。
4. 以同一個標準 Boss 進行角色排名是合理的固定基準，但不等於所有敵人與關卡的實戰分數。
5. Sheer DMG 不套用一般 DEF 乘區；命破模型不應被 953／794 常數污染。

### 判定

- F-109 不再列為「953／794 常數本身可能錯誤」。
- 改列為「固定 Lv.60 vs Lv.70 標準 Boss 的隱含基準未明示，且無法切換敵人」。
- 若產品只定位為同一敵人條件下的角色配裝比較，可保留預設常數，但必須在 UI／文件明示基準。
- 若產品定位為關卡實戰預估，則必須加入敵人等級／DEF／RES／減防／無視防禦等輸入或資料預設。

## 三、與 PEN／DEF ignore 模型的關係

一般有效 DEF 結構可拆為：
`Effective DEF = max(Enemy DEF × (1 − DEF Reduction) × (1 − PEN Ratio) − Flat PEN, 0)`

其中：
- DEF Reduction／DEF ignore 是敵方 DEF 減少層。
- PEN Ratio 是攻擊者百分比穿透層。
- Flat PEN 是固定穿透值。
- 不能把三者混為同一個欄位。

來源：
- ZZZ_DMG_OPT effective DEF 函數註解：https://github.com/vidanj/ZZZ_DMG_OPT/blob/master/zzz_dmg_calc/formulas.py

這項結構也支持 F-110 的修正方向：佩洛伊斯／希格莉德的 24% 主詞條 PEN Ratio 與河豚 2 件 +8% 應形成 32% PEN Ratio，Flat PEN 27 仍另行扣除。

## 四、下一步測試向量

1. Lv.60 attacker、Lv.70 standard Boss、DEF 953、無 debuff／PEN：DEF multiplier 約 0.4545。
2. 同一敵人加 24% PEN Ratio、Flat PEN 27。
3. 同一敵人加 32% PEN Ratio、Flat PEN 27。
4. 加 20% DEF reduction 後，與 PEN Ratio 分別計算，驗證是否按公式分層。
5. 目標 DEF 改為 1590，確認一般攻擊分數變化。
6. 確認 Rupture Sheer DMG 不經過這一乘區。

## 五、本輪結論

F-109 已由「未解釋的固定常數」縮小為「有合理遊戲基準來源、但未向玩家揭示的預設敵人條件」。暫不改產品公式，先補足基準說明與可選目標需求決策。
