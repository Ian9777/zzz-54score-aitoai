# v71 全角色評分註冊與主詞條欄位追查紀錄（2026-12-15，校正版）

## 重要校正：撤回上一版「23 名角色缺少模型」結論

上一版用過窄的語法條件，只把 `AGENTS` 中「冒號後直接接 `{`」的角色算入，漏掉了以 `makeRuptureAgent(...)`、`makeSupportDefenseAgent(...)` 建立的角色。這是盤點方法錯誤。

本次重新按 `AGENTS` 的所有頂層角色鍵、工廠註冊迴圈及 `ORDER_KEYS` 逐一比對，結果為：

- `ORDER_KEYS`：60 個角色，60 個唯一 ID。
- `AGENTS` 直接定義：29 個角色（含手寫專屬模型及角色工廠呼叫）。
- `ATTACK_CONFIGS`：14 個角色，透過 `AGENTS[c.id] = makeAttackAgent(c)` 註冊。
- `ANOM_CONFIGS`：9 個角色，透過 `AGENTS[c.id] = makeAnomalyAgent(c)` 註冊。
- `A_RANK_AGENTS`：8 個角色，透過 `Object.entries(A_RANK_AGENTS)` 寫回 `AGENTS`。
- 四組來源合計 60 個唯一 ID，與 `ORDER_KEYS` 完全相符；**缺少註冊：0 名**，清單外多餘註冊：0 名。
- 四組來源間沒有重複 ID。

因此，上一版列出的 23 名「缺少模型」全部撤回；不能再把它們列為缺少模型，也不能再聲稱這些角色會因 `AGENTS[k]` 為 undefined 而導致篩選或啟動崩潰。

## 一、版本與核對基準

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 工作分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- PR：#8，Open／Draft／未合併
- 本次核對時 PR head：`0eb82c4a6f0dbe9321a5296d9d8b9c4041f819f8`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 主程式 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 主程式 fetch 長度：712,606 字元
- v70 FIX8：唯讀，未修改

## 二、全角色註冊覆蓋結果

| 註冊來源 | 角色數 | 註冊方式 |
|---|---:|---|
| `AGENTS` 直接定義 | 29 | 專屬物件、`makeRuptureAgent`、`makeSupportDefenseAgent` |
| `ATTACK_CONFIGS` | 14 | `makeAttackAgent` 工廠後寫入 `AGENTS` |
| `ANOM_CONFIGS` | 9 | `makeAnomalyAgent` 工廠後寫入 `AGENTS` |
| `A_RANK_AGENTS` | 8 | `Object.entries` 寫入 `AGENTS` |
| 合計唯一角色 | **60** | 與 `ORDER_KEYS` 60/60 完全對應 |

### 直接定義的 29 名角色

`miyabi`、`yixuan`、`shunguang`、`remiel`、`kafka`、`velina`、`sunbringer`、`claret`、`yidhari`、`banyue`、`s_billy`、`lycaon`、`koleda`、`qingyi`、`lighter`、`trigger`、`jufufu`、`dialyn`、`nangongyu`、`norma`、`roxy`、`rina`、`astra`、`yuzuha`、`lucia`、`chinatsu`、`caesar`、`zhao`、`robin`。

### 8 名 A 級模型

`nicole`、`lucy`、`soukaku`、`panyinhu`、`pulchra`、`piper`、`manato`、`seth`。

## 三、目前仍成立的主詞條 UI／資料模型問題

這項結論不受上述角色註冊校正影響，仍需處理：

1. `renderInputs()` 只迭代 `getVariant().fields`，建立各屬性的數值輸入框。
2. 角色模型的 `fields` 是聚合後的面板屬性輸入，不是 4／5／6 號位主詞條選擇器。
3. `applyLazyToValues()` 讀取 `d4`、`d5`、`d6`，將三個狀態合併成 `mainBonus`，再用通用進度比例調整各欄位。
4. 這個流程沒有把各槽位選項明確映射成對應屬性，也不能追溯某個面板數值來自哪一個主詞條。
5. 因此目前 UI 是「通用屬性數值輸入＋抽象主詞條加成」，不是逐槽位合法主詞條模型。

