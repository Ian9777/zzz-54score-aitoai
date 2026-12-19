# v71 WP-27：手動面板欄位定義靜態盤點（第一輪）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`  
性質：唯讀靜態文字盤點；不是完整 AST／執行期 schema 擷取，不修改產品程式。

## 1. 本輪方法與覆蓋界線

以固定主程式 Blob 進行全文掃描，擷取符合下列明確欄位物件格式的定義：

`{ key, label, unit, step, maxVal }`

共命中 **159 個欄位定義片段、11 種 field key**。這是文字模式命中數，不等於 159 個獨立 variant，也不等於完整角色／variant 數。部分欄位由 cfg 等動態設定產生，部分資料格式可能不符合此正規表示式；因此不得把本輪數量當成全量 schema 覆蓋率。

## 2. Field key 分布

| key | 命中數 | 本輪觀察到的 unit | 備註 |
|---|---:|---|---|
| atk | 34 | 空字串 | 同 key 仍需核對角色公式與有效範圍 |
| cr | 30 | % | 百分比欄位 |
| cd | 28 | % | 百分比欄位 |
| er | 21 | /s、空字串 | **同 key 出現兩種 unit 表示，須追查空字串是否代表顯示省略或不同語意** |
| pen | 14 | 空字串 | 需區分穿透值與穿透率 |
| ap | 11 | 空字串 | 異常精通 |
| hp | 8 | 空字串 | 需核對基礎值／面板值範圍 |
| imp | 8 | 空字串 | 衝擊力 |
| def | 2 | 空字串 | 防禦力 |
| am | 2 | 空字串 | 異常掌控 |
| pen_p | 1 | % | 與 pen 不同 key，勿合併 |

## 3. 直接可見的相容性警訊

### 3.1 相同 key 不足以證明相容

`atk`、`cr`、`cd` 在多角色重複使用，但其 maxVal 可能來自不同 cfg、不同 variant、不同評分模型。僅以 key 相同就保留，仍可能把舊角色輸入帶入另一個角色。

### 3.2 er 存在 unit 表示差異

本輪 21 個 `er` 定義同時出現 `/s` 與空字串。需進一步檢查空字串是否只是個別資料定義漏標單位，或其實代表不同數值語意。未釐清前，`er` 不應自動列為 C0/C1。

### 3.3 pen 與 pen_p 不可互換

`pen` 是無單位數值欄位，`pen_p` 是百分比欄位。不能只因名稱相似而映射或保留。

### 3.4 maxVal 不是相容性證據

maxVal 可能是數字常數，也可能是 cfg 欄位、衍生值。欄位上限改變不等於語意改變；反之，上限相同也不代表語意相同。相容判斷仍需 agentId、穩定 variantId、field key、unit、semanticId、計分公式用途與允許範圍。

## 4. selectAgent 呼叫入口重新盤點

本輪以全文正規式掃描 `selectAgent(...)`，共 16 個命中：包含函式定義 1 個、實際呼叫 15 個。可辨識的操作類別：

- 搜尋／角色清單選角。
- W0 tier、custom preset、custom apply。
- T榜／raising 導覽。
- W 音擎變更。
- M 影畫推薦 variant 變更。
- 手動 variant 選擇。
- 語言切換（明確使用 keep）。
- 分享快照初始化。
- native desktop payload hydrate。
- mini panel 選角及前後切換。

這表示回歸測試不能只覆蓋一般角色清單與 W0 面板；還要覆蓋載入／初始化、分享快照、mini panel 等路徑。這些入口是否都應重設，需按使用者意圖分開核定。

## 5. 建議下一輪精確化工作

1. 以 AGENTS 資料結構為單位擷取每個 agent／variant 的完整 field list，而非只做全文 regex 統計。
2. 對每個欄位加入 agentId、variantId、key、label、unit、step、maxVal 原始表示、score 函式引用等欄位。
3. 優先追查 `er` 空 unit、`pen`／`pen_p` 差異。
4. 對動態 cfg 生成欄位另建解析規則；未能解析者標記 unknown，不猜測。
5. 將相容分級套用於實際 variant pair，產出 C0～C4 數量及逐欄依據。

## 6. 驗證界線

- **已完成：** 指定主程式 SHA 的全文掃描；159 個符合格式的欄位片段、11 種 key；16 個 selectAgent 命中（含定義）。
- **已確認的警訊：** er 同 key 有兩種 unit 表示；pen 與 pen_p 分屬不同 key。
- **未完成：** 完整 AGENTS AST 擷取、全角色／variant 欄位 schema 對照、semanticId 建立、瀏覽器互動測試、Windows／pywebview 實機測試。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8、Google Sites。
- **未核准：** C0～C4 政策仍是決策草案，不可直接修改產品。
