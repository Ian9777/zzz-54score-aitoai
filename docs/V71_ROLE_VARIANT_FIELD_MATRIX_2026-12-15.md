# v71 全角色模型欄位初始矩陣（2026-12-15）

## 用途與限制

本表從唯一產品主程式 `shared/app/ZZZ54Score_v70_Source.html` 靜態抽取 60 名角色的模型註冊來源、variant ID 與輸入欄位 key，作為下一輪公式讀取與詞條來源審計的索引。

- 這是原始碼靜態抽取，不是遊戲內機制驗證、官方資料核實或瀏覽器實機驗收。
- 「欄位」指 `fields` 產生的使用者輸入欄位，不代表每個欄位都直接參與分數公式，也不代表欄位已正確反映主詞條／副詞條。
- 工廠模型欄位按工廠實際產生邏輯列出；支援模型若因套裝自動補入回能，也已列入。
- 角色輸入欄位與公式實際讀取欄位，下一輪必須分開逐一核對。

## 核對基準

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 工作分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- PR #8：Open／Draft／未合併
- 本次基準主程式 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 60 個 `ORDER_KEYS` 與 60 個 `AGENTS` 註冊 ID 完全相符。
- 共 60 名角色、62 個 variant（星見雅 2 個、儀玄 2 個，其餘各 1 個）。

## A. 專屬模型與命破／支援模型（37 名）

| 角色 ID | 模型來源 | Variant | 輸入欄位 key |
|---|---|---|---|
| miyabi | 專屬公式 | m0, m2 | atk / cr / cd / ap |
| yixuan | 專屬公式 | m0, m1 | hp / atk / cr / cd |
| shunguang | 專屬公式 | m0 | atk / cr / cd / pen |
| remiel | 專屬公式 | m0 | atk / ap / pen |
| kafka | 專屬公式 | m0 | atk / ap / er / pen |
| velina | 專屬公式 | m0 | atk / ap / er / pen |
| sunbringer | 專屬公式 | m0 | def / cr / cd / pen |
| claret | 專屬公式 | m0 | def / cr / cd / pen |
| yidhari | makeRuptureAgent | m0 | hp / atk / cr / cd |
| banyue | makeRuptureAgent | m0 | hp / atk / cr / cd |
| s_billy | makeRuptureAgent | m0 | hp / atk / cr / cd |
| lycaon | makeSupportDefenseAgent | m0 | imp / atk / cr / cd / pen |
| koleda | makeSupportDefenseAgent | m0 | imp / atk / cr / cd / er |
| qingyi | makeSupportDefenseAgent | m0 | imp / atk / cr / cd / pen |
| lighter | makeSupportDefenseAgent | m0 | imp / atk / cr / cd / pen |
| trigger | makeSupportDefenseAgent | m0 | cr / cd / atk / imp / pen |
| jufufu | makeSupportDefenseAgent | m0 | atk / cr / cd / imp / pen |
| dialyn | makeSupportDefenseAgent | m0 | cr / atk / cd / er |
| nangongyu | makeSupportDefenseAgent | m0 | am / ap / atk / pen |
| norma | makeSupportDefenseAgent | m0 | cr / cd / atk / er |
| roxy | makeSupportDefenseAgent | m0 | cr / er / cd / atk |
| rina | makeSupportDefenseAgent | m0 | pen_p / ap / atk / er |
| astra | makeSupportDefenseAgent | m0 | atk / er / cr / cd |
| yuzuha | makeSupportDefenseAgent | m0 | atk / am / ap / er |
| lucia | makeSupportDefenseAgent | m0 | hp / er / cr / cd |
| chinatsu | makeSupportDefenseAgent | m0 | atk / er / cr / cd |
| caesar | makeSupportDefenseAgent | m0 | imp / atk / cr / cd |
| zhao | makeSupportDefenseAgent | m0 | hp / er / cr / cd |
| robin | makeSupportDefenseAgent | m0 | hp / er / cr / cd |
| nicole | A級 makeSupportDefenseAgent | m0 | er / atk / cr / cd |
| lucy | A級 makeSupportDefenseAgent | m0 | atk / er / cr |
| soukaku | A級 makeSupportDefenseAgent | m0 | atk / er / ap |
| panyinhu | A級 makeSupportDefenseAgent | m0 | atk / er / hp |
| pulchra | A級 makeSupportDefenseAgent | m0 | imp / cr / atk |
| piper | A級 makeAnomalyAgent | m0 | atk / ap / pen |
| manato | A級 makeRuptureAgent | m0 | hp / atk / cr / cd |
| seth | A級 makeSupportDefenseAgent | m0 | atk / er / ap |

