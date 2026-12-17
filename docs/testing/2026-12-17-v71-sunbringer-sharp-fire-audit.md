# v71 挽晝 Sharp DMG／火傷乘區第三輪稽核（2026-12-17）

## 範圍與保護

- 候選 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- PR #8 head：`43a19eddda002c9af56676b39a98e3bacd2437ad`（Draft／Open）
- 相關敏感度腳本：`tools/qa/sunbringer_affinity_sensitivity.py`，Blob SHA `fbd31ced01f7e8d3a72c493f42d0749924600c37`
- Workflow run `49623279537` 的 CPython 3.14 與 3.15.3 jobs 均成功；它們只編譯並執行上述敏感度腳本，不代表產品 HTML 公式或遊戲內傷害驗收。
- 本輪只新增稽核文件；未修改產品 HTML、評分公式、玩家資料、main、v70 FIX8 或 Google Sites。

## 一、候選 HTML 的實際 Sunbringer 公式

候選 `sunbringer` 欄位只有：
- DEF
- CRIT Rate（已含 0.35 CRIT DMG 轉化）
- CRIT DMG（僅供轉化）
- Flat PEN

實際公式：

```js
const effDef = Math.max(0, s.def) * 1.15;
const crBase = s.cr + 72;
const p1 = Math.min(1, Math.max(0, crBase / 100));
const p2 = Math.min(1, Math.max(0, (crBase - 100) / 100));
const sharpCritMult = (1 + p1 * 1.50) * (1 + p2 * 1.50);
const defMult = 794 / (Math.max(1, 953 * 0.80 - Math.max(0, s.pen)) + 794);
return effDef * sharpCritMult * defMult;
```

程式內有 DEF、雙段 Laceration 與一個 20% DEF ignore（0.80）；沒有 Fire DMG 欄位、Fire Sharp DMG 欄位、敵人 RES／Stun／Direct DMG、敵人等級輸入，也沒有明確標示 0.80 對應哪個 20% 效果。

## 二、遊戲機制交叉核對

### 1. 挽晝所有技能走 Sharp DMG，依 DEF 計算

Prydwen 3.4（2026-12-04 更新）與 Gachabase 3.4.12 角色資料指出：
- 挽晝技能造成 Sharp DMG，技能倍率以 DEF 計算。
- Sharp DMG 暴擊不吃一般 CRIT DMG，改使用 Laceration DMG Bonus。
- 超過 100% CRIT Rate 可再做第二次 Laceration 檢定。
- Core F 的 Eternal Day 提供 +40% CRIT Rate 與 20% DEF ignore。

來源：
- Prydwen：https://www.prydwen.gg/zenless/characters/sunbringer
- Pity.gg Core stage 表：https://pity.gg/zenless-zone-zero/characters/sunbringer
- Gachabase 3.4.12：https://zzz.gachabase.net/agents/1601/sunbringer/creator/3.4.12/20835659?lang=en

### 2. 4 件套 Monument of the Star 還有第二個 DEF ignore

Monument of the Star 4 件套：
- +12% CRIT Rate。
- 造成 Fire Sharp DMG 時，無視敵方 20% DEF。

挽晝 Core F 的 Eternal Day 另有 20% DEF ignore。候選配裝明確採用 Monument of the Star 4 件套，候選公式卻只有一個 `0.80`，沒有分開呈現 Core Passive 與 4 件套的兩個來源。

來源：
- Gachabase 3.4.12 Release/Creator：https://zzz.gachabase.net/drive-discs/34300/monument-of-the-star/creator?lang=en-US
- Pity.gg：https://pity.gg/zenless-zone-zero/drive-discs/monument-of-the-star
- Prydwen 說明其 DEF ignore 與角色本身 20% DEF ignore 的關係：https://www.prydwen.gg/zenless/characters/sunbringer

**判定：** 目前公式無法證明已完整套用兩個 20% DEF ignore。兩者在遊戲中的精確堆疊順序（同一 DEF reduction bucket 加算或分開乘算）仍需依遊戲實測／可核對公式確認；本紀錄不擅自把它定為 40% 或 36%。但只寫一個 0.80 不足以表達兩個獨立來源，列為 F-117。

### 3. Fire DMG 與 Fire Sharp DMG 是不同欄位

挽晝專武 Dragonfire Mirage R1：
- +20% CRIT Rate。
- 進戰或施放 EX Special 後，+20% Fire DMG。
- 同時 +10% Fire Sharp DMG，持續 25 秒。

Fire Sharp DMG Bonus 在 Sharp DMG 公式中是獨立乘區，位於雙段 Laceration 後；不能將它和一般 Fire DMG 合併成同一數值。

來源：
- Icy Veins 專武數值：https://www.icy-veins.com/zenless-zone-zero/sunbringer-guide-best-builds
- Pity.gg 挽晝配裝：https://pity.gg/zenless-zone-zero/characters/sunbringer/guide
- Sharp DMG 公式與乘區說明（含 Fire／Sharp DMG 的不同區段）：https://ztunner.online/guides/sharp-damage-zzz/

### 4. Fire DMG 主詞條與兩件套選擇

3.4 遊戲資料與多份 3.4 build guide 將 5 號位 Fire DMG Bonus 列為挽晝可用／推薦主詞條；S 級 5 號 Fire DMG 主詞條 +15 為 30%。2 件套 Inferno Metal 提供 +10% Fire DMG；Thorned Rose 2 件套提供 DEF +16%。

