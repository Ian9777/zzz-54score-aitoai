# v71 支援角色 Buff 等級、Mindscape 與受益對象稽核（2026-12-17）

## 範圍與保護

- 候選產品：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 本輪只新增稽核文件；沒有修改產品 HTML、main、v70 FIX8、Google Sites、PR 合併狀態或玩家資料。

## F-129：潘引壺 +720 Sheer Force 被當成無 Mindscape 條件的預設值

**狀態：確認的配置假設缺漏，可能造成 M0–M5 分數高估。**

候選程式的潘引壺設定：
- label：`A級 0金（雲巋4+搖擺2）`
- reason：3,000 ATK 吃滿命破專屬 +720 Sheer Force
- 欄位沒有 Mindscape／Cinema 等級輸入，也沒有 M6 前提。
- score 將 3,000 ATK 視為 +720 已達標。

技能資料：
- M0–M5：滿核心技能時最高 540 Sheer Force。
- M6：額外 +6% ATK 轉換，最高 720 Sheer Force。
- 兩種 Mindscape 狀態都以 3,000 ATK 作為滿額門檻。
- EX Special 命中並觸發 Quick Assist 後，只有透過該 Quick Assist 或 Chain Attack 進場的下一名角色取得 Meridian Flow，持續 25 秒；不是全隊同時獲得。
- Additional Ability 的 Depleted Qi 還要求隊伍中有 Rupture 角色或同陣營角色，Touch of Death 命中後提供敵方受傷提高 20%，每次 10 秒刷新。

因此候選「A級 0金」與 +720 上限並列，但沒有 M6 條件，不能讓 M0–M5 玩家視為 +720 已滿。也沒有區分受益角色單一切入對象與隊伍全體。建議拆分 M0–M5／M6，並將 540／720 分開計分或標示。

來源：
- https://www.prydwen.gg/zenless/characters/pan-yinhu （Core Passive、M6、25 秒、受益角色與 Depleted Qi 條件）
- https://www.icy-veins.com/zenless-zone-zero/pan-yinhu-guide-best-builds （M0–M5 540、M6 720、3,000 ATK 門檻）

## F-130：賽斯護盾滿額 ATK 門檻 2,850 與技能倍率／上限不相符

**狀態：確認候選門檻缺乏技能公式支持。**

候選程式：
- benchmarkText：攻擊 2,850（護盾上限）
- 欄位標籤：局外攻擊力（決定護盾厚度）
- score 以 2,850 ATK 為滿分門檻。
- note 說核心技升滿即可提供 +100 異常精通與厚盾。
- 沒有顯示 Core Skill 等級、M1、隊伍槽位或盾牌實際受益者。

技能資料：
- Core Passive 文字 Lv.1：初始 ATK 的 40% 作為護盾，最高 3,000，持續 25 秒，每 10 秒觸發一次。
- Prydwen 評論中的滿級 Core 數值為初始 ATK 的 80%，同樣最高 3,000；故滿級時需要 3,000 / 0.8 = **3,750 初始 ATK** 才達護盾上限。若採 Lv.1 40% 則需 7,500 ATK。
- 護盾提供異常精通；滿級 Core 的增益為 +100，但只給實際受到該護盾的賽斯本人與被指定的隊友，不是全隊。
- EX Special 給賽斯自己盾；強化蓄力普攻／Assist Follow-Up 觸發 Quick Assist 時，給隊伍順序中賽斯前一位角色盾。這需要預先安排隊伍位置。
- Additional Ability 要求至少一名隊友與賽斯同屬性或同陣營；Chain Attack 或強化蓄力普攻命中才施加敵方全屬性異常積蓄抗性 -20%，持續 20 秒。
- 主要輪轉依賴 EX Special 消耗 80 Energy 取得 75% Resolve，再以強化蓄力普攻消耗 Resolve 觸發指定隊友 Quick Assist；ER 影響可用頻率。

因此 2,850 ATK 不是滿級 80% × 初始 ATK／3,000 護盾上限的滿額門檻。即使以 2,850 × 0.8，也只有 2,280 護盾。候選需要修正門檻或清楚定義 2,850 是何種非滿盾評估目標；同時需把「自己＋指定隊友」與「全隊」分開。

來源：
- https://www.prydwen.gg/zenless/characters/seth （Core Passive Lv.1、滿級 80%、+100 AP、25 秒、10 秒冷卻、指定隊友、輪轉與隊伍條件）

## F-131：妮可 40% DEF Shred 及 25% Ether DMG Buff 的短持續與隊伍資格未納入評分

