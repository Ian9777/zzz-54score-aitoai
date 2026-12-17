# v71 擊破／防護角色轉換門檻與隊伍 Buff 稽核（2026-12-17）

## 範圍與保護

- 候選產品：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 本輪只新增稽核文件，沒有修改產品 HTML、main、v70 FIX8、Google Sites、PR 狀態或玩家資料。

## F-137：諾姆 88% 暴擊率被標成「極限滿額」，但 Core 轉換需 100% 初始暴擊率

**狀態：確認門檻不足；另有 Sheer Force 與隊伍 Buff 缺欄位。**

候選程式：
- benchmarkText：暴率 88%、暴傷 165%、攻擊 2,572、ER 1.92。
- score 暴率分母固定 88，達 88 即拿滿 35% 權重；note 只說 80%–88%。
- 沒有 Sheer Force 欄位，亦沒有 Tech Divide／En-Nah Barrage 的隊伍效果欄位。

技能資料：
- Core Passive Lv.7：初始 CRIT Rate 超過 50% 後，每 1% 額外初始暴率增加 1.7% CRIT DMG（上限 +85%）及 0.8% EX Special／Special／Ultimate Daze（上限 +40%）。兩項均需額外 50%，即初始暴率 100% 才封頂。
- 每 1 點 Sheer Force 轉換 +1.25 ATK，最高 +1,200 ATK；候選未輸入 Sheer Force，無法反映命破隊友 Buff 對諾姆自身攻擊的影響。
- Additional Ability 要求隊伍有 Attack／Rupture 角色或同陣營；命中敵人可疊 Tech Divide，每層 +3% Stun DMG Multiplier，最多10層，且增加敵人失衡時間2秒。
- En-Nah Barrage 期間全隊 +20% DMG，另有最高 +870 ATK；候選未表達啟動／持續狀態。
- Preheated Chamber 達80%後，下一次 Hat Trick 可將 Quick Assist 改為 Chain Attack；這是循環機制，不是固定 ER 線性輸出。

因此 88% 只能得到部分 Core 轉換，不應作為「100%極限」或封頂門檻。候選也把個人暴率評分與 Sheer Force 轉攻擊、敵方 Tech Divide、全隊 Barrage Buff 混在同一個未建模空間。建議暴率封頂設為100%，另列 Sheer Force 與團隊效果事件。

來源：
- https://www.prydwen.gg/zenless/characters/norma
- https://www.icy-veins.com/zenless-zone-zero/norma-profile-skills-mindscapes

## F-138：琉音 100% 暴率／衝擊轉換與 +40% 團隊 DMG Buff 缺少 Core Skill 等級及觸發條件

**狀態：確認技能等級前提與隊伍 Buff 缺漏。**

候選程式：
- benchmarkText 暴率100%、ER1.92；reason 說 Core 衝擊轉化在局外100%暴率封頂。
- score 權重暴率50%、攻擊15%、暴傷15%、ER20%。
- 沒有 Core Skill 等級、Positive Reviews、Customer Complaint、Paper 重擊命中或團隊 Buff 覆蓋時間。

技能資料：
- Core Passive Lv.1：初始暴率超過50%後，每多1%增加1.4 Impact，最高+100；以Lv.1倍率計，100%初始暴率只增加70 Impact，並未封頂。100%暴率達+100 Impact 是更高技能等級的假設，候選沒有技能等級欄位。
- Additional Ability 要求隊伍有 Attack／Rupture 角色或同陣營；EX Special／Ultimate 啟動後全隊獲得 Overwhelmingly Positive，+40% DMG、15秒。狀態期間再次使用EX／Ultimate，剩餘時間低於35秒時延長10秒。
- Core Passive 的 Paper 重擊命中會施加 Malicious Complaint；敵人失衡時額外延長2秒、Stun DMG Multiplier +15%，每次敵人失衡週期只能觸發一次。
- 琉音以 Positive Reviews 累積並消耗來將隊友 Chain Attack 升級成 Ultimate，需有至少90 Reviews；循環不能單靠1.92 ER推定。

因此100%暴率作為最大轉換門檻隱含高 Core Skill 等級；更重要的 +40% 全隊 DMG／15秒、隊伍資格與 Reviews 循環完全未進入候選評分。需將面板轉換、個人技能命中、全隊 Buff、敵人失衡 Debuff 分開。

