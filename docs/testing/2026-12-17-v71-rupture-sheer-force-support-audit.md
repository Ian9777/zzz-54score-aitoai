# v71 命破 Sheer Force／Lucia 與 Pan Yinhu 支援條件核對（2026-12-17）

## 範圍與保護

- 候選 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- PR #8 head：`43a19eddda002c9af56676b39a98e3bacd2437ad`（Draft／Open）
- 本輪只新增稽核文件；未修改產品 HTML、評分公式、玩家資料、main、v70 FIX8 或 Google Sites。

## 一、先更正 F-104 的術語

先前稽核把盧西婭的 +900 稱為「貫穿」。經 3.4 release 技能資料核對，這個名稱不正確：

- 盧西婭的 Darkbreaker 狀態給全隊 **Sheer Force（貫穿力／破力）**，最高 +900。
- 這不是 PEN Ratio，也不是 Flat PEN，更不是降低敵方 DEF 的穿透值。
- Rupture 的 Sheer DMG 以 Sheer Force 計算，並跳過敵方 DEF 乘區；不可把這個 +900 放入一般攻擊角色的 PEN／DEF 模型。

來源：
- Gachabase Lucia Release 3.4.0：https://zzz.gachabase.net/agents/1451/lucia/release/3.4.0/20992092?lang=en
- Prydwen Lucia：https://www.prydwen.gg/zenless/characters/lucia
- ZZZ Damage Optimizer 的 Sheer 公式說明：https://github.com/vidanj/ZZZ_DMG_OPT/blob/master/zzz_dmg_calc/formulas.py

## 二、候選產品的實際公式

`makeRuptureAgent(cfg)`：

```js
const sheer = Math.max(0, s.atk) * 0.3
  + Math.max(0, s.hp) * 0.1
  + 900;
const crIn = Math.min(1, Math.max(0, (s.cr + crInBonus) / 100));
const cdIn = Math.max(0, (s.cd + 100) / 100);
return sheer * (1 + crIn * cdIn);
```

程式在四名 S 級命破角色與真斗共用這個公式：
- 0.3 × ATK + 0.1 × HP + 固定 900 Sheer Force。
- 沒有 Lucia HP、Darkbreaker 狀態、Buff uptime 或隊伍選擇輸入。
- reason 寫「配 0+1 盧西婭（+900 貫穿）」；因此程式目前實際假設是「固定 Lucia 最高 +900 Sheer Force」隊伍。
- 公式沒有敵方 DEF 乘區，這與 Sheer DMG 忽略敵方 DEF 的一般公式相符；不要把一般角色的 953／794 DEF 乘區硬加到命破模型。

## 三、Lucia +900 的實際條件

3.4 release 的 Lucia EX Special（Harmony）命中後，使全隊進入 Darkbreaker：
- Sheer Force 基礎 +12。
- Lucia 每 200 點初始 Max HP 額外增加 7.4 Sheer Force。
- 總上限 +900。
- 狀態持續 20 秒，重複觸發刷新。
- 依該公式，Lucia 初始 Max HP 約 24,000 時到達 +900 上限；這是 Lucia 本人初始 HP，不是 Rupture 角色的 HP。
- 盧西婭另有 Ether Veil: Wellspring，全隊 Max HP +5%（持續時間與啟動條件依 Dream state）；這個隊伍 Max HP Buff 會增加 Rupture 的 Sheer Force。

來源：
- Gachabase Lucia 3.4.0 Release：https://zzz.gachabase.net/agents/1451/lucia/release/3.4.0/20992092?lang=en
- Pity.gg Lucia guide（Version 3.4 checked 2026-12-03）：https://pity.gg/zenless-zone-zero/characters/lucia/guide
- Mobalytics Lucia guide（明確指出 Combat HP Buff 會轉化為 Sheer Force）：https://mobalytics.gg/zzz/builds/lucia

### F-104 狀態修正

