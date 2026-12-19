# v71 AGENTS 完整欄位 Schema Inventory（執行期資料展開）

日期：2026-12-19  
來源：`shared/app/ZZZ54Score_v70_Source.html`（Blob SHA：`b685a5aca07c532037eb31fbc26505ed31dd16b1`）  
方法：讀取 `makeAttackAgent`、`makeAnomalyAgent`、`makeSupportDefenseAgent`、`makeRuptureAgent` 等工廠函式及完整 `AGENTS` 初始化區塊，於隔離 V8 環境執行資料定義，不執行 UI 或評分函式。動態 helper 產生的欄位也納入。

## 覆蓋統計

- 代理人：**60**
- Variant：**62**
- 欄位實例：**245**
- 欄位 key：**atk, cr, cd, ap, hp, pen, er, def, imp, am, pen_p**
- 此數量是目前 AGENTS 初始化完成後的執行期欄位實例，不是完整遊戲資料或測試完成率。

## Key / unit 分布

| key | unit | 實例數 |
|---|---:|---:|
| am | （空） | 7 |
| ap | （空） | 20 |
| atk | （空） | 57 |
| cd | % | 41 |
| cr | % | 43 |
| def | （空） | 2 |
| er | （空） | 3 |
| er | /s | 17 |
| hp | （空） | 10 |
| imp | （空） | 8 |
| pen_p | % | 1 |
| pen | （空） | 36 |

### ER 單位不一致
- `er` 共 20 個欄位實例：17 個 unit=`/s`，3 個 unit 為空。空 unit 出現在 Dialyn、Norma、Rina。
- 未取得足以核定單位的官方欄位契約前，標記為 **待確認**；不自動轉換、不把 `/s` 與空字串視為已證明等價。
- `pen`（穿透值）與 `pen_p`（穿透率）是不同 key，不可互換。

## 同角色多 Variant 相容對照

| Agent | From → To | Key / label / unit / step 完全一致 | maxVal 變化 |
|---|---|---|---|
| miyabi | m0 → m2 | 是 | atk 2951→3048; cr 89.8→74.6; cd 210→214.8 |
| yixuan | m0 → m1 | 是 | cr 69.8→60.2; cd 210→229.2 |

目前只有 Miyabi（m0/m2）及 Yixuan（m0/m1）有多個 variant；兩組欄位 key、label、unit、step 均一致，差異是 benchmark maxVal。此資料支持同角色 M variant 的 C1 候選保留；程式只針對這兩組明確白名單保留並重新計分。若原值超過新 variant maxVal，畫面提示保留原值、不自動降低。

## 完整欄位實例（245 rows）

