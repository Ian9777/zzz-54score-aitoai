# v71 支援／防禦角色評分與能量回復模型稽核（2026-12-17）

## 範圍與保護

- 候選 HTML：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 稽核分支：`audit/v71-formula-field-gaps-2026-12-16`
- 程式家族：`makeSupportDefenseAgent(cfg)`，以及 24 個呼叫點。
- 本輪只新增稽核文件；未修改產品 HTML、評分公式、main、v70 FIX8、Google Sites 或玩家資料。

## 一、Support/Defense 公式覆蓋盤點

候選程式共有 24 個 `makeSupportDefenseAgent()` 呼叫點。逐一比對各角色 fields 與 score(v)：
- 24/24 角色的欄位都有在各自 score 函式中被讀取，沒有發現「UI 有欄位但完全不進分數」的直接漏接。
- 其中 15 名角色的 score 直接使用 ER；其他角色沒有 ER 欄位或未把 ER 放進 score。
- 這只能證明欄位接線存在，不代表權重、門檻、Buff 覆蓋率或遊戲收益已經驗證。

## 二、F-107 深入核對：珂蕾妲 ER wrapper

### 實際套用條件

`makeSupportDefenseAgent()` 的 wrapper 規則：
1. 角色原始 fields 沒有 `er`；
2. discs 包含「搖擺爵士」或「月光騎士頌」；
3. 符合時自動加入 ER 欄位，預設門檻 1.44；
4. 最後將原始 score 乘上 `0.94 + 0.06 × clamp(ER / 1.44, 0, 1)`。

24 個呼叫點中，**只有珂蕾妲**符合「原始 fields 沒 ER + 指定套裝」兩條件。其餘角色不是已有 ER 欄位，就是沒有指定套裝。

### 珂蕾妲基礎 ER 與套裝值

- Lv.60 珂蕾妲基礎 Energy Regen = 1.2/s。
- 候選指定「震星迪斯科 4 + 搖擺爵士 2」；搖擺爵士 2 件提供 +20% Energy Regen。
- 因此 1.2 × 1.2 = 1.44/s。**1.44 的預設值本身有數值依據**，不是錯誤常數。

來源：
- Honey Hunter Koleda 3.2 base stats：https://zzz.honeyhunterworld.com/1101-char/?lang=EN&ver=3_2_0
- Gachabase Koleda 3.2：https://zzz.gachabase.net/agents/1101/koleda/release/3.2.0/18404427?lang=en-us
- Gachabase Swing Jazz：https://zzz.gachabase.net/drive-discs/31600/swing-jazz/release/3.3.0/20245314?lang=en

### F-122：珂蕾妲 ER 被轉成 6% 直接評分加權

**狀態：確認存在非技能公式的評分權重；是否屬產品預期的「養成完整度權重」需負責人／規格確認。**

珂蕾妲原始 score：
`0.50 × Impact + 0.20 × ATK + 0.15 × CR + 0.15 × CD`
（各欄先按 maxVal 歸一化，Impact 封頂 194。）

Wrapper 再乘：
`0.94 + 0.06 × clamp(ER / 1.44, 0, 1)`

結果：
- ER=0：總分乘 0.94。
- ER=0.72：總分乘 0.97。
- ER=1.44：總分乘 1.00。
- ER≥1.44：不再增加。

這個 6% 不是珂蕾妲技能中的「傷害 +6%」或「失衡 +6%」效果。ER 增加被動能量恢復；珂蕾妲可用 EX Special 造成大量 Daze，ER 因此會影響技能資源／循環及 Daze 頻率，但不能在沒有輪轉模型時直接視為 6% 角色傷害或固定 6% 總養成價值。

珂蕾妲 M2 另有 EX Special 命中回復 60 Energy、每 45 秒一次；這是獨立的能量來源。候選目前沒有 M2 開關或與 ER 的循環計算。其 3.2 Potential Awakening 是依隊伍 Armorer／非 Armorer 分別提供 Laceration DMG／CRIT DMG，與 ER wrapper 無關。

來源：
- Prydwen Koleda（EX Special 與 M2）：https://www.prydwen.gg/zenless/characters/koleda
- Gachabase Koleda 3.2 Potential 與 M2：https://zzz.gachabase.net/agents/1101/koleda/release/3.2.0/18404427?lang=en-US
- Prydwen Energy Regen 定義：https://www.prydwen.gg/zenless/guides/agents-attributes
- Prydwen Koleda build notes（ER 對 EX Special 資源及 Daze 循環的用途）：https://www.prydwen.gg/zenless/characters/koleda

### 額外 UI／配裝契約不一致

珂蕾妲 reason 明確寫「副詞條無衝擊力與回能」，且 54 詞配置全分配給雙暴、攻擊與小攻穿透；這與 wrapper 額外加入一個 ER 欄位並把 ER 納入分數的呈現容易產生誤解。
- 1.44 來源是基礎 1.2 × 搖擺爵士 2 件 +20%，不需要副詞條。
- 若 ER 欄位代表「套裝後面板 ER」，應標示它是基礎／套裝固定值，而非讓玩家誤以為需要副詞條補 ER。
- 若欄位允許輸入不同 ER，需說明是更換套裝、主詞條、武器或其他來源所致，並同步處理套裝選擇與其他欄位。

## 三、ER 在其他支援角色分數中的使用