- **已確認：** +900 的正確類型是 Sheer Force，不是穿透。
- **已確認：** +900 取決於 Lucia 的初始 HP 與 Darkbreaker 啟動／覆蓋；不能把它當成任何隊伍都存在的角色常數。
- **待驗證：** 候選所標「0+1 Lucia」是否明確代表 Lucia 初始 HP 24,000、Core F，以及 Darkbreaker 20 秒覆蓋；目前 UI 沒有讓玩家選擇或輸入這些條件。
- **待驗證：** 5% Ether Veil Max HP Buff 是否已被輸入的 `hp` 包含。欄位目前只寫「最大生命值」，沒有說是局外初始值或 Buff 後戰鬥值。
- **待驗證：** `cd + 100` 的固定暴傷來源與隊伍條件未在公式／UI 註明，不能先視為已核實。

## 四、Pan Yinhu 的 Sheer Force 是另一套條件

Pan Yinhu 的 Core Passive Meridian Flow：
- EX Special 命中並觸發 Quick Assist 後，下一位經 Quick Assist 或 Chain Attack 入場的 Agent 才會取得 Sheer Force Buff。
- Core F（M0–M5）最高 +18% Pan Yinhu 初始 ATK，最多 +540 Sheer Force，持續 25 秒。
- M6 額外 +6% 初始 ATK，最高上限 +720。
- 這與 Lucia 的固定 +900 不同，取決於 Pan Yinhu 的初始 ATK、Core Skill、Mindscape、入場順序與 25 秒覆蓋。

來源：
- Prydwen Pan Yinhu：https://www.prydwen.gg/zenless/characters/pan-yinhu
- Icy Veins Pan Yinhu：https://www.icy-veins.com/zenless-zone-zero/pan-yinhu-guide-best-builds
- Gachabase Pan Yinhu Release 2.1.0：https://zzz.gachabase.net/agents/1421/pan-yinhu/release/2.1.0/9117586

候選命破公式沒有 Pan Yinhu Sheer Force 欄位，也沒有 Lucia／Pan Yinhu 的隊伍方案切換。這不一定是單獨的數學錯誤，但代表目前的命破分數只對固定 Lucia 假設有效，不能拿去比較其他隊伍配置。

## 五、5% HP Buff 對 Sheer Force 的量級

若 `hp` 輸入是未套用 Lucia Ether Veil 的角色初始 Max HP，則 +5% Max HP 會額外增加：

`Δ Sheer Force = 0.1 × (0.05 × HP) = 0.005 × HP`

以候選三名 S 級命破角色的基準 HP 作純數值示例：
- HP 18,350 → 少算約 91.75 Sheer Force。
- HP 18,200 → 少算約 91.00 Sheer Force。
- HP 18,150 → 少算約 90.75 Sheer Force。

這些只是以候選輸入值計算的條件差，不代表已確認候選 `hp` 一定是 Buff 前面板；需先確認欄位契約。

## 六、修正前置條件

1. 將 `+900` 改正標示為 Lucia Darkbreaker Sheer Force，明示假設：Core F、初始 HP 24,000、Buff 已啟動。
2. 決定命破分數是固定 Lucia 隊伍指標，還是通用角色指標；若通用，需提供 Lucia／Pan Yinhu／無 Sheer Force 支援等方案。
3. 明確規定 `hp` 欄位是初始面板 HP 還是戰鬥中 Buff 後 HP，避免 5% HP 重複計算或漏算。
4. 將 Lucia 5% Ether Veil HP Buff 與 20 秒 Darkbreaker 分開處理；若按理論滿覆蓋簡化，UI 必須標示假設。
5. 加入 Pan Yinhu Core F +540、M6 +720 的條件向量，並測試 Quick Assist／Chain Attack 進場條件與 25 秒持續時間。
6. 查明 `cd +100` 固定暴傷的來源，並建立隊伍 Buff 契約。
7. 保持 Sheer DMG 不套用敵方 DEF 乘區；不要把 +900／+540／+720 改寫成 PEN Ratio 或 Flat PEN。

## 七、本輪判定

- F-104：+900 的正確術語與技能來源已修正；固定 +900 隊伍假設、Lucia 5% HP Buff、Buff 覆蓋與 `cd+100` 來源仍待驗證。
- 新增 F-119：命破分數目前固定假設 Lucia +900 Sheer Force，沒有替代支援／無支援方案，且 HP 輸入是否含 Lucia 5% 戰鬥 Max HP Buff 不明。
- 本輪未修改候選產品 HTML、評分公式、main、v70 FIX8 或 Google Sites。