## 四、穿透與其他重要屬性

- `pen`：固定穿透值，已有多個角色欄位與公式讀取。
- `pen_p`：獨立穿透率欄位，先前靜態掃描只在麗娜欄位定義找到。
- `isPen5`：攻擊配置中的固定布林設定；至少佩洛伊斯、希格莉德配置為 true，表示 5 號位穿透率主詞條被固定折算為防禦係數。
- 減防、無視防禦、穿透值、穿透率不能合併成同一屬性。
- `imp`（衝擊力）已在部分角色欄位及公式中出現；仍需逐角色核對其來源、主詞條適用性及公式權重。

不能簡化成「完全沒有穿透率」；準確說法是：目前部分角色透過固定配置或少數獨立欄位處理，尚未形成全角色可追溯的主詞條來源模型。

## 五、角色模型註冊與公式正確性是兩個不同問題

本次只確認 60 名角色都有註冊到 `AGENTS`，不代表：
- 60 名角色的公式都正確；
- 所有 `variants` 都已逐一核對；
- 角色的技能、隊伍增益、抗性／防禦乘區都已完整；
- 角色詞條配置符合遊戲內合法槽位；
- 角色的基準面板與傷害結果已實測；
- 資料來源已取得官方或可信來源核實。

此外，`AGENT_ROLL_BREAKDOWNS` 是詞條分配／展示紀錄，不能取代角色公式或合法主詞條映射。

## 六、原先風險判斷的更正

上一版指出 `renderRoleFilters()`、`getFilteredAgents()` 可能因 23 名角色缺少 `AGENTS[k]` 而解參考 undefined。由於本次已證實 60 個 `ORDER_KEYS` 均有 `AGENTS` 註冊，**這個以「缺少模型」為前提的風險判斷撤回**。

目前沒有足夠證據把該問題列為已存在的啟動／篩選崩潰。仍可在後續測試中驗證角色清單與篩選功能，但不應把先前的推論當成已重現 bug。

## 七、下一步工作順序

1. 建立 60 名角色 × variant 的完整矩陣，逐一抽取欄位、模型工廠／專屬公式、score 讀取屬性與條件。
2. 對每個欄位標註來源類型：主詞條、副詞條、角色技能自拐、隊伍增益、裝備／音擎、固定假設或人工輸入。
3. 建立 4／5／6 號位合法主詞條對照表，並按角色／流派標示不適用選項。
4. 對穿透值、穿透率、減防、無視防禦、貫穿力分別建模，避免同名或相近概念混算。
5. 公式與資料來源核對完成後，再設計 UI 與獨立評分核心；目前不直接修改產品 HTML。

## 完成狀態

- [x] 重新核對 PR #8 與 canonical HTML SHA。
- [x] 重新抽取 60 名 `ORDER_KEYS`。
- [x] 修正解析方法，涵蓋直接物件、角色工廠呼叫及動態寫回 `AGENTS` 的來源。
- [x] 驗證 60/60 角色均有 `AGENTS` 註冊，無缺漏、無清單外多餘鍵、無跨來源重複 ID。
- [x] 撤回上一版 23 名角色缺少模型及其 undefined 風險結論。
- [x] 確認 UI 尚無逐槽位 4／5／6 號位主詞條選擇器。
- [x] 確認懶人主詞條仍以抽象加成處理。
- [ ] 完成 60 名角色 × variant 公式讀取矩陣。
- [ ] 完成主詞條／副詞條／技能／隊伍增益來源標註。
- [ ] 完成 4／5／6 號位合法主詞條資料表。
- [ ] 完成穿透相關屬性與貫穿力的分離驗證。
- [ ] 瀏覽器實機驗證角色篩選與各角色 variant 切換。
- [ ] 可信來源核實角色機制與面板基準。

## 保護聲明

本次僅修正工作分支中的診斷文件；沒有修改 canonical HTML、main、v70 FIX8、Google Sites、玩家資料、EXE 或正式發布版本。PR #8 維持 Open／Draft／未合併。