來源：
- https://www.prydwen.gg/zenless/characters/dialyn
- https://zzz.gachabase.net/agents/1481/dialyn/release?lang=eng

## F-139：凱撒 170 Impact 被標為「滿盾」，且 +1,000 ATK Buff 未區分當前持盾角色

**狀態：確認說明／受益對象錯置；170 是建議面板，不是已證實的盾值封頂。**

候選程式：
- benchmarkText：Impact170（滿盾）。
- reason 稱護盾厚度完全看初始 Impact，6號衝擊＋震星2＋專武=170滿盾。
- 同段稱 +1,000 ATK 拐無需面板門檻；沒有隊伍資格、觸發事件或當前持盾者欄位。

技能資料：
- Core Passive 最高級護盾公式為 1,400% Base Impact +1,400；資料未列出「Impact 170 即盾值封頂」的上限。因此170應先視為候選配裝建議／Endgame stat，而非技能封頂值。
- Radiant Aegis 由 EX Special、Chain Attack、Ultimate 或 Retaliation 觸發；護盾持續90秒，護盾值由全隊共享，但實際裝備在當前場上角色。
- +1,000 ATK 與抗打斷只給當前護盾持有者；角色切換後護盾轉移，離開場上角色的技能／Swap-cancel傷害不會因為凱撒在隊伍中就自動取得該 ATK Buff。
- Additional Ability 要求隊友可用 Defensive Assist 或同陣營；Perfect Block、Retaliation、Defensive Assist 或 Basic Attack: Dead End 命中後，對7m內敵人施加 +25% DMG Taken，30秒。
- 因此「全隊盾值共享」與「單一場上持盾角色取得+1,000 ATK」是不同受益規則，不能混稱全隊攻擊拐。

建議把170從「滿盾」改為待驗證的配裝建議值；另以當前盾持有者與敵方Debuff狀態分別計算隊伍收益。

來源：
- https://www.prydwen.gg/zenless/characters/caesar （Core Passive、Radiant Aegis、Additional Ability、Endgame stat）

## F-140：波可娜的 Hunter's Gait／Binding Trap／M6 受益傷害類型沒有分開

**狀態：確認條件缺漏；現行「後台追擊＋山大王」不能代表完整支援價值。**

候選程式：
- benchmarkText：Impact168、CR55%、ATK2400。
- reason 稱後台持續失衡與觸發山大王4全隊暴傷拐。
- 沒有 Core Skill 等級、Hunter's Gait觸發、隊伍資格、Binding Trap、Mindscape或 Aftershock 以外傷害類型開關。

技能資料：
- Core Passive Lv.1：EX Special／Assist Follow-Up／Chain Attack／Ultimate 啟動 Hunter's Gait，Daze +15%、6秒；切出後若狀態仍在，會延續至波可娜重新上場。最高技能等級資料可達 +30% Daze，故候選若採+30%需明示技能等級。
- Additional Ability 要求隊伍有 Attack／Rupture 或同陣營；命中指定技能後對敵人施加 Binding Trap 15秒，所有單位對該目標的 Aftershock DMG +30%。
- M6 才讓 Binding Trap 從僅適用 Aftershock DMG 擴大到所有傷害類型；候選沒有 M6 欄位，不能把M6泛用增傷當作A級0金預設。
- 後台 Nightmare Shadow 需要 Hunter's Gait、Fang資源及隊友重擊 Special／EX命中觸發；每次消耗 Fang，並非無條件持續後台攻擊。
- 山大王4件套另需 Stun角色使用EX Special或Chain Attack，且裝備者暴率≥50%，提供全隊+30%暴傷15秒；同名套裝被動不疊加。

候選的55%暴率只表示可符合山大王門檻，並不代表Buff已觸發或全程覆蓋；而M6泛用增傷與M0 Aftershock專用增傷應分開呈現。

來源：
- https://www.prydwen.gg/zenless/characters/pulchra
- https://www.icy-veins.com/zenless-zone-zero/pulchra-profile-skills-mindscapes

## F-141：南宮羽缺少異常／失衡事件驅動的團隊傷害與積蓄增益

**狀態：確認團隊效果缺欄位；211 AM／410 AP配裝目標的技能等級前提待明示。**

候選程式：
- benchmarkText：AM211、AP410、ATK2259、PEN54。
- reason 說專武+30% AM、6號掌控與法厄同2件套達211局外AM。
- score 僅計 AM42%、AP33%、ATK17%、PEN8%；沒有 Impact、Vibrato、Abloom、團隊DMG或技能觸發欄位。

