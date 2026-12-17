# v71 支援角色隊伍 Buff 條件稽核（2026-12-17）

## 範圍與基準

- Repo：`SRVSZiwei/zzz-54score-aitoai`
- 候選產品 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 HTML Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 本輪對照：候選程式角色定義、角色技能文字及 Prydwen 於 2026-12-02 更新的角色資料頁。
- 僅新增稽核紀錄；沒有修改產品 HTML、main、v70 FIX8、Google Sites、玩家資料或既有正式決策。

## F-125：麗娜 72% PEN Ratio 門檻未完整表達 Potential 團隊 Buff 與部署條件

**狀態：確認的模型欄位／Buff 條件缺漏。**

候選程式：
- 角色設定為 0+1（月光4＋河豚2），reason 寫明 3.1 Potential Awakening +1.6% PEN Ratio，局外 72% 達到 30% 團隊 PEN Ratio。
- score 以 PEN Ratio 55%、AP 20%、ATK 15%、ER 10% 加權。
- 72% 達標提示只說明「30% 團隊穿透拐」，沒有提示 Potential Awakening 同時提供的團隊 ATK／DEF Buff，也沒有表示它們與 Bangboo 部署狀態綁定。

外部技能資料顯示：
- Core Passive：全隊 PEN Ratio = Rina PEN Ratio ×25% +12%，上限 30%。
- Potential Awakening：在 Core Passive Buff 生效時，每 1% Rina PEN Ratio，隊友獲得 8 ATK 與 6.5 DEF，最高 576 ATK／468 DEF。
- 這些 Buff 只在 Drusilla 與 Anastella 部署時存在；一般部署持續時間有限，M1 可額外延長 5.5 秒，EX Special／Chain／Ultimate 的 Spotless 狀態可協助維持部署。
- Prydwen 同時指出即使開啟 Potential，仍可能依賴 M1 才較容易維持完整 Buff。

因此，72% 作為穿透 Buff 封頂門檻有依據，但不能將它描述成無條件、永久的完整團隊收益。現有 score 沒有獨立表示 +576 ATK／+468 DEF、部署 uptime、M1 與 Spotless 維持條件。

來源：
- https://www.prydwen.gg/zenless/characters/rina （Core Passive、Potential、M1、Bangboo 部署及 Spotless 說明）
- https://hoyobuild.com/en/zzz/characters/rina （72% PEN Ratio 配裝門檻及 Buff 維持說明）

## F-126：照的 27,000 HP／40% 團隊增傷缺少隊伍條件與 Ether Veil 狀態

**狀態：確認的條件模型缺漏。**

候選程式：
- reason 寫「核心技 40% 全隊增傷在局外 27,000 生命封頂」。
- score 以初始 HP 27,000 作主要門檻，未輸入隊伍角色類型或 Ether Veil 狀態。
- notes 在 HP 達 27,000 時直接顯示「已吃滿全隊 40% 增傷」。

技能資料顯示：
- Additional Ability 需要隊伍中另有 Attack、Anomaly 或 Support 角色。
- 照必須處於任意 Ether Veil 中，才會啟動全隊 DMG Bonus。
- 初始 HP 超過 15,000 後，每額外 400 初始 HP 增加 1% DMG Bonus，最高 40%，27,000 初始 HP 達上限。
- Ether Veil 本身需要累積 Frostbite Points 並透過技能／切入觸發；Buff 並非只要面板 HP 達標就永久存在。
- Core Passive 的 Wellspring 另提供全隊 +5% Max HP 40 秒及 +100 ATK 50 秒，這些與 40% DMG Bonus 的條件、持續時間不同。

所以 27,000 HP 門檻本身正確，但「達標＝全隊 40% 永久生效」不成立。應分開記錄面板上限、隊伍資格、Ether Veil uptime 及其他獨立 Buff。

來源：
- https://www.prydwen.gg/zenless/characters/zhao （Core Passive、Additional Ability、Ether Veil 條件及持續時間）

## F-127：蒼角 +1,000 ATK 不是全隊同時取得的無條件 Buff

**狀態：確認的受益對象／觸發條件表達缺漏。**

候選程式：
- reason 寫「展旗直接提供 +1,000 攻擊與冰屬性增傷」。
- score 以局外 ATK 2,500 為 +1,000 ATK 滿拐門檻，並以 ATK 58% 權重評分。
- reason 未交代 Vortex 消耗、Quick Assist／Chain Attack 傳遞與受益角色限制。

