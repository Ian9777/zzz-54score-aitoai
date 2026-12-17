# v71 支援角色耀嘉音／知更鳥團隊增益條件稽核（2026-12-17）

## 範圍與保護

- 候選產品：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 本輪只新增稽核文件，沒有修改產品 HTML、main、v70 FIX8、Google Sites、PR 狀態或玩家資料。

## F-135：耀嘉音 3,429 ATK／+1,200 ATK Buff 未明示 Core Skill Lv.7 與單一進場角色受益條件

**狀態：確認的技能等級與受益對象前提缺漏。**

候選程式：
- reason 寫「局外 3,429 攻即可吃滿 +1,200 攻擊拐」。
- 欄位包含 ATK、ER、CR、CD；沒有 Core Skill 等級、Idyllic Cadenza 狀態、隊伍成員類型或 Quick Assist／Chain Attack／Assist 觸發頻率。
- 3,429 × 35% ≈ 1,200，代表此門檻隱含採用 Core Passive Lv.7 的 35% 倍率；Lv.1 倍率只有 22%，同樣 3,429 ATK 不會達 +1,200。

技能資料：
- Core Passive 在 Idyllic Cadenza 狀態中，當其他隊員透過 Quick Assist、Chain Attack、Defensive Assist 或 Evasive Assist 進場，且耀嘉音消耗 Energy 釋放 Tremolo 攻擊時，耀嘉音與該名進場角色獲得 ATK Buff。
- Buff 等於耀嘉音初始 ATK 的 22%（Lv.1）至 35%（Lv.7），上限 +1,200。
- 持續 20 秒，重複觸發可延長至最多 30 秒。
- Buff 並非同一觸發事件下直接發給全隊每名角色，而是耀嘉音與符合進場條件的那一名角色。
- Additional Ability 還要求隊伍中至少有 Attack、Anomaly 或 Rupture 角色。

因此 3,429 ATK 門檻有數學依據，但僅對 Core Passive Lv.7 成立。候選沒有技能等級輸入，會讓低技能等級使用者被錯誤顯示為滿額；同時應將「下一位進場角色」與「全隊 Buff」分開描述，並考慮隊伍輪轉能否讓主要輸出角色在 Buff 時間內吃到效果。

來源：
- https://www.prydwen.gg/zenless/characters/astra-yao （Core Passive Lv.1、進場觸發、20 秒／最多 30 秒、受益角色）
- https://www.icy-veins.com/zenless-zone-zero/astra-yao-profile-skills-mindscapes （Core Passive Lv.7 35% 與隊伍資格）

## F-136：知更鳥 26,000 HP 防禦 Buff 缺少 Backstage Concerto 狀態與退出後延續時間

**狀態：確認的 Buff 狀態／持續時間欄位缺漏；26,000 HP 門檻有技能資料支持。**

候選程式：
- benchmarkText 寫 26,000 生命為滿拐。
- fields 有 HP、ER、CR、CD，沒有 Backstage Concerto 狀態、技能等級、觸發事件或狀態持續時間。
- reason 將生命與回能作為主要畢業條件，未區分 DEF Buff 與其他團隊效果。

技能資料：
- 知更鳥透過特定 Special 技能並切出／自動發動後進入 Backstage Concerto，持續 80 秒，重複觸發刷新。
- Backstage Concerto 期間，全隊取得 Guardian Aria DEF 增益：初始 HP 超過 16,000 後，每 1,000 HP 增加 80 DEF，最高 800 DEF；26,000 初始 HP 達上限。
- 知更鳥離開 Backstage Concerto 後，DEF Buff 還會額外持續 15 秒。
- 因此 26,000 HP 是 DEF 增益上限，不等於無條件永久全隊增益。它也不是直接攻擊力／傷害增益，除非隊伍成員本身的機制會以 DEF 轉換輸出。

候選應將 26,000 HP 定義為 Guardian Aria 的最大 DEF 門檻，並把 Backstage Concerto 觸發與持續時間分開；不宜把它簡化成全隊傷害滿拐。

來源：
- https://zzz.gachabase.net/agents/1661/robin/creator/3.4.12/20779791?lang=eng （Backstage Concerto 80 秒、Guardian Aria、26,000 HP 上限、退出後 15 秒）
- https://mobalytics.gg/zzz/builds/robin-build （Guardian Aria 的 HP→DEF 轉換及狀態條件）

## 本輪結論

- F-135：耀嘉音 3,429 ATK 門檻隱含 Core Passive Lv.7；Buff 每次觸發只給耀嘉音與該名進場隊友，持續 20 秒、最多延長至 30 秒。候選沒有技能等級／進場事件欄位。
- F-136：知更鳥 26,000 HP 是 Guardian Aria +800 DEF 上限；只在 Backstage Concerto 狀態生效，退出後延續 15 秒。候選未表達狀態／持續時間，且應避免稱作直接傷害滿拐。
- 兩項均為模型前提／狀態呈現缺口，並非已完成修復或遊戲內實測。
- 本輪只新增稽核文件，產品 HTML、main、v70 FIX8、Google Sites 與玩家資料均未修改。
