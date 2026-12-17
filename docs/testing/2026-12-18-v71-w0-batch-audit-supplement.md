# v71 W0 批次稽核補充紀錄（2026-12-18）

## 核對基準與保護界線

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 本輪核對的 main HEAD：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 稽核分支：`audit/w0-custom-state-flow-2026-12-18`
- 稽核分支原有 Commit：`d644862ff25122d19eb1d732a8d116d17ec2982d`（相對 main ahead 1、behind 0）
- v70 FIX8 唯讀；本輪未修改產品 HTML、Builder、BAT、EXE；未操作 Google Sites、未發布；未接觸玩家資料。

## 一、F-168 舊矩陣與最新 main 的差異

先前 F-168 文件引用的候選 HTML Blob SHA 為 `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`，與本輪 main 上的 `1923bfe9ea6e1d892a9ec2630f064ed207fd97db` 不同。因此 F-168 的「49 組」不能直接當成目前 main 的完整最終計數。

本輪以最新 main 重新核對 F-168 的四個具體重現案例，四例仍可由目前程式欄位結構確認：

| 角色／預設 | 目前角色欄位 | 預設差值 key | 結果 |
|---|---|---|---|
| 葉瞬光 `shunguang`／`drill_rig` | `atk, cr, cd, pen` | `er` | 不支援 |
| 南宮羽 `nangongyu`／`steam` | `am, ap, atk, pen` | `er` | 不支援 |
| 耀嘉音 `astra`／`cradle` | `atk, er, cr, cd` | `pen_p` | 不支援 |
| 照 `zhao`／`reel_projector` | `hp, er, cr, cd` | `imp` | 不支援 |

程式根因仍存在：
- 自訂預設的「同職業」分類只檢查 `preset.role === agent.role`，未檢查預設差值 key 是否存在於目前角色欄位。
- `getEffectiveVariant()` 以目前角色的 `baseV.fields` 建立 `newFields` 與 `ratioMap`；預設帶入但欄位不存在的 key 不會進入計算。
- 因此預設可能顯示為已選取，但缺少對應欄位的差值不會改變目標面板或分數。

### 最新 main 的第一個／預設 variant 靜態矩陣

以目前主程式的 `AGENTS` 與 `A_RANK_AGENTS` 註冊資料（共 37 個角色）及 `W0_CUSTOM_PRESETS`（43 筆含空白手動項目）重新比對，同職業預設的差值 key 與角色第一個／預設 variant 欄位：

- **68 組角色 × 預設配對**至少有一個 delta key 不存在。
- 其中 **42 組**是非零差值欄位缺失；另 **26 組**來自零差值 key 缺失。
- 這是「第一個／預設 variant」的靜態欄位相容性結果，不是 68 個公式錯誤，也不是最終全影畫矩陣。

| 預設 ID | 缺欄位角色數 | 缺欄位角色 |
|---|---:|---|
| `tusks_of_fury`（零差值） | 4 | 照、知更鳥、潘引壺、賽斯 |
| `spectral_gaze` | 1 | 南宮羽 |
| `dream_lit_hearth`（零差值） | 7 | 麗娜、耀嘉音、柚葉、千夏、妮可、露西、蒼角 |
| `drill_rig` | 1 | 葉瞬光 |
| `compiler` | 1 | 星見雅 |
| `hellfire`（零差值） | 4 | 琉音、南宮羽、諾姆、洛克茜 |
| `restrained`（零差值） | 4 | 琉音、南宮羽、諾姆、洛克茜 |
| `steam` | 8 | 萊卡恩、珂蕾妲、青衣、萊特、扳機、橘福福、南宮羽、普拉克 |
| `fossil` | 4 | 琉音、南宮羽、諾姆、洛克茜 |
| `demara` | 4 | 琉音、南宮羽、諾姆、洛克茜 |
| `six_shooter` | 4 | 琉音、南宮羽、諾姆、洛克茜 |
| `cradle`（零差值） | 7 | 耀嘉音、柚葉、盧西婭、千夏、妮可、露西、蒼角 |
| `bashful_demon` | 1 | 盧西婭 |
| `slice` | 7 | 耀嘉音、柚葉、盧西婭、千夏、妮可、露西、蒼角 |
| `transmorpher` | 2 | 凱撒、賽斯 |
| `peacekeeper` | 2 | 照、知更鳥 |
| `tremor_trigram` | 1 | 凱撒 |
| `reel_projector` | 4 | 照、知更鳥、潘引壺、賽斯 |
| `spring_embrace` | 2 | 照、知更鳥 |

**解讀限制：** 目前 68 組已由最新 main 的註冊資料和預設清單重新計算，但仍需逐一展開所有額外影畫 variant；同一角色在不同 variant 可能有不同欄位。正式修正前應以程式實際 runtime 的每個 variant 再跑一次矩陣測試。

## 二、7 筆零差值預設

