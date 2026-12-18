# F-198｜支援／擊破共用函式回能基準外部交叉驗證與 24 角色欄位一致性（2026-12-18）

## 核對基準
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 稽核分支：`audit/w0-custom-state-flow-2026-12-18`
- 本輪 main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- 本輪 audit 相對 main：ahead 56、behind 2（以 compare main...audit 結果為準）
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 前案：F-197 `docs/testing/2026-12-18-v71-support-defense-hidden-energy-score-audit.md`
- 本文件為唯讀稽核；未修改產品 HTML、Builder、BAT、EXE 或 Google Sites。

## 一、F-197 的 1.44 回能基準外部交叉核對

F-197 已確認 `makeSupportDefenseAgent(cfg)` 對「原始 fields 沒有 ER、且 discs 含搖擺爵士或月光騎士頌」的角色，新增回能欄位並以 1.44 作為欄位上限、預設值及 benchmark 目標；珂蕾妲是目前 24 個呼叫中唯一命中者。

本輪找到相互吻合的外部資料：
1. Gachabase 珂蕾妲 Lv.60 角色資料列出 Base Energy Regen = 1.2。
   - https://zzz.gachabase.net/agents/1101/koleda/release/3.2.0/18404427?lang=en-us
2. Swing Jazz 2 件套效果為 Energy Regen +20%。
   - https://zzz.gachabase.net/drive-discs/31600/swing-jazz/release/2.5.0/13184277?lang=en-US
3. Moonlight Lullaby 2 件套效果同樣為 Energy Regen +20%。
   - https://zzz.gachabase.net/drive-discs/33400/moonlight-lullaby/release/3.2.0/18404427?lang=en-US
4. Prydwen 珂蕾妲 3.2 配裝頁亦將 Swing Jazz／Moonlight Lullaby 列為可選 2 件套，並說明回能對 EX Special 使用與循環有幫助。
   - https://www.prydwen.gg/zenless/characters/koleda

數學交叉：
- 基礎回能 1.2 ×（1 + 20%）= 1.44。
- 因此程式以 1.44 作為「基礎回能加上任一 2 件套 +20%」的參考值，有外部資料支持；F-197 原先對 1.44 來源的疑問已縮小。
- 這仍不是本專案在遊戲內實機量測，也不能直接推廣成所有角色都固定有 1.2 基礎回能；角色本身基礎值與套裝條件必須個別確認。

## 二、1.44 目標與 6% 評分權重必須分開

外部資料支持「珂蕾妲基礎 1.2 + 2 件套 20% = 1.44」的數值來源，也支持回能有助於她的 EX Special 循環。

但外部資料沒有證明：
- 1.44 是所有珂蕾妲隊伍、武器、影畫與操作循環下的唯一最佳目標。
- 回能在 ZZZ 54 Score 的總評分中應固定占 6%。
- 1.44 以上的回能完全沒有價值，或 1.44 以下的收益可用線性比例表示。

主程式目前採用：
`res.pct = res.pct * (0.94 + 0.06 * clamp(ER / 1.44, 0, 1))`
這是本專案評分模型自行設定的 6% 權重，不是遊戲內「套裝 20%」或「傷害增加 6%」的換算。應保留為待驗證的模型設計，不可因 1.44 數值來源獲得外部支持，就連帶認定 6% 權重正確。

## 三、24 個共用函式角色欄位／進度條一致性掃描

以主程式 SHA `1923bfe9ea6e1d892a9ec2630f064ed207fd97db`，對 24 個 `makeSupportDefenseAgent({...})` 呼叫進行唯讀靜態掃描：
- 24/24 角色：每個原始 `fields[].maxVal` 都能對應 score bars 中同一 key 的 max；未發現欄位上限與進度條上限不一致。
- 24/24 角色：欄位 key 與 score bars 的對應未發現缺漏。
- 六名支援角色的基礎門檻與額外超額區間差異，已由 F-196 記錄；本輪不重複計算為新問題。
- 其餘角色在本輪檢查的欄位／bars 對應上未發現新增矛盾。

此掃描只排除「欄位 maxVal 與 bars max 不一致」這一類靜態問題，不代表 24 名角色的公式權重、遊戲循環、門檻文字、W0／影畫條件或合法 54 詞配置都已驗證。

## 四、更新後判定

已獲外部資料支持：
- 珂蕾妲基礎回能 1.2。
- 搖擺爵士與月光騎士頌 2 件套皆為回能 +20%。
- 1.44 可由 1.2 × 1.2 得出，作為套裝後的參考回能值具合理來源。

仍待驗證：
- 6% 評分權重是否符合珂蕾妲的實際循環收益。
- 1.44 是否應是珂蕾妲所有情境的評分目標。
- 其他角色是否應採用角色專屬基礎回能與循環門檻，而非共用常數。
- 遊戲內顯示值、套裝套用與實際循環的實機核對。

## 五、驗證狀態
- Repository／分支／主程式 SHA：完成。
- 24 個共用函式角色 fields／bars 對應掃描：完成（靜態）。
- 珂蕾妲基礎回能及兩種 2 件套效果外部交叉核對：完成（公開資料）。
- 1.44 數學來源：完成（1.2 × 1.2）。
- 6% 評分權重與實戰循環收益：未驗證。
- 遊戲內實機數值：未驗證。
- 瀏覽器實機測試：未進行。
- 產品 HTML／Builder／BAT／EXE：未修改。
- Google Sites：未操作、未發布。