技能資料顯示：
- Fly the Flag 會給蒼角自身依初始 ATK 計算的 ATK Buff；消耗 Vortex 時該 ATK Buff 加倍，上限 1,000。
- Buff 可傳遞給由 Fly the Flag 觸發的 Quick Assist 或 Chain Attack 切入的角色，並刷新持續時間；這不是全隊每名角色同時獲得 +1,000 ATK。
- Additional Ability 另有隊伍同屬性或同陣營條件；消耗 Vortex 的 Fly the Flag 才提供冰傷相關團隊增益。
- Prydwen 說明 +1,000 ATK 的受益對象是單一切入 Agent，而非全隊所有隊員。

所以 2,500 ATK 作為「Vortex 消耗時 +1,000 ATK」的建議門檻可成立，但必須把受益對象與 Vortex／傳遞條件明確寫出；否則會高估多輸出隊的整隊 ATK Buff。

來源：
- https://www.prydwen.gg/zenless/characters/soukaku （Core Passive、Additional Ability、Vortex 與 Buff 傳遞說明）
- https://zzz.gachabase.net/agents/1131/soukaku/release/3.2.0/18860645?lang=en （Blade Banner 技能條件）

## F-128：橘福福的 Core Buff 與山大王四件套 Buff 缺少觸發／持續時間分層

**狀態：確認的條件呈現缺口；配裝門檻仍需完整輪轉測試。**

候選程式：
- reason 將 3,400 ATK 的 Core 全隊暴傷加成與山大王四件套 ≥50% CRIT Rate 條件並列。
- notes 僅判斷 ATK 是否達 3,400、CR 是否達 50%，沒有記錄實際觸發狀態或 Buff uptime。
- score 以 ATK 38%、CR 24%、CD 14%、Impact 19%、PEN 5% 加權。

技能／裝備資料顯示：
- Core Passive 的 Tiger's Roar 需橘福福累積至少 100 Might，Hu Wei 命中敵人，且橘福福不在前台時發動 Aftershock Chain Attack；團隊 Buff 持續 30 秒，重複觸發刷新。
- Core Buff 的全隊 CRIT DMG 依初始 ATK 成長；3,400 ATK 是額外增益達上限的門檻，不能僅憑面板達標就視為已觸發。
- 山大王四件套是另一個獨立 Buff：Stun 角色使用 EX Special 或 Chain Attack 時觸發，基本 +15% 全隊 CRIT DMG；裝備者 CRIT Rate ≥50% 再增加 +15%；持續 15 秒，重複觸發刷新。同名被動不能疊加。
- 因此 Core 的 30 秒 Tiger's Roar 與 Drive Disc 的 15 秒效果是兩個不同事件、不同時間窗；也不能把山大王的 50% CR 門檻當成永久面板 Buff。

本次確認的是程式未把兩種 Buff 的觸發與 uptime 分開表達，不是判定 3,400 ATK 或 50% CR 門檻本身錯誤。

來源：
- https://www.prydwen.gg/zenless/characters/ju-fufu （Core Passive、Might、Aftershock Chain Attack、Tiger's Roar 條件）
- https://www.prydwen.gg/zenless/disk-drives （King of the Summit 4 件套觸發條件、15 秒持續時間及不疊加規則）

## 本輪數值／條件核對摘要

| 角色 | 候選門檻 | 核實結果 | 未表達的條件 |
|---|---:|---|---|
| 麗娜 | 72% PEN Ratio | 穿透 Buff 封頂門檻有依據 | +576 ATK／+468 DEF、Bangboo 部署 uptime、M1／Spotless |
| 照 | 27,000 初始 HP | 40% DMG Bonus 上限有依據 | 隊伍角色類型、Ether Veil 啟動及 uptime |
| 蒼角 | 2,500 ATK | Vortex 消耗時可達 +1,000 ATK | 只傳給切入角色、Quick Assist／Chain 條件、同屬性／陣營條件 |
| 橘福福 | 3,400 ATK、50% CR | 兩個門檻各有機制依據 | Core 30 秒觸發與山大王 15 秒觸發須分開 |

## 後續工作

1. 把支援角色各項團隊 Buff 拆成「面板門檻、觸發事件、受益對象、持續時間、隊伍資格、疊加規則」六個欄位核對。
2. 繼續檢查耀嘉音、露西、妮可、賽斯、盧西婭、潘引壺、橘福福及其他支援角色的同類問題。
3. 不把技能等級、Mindscape、Potential、武器／套裝條件默認成所有玩家都擁有；候選建議需清楚標示配置前提。
4. 待分數語義確認後，再決定是否將個人養成分數與隊伍 Buff 評估拆開。

## 本輪結論

新增 F-125～F-128。這四項是條件／模型呈現缺口，不代表已完成產品修復，也不代表所有相關數值已在遊戲內實測。本輪只新增稽核文件，產品 HTML、main、v70 FIX8、Google Sites 及玩家資料均未修改。
