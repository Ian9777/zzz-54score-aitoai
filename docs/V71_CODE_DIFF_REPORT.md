# ZZZ 54 Score v71｜程式差異初步報告

- 日期：2026-12-14
- 狀態：三份可取得原始 HTML 已完成文字級／函式名稱／語法抽樣比對；主線共用 HTML 尚未完成本機位元組級 diff。
- 本報告不是完整程式安全審查、不是完整公式驗證，也不是 v71 發版驗收。

## 1. 比較範圍與檔案識別

| 別名 | 原始檔 | 大小 | SHA-256／Git Blob |
|---|---|---:|---|
| FIX8 | 51_s_8_a_box_v70_FIX8.html | 735,315 bytes | 26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a |
| Hotfix 3 | ZZZ54Score_v70_FIX8_Packaging_Hotfix3.html | 748,942 bytes | 7f57573cf82096490e8d16de93ac7235f8dda3f5d4d9286bdd0b38943afd50f0 |
| 邊際診斷 | ZZZ54_v71_marginal_value_diagnostic.html | 738,938 bytes | 4a73c486fb70029d9b9b726e8f2de7bdcca2c766152cec5650813b6e0a64c882 |
| main 共用來源 | shared/app/ZZZ54Score_v70_Source.html | 828,540 bytes | Git Blob 1923bfe9ea6e1d892a9ec2630f064ed207fd97db |

前三份原始 HTML 均已 materialize 到本次工作容器；main 共用來源目前只核對 Repository Blob、大小、標記及結構抽樣，沒有取得到同一容器做完整逐行比較。因此本報告不聲稱已完成四方完整 diff。

## 2. 靜態比較結果

| 項目 | FIX8 | Hotfix 3 | 邊際診斷 |
|---|---:|---:|---:|
| 行數 | 8,753 | 8,934 | 8,794 |
| inline JS 區塊 | 2 | 2 | 2 |
| JS 區塊 Node --check | 2/2 PASS | 2/2 PASS | 2/2 PASS |
| HTML id 字串計數 | 149 | 152 | 150 |
| 四態邊際診斷 | 無 | 無 | 有 |
| THEORY_MEASURED_AGENT_IDS | 無 | 有，44 個清單 ID | 無 |
| 獨立理論狀態函式 | 無 | getTheoryMeasurementStatus | 無 |
| 獨立來源狀態函式 | 無 | getAgentDataSourceStatus | 無 |

ID 靜態掃描有一筆字串 \u0024{k} 被 regex 當成重複 ID；這是模板字串動態值的抽樣誤報，不應當成真實 DOM 重複 ID。這輪沒有透過瀏覽器枚舉完整動態 DOM，因此不宣稱 ID 的動態唯一性已通過。

## 3. 行級差異統計

以 Python difflib 對實際 HTML 逐行比較：

- FIX8 → Hotfix 3：33 個 unified-diff hunk，新增兩個具名狀態函式；主要差異包括資料狀態搜尋分類、桌面下載 Modal、下載／打包說明、更新標記與多語文案。
- FIX8 → 邊際診斷：3 個 hunk；主要差異是 v71 開發版 badge、插入 marginal-value-box、加入邊際收益四態診斷區塊。
- Hotfix 3 → 邊際診斷：36 個 hunk；確認兩者不是可直接互換的同一版本，不能整份覆蓋。

## 4. 各線應保留與待核對功能

### FIX8 基準

- 保留 54 詞既有 benchmark 與角色專屬極限面板，作唯讀回歸依據。
- 不可把此檔直接覆蓋主線共用 HTML，也不可將它改名成 v71 就當作完成整合。

### Hotfix 3 線

- 增加 THEORY_MEASURED_AGENT_IDS 清單（44 IDs）以及兩個具名狀態函式：getTheoryMeasurementStatus、getAgentDataSourceStatus。
- 加入理論測定狀態與資料來源狀態的搜尋分類，概念上應保留其分離。
- 包含下載 UI、離線 BAT／EXE 建置說明、版本旗標及較完整的電腦離線 Modal。
- 但該線標題仍是 v70；44 個理論測定 ID 是現有程式的歷史標記，不代表已由本輪逐一重算與獨立驗證。
- 其中 BAT／EXE 說明與 Windows 成品未經本輪 Windows 10／11 實機驗證，不能直接對外提供。