目前其他角色各自將 ER 直接放入線性權重或獨立轉換，例：
- 琉音：20% 權重，目標 1.92。
- 諾姆：20%，目標 1.92。
- 洛克茜：34%，目標 3.12（角色專屬轉換敘述）。
- 麗娜：10%，目標 2.16。
- 耀嘉音／盧西婭／千夏／照：各 22%，目標分別 2.40／2.16／2.60／1.92。
- 知更鳥：18%，目標 1.92。
- 妮可：72%，目標 2.88。
- 露西：36%，目標 2.50。
- 蒼角：30%，目標 2.16。
- 潘引壺：28%，目標 2.16。
- 賽斯：25%，目標 2.04。
- 浮波柚葉：8% 加成，目標 2.16。

以上百分比是候選程式的 score 權重，不是遊戲技能的傷害／Buff 百分比。部分 ER 影響角色循環與 Buff 覆蓋，部分角色有特定轉換；但候選沒有統一的戰鬥時長、能量來源、技能成本、輪轉／覆蓋率模型。因此不能將不同角色的 ER 權重當成可跨角色比較的遊戲收益。

## 四、F-123：支援角色的 ER 權重缺少共同計量基準

**狀態：確認規格／模型可解釋性缺口；尚不能判定所有個別權重都錯。**

- 相同的 20% ER 權重，在不同角色可能代表不同技能循環收益。
- 妮可 ER 權重 72%，露西 36%，耀嘉音等 22%，沒有在程式或文件中提供統一的推導方式。
- ER 是每秒能量恢復，不等於固定比例傷害；角色技能消耗、EX 特殊技收益、回能觸發條件、後台／前台時間、M2／專武等都會改變其價值。
- 若本產品定位是「角色個別養成完整度分數」，權重可作設計型 heuristic，但必須明確標記不是傷害模擬，並保存權重依據。
- 若定位是「角色／隊伍收益比較」，需建立戰鬥時間、技能成本、能量來源、Buff uptime 及隊伍輪轉模型；單一 ER 權重不足以支撐跨角色比較。

## 五、F-124：隊伍 Buff 門檻與個人分數的邊界尚未定義

支援角色的 score 中有不少門檻實際對應隊伍 Buff，而非角色自身傷害，例如：
- 麗娜 72% PEN Ratio → 30% 全隊穿透 Buff。
- 露西 2,500 ATK → +600 全隊 ATK。
- 蒼角 2,500 ATK → +1,000 ATK。
- 潘引壺 3,000 ATK → +720 Sheer Force（命破專屬）。
- 耀嘉音 3,429 ATK → +1,200 ATK。
- 盧西婭 24,000 HP → +900 Sheer Force。
- 照 27,000 HP → 全隊 40% DMG Buff。
- 橘福福 3,400 ATK／50% CR → 其 Core／套裝支援條件。

候選 score 主要把門檻達成程度加權成一個角色分數；沒有把隊伍中主 C、屬性、Buff 生效時間、重疊來源與實際傷害佔比輸入模型。因此分數較接近「指定配裝／指定隊伍假設下的支援者養成門檻完成度」，不等於隊伍總傷害或全隊收益排名。

本輪只確認此模型邊界，未逐條重新驗證上述每個角色技能數值；其數值與適用條件仍須各自核實。

## 六、修正前置條件

1. 專案決定 Support/Defense 分數的正式語義：個人傷害、支援門檻完成度、養成完整度，或隊伍實戰收益；不得混用。
2. 對珂蕾妲決定 ER 欄位是固定套裝值／可變面板輸入／輪轉評估；不得把 ER 直接稱為傷害加成。
3. 若保留珂蕾妲 6% 權重，文件必須標明它是設計型養成分數權重，並說明推導依據；否則移除或以可測量的 Daze／EX Special 循環模型取代。
4. 對 15 名使用 ER 的角色逐一核實 ER 目標、技能成本、Buff uptime、武器／套裝條件及權重。
5. 將「角色自身分數」與「隊伍 Buff 貢獻」分開展示，避免把 +600 ATK、+30% PEN Ratio、+900 Sheer Force 等團隊效果直接等同角色自身傷害。
6. 建立支援角色測試向量：低 ER／目標 ER／超過門檻、M0／關鍵 Mindscape、專武／非專武、Buff 觸發／未觸發、短／長戰鬥時間。
7. 不在本輪直接修改產品分數或 UI；待模型語義與正式依據確認後再建立可回退修正分支。

## 七、本輪結論

- F-107：wrapper 仍只套用珂蕾妲；1.44 ER 預設值可由基礎 1.2 × 搖擺爵士 2 件 +20% 解釋。修正舊稽核中「ER 欄位無依據」的說法。
- F-122：珂蕾妲 ER 被轉成 6% score 乘數，沒有對應的直接傷害／失衡固定百分比技能效果；屬未證明的 heuristic 權重，需確認產品分數語義。
- F-123：多名支援角色使用不同 ER score 權重，未見共同推導或輪轉模型；屬模型規格缺口，不能逕稱各權重都錯。
- F-124：支援角色隊伍 Buff 門檻被壓成個人分數，未明確區分自身養成與團隊收益；需明確定義分數語義。
- 本輪只新增稽核文件，未修改候選產品 HTML、main、v70 FIX8、Google Sites 或玩家資料。
