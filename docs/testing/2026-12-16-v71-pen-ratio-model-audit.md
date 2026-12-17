# v71 穿透率／防禦乘區差異稽核（2026-12-16）

## 基準與保護範圍

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 產品分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 來源 Git Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 本文件只新增稽核紀錄；未修改產品 HTML、公式、玩家資料、v70 FIX8、main 或 Google Sites。

## 一、屬性定義與槽位合法性

目前外部機制資料一致指出：

- 4 號主詞條池：HP%、ATK%、DEF%、暴擊率、暴擊傷害、異常精通。
- 5 號主詞條池：HP%、ATK%、DEF%、PEN Ratio、屬性傷害加成。
- 6 號主詞條池：HP%、ATK%、DEF%、異常掌控、衝擊力、能量自動回復。
- 副詞條的固定 PEN 與 5 號主詞條 PEN Ratio 是兩種不同屬性。
- 異常精通（Proficiency）與異常掌控（Mastery）不同；前者影響異常傷害，後者影響異常積蓄效率。
- Impact 是衝擊力，影響失衡／累積失衡值，不是穿透屬性。

參考來源：
- Pity.gg Drive Disc 槽位與主詞條池：https://pity.gg/zenless-zone-zero/drive-discs/monument-of-the-star
- Prydwen PEN 與 PEN Ratio 定義：https://www.prydwen.gg/zenless/guides/beginner-guide
- Prydwen 異常屬性定義：https://www.prydwen.gg/zenless/stats
- Gachabase 河豚電音套裝資料：https://zzz.gachabase.net/drive-discs/31100/puffer-electro/beta?lang=eng

## 二、確認的程式差異

### F-110｜PEN Ratio 沒有成為跨角色可調輸入，推薦配置與計分假設不一致

1. 62 個變體的欄位矩陣中，只有麗娜（`rina`）具有 `pen_p` 輸入。其他角色的 `pen` 是固定穿透值，不能代表百分比穿透率。
2. `makeAnomalyAgent()` 動態欄位只有 `atk`、`ap`、可選 `am`、`pen`；沒有 `pen_p`。月城柳（`yanagi`）的推薦文字卻明確寫 5 號選 PEN Ratio，而她的分數函式只使用固定 PEN 值。
3. 葉瞬光（`shunguang`）的建議配置標示「5號穿透」，公式直接寫入 `953 * 0.76`（固定 24% PEN Ratio），沒有可調的 `pen_p` 欄位；因此無法比較改成其他 5 號主詞條後的收益。
4. 挽晝（`sunbringer`）的說明允許 5 號改穿透率，但公式固定使用 `953 * 0.80`（固定 20% PEN Ratio）；沒有可調輸入或來源欄位。克拉蕾（`claret`）的說明也允許 5 號穿透率，但公式只扣固定 PEN，沒有 PEN Ratio。
5. 佩洛伊斯（`pelois`）與希格莉德（`sigrid`）的 Attack config 設定 `isPen5: true`，通用公式只乘 `0.76`，相當於 24% PEN Ratio；兩者推薦配置同時使用河豚電音 2 件套。河豚 2 件套另提供 +8% PEN Ratio，完整基準應為 32%，但目前固定布林值只呈現 24%。
6. 這些固定值讓模型無法在同一角色內比較 5 號屬傷／攻擊／穿透率的實際收益，也無法準確反映不同套裝與隊伍減防／穿透條件。

**分類：** 已確認的資料模型／輸入映射缺口與固定配置不完整。遊戲機制來源可支持 PEN 與 PEN Ratio 分離、槽位主詞條池及河豚 2 件套 +8%；但各角色應採用的最佳 5 號主詞條仍需依角色輸出結構與隊伍條件核實。不得直接把所有角色一律加入 PEN Ratio 權重。

### F-109 修訂｜953／794 固定值的參考條件已找到

先前紀錄將 953／794 列為尚未確認來源的固定常數。此次找到獨立傷害公式資料：

- 794 是攻擊者等級 60 的防禦乘區 Level Factor。
- 約 952.8（程式取 953）是特定等級 70 Boss 的防禦力參考值。
- 防禦乘區的一般結構為：
  `LevelFactor / (LevelFactor + max(0, EnemyDEF × (1 - DEFShred) × (1 - PENRatio) - FlatPEN))`。
- 因此候選程式的 953／794 並非任意常數，而是固定「角色 Lv60 對指定 Lv70 Boss」基準的近似值。
- 但它不是所有敵人、所有等級、所有防禦力與隊伍條件的通用公式。候選程式沒有可調敵人 DEF、DEF shred、PEN Ratio 或隊伍減防輸入；部分模型將 PEN Ratio 寫成固定常數。

參考來源：
- 日文 ZZZ 傷害公式與 Lv60 Level Factor 794、Lv70 Boss DEF 952.8：https://wikiwiki.jp/zenless/%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F
- Ether Core Labs 防禦乘區與有效防禦公式（更新於 2026-12）：https://ethercorelabs.com/guide/damage-model
- GitHub ZZZ damage calculator 的 PEN Ratio／Flat PEN 分離實作：https://github.com/vidanj/ZZZ_DMG_OPT/blob/master/zzz_dmg_calc/formulas.py