最新 main 的 `W0_CUSTOM_PRESETS` 仍有以下 7 筆零差值：

| 預設 ID | 標示效果 | 實際 delta |
|---|---|---|
| `tusks_of_fury` | +18% 衝擊 | `imp: 0` |
| `dream_lit_hearth` | +30% 生命 | `hp: 0` |
| `hellfire` | +18% 衝擊 | `imp: 0` |
| `restrained` | +18% 衝擊 | `imp: 0` |
| `cradle` | +24% 穿透率 | `pen_p: 0` |
| `qingyi_ding` | +25% 生命 | `hp: 0` |
| `radiowave` | +25% 生命 | `hp: 0` |

目前計算流程對零差值不會產生任何欄位或分數變動（`if (!delta) return f`）。這是可確認的程式事實，但**尚不能單憑零值判定數值錯誤**：差值定義是相對 0+1 專武的局外面板差，理論上可能存在替代音擎與基準專武該項數值相同的情況。

待辦是逐筆核對角色基準面板、音擎白值／主屬性與 0+1 比較口徑；若實際應有非零差值，才列為數值 Bug。另需補上 UI 提示，避免玩家把「已選取」誤解成「已有有效數值變化」。

## 三、與上一輪狀態流程發現合併判讀

以下仍是最新主程式已確認的靜態事實，尚未瀏覽器實機驗證：

1. W0 tier 與 custom 差值仍放在全域單一 state，未按角色 ID 分開。
2. 角色／影畫切換共用 `selectAgent()` 流程，未見自訂預設的角色相容性重驗。
3. W0 tier/custom 未列入偏好保存與啟動還原欄位。
4. 以上是狀態流程風險；是否造成玩家實際評分污染、重新整理後重置是否符合正式產品需求，仍待受控實機測試與正式需求確認。

## 四、狀態與下一批工作

- 已完成：最新 main／Blob 核對；四個 F-168 重現案例重新核對；最新 main 第一個／預設 variant 的 37 角色 × 同職業預設欄位矩陣；7 筆零差值清單重新核對；自訂差值套用路徑確認。
- 靜態檢查：完成上述範圍。
- 尚未完成：所有額外影畫 variant 的完整矩陣；7 筆零差值的遊戲面板基準比較；角色切換／影畫切換／重新載入的瀏覽器實測；最終 Bug 總表。
- 實機測試：未執行。
- 產品 HTML Diff：無。
- Google Sites：未修改、未發布。
- 修正策略：先完成全 variant 矩陣及基準核驗，再提出最小修正與回歸測試；本輪不改產品程式。


## 五、全影畫 variant 追加重算

後續已將每個角色的多個 `variants[].fields`，以及程式後段以 `AGENTS.<id>.variants.push()` 追加的變體納入靜態比對。最新 main 的來源宣告共整理出 **37 個角色、42 個 variant**。

- **82 組 variant × 同職業預設**至少有一個差值 key 不存在。
- 去重後為 **69 組角色 × 預設配對**，代表同一角色的多個 variant 可能重複遇到同一缺欄位問題。
- 其中 **51 組 variant 配對**涉及非零差值缺欄位；**31 組**涉及零差值 key 缺欄位。
- 這些是欄位相容性問題，不代表 82 個獨立公式錯誤。

| 預設 ID | 缺欄位 variant 數 | 涉及角色配對數 |
|---|---:|---:|
| `tusks_of_fury`（零差值） | 5 | 4 |
| `spectral_gaze` | 1 | 1 |
| `dream_lit_hearth`（零差值） | 8 | 7 |
| `drill_rig` | 1 | 1 |
| `compiler` | 2 | 1 |
| `hellfire`（零差值） | 5 | 4 |
| `restrained`（零差值） | 5 | 4 |
| `steam` | 8 | 8 |
| `fossil` | 5 | 4 |
| `demara` | 5 | 4 |
| `six_shooter` | 5 | 4 |
| `cradle`（零差值） | 8 | 7 |
| `bashful_demon` | 1 | 1 |
| `slice` | 8 | 7 |
| `transmorpher` | 2 | 2 |
| `peacekeeper` | 3 | 2 |
| `tremor_trigram` | 2 | 2 |
| `reel_projector` | 5 | 4 |
| `spring_embrace` | 3 | 2 |

額外 variant 數量主要來自星見雅、儀玄、洛克茜、千夏、知更鳥；各自的欄位已按 source 中宣告的每個 variant 分開計算。知更鳥的生命 variant 欄位比一般 variant 少回能欄位，故必須按 variant 驗證，不能只按角色做一次判斷。

**本次靜態全 variant 矩陣已完成。** 尚待瀏覽器實機驗證：選取不相容預設時的 UI 表現、切換影畫後是否仍顯示已套用，以及實際分數是否完全未變。若後續程式新增角色或 variant，矩陣需重新生成。