## B. 攻擊模型（14 名）

`makeAttackAgent` 共用輸入欄位為 atk / cr / cd / pen；只有設定 `erReq` 的角色會加入 er。

| 角色 ID | Variant | 輸入欄位 key | 特別設定 |
|---|---|---|---|
| ellen | m0 | atk / cr / cd / pen | — |
| zhuyuan | m0 | atk / cr / cd / pen | — |
| nekomata | m0 | atk / cr / cd / pen | — |
| s11 | m0 | atk / cr / cd / pen | — |
| harumasa | m0 | atk / cr / cd / pen | — |
| evelyn | m0 | atk / cr / cd / pen | — |
| s0anby | m0 | atk / cr / cd / pen | — |
| hugo | m0 | atk / cr / cd / pen | — |
| seed | m0 | atk / cr / cd / pen | — |
| orphie | m0 | atk / cr / cd / er / pen | erReq 3.74 |
| cissia | m0 | atk / cr / cd / er / pen | erReq 3.74 |
| pelois | m0 | atk / cr / cd / pen | isPen5 = true |
| sigrid | m0 | atk / cr / cd / pen | isPen5 = true |
| severian | m0 | atk / cr / cd / pen | — |

## C. 異常模型（9 名）

`makeAnomalyAgent` 共用欄位為 atk / ap / pen。若 `amReq > 0` 或驅動盤包含「法厄同之歌」，會加入 am。

| 角色 ID | Variant | 輸入欄位 key | 特別設定 |
|---|---|---|---|
| grace | m0 | atk / ap / pen | — |
| jane | m0 | atk / ap / pen | — |
| burnice | m0 | atk / ap / pen | — |
| yanagi | m0 | atk / ap / pen | — |
| vivian | m0 | atk / ap / am / pen | 法厄同之歌 |
| alice | m0 | atk / ap / am / pen | 法厄同之歌 |
| aria | m0 | atk / ap / am / pen | 法厄同之歌 |
| promeia | m0 | atk / ap / am / pen | 法厄同之歌 |
| phoenix | m0 | atk / ap / am / pen | amReq 255、法厄同之歌 |

## D. 初始欄位覆蓋觀察

- atk、cr、cd、er、pen、ap、hp、imp、am、def、pen_p 都在至少一個角色欄位模型中出現。
- `pen_p` 目前只有麗娜欄位明確出現。
- `imp` 出現在多名擊破／支援角色模型，但這只證明欄位存在，尚未證明其面板來源、6 號位適用性及評分權重正確。
- 異常模型的 `am` 是條件欄位，並非所有異常角色都有。
- 攻擊模型的 `isPen5` 是固定配置，不是動態主詞條選擇。
- 命破模型 `makeRuptureAgent` 的輸入欄位為 hp / atk / cr / cd；公式不以一般攻擊模型的 pen 欄位計算。

## E. 下一輪必須補上的欄位

本表還沒有完整列出每個角色的公式讀取集合。下一輪按角色逐一追：
1. `fields` 每個輸入值是否被 score 讀取。
2. 公式是否讀取未出現在 `fields` 的固定參數、技能自拐或隊伍條件。
3. 哪些欄位是主詞條、哪些是副詞條、哪些是角色／隊伍增益後的總面板。
4. 哪些欄位存在但沒有真正參與分數。
5. 哪些重要屬性（含貫穿力）被文字描述提到，但尚未成為可驗證的公式輸入。

## 狀態

- [x] 60 名角色註冊覆蓋核對。
- [x] 60 名角色的模型來源與輸入欄位初始矩陣。
- [x] 攻擊／異常／命破／支援模型工廠的條件欄位補入規則。
- [ ] 60 名角色 × variant 的公式實際讀取集合。
- [ ] 每個欄位的主詞條／副詞條／技能／隊伍來源。
- [ ] 4／5／6 號位合法主詞條矩陣。
- [ ] 公式數值與遊戲內實測驗證。

本文件只記錄靜態原始碼結果，不授權修改產品 HTML。未修改 v70 FIX8、Google Sites、玩家資料、EXE 或正式發布版本。
