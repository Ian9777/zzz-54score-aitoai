# F-178｜影畫 M1 提示提前揭露 M2 效果的共通顯示門檻稽核（2026-12-18）

## 核對基準與保護界線
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- main HEAD：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 稽核分支核對前 HEAD：`c8fd2922b862bd686441c100888948e7f94f747e`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 本輪只讀靜態檢查；未修改產品 HTML、Builder、BAT、EXE；未操作 Google Sites、未發布；未接觸玩家資料。

## 一、發現摘要
`MINDSCAPE_STAT_SHIFTS` 中共有 38 個角色條目同時滿足：
- `minM: 1`
- `changes: {}`
- 繁中訊息包含 M1/M2 兩階段效果描述。

目前 `getEffectiveVariant()` 只在 `mVal >= mShift.minM` 時加入整段 `mShift.msg`，不會依 M1、M2 拆開訊息。因此只要角色達到 M1，UI 就會顯示同一段包含 M2 效果的完整訊息。

這是顯示條件粒度不足的共通問題；不是 38 個獨立公式錯誤。

## 二、38 個受影響角色
`roxy`、`robin`、`vivian`、`caesar`、`shunguang`、`remiel`、`velina`、`phoenix`、`kafka`、`yidhari`、`banyue`、`s_billy`、`lycaon`、`koleda`、`lighter`、`dialyn`、`nangongyu`、`norma`、`astra`、`yuzuha`、`lucia`、`chinatsu`、`zhao`、`nekomata`、`s11`、`evelyn`、`hugo`、`seed`、`orphie`、`cissia`、`pelois`、`sigrid`、`severian`、`grace`、`jane`、`alice`、`aria`、`promeia`。

## 三、程式路徑證據
1. 影畫表中上述條目均以 `minM: 1` 為觸發門檻，整段訊息包含 M1 與 M2 效果。
2. `getEffectiveVariant(agentId, variantIdx, mVal, wVal)` 取得 `mShift` 後，只有單一判斷 `mVal >= mShift.minM`。
3. 條件成立後直接將 `mShift.msg[currentLang]` 整段加入 `msgs`，沒有 M1/M2 子訊息或各自門檻。
4. 38 筆 `changes: {}` 不會改動任何面板欄位上限；因此這輪發現主要是訊息顯示條件，不應推論這 38 個角色的分數公式都漏算影畫數值。
5. F-177 耀嘉音是其中一個更嚴重的特例：M2 約 2,960 攻擊門檻不僅提前顯示，且根本沒有進入評分函式，已另立 F-177。

## 四、代表案例
- **知更鳥**：M1 的全隊 20% 無視防禦與 M2 的降全抗寫在同一段；M1 起便整段顯示。
- **凱撒**：M1 即時掛盾／降抗與 M2 攻拐增至 1,500 寫在同一段；M1 起便整段顯示。
- **耀嘉音**：M1 降全抗與 M2 攻擊滿拐門檻降低寫在同一段；M1 起便顯示 M2 約 2,960，且 F-177 已確認評分仍採 3,429。
- **萊卡恩**：M1 強化 E 失衡與 M2 失衡回能寫在同一段；M1 起便顯示 M2 效果。
- **格莉絲**：M1 普攻第四段全隊回能與 M2 降電抗寫在同一段；M1 起便顯示 M2 效果。

## 五、分類與限制
### 已確認程式靜態問題
- 38 個角色的 M1 觸發訊息包含 M2 效果描述，沒有按 M2 等級拆分顯示。
- 此問題屬影畫提示的條件判斷／文案顯示錯誤。

### 尚未確認
- 各角色 M1/M2 的實際遊戲機制與數值是否完全正確。
- 各角色 M2 是否應改動自身評分公式或僅影響隊伍模擬；須按角色公式與產品用途逐一判定。
- 本輪未執行瀏覽器影畫切換或遊戲內實測。

## 六、建議修正方向（本輪不執行）
- 將影畫訊息拆為 M1、M2 子訊息，分別依 `mVal >= 1`、`mVal >= 2` 顯示。
- 對 M3/M4/M5/M6 亦採相同的階段化結構，避免未解鎖效果提前顯示。
- 只在確認影畫改變面板門檻時才修改 `changes` 或評分公式；純實戰機制提升不應硬塞進面板欄位差值。
- 耀嘉音 2,960 攻擊門檻獨立依 F-177 先做外部數值核實，再決定公式修改。

## 七、驗收與狀態
- 新增已確認程式靜態顯示問題：1 類共通問題，涵蓋 38 個角色條目。
- 新增已驗證遊戲機制 Bug：0。
- 產品主程式 Diff：無。
- Google Sites：未修改、未發布。
- 下一步：檢查 `MINDSCAPE_STAT_SHIFTS` 以外的影畫 hooks／T 榜投資顯示是否也有 M1/M2 門檻共用或效果提前顯示，並抽查 M3/M4/M5/M6 的呈現條件。
