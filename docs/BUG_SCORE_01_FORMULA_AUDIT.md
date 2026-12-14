# BUG-SCORE-01｜裝甲師暴率封頂公式稽核（v71 候選）

- 日期：2026-12-14（Asia/Taipei）
- 狀態：**已在 v71 預實測分支建立修正與回歸測試；等待獨立公式複核及遊戲實測，不是正式基準變更**
- 唯讀基準：Library `51_s_8_a_box_v70_FIX8.html`，735,315 bytes，SHA-256 `26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a`。FIX8 原件未修改。
- v71 候選來源：`shared/app/ZZZ54Score_v70_Source.html`，目前 Blob SHA `23a1e69779fafcc1ba55502124567f9ecd3083b4`，分支 `work/2026-12-14-v71-rebuild-v70.15-reference`。
- 來源原則：官方遊戲文字優先；本次可查到的具體數值佐證來自第三方攻略，需標為社群參考，不可冒充官方資料。

## 1. 問題與證據

FIX8 與 v71 候選原先都有兩組互相矛盾的資料：

| 角色／配置 | 面板基準 | 基準文字的戰鬥暴率 | 原程式加值 | 推導應用加值 |
|---|---:|---:|---:|---:|
| 挽晝 0+1、星之碑 4 件 | 129.3% | 201.3% | +44 | +72 |
| 克拉蕾 0+1、荊棘玫瑰 4 件 | 130.5% | 201.5% | +43 | +71 |

兩段程式都以 `p2 = min(1, max(0, (crBase - 100) / 100))` 計算第二次銳暴／裂傷機率，因此只有戰鬥暴率到 200% 才完全封頂。原本 +44／+43 會把封頂點推到面板 156／157，與基準文字的 201.3%／201.5% 不一致。

Claude 2026-12-13 獨立重算指出：挽晝面板 128.0 在原 +44 模型仍只有 99.0712%，而改以 +72 時達 100%；克拉蕾亦有相同型態。這個重算可以由公式獨立重現。

## 2. 加值拆解與外部佐證

### 挽晝：+72

- 核心技能：+40% CRIT Rate。
- 星之碑 4 件：+12% CRIT Rate。
- 專武 Dragonfire Mirage：+20% CRIT Rate。
- 合計：40 + 12 + 20 = **72**。

Prydwen 的 2026-12-04 更新頁在終局面板段落列出 Core +40%、Drive Disc 4 件 +12%、Signature +20%；HoyoBuild 亦列出專武 +20%、星之碑 4 件 +12%。Prydwen 同頁的技能簡述另有 +22% 字樣，與其 build／review 段落的 +40% 不一致，因此這仍需以遊戲內技能文字／實機確認，不能視為官方定論。

### 克拉蕾：+71

- Crimson Inscription 狀態核心技能：+30% CRIT Rate。
- 專武 Crimson Thirst：+25% CRIT Rate。
- 荊棘玫瑰 4 件、初始防禦達 1,800：+16% CRIT Rate。
- 基準防禦 2,980 已高於 1,800 門檻。
- 合計：30 + 25 + 16 = **71**。

Gachabase v3.2.0 Release Claret 角色資料記載 Crimson Inscription 狀態內 +30%；同版本 W-Engine 資料列 Crimson Thirst +25%；Gachabase v3.3.0 Release Thorned Rose 4 件記載初始 DEF 達 1,800 時 +16%。候選基準 DEF 2,980 已高於門檻，因此 +71 有跨版本遊戲資料鏈支持。Prydwen 摘要另列 +15%，與 release 資料及詳細段落不一致，保留為次要來源衝突。Gachabase 為第三方遊戲資料彙整，仍非實機驗證。

