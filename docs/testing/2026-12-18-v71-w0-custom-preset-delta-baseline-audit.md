# F-169｜W0 自訂音擎差值未依角色專武基準計算（2026-12-18）

## 分類與嚴重度

- 分類：W0 數值建模／可能造成錯誤評分
- 優先級：高；應先於產品修正前完成完整音擎差值重算
- 狀態：最新 main 靜態程式核對＋外部 Lv.60 音擎資料交叉檢查；尚未遊戲內實測
- 本輪基準 main HEAD：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- v70 FIX8 唯讀；沒有修改產品 HTML、Builder、BAT、EXE、Google Sites 或玩家資料。

## 根因

目前自訂音擎面板的標題／提示明確把輸入定義為「相對 0+1 專武的局外數值差」，但 `W0_CUSTOM_PRESETS` 對每把音擎只保存一份全域 `deltas`，再按職業提供給該職業所有角色。

問題在於比較基準是「各角色自己的專武」，不是同職業共用一把基準武器。即使兩把替代音擎的主副屬性相同，對不同角色的專武差值也可能不同；若武器主屬性、基礎攻擊力不同，更不能用同一組固定差值套用整個職業。

`getEffectiveVariant()` 只按目前角色欄位套用這份全域 delta，沒有根據 `agentId` 計算替代音擎與該角色專武的差異。這會同時造成：
- 差值不存在於角色欄位時，預設被選取但沒有任何分數變化。
- 差值 key 存在時，也可能套入不屬於該角色的數值，造成分數高估或低估。
- 零差值可能只對該武器原本的專屬角色成立，不能推廣到整個職業。

## 已交叉核對的具體案例

### 案例 A：琉音（Dialyn）選擇擊破自訂音擎

最新 main 中琉音的欄位為 `cr, atk, cd, er`，沒有 `imp` 欄位。

| 音擎 | Lv.60 基礎攻擊力 | Lv.60 主屬性 |
|---|---:|---|
| 琉音專武「昨夜來電」 | 713 | 暴擊率 24% |
| 「索魂影瞳」 | 713 | 暴擊率 24% |
| 「燃獄齒輪」 | 684 | 衝擊力 18% |

目前程式資料：
- `spectral_gaze` 設為 `cr: 12`。但它與琉音專武在 Lv.60 基礎攻擊力及暴擊率主屬性相同；以本工具「局外面板差」的比較口徑，這兩項主副屬性差值應為 0，而不是額外增加 12 暴擊率點數。武器被動差異不屬於此面板 delta。
- `hellfire` 設為 `imp: 0`。琉音沒有 `imp` 欄位，因此該預設完全不改變她的目標面板或分數；同時也沒有反映相較專武的基礎攻擊力差異（713 對 684）與暴擊率主屬性差異（24% 對無暴擊率主屬性）。

這兩例一高一低：同職業共用 delta 可能把不該有的暴擊率加進去，也可能把實際存在的面板差異整個漏掉。

### 案例 B：儀玄（Yixuan）選擇命破 A 級音擎

最新 main 中儀玄欄位為 `hp, atk, cr, cd`。她的專武「青冥籠舍」Lv.60 為基礎攻擊力 743、生命值 30%；兩把命破 A 級音擎則為：

| 音擎 | Lv.60 基礎攻擊力 | Lv.60 主屬性 |
|---|---:|---|
| 儀玄專武「青冥籠舍」 | 743 | 生命值 30% |
| 活動「青漪靈鼎」 | 595 | 生命值 25% |
| 大月卡「電波漫步」 | 594 | 生命值 25% |

目前程式的 `qingyi_ding` 與 `radiowave` 都只設定 `hp: 0`。但相較儀玄專武，兩把 A 級音擎至少存在生命主屬性少 5 個百分點、基礎攻擊力少約 148–149 點的差異。儀玄的模型又同時有 `hp` 與 `atk` 欄位，因此零差值無法表達實際面板差異。

以上只確認武器 Lv.60 原始數值差異；轉換成儀玄實際局外面板的精確 delta，仍須依角色基礎值與攻擊／生命加成口徑計算，不能直接把 148–149 當成最終面板差值。



### 案例 C：青衣／萊特使用「燃獄齒輪」或「拘縛者」

青衣的專武「玉壺青冰」與萊特的專武「燭火」類音擎「Blazing Laurel」在 Lv.60 都是基礎攻擊力 713、衝擊力 18%；但「燃獄齒輪」與「拘縛者」Lv.60 都是基礎攻擊力 684、衝擊力 18%。

目前 `hellfire`、`restrained` 都只設定 `imp: 0`。對青衣／萊特而言，衝擊主屬性相同，但基礎攻擊力少 29；目前 delta 沒有反映這項差異，因此預設會顯示已選取、面板卻不會因基礎攻擊力下降而重算。

這也證明「零差值」可能只對某些專武持有人成立，不能直接套用到同職業其他角色。