**狀態：確認觸發條件與持續時間呈現缺漏；2.88 ER 權重仍待輪轉驗證。**

候選程式：
- reason 寫「強化特殊技與終結技提供最高 40% 減防與聚怪」。
- sub 將 ER 2.88 當作指定套裝＋6 號回能門檻。
- score 中 ER 權重高達 72%，但沒有敵人減防覆蓋率、隊伍屬性／陣營資格或 M2 回能欄位。

技能資料：
- Nicole Core Passive 的減防由強化子彈或 Energy Field 命中觸發，滿級可達 40%，持續只有 3.5 秒。
- Additional Ability 要求隊伍另一角色與妮可同屬性或同陣營；減防 Debuff 生效時，隊伍對該敵人另有 25% Ether DMG，亦只有 3.5 秒。
- M2 每次 Core Passive Debuff 觸發回復 5 Energy，每 15 秒一次。
- 減防覆蓋需要持續命中與重新施加，不能由面板 ER 直接推定為「完整覆蓋率」。
- Prydwen 明確提醒妮可減防 uptime 很低、需管理；與 Rupture 角色不協同，且減防會降低 PEN Ratio 的相對價值。

因此候選 40% 數值可作滿級技能上限，但需要標明技能等級與 3.5 秒時間窗；隊伍 Ether Buff 不是無條件，ER 2.88 亦不能直接等同 40% 減防覆蓋率。需將技能等級、隊伍資格、敵人命中、Buff uptime、M2 能量來源獨立表示。

來源：
- https://www.prydwen.gg/zenless/characters/nicole-demara （Core Passive、Additional Ability、M2、減防 uptime 及 Rupture／PEN 協同提醒）

## F-132：露西 +600 ATK 門檻與技能等級、觸發方式及持續時間未明示

**狀態：確認的前提／持續時間缺漏；2,500 ATK 是否正確取決於候選預設技能等級。**

候選程式：
- 以 2,500 局外 ATK 作為 +600 全隊攻擊 Buff 的滿額門檻。
- score 將 ATK 權重設為 52%、ER 36%、CR 12%。
- reason 說「開 E 即可提供全隊 +600」，未顯示技能等級與 Line Drive／Fly Ball 差異。
- 未列 M2／M6 對 Buff 觸發與延長的影響。

技能資料：
- Cheer On! 需 EX Special 後，守衛豬觸發爆炸才施加給全隊、Bangboo 與守衛豬。
- Buff 公式依 Special 等級變化；Prydwen 顯示 Lv.1 為 Lucy ATK ×13.8% +44，最高 +600。
- Line Drive 持續 10 秒，Fly Ball 持續 15 秒；重複觸發刷新。
- M2 讓 Chain Attack／Ultimate 也能施加 Cheer On!；M6 隊友 EX Special 觸發守衛豬爆炸可延長 Buff，最多延長至 30 秒。
- Prydwen 指出 600 ATK Buff 容易維持，但仍需實際 EX／爆炸觸發；M2、尤其 M6 會顯著改善 uptime。
- 因此 2,500 ATK 門檻只有在採用對應高等級 Special 倍率時才成立；候選沒有 Special 等級輸入，無法知道 2,500 是依哪個等級推得。不能直接判定門檻錯，但其假設不透明。

來源：
- https://www.prydwen.gg/zenless/characters/lucy （Cheer On! 公式、Line Drive／Fly Ball 時間、M2／M6 與 600 ATK 上限）

## F-133：盧西婭 +900 Sheer Force 門檻未標示技能等級及 20 秒 Darkbreaker 狀態

**狀態：確認的技能等級／Buff 狀態欄位缺漏；24,000 初始 HP 上限有技能資料支持。**

候選程式：
- 24,000 HP 被視為 +900 Sheer Force 滿拐。
- 沒有 Special Skill 等級欄位、Harmony 觸發狀態或 20 秒 uptime。
- 分數另將 ER 以 22% 權重納入，但沒有 Dream Points、技能使用頻率或輪轉時長模型。

技能資料：
- 使用任意 Harmony 會給全隊 Darkbreaker；Sheer Force 基礎 +12，之後依初始 HP 成長，24,000 初始 HP 達 +900 上限。
- Darkbreaker 持續 20 秒，重複觸發刷新。
- 角色另有 Ether Veil、20% DMG、30% CRIT DMG 等不同 Buff，觸發條件與時間窗不相同。
- Prydwen 的滿級技能資料將 24,000 HP 與 900 Sheer Force 上限連結；候選未顯示其技能等級前提。
- 因此 24,000 HP 可作指定技能等級下的上限門檻，但不能把它當成不依技能等級、永久生效的 +900 團隊 Buff。