### 邊際診斷線

- 在評分面板中新增 marginal-value-box。
- 加入四態：仍有收益、目前公式平坦／封頂、增加後分數下降、無法判定。
- 將差值文案定義為模型評分百分點，不是實際傷害或每次副詞條價值。
- 公式出錯／非有限值不再一律偽裝成 0，這個防錯概念應保留。
- badge 已顯示 v71 開發版，但程式核心仍源自 FIX8；版本標籤不代表整合已完成。

## 5. 已確認的 105% 診斷限制

邊際診斷線目前在計算診斷差值前，仍使用：

- rawPct = Math.min(105, Math.max(0, res.pct))
- pct = stage === 'extreme' ? rawPct : Math.min(105, ...)

而共用角色 score() 函式中也有多處 Math.min(105, ...)；診斷線並沒有從模型取得未截斷的 raw score。

因此：當某個角色或輸入已經受 105% 上限截斷時，屬性再增加所造成的公式變化可能被上限遮蔽，診斷面板可能把「分數被顯示上限遮住」誤認成「模型已平坦」。

**修正方向：**
1. 模型層回傳未截斷分數與顯示分數兩者，兩者名稱與用途明確區分。
2. 邊際診斷只使用未截斷的模型分數；玩家正式 UI 才使用既有的顯示上限。
3. 對 104.9%、105.0%、105.1%、遠高於 105% 等邊界建立合成測試，確認診斷變化不會被 UI clamp 吃掉。
4. 未完成前，不得把「105% 以上已無收益」當成公式結論。

## 6. 其他高優先阻擋

1. Hotfix 3 中 65/35、70/30、75/25 等 overflow 比例是固定經驗／功能分配值；不能宣稱是即時計算出的精確邊際收益。
2. 逐角色 variant、條件 Buff、能量／生命／攻擊轉化、穿透與異常門檻仍需逐項核實；4 類共用建模器不等於只有 4 個角色公式。
3. Hotfix 3 的 44 個理論測定 ID 必須核對角色 benchmark、54 詞合法分配、來源與計算依據；未驗證者不得自動顯示為已測定。
4. sourceStatus 與 benchmarkStatus 必須分開；官方公開、社群參考、玩家推算、來源未核實不可互相升格。
5. 54 詞需驗證六槽主詞條、各槽四種不同副詞條、主副詞條互斥、三線／四線起始與升級次數，不能只用 maxVal 推出理論極限。
6. Box／JSON／localStorage 寫入、關閉重開、損壞資料、版本遷移與失敗回復尚未由本輪完整驗證。
7. Hotfix 3 的 Windows BAT／EXE 說明不能取代 Windows 實機結果；BAT .txt 檢查副本禁止執行。
8. R3 Builder 僅支援 Python 3.15.3 Preview，預設 HTML 不在 main；不能用它作正式桌面版發行流程。

## 7. 下一步決定

**建議的暫定整合方向：** 以 Hotfix 3 的介面／資料狀態功能作為可移植候選，從受保護 FIX8 的新工作副本重新建一條整合線，再把邊際診斷四態作為獨立功能區塊移植進去；不可直接修改 FIX8 或直接用任何整份 HTML 覆蓋 main。

在正式選定 canonical source 前，還必須：
- 完成 main 共用來源的 raw 檔差異檢查；
- 核對 Hotfix 3 的 44 個 benchmark ID 與每個來源狀態；
- 排除下載 UI 中尚未 Windows 驗證的 BAT／EXE 宣稱；
- 先解決 105% raw score 與顯示 score 分離。

這只是最安全的候選整合路線，不是已建立或已合併的 v71 主程式。

## 8. 2026-12-14 補充核對｜main 共用來源與 Preview 1.4 分支

本節是針對先前「main 共用來源尚未取得 raw 內容」的補充。GPT-6 已透過 Repository 讀取完整 `shared/app/ZZZ54Score_v70_Source.html`，並與 Library 中三份候選檔的已知大小／SHA 及 Preview 1.4 分支的具名區塊交叉核對。這仍是靜態程式檢查，不是瀏覽器、遊戲或 Windows 實測。