## 外部資料來源（Lv.60 數值）

以下資料用於交叉核對武器名稱、專屬角色與 Lv.60 基礎數值；不是遊戲內實機驗收：
- Yesterday Calls（琉音專武）：https://zzz.gachabase.net/w-engines/14148/yesterday-calls/release/3.4.0/21018674?lang=en
- Spectral Gaze（扳機專武）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/spectral-gaze/
- Hellfire Gears： https://www.prydwen.gg/zenless/w-engines
- Qingming Birdcage（儀玄專武）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/qingming-birdcage/
- 青漪靈鼎：https://zzz.gg/zh-hant/w-engines/%E9%9D%92%E6%BC%AA%E9%9D%88%E9%BC%8E
- Radiowave Journey：https://gachage.win/zzz/weapons/

SenseOS 標示其武器資料取自 HoYoLAB Wiki；GachaBase 提供版本 3.4 的正式版資料頁。不同資料站對部分基礎攻擊力會有 1 點顯示差異，故本紀錄保留來源數值區間，不把 1 點差異誇大成獨立 Bug。

## 判定

**F-169 成立為高優先級數值建模缺陷。** 已有兩個角色案例證明全域職業預設差值不能可靠代表各角色相對專武的局外面板差：
1. 琉音：`spectral_gaze` 的暴擊率差值疑似多加 12；`hellfire` 對她完全不生效。
2. 儀玄：`qingyi_ding` 與 `radiowave` 的零差值漏掉生命主屬性及基礎攻擊力差異。

這不等於所有 7 筆零差值都錯；其餘零差值仍須逐角色對照各自專武。已確認的是：不能用一份全域 delta 代表整個職業，也不能只看角色職業或預設名稱判定數值正確。

## 建議修正方向（尚未執行）

1. 將自訂預設改為「角色 × 音擎」差值，或由角色專武基準與替代音擎 Lv.60 數值即時計算。
2. 明確區分基礎攻擊力、生命／攻擊百分比、暴擊率、衝擊、穿透等不同面板單位，換算後才寫入角色欄位。
3. 若角色模型沒有某項必要欄位，不得顯示為有效套用；需提示未建模／不支援。
4. 加入逐角色逐 variant 的數值測試，至少涵蓋上述琉音、儀玄案例及 7 筆零差值。
5. 完成基準與公式核驗後，再提出最小可回退修正；本輪不改產品程式。

## 驗收狀態

- 靜態程式檢查：完成本文件列出的欄位與 delta 路徑核對。
- 外部 Lv.60 數值交叉檢查：完成上述案例。
- 瀏覽器實機測試：未執行。
- 遊戲內面板／配裝實測：未執行。
- 產品 HTML Diff：無。
- Google Sites：未修改、未發布。


## 更正紀錄（2026-12-18：CR delta 單位與琉音案例）

前版案例 A 將 `cr: 12` 誤寫為「增加 12 個暴擊率百分點」。依主程式 UI 提示（第 5040 行），`cr` 自訂差值採內部半倍率單位：24% 暴擊率差應填 `12`。因此 `cr: 12` 的含義是 +24% 顯示面板暴擊率，不是 +12%。

更正後的案例 A 判定仍成立，但理由更精確：
- 最新 main 的琉音專武基準是「昨夜來電」：Lv.60 基礎攻擊力 713、暴擊率 24%。
- 「索魂影瞳」Lv.60 同樣是基礎攻擊力 713、暴擊率 24%。
- 最新 main 的 `W0_RANK_SHIFTS.dialyn.sRank` 明確將索魂影瞳的角色專屬差值設為空變更（`changes: {}`），表示兩者在本模型採用的局外面板差值為 0。
- 但通用 `W0_CUSTOM_PRESETS.spectral_gaze` 卻設為 `cr: 12`，即額外 +24% 暴擊率。這與同一份程式內的角色專屬基準設定直接矛盾。

**修正後結論：** 琉音選取通用「索魂影瞳」預設時，會錯誤增加 24% 暴擊率；正確面板 delta 應為 0（僅就已核對的 Lv.60 白值與暴擊率主屬性而言）。武器被動差異不在本自訂面板 delta 的建模範圍內。

外部交叉來源：
- Yesterday Calls Lv.60：713 基礎攻擊力、24% 暴擊率，SenseOS／Icy Veins。
- Spectral Gaze Lv.60：713 基礎攻擊力、24% 暴擊率，SenseOS／Icy Veins。
- 程式內部交叉來源：`W0_RANK_SHIFTS.dialyn.sRank` 對索魂影瞳為 `changes: {}`；通用預設 `spectral_gaze` 為 `cr: 12`。

前版「琉音選索魂影瞳多加 12 暴擊率點數」應以本更正段落取代，不再作為有效敘述。F-169 的核心問題（通用職業預設差值與角色專屬基準不一致）仍成立。


