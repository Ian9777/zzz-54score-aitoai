# v71 WP-27：音擎／W0 操作觸發手動面板重設的靜態追查

日期：2026-12-19  
主線：A｜v71 糾錯稽核  
分支：`audit/w0-custom-state-flow-2026-12-18`  
唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`  
主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`  
性質：唯讀靜態追查；不修改產品程式，不代表已核准修正方案。

## 1. 核心程式行為

`selectAgent(key, variantIdx, presetMode = 'max')` 在每次呼叫時，會取得目標 variant 的 `v.fields`，逐欄執行：

```js
v.fields.forEach(f => {
  if (presetMode === 'keep' && state.values[f.key] !== undefined) return;
  state.values[f.key] = presetMode === 'clear' ? 0 : f.maxVal;
});
```

因此只要呼叫端未明確傳入 `keep`，預設即為 `max`；即使角色與 variant 都沒有改變，也會將目標欄位逐一重設為 `maxVal`。

## 2. 本次確認的四個同角色／同 variant 觸發入口

在主程式 Blob SHA `1923bfe9ea6e1d892a9ec2630f064ed207fd97db` 中，精確搜尋 `selectAgent(state.agent, state.variantIdx, 'max')` 得到 4 個呼叫點：

| 入口 | 靜態確認的操作 | 呼叫結果 |
|---|---|---|
| W 音擎選擇 | `rater-w-select` change | 同角色同 variant 以 max 重建 |
| W0 tier | `.w0-pick` click，先改 `state.raterW0Tier` | 同角色同 variant 以 max 重建 |
| W0 custom preset | `w0-custom-preset` change，先更新 `state.raterW0Custom` | 同角色同 variant 以 max 重建 |
| W0 custom apply | `btn-w0-custom-apply` click，先讀取差值並更新 `state.raterW0Custom.deltas` | 同角色同 variant 以 max 重建 |

這四個入口不需要使用者切換角色或 variant，就會觸發面板欄位重設。

## 3. 影畫與 variant 入口

另確認：
- `rater-m-select` change 會先計算推薦 variant，再呼叫 `selectAgent(state.agent, nextVar, 'max')`。
- `mindscape-select` change 會呼叫 `selectAgent(state.agent, parseInt(...), 'max')`。
- 角色或 variant 變更的欄位重設與 W 音擎／W0 同角色操作的重設，根因相同，但使用者意圖不同，修正時不應混成一種行為。

## 4. 一個重要區分：W0 custom 資料與面板資料不是同一份

W0 custom 的差值保存在 `state.raterW0Custom.deltas`；玩家評分面板值保存在 `state.values`。

本次靜態程式片段顯示，W0 preset／apply handler 先更新 custom state，再呼叫 max preset 重建面板。也就是說：
- W0 custom 差值本身被更新，不代表玩家手動面板值被保留。
- 面板被重設，不代表 W0 custom 差值也一起遺失。
- 驗收必須分別檢查兩份 state，不能只看 W0 自訂欄位仍顯示原值就判定沒有資料覆蓋。

## 5. 建議的最小回歸測試

以下是測試要求，不是已執行結果：

1. 任選具有多欄位的角色，手動輸入非 max 值，僅改 W：所有相容欄位應保持原值，分數依新 W 重算。
2. W0 tier 切換：分別比對 `state.values` 與 `state.raterW0Tier`。
3. W0 custom preset 切換：確認 custom preset/deltas 更新，但手動面板欄位不被無提示重設。
4. W0 custom apply：確認輸入差值套用後，玩家面板欄位的保留政策一致且可見。
5. M／variant 切換：逐欄相容判定，不得因相同 field key 就盲目保留。
6. 跨角色切換：不得將上一角色值直接套入下一角色。
7. 對四個 W/W0 呼叫點及 M／variant 呼叫點逐一回歸，避免只修到其中一個 handler。

## 6. 修正方向與待核定事項

優先考慮把「改變評分條件」與「重設面板輸入」拆成兩個明確操作：W／W0 若只改變基準或增益，應重新計算而不重設玩家輸入；M／variant 則走逐欄相容政策。不可將所有呼叫一律改成 `keep`，也不可用 field key 相同作唯一相容依據。

仍待負責人核定：
- W／W0 改變時，是否一律保留目前角色／variant 的手動面板值。
- M／variant 間 C0/C1 欄位是否保留。
- 超過新 variant 合理範圍的舊值，建議保留原始輸入並顯示警示，不靜默夾限。
- 跨角色輸入是否暫存及其生命週期。

## 7. 驗證界線

- **已完成：** 從指定主程式 SHA 讀取原始碼；確認 selectAgent 重設迴圈及 4 個 W/W0 呼叫點；確認 M／variant 入口；區分 W0 custom state 與手動面板 state。
- **未完成：** 全角色欄位 schema 機器比對、瀏覽器互動測試、Windows／pywebview 實機測試。
- **未修改：** 產品 HTML、Builder、BAT、EXE、v70 FIX8、Google Sites。
- **未發布：** 未合併 main，未部署網站。