### 8.1 105% clamp：四條主要候選線都沒有真正解決

| 檔案／分支 | 識別 | `Math.min(105,` 出現次數 | `updateScore()` 使用方式 | 結論 |
|---|---|---:|---|---|
| v70 FIX8 Library 原件 | 735,315 bytes；SHA-256 `26a7ec262e196cf37924d6affbaf8f11485884194a27fca36cb8da9b16fddd3a` | 36 | `res.pct` 先被限制到 0–105，再寫入 `lastComputedPct` | 未提供未封頂模型值 |
| Hotfix 3 主程式 | 748,942 bytes；SHA-256 `7f57573cf82096490e8d16de93ac7235f8dda3f5d4d9286bdd0b38943afd50f0` | 36 | 同樣先限制到 105 | 未提供未封頂模型值 |
| 邊際診斷線 | 738,938 bytes；SHA-256 `4a73c486fb70029d9b9b726e8f2de7bdcca2c766152cec5650813b6e0a64c882` | 36 | 診斷前取得的 `res.pct` 已受模型／顯示上限限制 | 四態診斷不能可靠判斷 105% 以上的公式變化 |
| main 共用來源 | `shared/app/ZZZ54Score_v70_Source.html`；Blob `1923bfe9ea6e1d892a9ec2630f064ed207fd97db` | 36 | 第 5357–5360 行先呼叫 `v.score`，再以 `Math.min(105, Math.max(0, res.pct))` 限制，之後才寫入 `lastComputedPct` | 問題仍在 |
| Preview 1.4 | `preview/v70x-early-1-4-recovery-test` 分支檔案；Blob `315ea81fdb879f2e08e592186004bbf26d6b3eed` | 36 | 第 5439–5442 行同樣先限制 `res.pct` | 亦未解決 |

**必要修正層級：** 不能只改 `updateScore()` 的顯示行。多個角色 variant 的 `score()` 本身已含 105 上限；必須在模型介面提供未封頂結果（例如 `rawPct`）與顯示值（例如 `displayPct`），再讓畫面沿用既有上限，而邊際診斷只使用未封頂值。所有角色 variant 都要經過測試，不能只修單一角色。

最低合成測試：104.9%、105.0%、105.1%、110% 及公式回傳非有限值；須證明 UI 仍受限於既有顯示政策，但診斷可以正確分辨模型增減、平坦、封頂及錯誤。FIX8 保持唯讀，不把修正寫回基準。

### 8.2 卡芙卡前瞻排除：Preview 1.4 已有可移植實作，main 共用來源尚未同步

- main 共用來源的 `PREVIEW_AGENTS` 在第 3458 行將 `kafka` 標記為前瞻。
- main 的固定 `SEARCH_CATEGORY_PRESETS` 中，8 個陣營 predicate（第 6789–6850 行）沒有統一加上 `!PREVIEW_AGENTS[k]`。計數由第 6888 行的 `ORDER_KEYS.filter(k => item.test(k, AGENTS[k])).length` 計算。這種寫法容易在新增相應陣營分類或調整成員清單時，把前瞻角色帶入分類結果。
- Preview 1.4 分支（Blob `315ea81fdb879f2e08e592186004bbf26d6b3eed`）已有 `buildFactionSearchPresets()`，第 6703–6721 行分別在陣營集合、成員名稱及 predicate 三處排除 `PREVIEW_AGENTS[k]`。這是目前已找到的可移植修正。
- Preview 1.4 的獨立 recovery-test 副本把 `PREVIEW_AGENTS = {}`，只用來模擬正式實裝後解除前瞻標記；不得把這個測試副本當作正式資料，也不得因此提前恢復卡芙卡。
- 可移植到 v71 的驗收條件：前瞻角色不出現在一般角色清單、未測定列表、來源分類列表、陣營集合、陣營成員名稱、陣營人數、T 度榜及其他統計；解除前瞻標記的測試副本才恢復正常。正式資料仍保留 Kafka 的前瞻旗標，直到正式實裝資訊有可核實依據。

