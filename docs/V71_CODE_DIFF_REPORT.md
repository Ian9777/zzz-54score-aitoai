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