來源：
- https://www.prydwen.gg/zenless/characters/lucia （Darkbreaker、20 秒、24,000 初始 HP 上限與其他團隊 Buff）
- https://www.icy-veins.com/zenless-zone-zero/lucia-profile-skills-mindscapes （Sheer Force 技能數值與狀態）

## F-134：浮波柚葉 3,000 ATK／171 AM 之外的隊伍資格、觸發及版本資料差異未處理

**狀態：確認條件欄位缺漏；Buff 數值需先鎖定遊戲版本。**

候選程式：
- reason 假設 0+1，局外 AM 171，進戰靠專武 +30 達 201，吃滿 200 天賦。
- 3,000 ATK 是團隊攻擊 Buff 門檻；ER 在 score 中占 8%。
- 沒有輸入隊伍是否含異常角色／同陣營、Tanuki Wish 是否已觸發或持續時間。

技能資料：
- Tanuki Wish 由 EX Special 或 Ultimate 命中敵人觸發，全隊 ATK Buff 與 15% DMG 持續 40 秒，重複觸發刷新；3,000 初始 ATK 達全額 ATK Buff。
- Additional Ability 要求隊伍有 Anomaly 角色或同陣營；Sweet Scare 生效後，AM 超過 100 的部分提升異常積蓄率與 Attribute Anomaly／Disorder DMG，最高 AM 200。
- 候選 171 局外 AM + 專武 30 的設計方向可對應 200 門檻，但需確認武器確為該專武與該版本效果。
- 目前檢索到的 Prydwen 資料記載 Tanuki Wish 上限 +600 ATK；Gachabase 3.4.3 beta 資料則記載上限 +1,200 ATK。兩者版本／資料狀態不同，不能混用；本輪不擅自判定哪一個是目前正式 live 值。
- 候選程式沒有標明採用版本，亦未把 40 秒 Buff、隊伍資格、Sweet Scare 觸發或 ER 8% 權重的循環依據寫清楚。

來源：
- https://www.prydwen.gg/zenless/characters/ukinami-yuzuha （Tanuki Wish、3,000 ATK、40 秒、AM 200 與隊伍資格）
- https://zzz.gachabase.net/agents/1411/yuzuha/beta/3.4.3/20286631 （3.4.3 beta 版本的 +1,200 ATK 數值；僅作版本差異線索，不當作正式 live 數值）

## 本輪判定摘要

| 編號 | 角色 | 核心問題 | 判定 |
|---|---|---|---|
| F-129 | 潘引壺 | +720 需要 M6，Buff 只給 Quick Assist／Chain 進場角色 | 確認配置假設缺漏 |
| F-130 | 賽斯 | 2,850 ATK 不能達滿級護盾 3,000 上限；+100 AP 只給盾牌持有者 | 確認門檻與受益對象問題 |
| F-131 | 妮可 | 40% DEF shred 僅 3.5s；Ether DMG 另有隊伍資格 | 確認觸發／uptime 缺漏 |
| F-132 | 露西 | +600 依技能等級；Line/Fly Ball 10／15s，M2/M6 改善 uptime | 確認前提未標示 |
| F-133 | 盧西婭 | +900 依技能等級，Darkbreaker 20s 刷新 | 確認前提未標示 |
| F-134 | 浮波柚葉 | 40s Buff 與隊伍條件未建模，Prydwen／3.4.3 beta ATK 上限資料不一致 | 條件缺漏＋版本待核 |

## 後續工作

1. 為每位角色加入或明確文件化技能等級、Mindscape、武器與套裝假設；沒有欄位時不得把高配條件默認為普遍基準。
2. 將全隊 Buff、指定受益角色 Buff、敵方 Debuff 分開。
3. 將觸發事件、持續時間、刷新方式、冷卻與隊伍資格分開。
4. 對 ER 權重建立戰鬥時間／能量循環向量，不再以固定線性分數假裝覆蓋率。
5. 先鎖定 ZZZ 版本與資料來源，再處理柚葉 +600／+1,200 的衝突。
6. 不在本輪直接修改產品 HTML。

## 本輪結論

新增 F-129～F-134。這些是候選產品模型的前提、條件或數值門檻缺口；不是遊戲內實測結果。F-130 為明確可計算的護盾門檻問題；F-129 為 M6 假設未顯示；其餘多數屬技能等級／觸發／uptime 未建模，不能全部一概稱作公式數值錯誤。