### 8.3 狀態與來源資訊

- main 共用來源的 `THEORY_MEASURED_AGENT_IDS` 有 44 個 ID；這只能說明程式有一份標記清單，不代表本輪已逐角色重算 54 詞合法性、公式與來源。
- `AGENT_DATA_SOURCE_STATUS` 目前是空的 `Object.freeze({})`，未知角色預設為 `unverified`。理論測定狀態與來源狀態分離的程式架構值得保留，但 44 個「已測定」ID 仍需逐項審查。
- main 共用來源的本機儲存仍使用 `zzz_v34_box_v1` 等 v70 系列鍵，未見獨立 schema version；候選 v71 工具已使用獨立 `zzz_v71_box_v1`／boxStore 概念。存檔相容與遷移仍是獨立阻擋，不得直接假設兩者相容。

### 8.4 下一個工程交付（不動正式基準）

1. 鎖定 v71 整合工作副本的來源組合與 manifest；先不把任一整份候選 HTML 覆蓋到 main。
2. 以 Preview 1.4 的 `buildFactionSearchPresets()` 作為 Kafka 前瞻排除的可移植依據，建立一般／前瞻解除旗標兩組回歸測試。
3. 設計並實作模型層 `rawPct`／`displayPct` 分離，盤點所有角色 variant 中 105 上限的位置，逐個驗證。
4. 再整合 Hotfix 3 的資料狀態／UI 功能與邊際診斷；完成後才決定 canonical source 並更新 manifest。

**本節完成範圍：** 已完成 main 完整原始碼讀取、105% 限制定位、Preview 1.4 陣營排除實作定位，以及候選檔雜湊／尺寸核對。尚未修改任何產品 HTML、建立整合分支、合併功能、完成角色公式全量審計、執行瀏覽器／Windows 測試或發布 v71。



## 4. 2026-12-14｜v71 工作分支第一輪：rawPct／displayPct 與 Kafka 前瞻隔離

**基準**
- main HEAD：`a1aab1144fb2a7f00af30675b1ef41aa36f1f85c`
- 原始唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 原始 Git Blob：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- v70 FIX8 唯讀基準：不在本輪變更範圍。

**分數模型**
- 40 個 `score(v)` 方法中，有 27 個模型方法在回傳前執行 105% clamp。
- 這 27 個方法改為保留模型公式原式，先產生 `rawPct`，再產生 `displayPct = Math.min(105, rawPct)`，並保留 `pct = displayPct` 及既有 UI 相容欄位。
- 共用 `updateScore()` 優先讀取 `res.rawPct`；無 raw 欄位的 13 個方法以原 `res.pct` 作為 raw fallback。畫面分數仍採 0–105 clamp。
- Box 的 `pct` 維持舊顯示／統計欄位；新增 `rawPct` 保存未封頂模型輸出。舊 Box、舊 JSON、舊分享 v14 均可讀取；分享 v15 寫入第四欄 rawPct。
- 這輪沒有改任何角色基準常數或 54 詞分配公式。

**Kafka 前瞻**
- 從 Preview 1.4（Blob `285a16a9182f860faa589036304a4e181828b1d5`）移植完整 `getFilteredAgents()` 與動態 `buildFactionSearchPresets()` 區塊。
- 前瞻角色預設不進一般清單；只有直接搜尋角色 ID／名稱時才顯示。動態陣營清單、成員名稱與 predicate 均排除前瞻角色。
- 角色資料仍維持原前瞻旗標，沒有解除 Kafka 的 Preview 狀態。

**未動與待查**
- `crBase = s.cr + 44` 與 `crBase = s.cr + 43` 均原樣保留。現有證據只確認兩處存在，不能推導應改成 +72 或統一偏移。
- 未修改 v70 FIX8、main、Google Sites、BAT 或 EXE。

**本輪靜態核對**
- 27 個受影響模型方法全部具備 rawPct／displayPct 回傳欄位；原有 pct 欄位仍存在。
- 40 個 score 方法數量未變；+44、+43 各一處且未變。
- Box 的清理、儲存、分享序列化及舊格式解碼均已納入 rawPct。
- 本輪未完成 Node 語法、全角色數值、瀏覽器、Windows 與 LocalStorage 重開測試；不可標記為實機通過。