## 第二批交叉案例：通用預設與角色專屬 W0 設定不一致

以下均是同一份最新 main 內部的交叉比對，外加 Lv.60 武器資料核驗；仍屬靜態稽核，不是瀏覽器或遊戲內實測。

### 案例 D：儀玄的兩把生命主屬性 A 級音擎

最新 main 的儀玄模型欄位包含 `hp` 與 `atk`。她的 0+1 基準武器「青冥籠舍」Lv.60 為 743 基礎攻擊力、30% HP；「青漪靈鼎」（Cauldron of Clarity）與「電波漫步」（Radiowave Journey）Lv.60 都是 594 基礎攻擊力、25% HP。

因此，相對儀玄基準武器，兩把 A 級武器至少有：
- 基礎攻擊力少 149。
- HP 主屬性少 5 個百分點。

但目前通用預設 `qingyi_ding` 與 `radiowave` 都只設 `hp: 0`，沒有 `atk` 差值，也沒有反映 HP 主屬性差。這兩個預設套到儀玄時，會顯示已選取但不會重算這些面板缺口。

注意：HP 的精確絕對值差須依儀玄基礎生命與模型換算規則計算；本案不把 5% 直接誤當成固定生命點數。

### 案例 E：柚葉選用「啜泣搖籃」

最新 main 中柚葉的模型欄位只有 `atk, am, ap, er`，沒有 `pen_p`。角色專屬 `W0_RANK_SHIFTS.yuzuha.sRank` 對 S 級「啜泣搖籃」明確記錄 `er: -0.72`（60% 回能主屬性差異）。

但通用 `W0_CUSTOM_PRESETS.cradle` 只有 `pen_p: 0`：
- `pen_p` 不存在於柚葉欄位，會被 `getEffectiveVariant()` 忽略。
- 真正需要的 `er: -0.72` 沒有被寫入。

結果是這個通用預設套用到柚葉時，面板及分數完全不變，與角色專屬 W0 設定互相矛盾。這是可由程式欄位及差值流程確認的靜態缺陷。

### 案例 F：維琳娜選用「嵌合編譯器」

最新 main 中維琳娜模型欄位包含 `atk, ap, er, pen`。角色專屬 `W0_RANK_SHIFTS.velina.sRank` 對「嵌合編譯器」記錄 `er: -0.72`、`atk: -60`；但通用預設 `W0_CUSTOM_PRESETS.compiler` 只記錄 `pen: 120`。

因此通用預設漏掉了角色專屬 W0 設定明確列出的回能與攻擊差值。穿透值部分另需核對模型對 PEN Ratio 的換算口徑，不能僅因欄位名稱相近就視為已正確等價。

## 本批結論更新

新增可重現的角色差異案例：
- 琉音 × 索魂影瞳：通用 `cr:12` 與角色專屬零差值設定矛盾（已更正 CR 單位）。
- 儀玄 × 青漪靈鼎／電波漫步：通用零差值漏掉基礎攻擊與 HP 主屬性差。
- 柚葉 × 啜泣搖籃：通用預設欄位不在角色模型內，角色專屬設定的回能差值也未套用。
- 維琳娜 × 嵌合編譯器：通用預設漏掉角色專屬設定的攻擊與回能差值。
- 青衣／萊特 × 燃獄齒輪／拘縛者：相同 18% 衝擊主屬性仍有 29 點基礎攻擊差，通用 `imp:0` 未反映 `atk` 差值。

這些案例證明通用預設不是單純「可能有 49／82 組欄位不相容」；即使差值 key 存在，也可能因角色自己的專武基準不同而給錯值。修正方向應改為角色 × 音擎的面板差資料，不能只修補欄位相容性。


## 新增外部 Lv.60 資料來源索引

- Qingming Birdcage（儀玄專武，743 ATK／30% HP）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/qingming-birdcage/
- Cauldron of Clarity／青漪靈鼎（594 ATK／25% HP）：https://zzz.gachabase.net/w-engines/13019/cauldron-of-clarity/
- Radiowave Journey／電波漫步（594 ATK／25% HP）：https://zzz.gachabase.net/w-engines/13014/radiowave-journey/release/3.4.0/21229610?lang=en
- Ice-Jade Teapot／玉壺青冰（青衣專武，713 ATK／18% Impact）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/ice-jade-teapot/
- Blazing Laurel／燭火（萊特專武，713 ATK／18% Impact）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/blazing-laurel/
- Hellfire Gears／燃獄齒輪（684 ATK／18% Impact）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/hellfire-gears/
- Spectral Gaze／索魂影瞳（713 ATK／24% CR）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/spectral-gaze/
- Yesterday Calls／昨夜來電（713 ATK／24% CR）：https://senseos.gg/wiki/zenless-zone-zero/w-engines/yesterday-calls/

資料來源以 Lv.60 武器數值為限；武器被動、角色面板換算、遊戲內實際顯示仍須另行驗證。