### 參考網址（第三方資料）
- Gachabase Sunbringer v3.4.0 Release（Eternal Day +40%）：https://zzz.gachabase.net/agents/1601/sunbringer?branch=release&cur=release_3.4.0_20966653&lang=en
- Gachabase Dragonfire Mirage v3.4.0 Release（CRIT Rate +20%）：https://zzz.gachabase.net/w-engines/14160/dragonfire-mirage/release/3.4.0/20966653
- Gachabase Monument of the Star v3.4.0 Release（4 件 +12%）：https://zzz.gachabase.net/drive-discs/34300/monument-of-the-star/release?lang=en
- Gachabase Claret v3.2.0 Release（狀態內 +30%）：https://zzz.gachabase.net/agents/1611/claret/release/3.2.0/18761130
- Gachabase Crimson Thirst v3.2.0 Release（CRIT Rate +25%）：https://zzz.gachabase.net/w-engines/release/3.2.0?lang=en
- Gachabase Thorned Rose v3.3.0 Release（初始 DEF 1,800 時 +16%）：https://zzz.gachabase.net/drive-discs/34200/thorned-rose/release?lang=zh-en

- Prydwen Sunbringer（2026-12-04）：https://www.prydwen.gg/zenless/characters/sunbringer
- HoyoBuild Sunbringer：https://hoyobuild.com/en/zzz/characters/sunbringer
- Prydwen Claret（2026-12-02）：https://www.prydwen.gg/zenless/characters/claret
- Icy Veins Claret：https://www.icy-veins.com/zenless-zone-zero/claret-guide-best-builds

## 3. v71 候選已實作的修改

只修改 v71 候選分支，不改 v70 FIX8、不改 main：

- 挽晝模型與提示加值：`+44 → +72`。
- 克拉蕾模型與提示加值：`+43 → +71`。
- 兩角色的提示門檻：`effCr < 198` 改為 `effCr < 200`，避免 198–199.9% 被誤報為已達 200% 封頂。
- 保留基準文字、角色防禦／穿透參數、傷害乘區及 54 詞資料不變。
- `lastModelPct` 改為保存完整浮點模型值，不再先四捨五入到小數一位；只有畫面標示格式化為一位小數。Box／JSON／分享保存的 `modelPct` 因此保留原始精度。
- 桌面 payload 標記為 `version: 'v71-candidate'`、`schemaVersion: 2`；這是候選存檔標記，正式發版前仍需鎖定最終 schema。
- 新增 `tools/qa/test_bug_score_01.py`，測試兩個角色的封頂邊界及來源碼加值。

## 4. 獨立公式回歸數值

固定其他屬性，使用原始公式的兩段 Laceration 乘區計算：

| 角色 | 面板暴率 | 新候選模型相對基準 |
|---|---:|---:|
| 挽晝 | 127.9% | 99.94% |
| 挽晝 | 128.0% | 100.00% |
| 挽晝 | 128.1% | 100.00% |
| 挽晝 | 129.3% | 100.00% |
| 克拉蕾 | 128.9% | 99.94% |
| 克拉蕾 | 129.0% | 100.00% |
| 克拉蕾 | 129.1% | 100.00% |
| 克拉蕾 | 130.5% | 100.00% |

這證明修正後的數學模型符合「戰鬥暴率到 200% 後第二次判定封頂」的設定；不證明遊戲內部倍率或角色技能描述已實測正確。

## 5. 驗收界線

已完成：
- 靜態確認兩處舊加值只出現在挽晝／克拉蕾對應變體。
- 修改只在 v71 候選分支；v70 FIX8 唯讀。
- 兩個 inline JavaScript 區塊以 V8 語法編譯通過。
- 以獨立 Python 數學計算重現新模型的 127.9／128.0／128.1／129.3 及克拉蕾對應邊界。
- 已新增可重跑的 Python regression test。

尚未完成：
- 尚未在 Windows／真實瀏覽器啟動 v71 候選。
- 尚未於遊戲內確認實際戰鬥暴率、增益條件與 200% 上限。
- 尚未完成合法 54 詞重新分配測試。
- 尚未由非實作者獨立複核兩角色加值；Gachabase release 資料已補強外部依據，但仍需遊戲內實機確認。
- 尚未核准是否將此公式作為 v71 新基準。

## 6. 回退與版本規則

- 只回退 v71 分支此檔案的 commit 即可；FIX8 原件不動。
- 若獨立複核推翻 +72／+71，應在 v71 分支另開修正，不可回寫 FIX8。
- 公式一旦核准，須同步更新公式卡、回歸測試、版本 manifest 與變更說明；不可只改程式碼。
