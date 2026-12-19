# v71 WP-27 手動面板欄位相容與保留策略（決策草案）

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
稽核分支：`audit/w0-custom-state-flow-2026-12-18`  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
性質：唯讀靜態分析與產品決策草案；不修改程式，不視為已核准規格。

## 1. 問題界定

目前 `selectAgent(key, variantIdx, presetMode)` 的 `max` 模式會將目標 variant 每個 field 的 `state.values[field.key]` 設為 `maxVal`。主要玩家操作（角色、M、W、variant、W0 tier/custom、mini panel、raising/tier jump）均可走到這個路徑。即使同角色同 variant，只變更 W 或 W0 custom，也可能覆蓋手動輸入。

不能將所有呼叫一律改成 `keep`：`keep` 僅以 field key 相同作保留依據，沒有證明兩欄位的單位、計算語意、上限及分數權重相容。

## 2. 欄位相容分級

| 等級 | 判定條件 | 建議處理 | 例子／注意 |
|---|---|---|---|
| C0 完全相同 | agentId、variantId、field key、單位、語意、範圍均相同 | 保留手動值 | 同角色同 variant 只改 W 或 W0 顯示基準時 |
| C1 安全延續 | agent 不變；field key/單位/語意一致；新上限變更但值仍在允許輸入範圍 | 保留原值，重新計分；若超過新上限，保留原始值並顯示超限提示，不靜默夾限 | 上限調整需分清顯示上限與評分有效上限 |
| C2 需轉換 | 同一屬性但單位或尺度不同，且有明確、可逆、經核准的轉換 | 暫不自動轉換；顯示需重新確認 | 百分比與倍率、基礎值與加成值 |
| C3 不相容 | key 相同但語意不同，或角色不同且無明確對應 | 不帶入；使用目標預設 | 不可因都叫 atk 就假設公式基準一致 |
| C4 新增／移除欄位 | 目標 variant 有新欄位，或舊欄位不存在 | 新欄位用明確預設；舊值只可暫存，不參與目標計分 | 舊欄位暫存的生命週期需另定 |

## 3. 依操作類型的建議策略

| 操作 | 建議策略 | 需要防範 |
|---|---|---|
| 同角色同 variant 改 W | C0/C1 保留手動值 | W 變更不應意外重置面板 |
| 同角色改 M | 先比較 variant 欄位定義；逐欄 C0/C1 保留，C2/C3 不自動沿用 | 影畫可能改變 variant 推薦及欄位意義 |
| 同角色切 variant | 逐欄做相容判定；不可整包盲目 keep | 相同 key 不代表相同語意 |
| W0 tier／custom preset／apply | 若只改基準或隊伍條件而欄位定義不變，保留面板；若欄位定義變更則逐欄判斷 | 目前 W0 custom apply 也會觸發 max |
| 跨角色切換 | 不直接帶入前一角色的 state.values | 同名欄位可能有不同評分模型 |
| raising／tier jump／mini panel 導覽 | 視為跨角色切換，沿用跨角色政策 | 避免導覽捷徑有不同資料保留行為 |
| 語言切換 | 保留所有值，不重新套 max | 目前使用 keep，應列回歸測試 |
| 初次啟動／載入 | 依明確初始化／存檔政策 | 不與使用者工作階段內切換混為一談 |

## 4. 暫存資料模型草案

如產品決定保留使用者切換角色後再切回的輸入，建議暫存鍵至少包含：

- `agentId`
- `variantId`（若缺少穩定 ID，需先補規格，不能只依 array index）
- `fieldKey`
- `unit`
- `semanticId`（需由資料表提供穩定語意識別）
- `value`
- `updatedAt`（僅供暫存淘汰／除錯，不作多裝置來源仲裁）

暫存應與正式 Box、notes、prefs、W0 custom state 分開；不可默默混入既有完整 payload。跨工作階段保存、雲端同步、匯出匯入均是獨立決策。

## 5. 最小可驗收規則

1. 同角色同 variant 改 W：所有面板手動值完全不變，分數按新 W 重新計算。
2. 同角色同 variant 改 W0 preset：若 field schema 未變，面板手動值不變。
3. 同角色切 M／variant：只保留逐欄證明相容的值；其他欄位依核准預設處理。
4. 跨角色：不將上一角色數值直接套到下一角色。
5. 語言切換：所有面板值不變。
6. 任一切換後，畫面欄位、state.values、分數及提示必須一致。
7. 若有欄位被重設，必須可辨識地告知使用者，不可靜默覆蓋。
8. 回歸測試涵蓋所有已盤點的 selectAgent 呼叫入口，而非只測角色清單。

## 6. 尚待負責人決策

- 跨角色輸入是否暫存、暫存多久、何時清除。
- 同角色跨 variant 是否保留 C1 欄位。
- 超過新 variant 上限時，是否保留原值並警示（建議如此），或要求確認。
- 是否保存手動面板跨工作階段；若是，是否納入新 schema。
- C2 轉換是否允許，以及誰負責維護 semanticId／單位對照。
- 角色／variant資料表是否提供穩定 variantId 與 field semanticId。

## 7. 驗證狀態

- **靜態確認：** selectAgent 的 max/keep 行為與呼叫入口已盤點。
- **本文件完成：** 相容分級、操作策略、暫存模型及驗收規則草案。
- **尚未執行：** 瀏覽器互動測試、欄位 schema 全量機器比對、Windows／pywebview測試。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8、Google Sites。
- **未核准：** 本文件所有策略均為建議，不能直接視為正式產品決策。

## 8. Repository 基線（提交前）

- main HEAD：`8f1a43d76c5a8be6b35e49719de00e7ff359b645`
- audit HEAD：`01afd0fdac1e6b8584cdfab212187bc19c6346cf`
- audit 相對 main：ahead 112、behind 2。
- v71 主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- Builder Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
