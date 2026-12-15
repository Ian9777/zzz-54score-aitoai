# v71 Armorer／Sharp DMG 乘區完整性稽核（2026-12-16）

## 基準與保護範圍

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 產品分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 來源 Git Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 本輪只新增稽核紀錄；未修改產品 HTML、分數公式、玩家資料、v70 FIX8、main 或 Google Sites。

## 一、外部機制核實

現行角色資料與版本資料支持以下機制：

1. 挽晝（Sunbringer）與克拉蕾（Claret）的技能傷害屬於 Sharp DMG，基礎技能倍率使用 DEF，而不是一般 ATK。
2. Sharp DMG 觸發暴擊時，不使用一般 CRIT DMG，而使用 Laceration DMG；暴率超過 100% 時，還有額外 Laceration 檢定。
3. Sharp DMG 仍有一般 DMG% 乘區，另有獨立 Sharp DMG% 乘區；敵方 DEF、PEN、PEN Ratio、RES、Stun 等也可能影響結果。
4. 挽晝專武 Dragonfire Mirage 提供 Fire DMG 與 Fire Sharp DMG；克拉蕾專武 Crimson Thirst 提供 Electric DMG 與 Electric Sharp DMG。
5. Inferno Metal 2 件套提供 Fire DMG +10%。這是一般 Fire DMG 增益，不是 DEF 增益。
6. 官方 v3.4 更新公告也將 Sharp DMG 與 Fire DMG 分別列為可獨立增加的效果。

參考來源：
- Prydwen 挽晝角色頁（Sharp DMG、Laceration）：https://www.prydwen.gg/zenless/characters/sunbringer
- Prydwen 克拉蕾角色頁（Sharp DMG、Laceration）：https://www.prydwen.gg/zenless/characters/claret
- HoyoBuild 挽晝專武（Fire DMG +20%、Fire Sharp DMG +10%）：https://hoyobuild.com/en/zzz/characters/sunbringer
- Icy Veins 克拉蕾專武（Electric DMG、Electric Sharp DMG）：https://www.icy-veins.com/zenless-zone-zero/claret-guide-best-w-engine-drive-discs-and-team
- Pity.gg Inferno Metal（2 件套 Fire DMG +10%）：https://pity.gg/zenless-zone-zero/drive-discs/inferno-metal
- Z-Tunner Sharp DMG 實測公式（DMG% 與 SharpDMG% 分開）：https://ztunner.online/guides/sharp-damage-zzz/
- HoYoverse v3.4 官方更新公告（Sharp DMG 與 Fire DMG 分別列項）：https://zenless.hoyoverse.com/en-us/news/167559

## 二、候選程式實際欄位與公式

### 挽晝（sunbringer.m0）

輸入欄位只有：
- `def`、`cr`、`cd`、`pen`

核心公式包含：
- `effDef = max(0, def) × 1.15`
- Laceration 的兩段檢定
- 固定 `953 × 0.80` 敵方 DEF 假設與固定 PEN 值

缺少可輸入／計算的欄位：
- `fire_dmg` 或一般 `dmg_bonus`
- `fire_sharp_dmg` 或 `sharp_dmg_bonus`
- 目標 Fire RES／RES shred
- Stun multiplier／實際失衡窗口
- Maim／Emberburst 等額外傷害是否納入總輸出

### 克拉蕾（claret.m0）

輸入欄位只有：
- `def`、`cr`、`cd`、`pen`

核心公式包含：
- `effDef = max(0, def) × 1.15`
- Laceration 的兩段檢定
- 固定敵方 DEF 假設與固定 PEN 值

缺少可輸入／計算的欄位：
- `electric_dmg` 或一般 `dmg_bonus`
- `electric_sharp_dmg` 或 `sharp_dmg_bonus`
- 目標 Electric RES／RES shred
- Stun multiplier／實際失衡窗口
- Maim 額外 AoE 傷害是否納入總輸出

## 三、確認的問題

### F-106 升級為已確認的模型缺口

候選公式只用 DEF、Laceration、固定 DEF 乘區與 PEN，沒有一般元素 DMG% 與獨立 Sharp DMG% 的輸入。

因此：
- 無法可靠比較挽晝的 Fire DMG 2 件套（例如 Inferno Metal +10%）與 DEF 2 件套／DEF 主詞條。
- 無法可靠比較挽晝 5 號 Fire DMG 與 DEF 主詞條。
- 無法可靠比較克拉蕾專武的 Electric DMG／Electric Sharp DMG 增益、PEN Ratio 主詞條與 DEF 主詞條。
- 只用 DEF 面板加 Laceration 估分，會把「防禦面板提高」當成主要收益，卻沒有把元素傷害與 Sharp DMG 的其他乘區放進同一個模型。

**分類：** 已確認模型不完整；不是說 DEF 公式本身必然錯，而是現有模型不足以完成上述裝備收益比較。不得直接新增一個任意火傷權重或 Sharp DMG 權重來補洞。

## 四、修正前必須補齊

1. 確認一般 Fire／Electric DMG% 是否作用於各類 Sharp DMG，以及其與 Sharp DMG% 的乘區順序。
2. 建立挽晝與克拉蕾各自的專武、套裝、隊友 Buff／Debuff、Maim／Emberburst 貢獻清單。
3. 將 5 號主詞條 Fire DMG／Electric DMG／PEN Ratio／DEF% 的合法選項映射到各自實際數值。
4. 以同一角色、同一敵人、同一隊伍、同一技能循環，逐項切換 5 號主詞條及 2 件套，做控制變因測試。
5. 對照遊戲內傷害數字或可重現的資料計算，確認乘區、Buff uptime 與 Maim 占比後，才可提出新公式。

## 五、F-103 相關欄位重新說明

挽晝與克拉蕾的 `cd` 不直接進入核心公式，因兩者 UI 已明示 0.35 暴傷轉暴率已反映在 `cr` 面板暴率。這屬於輸入契約問題，不應與本報告的 Sharp DMG 乘區缺口混為一談。

**本輪未修改任何正式分數、公式或玩家資料。**