技能資料：
- Core Passive Lv.1：初始 AM 超過110後，每點增加1 Impact；因此211 AM對應+101 Impact（前提為211確為初始面板值）。
- Core Passive Lv.1：Basic Attack: Adorable Explosive Impact 或 EX Special 命中後，異常積蓄率 +17%、Daze +11%、全隊 DMG +13%，持續30秒；重複觸發刷新。技能升級後數值提升，候選未標示等級。
- 敵人失衡期間，Abloom／Disorder／施加異常會累積 Vibrato，最多4層；清除時依目標身上異常造成額外 Abloom DMG，倍率受層數影響。候選沒有隊伍異常來源、失衡窗口與 Abloom 觸發模型。
- Additional Ability 要求隊伍有 Anomaly 角色或同陣營；對失衡敵人的異常積蓄率提高，Chain Attack另有加成。
- M1 另有全屬性 RES -18% 40秒；這不是0+1預設，必須分開。
- Ultimate啟動 Ether Veil，給全隊 +50 ATK 30秒。

候選目前只把個人異常掌控／精通當作支援評分，漏掉她重要的30秒團隊傷害、異常積蓄與失衡Abloom條件。需把面板、Core等級、隊伍資格、敵人失衡／異常事件分開。

來源：
- https://www.prydwen.gg/zenless/characters/nangong-yu
- https://zzz.gachabase.net/agents/1511/nangong-yu/release/2.7.0/14422085?lang=eng

## F-142：洛克茜 3.12 ER／76% 暴率門檻隱含高 Core Skill 與專武戰鬥暴率，隊伍 Buff 事件未納入

**狀態：確認技能等級假設與團隊 Buff 缺欄位；3.12／76% 只在指定配裝條件成立。**

候選程式：
- label 0+1，專武飛月銀棺；reason 假設武器+60% ER、6號+60%、搖擺／月光2件效果，達3.12 ER。
- reason 另假設專武進戰+24% CR，故局外76%達戰鬥100%。
- score 把 ER34%、CR38%作為主要門檻，未呈現 Cleanse／Contamination／Windswept觸發與隊伍受益者。

技能資料：
- Core Passive Lv.1：初始 ER 高於1.2後，每0.01增加5 ATK與0.4 Impact，最高+480 ATK與+40 Impact；這是Lv.1值。候選的+960 ATK／+76.8 Impact等價於更高技能等級假設，卻沒有Core Skill等級欄位。
- Core Passive Lv.1 的 Cleanse／Contamination觸發後，依洛克茜暴率提供隊伍對應屬性與風傷的暴傷／Laceration增益，並持續50秒；候選將76%局外＋武器戰鬥+24%當成100%門檻，但沒有表示戰鬥狀態是否實際觸發、目標屬性及Armor／非Armor受益差異。
- Additional Ability 要求隊伍有 Attack、Rupture 或 Armorer；敵人 Windswept狀態下，對風傷及觸發Contamination的屬性傷害另有增益；EX Special提供50秒異常積蓄率增益。
- 3.12 ER可作指定滿級Core與裝備配置目標，不是通用角色面板硬門檻；76%局外CR只在候選指定專武確實提供+24%戰鬥暴率時成立。

來源：
- https://www.prydwen.gg/zenless/characters/roxy
- https://zzz.gachabase.net/agents/1621/roxy/creator/3.2.12/18533899?lang=en-US

## 本輪結論摘要

| 編號 | 角色 | 判定 |
|---|---|---|
| F-137 | 諾姆 | 88%暴率不能吃滿Core轉換；缺Sheer Force與隊伍增益 |
| F-138 | 琉音 | 100%暴率轉Impact隱含技能等級；缺+40%全隊DMG／15秒與循環 |
| F-139 | 凱撒 | 170 Impact不是已證實盾值封頂；+1,000 ATK只給當前盾持有者 |
| F-140 | 波可娜 | Hunter's Gait／Binding Trap／M6傷害類型差異缺漏 |
| F-141 | 南宮羽 | 缺30秒團隊DMG、異常積蓄、失衡Vibrato／Abloom條件 |
| F-142 | 洛克茜 | 3.12 ER／76% CR隱含高技能等級及專武條件；缺隊伍Buff觸發 |

以上為程式靜態檢查與技能資料比對，並非遊戲內實測。本輪未修改產品。