## 5. 2026-12-14｜rawPct 區塊格式校正與公式一致性

- 修正第一輪提交中 rawPct 區塊首行縮排重複及 pct 行多餘分號。
- 逐項抽取 main 原始版本 27 個模型層 clamp 公式，與工作分支 27 個 rawPct 表達式比較；27/27 完全相同。
- 新增 `.github/workflows/v71-static-validation.yml`，後續 push 自動執行 Node.js 22 inline script 語法檢查及核心靜態斷言。工作流程尚未執行，不預先標記語法通過。


## 6. 2026-12-14｜+44／+43 角色歸屬與差異

- `+44` 對應挽晝（Sunbringer），模型採用 20% 防禦降低假設（`953 * 0.80`），基準為防 3,023／暴率 129.3%。
- `+43` 對應克拉蕾（Claret），模型未採同一防禦降低假設（`953`），基準為防 2,980／暴率 130.5%。
- v70.15、main、Preview 1.4 均保留此配置；目前尚無遊戲內增益來源足以證明兩者的暴率門檻完全正確。故本輪保留兩者，不統一，不把現有差異宣稱為已驗證正確。


## 7. 2026-12-14｜Box 本機資料 schema v2 遷移

- 保留既有 `zzz_v34_box_v1` key，新增 `zzz_v34_box_schema_v2` marker。
- 啟動時 sanitize Box，舊紀錄缺少 rawPct 時回填 pct；不清除舊 key、不另造玩家資料庫。
- `saveStorage()` 寫入 schema marker，桌面 payload 增加 `boxSchemaVersion: 2`；保留 `version: 'v70'`，等待 Windows EXE 相容性驗證後再決定是否更新。
- 目前僅完成靜態路徑檢查，尚未完成實機重開與匯入匯出。


## 8. 2026-12-14｜Box 遷移資料保護加固

- 啟動讀取若遇到壞 JSON／非物件資料，不自動用空物件覆寫舊 key。
- 第一次後續成功寫入時先備份原始字串至 `zzz_v34_box_recovery_backup_v1`；備份或寫入失敗即停止 Box 寫入。
- sanitizeBoxData 保留合法 ID 格式的未知角色物件，已知角色仍套用欄位範圍清理。
- 初始遷移、saveStorage、桌面原生讀取統一走 persistBoxStorage。
- 實機測試尚未執行。


## 9. 2026-12-14｜0.4.8 四態邊際診斷整合

- 從 Library 參考檔 `ZZZ54_v71_marginal_value_diagnostic.html` 整合四態診斷區塊到 canonical source。
- 以 rawPct 優先計算局部敏感度，舊方法 fallback 至 pct；診斷值為模型分數百分點變化，不宣稱等於實際傷害或單次 roll 價值。
- 新增 rawPct >105% 的模型原始輸出提示；畫面評級仍封頂 105%。

## 10. 2026-12-14｜Hotfix3／桌面下載與 EXE Builder 安全修正

- Hotfix3／Preview 1.4 的 theory/source 分類與動態 faction preset 已整合；44 筆 Source Audit registry 未有外部來源 URL／roll matrix，source status 不標記為 verified。
- BAT marker 更新為 `.ver_v71_rawpct_schema2`。
- Hotfix4 Py3.15.3 EXE Builder 預設執行 Preflight；缺少精確 preview HTML 時阻擋建置，明確標示不供玩家發布。
- 移除硬編碼個人 Python 路徑。
- Box 遷移新增 pre-v71 一次性備份，備份失敗時不遷移。


## 11. 下載說明檔案路徑與用途校正

- 使用者說明中的 Google Drive 上傳來源改為 v71 唯一產品主程式 `shared/app/ZZZ54Score_v70_Source.html`，明確禁止覆寫 v70 FIX8。
- `zzz-54score-v70-offline.html` 保留為相容性檔名，僅供 BAT 啟動器；不再宣稱可直接供 Hotfix4 Py3.15 Preview Builder 使用。