來源：
- Gachabase 挽晝 3.4.12 in-game build guide：https://zzz.gachabase.net/agents/1601/sunbringer/creator?lang=en-us
- Pity.gg：https://pity.gg/zenless-zone-zero/characters/sunbringer/guide
- Icy Veins：https://www.icy-veins.com/zenless-zone-zero/sunbringer-guide-best-builds

候選 HTML 的 Sunbringer fields 沒有 `fireDmg` 或 `fireSharpDmg`，因此目前不能輸入／比較 5 號 Fire DMG 主詞條，也不能顯示專武 Fire DMG 與 Fire Sharp DMG 的分離乘區。

## 三、F-106｜挽晝火傷乘區缺漏，範圍確認擴大

**狀態：公式缺少可輸入的 Fire DMG，且未建立 Fire Sharp DMG 獨立乘區；確認為模型能力缺口。**

缺少的項目：
1. Fire DMG Bonus（含專武 +20%、5 號主詞條可能 +30%、2 件套 +10% 與其他適用隊伍增益）。
2. Fire Sharp DMG Bonus（專武 R1 +10% 持續 25 秒，及其他適用增益）。
3. Fire Sharp DMG 專用 DEF ignore（Monument 4 件套 20%）與 Core F Eternal Day 20% 的分別套用及堆疊規則。
4. 敵人 Fire RES／All-Attribute RES、Stun、Direct DMG 等 Sharp DMG 公式區段。
5. Fire Sharp、Maim、Emberburst 等不同傷害組成與各自適用條件。

候選公式使用 `953 × 0.80`，僅表示一個 20% DEF ignore；`effDef = s.def × 1.15` 也沒有在這段公式中註明來源。不得在未核實前直接改成 0.60 或 0.64。

## 四、F-118｜敏感度腳本的適用範圍與產品公式不一致

現有腳本：
- `current_def_before_robin=3023`
- `robin_flat_def=800`
- `character_base_def=441`
- `wengine_base_def=446`
- `drive_def_pct=0.16`
- `existing_fire_dmg_bonus=0.20`
- `fire_gain = 0.10 / (1 + 0.20)`

CI 輸出（CPython 3.14 與 3.15.3 相同）：
- +16% DEF：不含 Robin 時 +4.695%；加入 Robin +800 DEF 後 +3.712%。
- +10% Fire DMG：按現有 +20% Fire DMG 基準計算為 +8.333%。
- Fire DMG 相對 DEF：不含 Robin 1.78 倍；加入 Robin +800 DEF 後 2.24 倍。

### 腳本目前能證明什麼

- 在它指定的輸入假設下，+10% Fire DMG 的相對增幅大於 +16% DEF。
- Robin 的 +800 固定 DEF 會稀釋再增加 +16% DEF 的相對收益。
- 這是純數值敏感度測試，並非產品公式回歸，也不是遊戲內傷害測試。

### 腳本目前不能證明什麼

- `existing_fire_dmg_bonus=0.20` 只計入專武 +20%；沒有明示 5 號位若採 Fire DMG +30% 時的基準。若 5 號位 Fire DMG 已裝備，+10% Fire DMG 的相對收益應按新的既有 Fire DMG 總量重新計算。
- 沒有獨立列入專武 +10% Fire Sharp DMG；此項是不同乘區。
- 沒有模擬 Core F 與 Monument 4 件套兩個 DEF ignore 的交互。
- 腳本使用 `current_def_before_robin` 及 Robin +800 固定 DEF；產品公式卻是 `s.def * 1.15`，未說明 1.15 的來源，也沒有 Robin DEF 欄位。兩者不是同一模型。
- 沒有把 5 號 Fire DMG 與 DEF 主詞條的互斥選擇放進同一個實際配裝模型。

因此 8.333% 與 2.24 倍必須標示為「限定假設的邊際敏感度」，不可宣稱已驗證挽晝最終配裝收益。

## 五、回歸測試／修正前置條件

1. 在遊戲內或可靠資料核實 Core F 20% 與 Monument 4 件套 20% DEF ignore 的堆疊方式。
2. 核實 1.15 DEF 乘數的來源；若找不到來源，不得保留為已驗證常數。
3. 把 Fire DMG 與 Fire Sharp DMG 拆成兩個獨立輸入／乘區。
4. 增加 5 號 Fire DMG +30% 與 DEF% 的互斥主詞條測試。
5. 比較以下情境：專武 Fire DMG +20%、Fire Sharp DMG +10%；5 號 Fire DMG +30%／DEF%；2 件套 Fire DMG +10%／DEF +16%；Robin DEF 0／800／1,000；Monument DEF ignore 0／20%；Core DEF ignore 0／20%。
6. 分開核對普通 Fire Sharp、Maim、Emberburst，不能把全套技能一律視為同一個乘區。
7. 完成數值與技能條件核實後，才在可回退分支修改產品公式。

## 六、本輪判定

- F-106：Fire DMG 欄位與 Fire Sharp DMG 獨立乘區缺漏，確認。
- F-117：挽晝 Core F 與 Monument 4 件套各有 20% DEF ignore；候選只表達一個 20%，另一個來源未被明確建模，確認缺口；精確堆疊順序待驗證。
- F-118：`1.15` DEF 乘數缺乏來源說明，且產品公式與敏感度腳本使用不同 DEF 模型，待驗證。
- 現有敏感度 CI 只測腳本，不測產品 HTML；不能將它算成公式修正或遊戲內驗收。
- 本輪未修改候選產品 HTML、評分公式、main、v70 FIX8 或 Google Sites。