**分類修訂：** 953／794 的來源與參考基準已有相當支持；F-109 不再描述為「常數來源未知」，改列為「固定敵方條件與缺少可調條件」。仍需確認專案是否正式採用該 Lv60 vs Lv70 Boss 基準。

## 三、目前可重現的候選程式位置

| 角色／模型 | 程式現況 | 差異 |
|---|---|---|
| 月城柳 | `makeAnomalyAgent` 僅有固定 `pen` | 推薦 5 號 PEN Ratio，公式無 `pen_p` |
| 葉瞬光 | `953 * 0.76` | 假設固定 24%，無法切換 5 號 |
| 挽晝 | `953 * 0.80` | 假設固定 20%，無法切換 5 號 |
| 克拉蕾 | `953 - pen` | 未納入 PEN Ratio，無法切換 5 號 |
| 佩洛伊斯 | `isPen5=true` → 0.76 | 24% 固定值；河豚 2 件套 +8% 未反映 |
| 希格莉德 | `isPen5=true` → 0.76 | 24% 固定值；河豚 2 件套 +8% 未反映 |
| 麗娜 | 有 `pen_p` 欄位 | 目前唯一有獨立 PEN Ratio 欄位的角色 |

## 四、待辦與修正邊界

1. 建立全角色／變體的 `pen`、`pen_p`、敵方 DEF、DEF shred、隊伍 PEN buff 來源矩陣。
2. 逐一核對角色推薦 5 號主詞條與實際公式常數；特別核對月城柳、葉瞬光、挽晝、克拉蕾、佩洛伊斯、希格莉德。
3. 確認河豚 2 件套 +8% 是否已在各角色公式的其他位置計入；目前 `pelois`／`sigrid` 的 `isPen5` 本身只代表 24%。
4. 確認 953／794 的固定基準是否為正式採用的比較環境；若保留，UI／文件應標示目標敵人假設。
5. 依獨立傷害測試建立 5 號主詞條敏感度測試，完成後再提出可回退的公式／欄位 schema 修正方案。

**本輪未修改任何正式分數、公式或玩家資料。**

## 五、4／5／6 號懶人快選的模型邊界（F-111）

- UI 每個槽位只提供「推薦主詞條」與「錯誤過渡主詞條」兩類選項，並非實際選擇 HP%／ATK%／暴擊率／PEN Ratio／元素傷害等具體主詞條。
- `applyLazyToValues()` 把 d4／d5／d6 結果合併成單一 `mainBonus`（推薦時分別 +0.10／+0.08／+0.10，錯誤時分別 -0.08／-0.06／-0.08），再套用到變體的所有輸入欄位；沒有依槽位合法主詞條、角色模型與對應屬性增量逐一計算。
- UI 同時明示這是「快速估算，非實際驅動盤逐條模擬」，因此目前將它列為已知近似模型／功能邊界，不單獨定性為程式故障；但不可把懶人快選分數當成實際主詞條收益比較或合法詞條驗收。
- 建議後續若要升級，需先建立每個變體的 slot4／slot5／slot6 合法主詞條與實際數值增量，再由具體選擇映射到對應欄位；不應只調整通用權重。

## 2026-12-17 來源複核（PEN Ratio 與隊伍條件）

- Puffer Electro 2 件套 +8% PEN Ratio 已由 Gachabase v3.4.0 Release 資料再次確認。候選 `pelois`、`sigrid` 使用 `isPen5=true`，程式防禦乘區 `953 × 0.76` 只代表 24% PEN Ratio；兩角色配置同時使用河豚 2 件套時，若 8% 未在其他地方計入，對應基準應為 32%，不是 24%。本候選目前沒有其他套裝欄位或加算路徑可見，故維持 F-110 高優先修正項。
- 麗娜（Rina）Core Passive 的 PEN Ratio Buff 有條件：Drusilla 或 Anastella 在場時生效；Buff 以 Rina 自身 PEN Ratio 的 25% 加上 Core Passive 固定值計算，並有 30% 上限。Prydwen 頁面指出 Core 6 固定加值為 12%，故 72% Rina PEN Ratio 可達 30% 隊伍 Buff。候選麗娜模型的 `pen_p` 欄位及 72% 目標是加權指標，並非直接計算敵方有效 DEF，也沒有表示隊友／召喚物在場的 Buff 覆蓋條件；不能將此 72% 直接等同敵人 DEF 減少 72%。
- PEN Ratio 與固定 PEN（pen）仍需分別套用於有效敵方 DEF；DEF shred、角色特定 DEF ignore 與條件式隊伍 Buff 亦須分開，不得把所有百分比合併成單一欄位。

來源：
- Gachabase Puffer Electro v3.4.0 Release：https://zzz.gachabase.net/drive-discs/31100/puffer-electro/release/3.4.0/21075041
- Prydwen Rina（Core Passive 與 72%／30% 條件）：https://www.prydwen.gg/zenless/characters/rina
- Prydwen Stats（角色基礎 PEN Ratio）：https://www.prydwen.gg/zenless/stats

本節只補來源與適用條件；未修改任何角色公式或產品 HTML。