| Agent | Variant | key | label | unit | step | maxVal |
|---|---|---|---|---:|---:|---:|
| miyabi | m0 | atk | 攻擊力 | （空） | 1 | 2951 |
| miyabi | m0 | cr | 暴擊率 | % | 0.1 | 89.8 |
| miyabi | m0 | cd | 暴擊傷害 | % | 0.1 | 210 |
| miyabi | m0 | ap | 異常精通 | （空） | 1 | 292 |
| miyabi | m2 | atk | 攻擊力 | （空） | 1 | 3048 |
| miyabi | m2 | cr | 暴擊率 | % | 0.1 | 74.6 |
| miyabi | m2 | cd | 暴擊傷害 | % | 0.1 | 214.8 |
| miyabi | m2 | ap | 異常精通 | （空） | 1 | 292 |
| yixuan | m0 | hp | 最大生命值 | （空） | 10 | 18250 |
| yixuan | m0 | atk | 攻擊力 | （空） | 1 | 2076 |
| yixuan | m0 | cr | 暴擊率 | % | 0.1 | 69.8 |
| yixuan | m0 | cd | 暴擊傷害 | % | 0.1 | 210 |
| yixuan | m1 | hp | 最大生命值 | （空） | 10 | 18250 |
| yixuan | m1 | atk | 攻擊力 | （空） | 1 | 2076 |
| yixuan | m1 | cr | 暴擊率 | % | 0.1 | 60.2 |
| yixuan | m1 | cd | 暴擊傷害 | % | 0.1 | 229.2 |
| shunguang | m0 | atk | 攻擊力 | （空） | 1 | 3053 |
| shunguang | m0 | cr | 暴擊率 | % | 0.1 | 50.6 |
| shunguang | m0 | cd | 暴擊傷害 | % | 0.1 | 272.4 |
| shunguang | m0 | pen | 穿透值 | （空） | 1 | 27 |
| remiel | m0 | atk | 攻擊力（上限 4,000） | （空） | 1 | 3997 |
| remiel | m0 | ap | 異常精通 | （空） | 1 | 574 |
| remiel | m0 | pen | 穿透值（6 詞補傷） | （空） | 1 | 54 |
| kafka | m0 | atk | 攻擊力 | （空） | 1 | 2999 |
| kafka | m0 | ap | 異常精通 | （空） | 1 | 518 |
| kafka | m0 | er | 能量自動回復（月光2+6號 2.16） | /s | 0.01 | 2.16 |
| kafka | m0 | pen | 穿透值 | （空） | 1 | 54 |
| velina | m0 | atk | 攻擊力 | （空） | 1 | 2523 |
| velina | m0 | ap | 異常精通 | （空） | 1 | 578 |
| velina | m0 | er | 能量自動回復（目標 2.88） | /s | 0.01 | 2.88 |
| velina | m0 | pen | 穿透值 | （空） | 1 | 54 |
| sunbringer | m0 | def | 防禦力 | （空） | 1 | 3023 |
| sunbringer | m0 | cr | 局外面板暴擊率（已含 0.35 暴傷轉化） | % | 0.1 | 129.3 |
| sunbringer | m0 | cd | 暴擊傷害（0.35 已計入面板暴率） | % | 0.1 | 78.8 |
| sunbringer | m0 | pen | 穿透值 | （空） | 1 | 27 |
| claret | m0 | def | 防禦力 | （空） | 1 | 2980 |
| claret | m0 | cr | 局外面板暴擊率（已含 0.35 暴傷轉化） | % | 0.1 | 130.5 |
| claret | m0 | cd | 暴擊傷害（0.35 已計入面板暴率） | % | 0.1 | 78.8 |
| claret | m0 | pen | 穿透值 | （空） | 1 | 27 |
| yidhari | m0 | hp | 最大生命值 | （空） | 10 | 18350 |
| yidhari | m0 | atk | 攻擊力 | （空） | 1 | 2060 |
| yidhari | m0 | cr | 暴擊率 | % | 0.1 | 68.6 |
| yidhari | m0 | cd | 暴擊傷害 | % | 0.1 | 214.8 |
| banyue | m0 | hp | 最大生命值 | （空） | 10 | 18200 |
| banyue | m0 | atk | 攻擊力 | （空） | 1 | 2070 |
| banyue | m0 | cr | 暴擊率 | % | 0.1 | 68.6 |
| banyue | m0 | cd | 暴擊傷害 | % | 0.1 | 214.8 |
| s_billy | m0 | hp | 最大生命值 | （空） | 10 | 18150 |
| s_billy | m0 | atk | 攻擊力 | （空） | 1 | 2085 |
| s_billy | m0 | cr | 暴擊率 | % | 0.1 | 68.6 |
| s_billy | m0 | cd | 暴擊傷害 | % | 0.1 | 214.8 |
| lycaon | m0 | imp | 衝擊力（6號+震星2） | （空） | 1 | 194 |
| lycaon | m0 | atk | 攻擊力 | （空） | 1 | 2420 |
| lycaon | m0 | cr | 暴擊率 | % | 0.1 | 65 |
| lycaon | m0 | cd | 暴擊傷害 | % | 0.1 | 130 |
| lycaon | m0 | pen | 穿透值（3 詞補滿 54 詞） | （空） | 1 | 27 |
| koleda | m0 | imp | 衝擊力（副詞條無） | （空） | 1 | 194 |
| koleda | m0 | atk | 攻擊力 | （空） | 1 | 2350 |
| koleda | m0 | cr | 暴擊率 | % | 0.1 | 60 |
| koleda | m0 | cd | 暴擊傷害 | % | 0.1 | 120 |
| koleda | m0 | er | 能量自動回復（套裝 +20%） | /s | 0.01 | 1.44 |
| qingyi | m0 | imp | 衝擊力（6號+震星2） | （空） | 1 | 194 |
| qingyi | m0 | atk | 攻擊力 | （空） | 1 | 2480 |
| qingyi | m0 | cr | 暴擊率 | % | 0.1 | 70 |
| qingyi | m0 | cd | 暴擊傷害 | % | 0.1 | 140 |
| qingyi | m0 | pen | 穿透值（3 詞補滿 54 詞） | （空） | 1 | 27 |
| lighter | m0 | imp | 衝擊力（6號+震星2） | （空） | 1 | 194 |
| lighter | m0 | atk | 攻擊力 | （空） | 1 | 2450 |
| lighter | m0 | cr | 暴擊率 | % | 0.1 | 70 |
| lighter | m0 | cd | 暴擊傷害 | % | 0.1 | 140 |
| lighter | m0 | pen | 穿透值（3 詞補滿 54 詞） | （空） | 1 | 27 |
| trigger | m0 | cr | 暴擊率（90% 吃滿失衡轉化） | % | 0.1 | 90 |
| trigger | m0 | cd | 暴擊傷害 | % | 0.1 | 155 |
| trigger | m0 | atk | 攻擊力 | （空） | 1 | 2400 |
| trigger | m0 | imp | 衝擊力（6號衝擊） | （空） | 1 | 165 |
| trigger | m0 | pen | 穿透值（3 詞補滿 54 詞） | （空） | 1 | 27 |
| jufufu | m0 | atk | 局外攻擊力（3,400 滿拐） | （空） | 1 | 3580 |
| jufufu | m0 | cr | 暴擊率（≥50% 觸發山大王） | % | 0.1 | 68 |
| jufufu | m0 | cd | 暴擊傷害 | % | 0.1 | 145 |
| jufufu | m0 | imp | 衝擊力 | （空） | 1 | 165 |
| jufufu | m0 | pen | 穿透值（3 詞補滿 54 詞） | （空） | 1 | 27 |
| dialyn | m0 | cr | 暴擊率（閾值 100%） | % | 0.1 | 100 |
| dialyn | m0 | atk | 攻擊力 | （空） | 1 | 2422 |
| dialyn | m0 | cd | 暴擊傷害 | % | 0.1 | 135 |
| dialyn | m0 | er | 能量自動回復 | （空） | 0.01 | 1.92 |
| nangongyu | m0 | am | 異常掌控（專武 211 / 無專 173） | （空） | 1 | 211 |
| nangongyu | m0 | ap | 異常精通 | （空） | 1 | 410 |
| nangongyu | m0 | atk | 攻擊力 | （空） | 1 | 2259 |
| nangongyu | m0 | pen | 穿透值 | （空） | 1 | 54 |
| norma | m0 | cr | 暴擊率 | % | 0.1 | 88 |
| norma | m0 | cd | 暴擊傷害 | % | 0.1 | 165 |
| norma | m0 | atk | 攻擊力 | （空） | 1 | 2572 |
| norma | m0 | er | 能量自動回復（副詞條無） | （空） | 0.01 | 1.92 |
| roxy | m0 | cr | 局外暴擊率（76% 滿轉） | % | 0.1 | 76 |
| roxy | m0 | er | 能量自動回復（畢業 3.12） | /s | 0.01 | 3.12 |
| roxy | m0 | cd | 暴擊傷害 | % | 0.1 | 155 |
| roxy | m0 | atk | 攻擊力 | （空） | 1 | 2480 |
| rina | m0 | pen_p | 局外穿透率（含潛能 72.0%） | % | 0.1 | 72 |
| rina | m0 | ap | 異常精通（30詞感電輸出） | （空） | 1 | 396 |
| rina | m0 | atk | 攻擊力 | （空） | 1 | 2559 |
| rina | m0 | er | 能量自動回復 | （空） | 0.01 | 2.16 |
| astra | m0 | atk | 局外攻擊力（3,429 滿拐） | （空） | 1 | 3650 |
| astra | m0 | er | 能量自動回復（月光+搖擺 2.40） | /s | 0.01 | 2.4 |
| astra | m0 | cr | 暴擊率（後台微幅補傷） | % | 0.1 | 50 |
| astra | m0 | cd | 暴擊傷害（後台微幅補傷） | % | 0.1 | 100 |
| yuzuha | m0 | atk | 局外攻擊力（3,000 滿拐） | （空） | 1 | 3329 |
| yuzuha | m0 | am | 局外異常掌控（極限 171） | （空） | 1 | 171 |
| yuzuha | m0 | ap | 異常精通（物理異常貢獻） | （空） | 1 | 396 |
| yuzuha | m0 | er | 能量自動回復（月光2+專武 2.16） | /s | 0.01 | 2.16 |
| lucia | m0 | hp | 最大生命值（24,000 滿拐） | （空） | 50 | 28500 |
| lucia | m0 | er | 能量自動回復（月光2+6號 2.16） | /s | 0.01 | 2.16 |
| lucia | m0 | cr | 暴擊率（選配補傷） | % | 0.1 | 50 |
| lucia | m0 | cd | 暴擊傷害（選配補傷） | % | 0.1 | 100 |
| chinatsu | m0 | atk | 局外攻擊力（3,500 滿拐） | （空） | 1 | 3720 |
| chinatsu | m0 | er | 能量自動回復（基礎1.00｜專武+6號 2.60） | /s | 0.01 | 2.6 |
| chinatsu | m0 | cr | 暴擊率（選配補傷） | % | 0.1 | 50 |
| chinatsu | m0 | cd | 暴擊傷害（選配補傷） | % | 0.1 | 100 |
| caesar | m0 | imp | 衝擊力（6號+震星2 = 170） | （空） | 1 | 170 |
| caesar | m0 | atk | 攻擊力（選配補傷） | （空） | 1 | 2450 |
| caesar | m0 | cr | 暴擊率（選配補傷） | % | 0.1 | 55 |
| caesar | m0 | cd | 暴擊傷害（選配補傷） | % | 0.1 | 120 |
| zhao | m0 | hp | 最大生命值（27,000 滿拐） | （空） | 50 | 31500 |
| zhao | m0 | er | 能量自動回復（6號回能 1.92） | /s | 0.01 | 1.92 |
| zhao | m0 | cr | 暴擊率（選配補傷） | % | 0.1 | 50 |
| zhao | m0 | cd | 暴擊傷害（選配補傷） | % | 0.1 | 100 |
| robin | m0 | hp | 最大生命值（26,000 滿拐） | （空） | 10 | 29860 |
| robin | m0 | er | 能量自動回復（6號回能 1.92） | /s | 0.01 | 1.92 |
| robin | m0 | cr | 暴擊率（追擊/登場技補傷） | % | 0.1 | 52.6 |
| robin | m0 | cd | 暴擊傷害（追擊/登場技補傷） | % | 0.1 | 115 |
| ellen | m0 | atk | 攻擊力 | （空） | 1 | 3152 |
| ellen | m0 | cr | 暴擊率 | % | 0.1 | 79.4 |
| ellen | m0 | cd | 暴擊傷害 | % | 0.1 | 205.2 |
| ellen | m0 | pen | 穿透值 | （空） | 1 | 27 |
| zhuyuan | m0 | atk | 攻擊力 | （空） | 1 | 2973 |
| zhuyuan | m0 | cr | 暴擊率 | % | 0.1 | 53.8 |
| zhuyuan | m0 | cd | 暴擊傷害 | % | 0.1 | 270.8 |
| zhuyuan | m0 | pen | 穿透值 | （空） | 1 | 27 |
| nekomata | m0 | atk | 攻擊力 | （空） | 1 | 2758 |
| nekomata | m0 | cr | 暴擊率 | % | 0.1 | 87.4 |
| nekomata | m0 | cd | 暴擊傷害 | % | 0.1 | 222.8 |
| nekomata | m0 | pen | 穿透值 | （空） | 1 | 27 |
| s11 | m0 | atk | 攻擊力 | （空） | 1 | 3256 |
| s11 | m0 | cr | 暴擊率 | % | 0.1 | 70.6 |
| s11 | m0 | cd | 暴擊傷害 | % | 0.1 | 208.4 |
| s11 | m0 | pen | 穿透值 | （空） | 1 | 27 |
| harumasa | m0 | atk | 攻擊力 | （空） | 1 | 3016 |
| harumasa | m0 | cr | 暴擊率 | % | 0.1 | 75.4 |
| harumasa | m0 | cd | 暴擊傷害 | % | 0.1 | 222.8 |
| harumasa | m0 | pen | 穿透值 | （空） | 1 | 27 |
| evelyn | m0 | atk | 攻擊力 | （空） | 1 | 2940 |
| evelyn | m0 | cr | 暴擊率 | % | 0.1 | 74.6 |
| evelyn | m0 | cd | 暴擊傷害 | % | 0.1 | 234 |
| evelyn | m0 | pen | 穿透值 | （空） | 1 | 27 |
| s0anby | m0 | atk | 攻擊力 | （空） | 1 | 2989 |
| s0anby | m0 | cr | 暴擊率 | % | 0.1 | 77 |
| s0anby | m0 | cd | 暴擊傷害 | % | 0.1 | 224.4 |
| s0anby | m0 | pen | 穿透值 | （空） | 1 | 27 |
| hugo | m0 | atk | 攻擊力 | （空） | 1 | 2924 |
| hugo | m0 | cr | 暴擊率 | % | 0.1 | 86.6 |
| hugo | m0 | cd | 暴擊傷害 | % | 0.1 | 210 |
| hugo | m0 | pen | 穿透值 | （空） | 1 | 27 |
| seed | m0 | atk | 攻擊力 | （空） | 1 | 2786 |
| seed | m0 | cr | 暴擊率 | % | 0.1 | 84.2 |
| seed | m0 | cd | 暴擊傷害 | % | 0.1 | 229.2 |
| seed | m0 | pen | 穿透值 | （空） | 1 | 27 |
| orphie | m0 | atk | 攻擊力 | （空） | 1 | 2632 |
| orphie | m0 | cr | 暴擊率 | % | 0.1 | 43.4 |
| orphie | m0 | cd | 暴擊傷害 | % | 0.1 | 213.2 |
| orphie | m0 | er | 能量自動回復（功能門檻 3.68） | /s | 0.01 | 3.74 |
| orphie | m0 | pen | 穿透值 | （空） | 1 | 27 |
| cissia | m0 | atk | 攻擊力 | （空） | 1 | 3073 |
| cissia | m0 | cr | 暴擊率 | % | 0.1 | 55.4 |
| cissia | m0 | cd | 暴擊傷害 | % | 0.1 | 258 |
| cissia | m0 | er | 能量自動回復（功能門檻 3.68） | /s | 0.01 | 3.74 |
| cissia | m0 | pen | 穿透值 | （空） | 1 | 27 |
| pelois | m0 | atk | 攻擊力 | （空） | 1 | 2776 |
| pelois | m0 | cr | 暴擊率 | % | 0.1 | 84.2 |
| pelois | m0 | cd | 暴擊傷害 | % | 0.1 | 213.2 |
| pelois | m0 | pen | 穿透值 | （空） | 1 | 27 |
| sigrid | m0 | atk | 攻擊力 | （空） | 1 | 3211 |
| sigrid | m0 | cr | 暴擊率 | % | 0.1 | 33.8 |
| sigrid | m0 | cd | 暴擊傷害 | % | 0.1 | 270.8 |
| sigrid | m0 | pen | 穿透值 | （空） | 1 | 27 |
| severian | m0 | atk | 攻擊力 | （空） | 1 | 2820 |
| severian | m0 | cr | 暴擊率 | % | 0.1 | 80.2 |
| severian | m0 | cd | 暴擊傷害 | % | 0.1 | 232.4 |
| severian | m0 | pen | 穿透值 | （空） | 1 | 27 |
| grace | m0 | atk | 攻擊力 | （空） | 1 | 2722 |
| grace | m0 | ap | 異常精通 | （空） | 1 | 518 |
| grace | m0 | pen | 穿透值 | （空） | 1 | 54 |
| jane | m0 | atk | 攻擊力 | （空） | 1 | 2530 |
| jane | m0 | ap | 異常精通 | （空） | 1 | 608 |
| jane | m0 | pen | 穿透值 | （空） | 1 | 54 |
| burnice | m0 | atk | 攻擊力 | （空） | 1 | 2930 |
| burnice | m0 | ap | 異常精通 | （空） | 1 | 518 |
| burnice | m0 | pen | 穿透值 | （空） | 1 | 54 |
| yanagi | m0 | atk | 攻擊力 | （空） | 1 | 2994 |
| yanagi | m0 | ap | 異常精通 | （空） | 1 | 518 |
| yanagi | m0 | pen | 穿透值 | （空） | 1 | 54 |
| vivian | m0 | atk | 攻擊力 | （空） | 1 | 2530 |
| vivian | m0 | ap | 異常精通 | （空） | 1 | 518 |
| vivian | m0 | am | 局外異常掌控（6號掌控+法厄同2） | （空） | 1 | 164 |
| vivian | m0 | pen | 穿透值 | （空） | 1 | 54 |
| alice | m0 | atk | 攻擊力 | （空） | 1 | 3008 |
| alice | m0 | ap | 異常精通 | （空） | 1 | 488 |
| alice | m0 | am | 局外異常掌控（6號掌控+法厄同2） | （空） | 1 | 164 |
| alice | m0 | pen | 穿透值 | （空） | 1 | 54 |
| aria | m0 | atk | 攻擊力 | （空） | 1 | 2530 |
| aria | m0 | ap | 異常精通 | （空） | 1 | 608 |
| aria | m0 | am | 局外異常掌控（6號掌控+法厄同2） | （空） | 1 | 164 |
| aria | m0 | pen | 穿透值 | （空） | 1 | 54 |
| promeia | m0 | atk | 攻擊力 | （空） | 1 | 2530 |
| promeia | m0 | ap | 異常精通 | （空） | 1 | 578 |
| promeia | m0 | am | 局外異常掌控（6號掌控+法厄同2） | （空） | 1 | 164 |
| promeia | m0 | pen | 穿透值 | （空） | 1 | 54 |
| phoenix | m0 | atk | 攻擊力 | （空） | 1 | 2523 |
| phoenix | m0 | ap | 異常精通 | （空） | 1 | 518 |
| phoenix | m0 | am | 局外異常掌控（含專武極限 255） | （空） | 1 | 255 |
| phoenix | m0 | pen | 穿透值 | （空） | 1 | 54 |
| nicole | m0 | er | 能量自動回復（6號回能 2.88） | /s | 0.01 | 2.88 |
| nicole | m0 | atk | 局外攻擊力（補傷副詞） | （空） | 10 | 2400 |
| nicole | m0 | cr | 暴擊率（補傷副詞） | % | 0.1 | 50 |
| nicole | m0 | cd | 暴擊傷害（補傷副詞） | % | 0.1 | 100 |
| lucy | m0 | atk | 局外攻擊力（2,500 吃滿+600拐） | （空） | 10 | 2750 |
| lucy | m0 | er | 能量自動回復（6號回能 2.50） | /s | 0.01 | 2.5 |
| lucy | m0 | cr | 暴擊率（小豬繼承暴率） | % | 0.1 | 50 |
| soukaku | m0 | atk | 局外攻擊力（2,500 吃滿+1,000拐） | （空） | 10 | 2700 |
| soukaku | m0 | er | 能量自動回復（6號回能 2.16） | /s | 0.01 | 2.16 |
| soukaku | m0 | ap | 異常精通（搭自由4紊亂） | （空） | 1 | 220 |
| panyinhu | m0 | atk | 局外攻擊力（3,000 吃滿+720貫穿拐） | （空） | 10 | 3150 |
| panyinhu | m0 | er | 能量自動回復（6號回能 2.16） | /s | 0.01 | 2.16 |
| panyinhu | m0 | hp | 最大生命值（生存容錯） | （空） | 50 | 13500 |
| pulchra | m0 | imp | 衝擊力（6號衝擊+震星2） | （空） | 1 | 168 |
| pulchra | m0 | cr | 暴擊率（觸發山大王4暴傷拐） | % | 0.1 | 55 |
| pulchra | m0 | atk | 局外攻擊力（後台追擊補傷） | （空） | 10 | 2400 |
| piper | m0 | atk | 攻擊力 | （空） | 1 | 2550 |
| piper | m0 | ap | 異常精通 | （空） | 1 | 430 |
| piper | m0 | pen | 穿透值 | （空） | 1 | 27 |
| manato | m0 | hp | 最大生命值 | （空） | 10 | 17800 |
| manato | m0 | atk | 攻擊力 | （空） | 1 | 1920 |
| manato | m0 | cr | 暴擊率 | % | 0.1 | 58 |
| manato | m0 | cd | 暴擊傷害 | % | 0.1 | 148 |
| seth | m0 | atk | 局外攻擊力（決定護盾厚度） | （空） | 10 | 2850 |
| seth | m0 | er | 能量自動回復 | /s | 0.01 | 2.04 |
| seth | m0 | ap | 異常精通（感電補傷） | （空） | 1 | 240 |

## 相容策略邊界

- 任何跨 Agent 輸入值轉移均不允許只因 key 相同就保留；同名 `atk`、`cr` 等欄位仍可能使用不同基準、進戰加成與評分函式。
- 同角色同 variant 的 W/W0 基準切換屬 C0，已改為 `keep`。
- Miyabi m0↔m2、Yixuan m0↔m1 的同角色 variant 切換為 C1 候選，已以明確 pair whitelist + 欄位 key/label/unit/step 檢查保留；新上限只影響參考上限與分數，不夾限原值。
- `er` unit 差異、跨角色欄位對應、未知未來 variant，均不自動轉換。

## 驗證界線

- 已在 V8 隔離環境成功執行 AGENTS 工廠初始化並展開 60 Agent / 62 Variant / 245 fields。
- 已對 2 組多 variant pair 做欄位定義逐欄比對；沒有其他同角色多 variant pair。
- 未執行瀏覽器 UI、Windows、pywebview 實機；未對外部遊戲資料來源做單位真偽核驗。
- 本文件是執行期靜態 schema inventory，不代表所有角色公式已完成正確性驗收。