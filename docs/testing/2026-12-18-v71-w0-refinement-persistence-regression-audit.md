# F-218｜W0 精煉設定在存檔讀取時被重設為 W1（2026-12-18）

## 1. 版本與範圍
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 稽核分支：`audit/w0-custom-state-flow-2026-12-18`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 本輪主程式 Blob SHA：`1923bfe9ea6e1d892a9ec2630f064ed207fd97db`
- 僅靜態程式檢查及 JavaScript 語意測試，未修改產品 HTML。

## 2. 確認問題：精煉 W0（數值 0）被錯誤當成未設定，回退成 W1

三條讀取路徑均使用相同錯誤模式：

### A. 匯入 JSON 存檔
約第 7328 行：
```js
if (parsed.prefs.raterW !== undefined)
  state.raterW = Math.max(0, Math.min(5, Number(parsed.prefs.raterW) || 1));
```

### B. 瀏覽器 localStorage 偏好設定
約第 8056 行：
```js
if (savedPrefs.raterW !== undefined)
  state.raterW = Math.max(0, Math.min(5, Number(savedPrefs.raterW) || 1));
```

### C. 桌面版原生存檔
約第 8222 行：
```js
if (data.prefs.raterW !== undefined)
  state.raterW = Math.max(0, Math.min(5, Number(data.prefs.raterW) || 1));
```

UI 選擇器本身允許 W0；change handler 約第 7023 行直接使用 `parseInt(e.target.value, 10)`，所以選擇 W0 時狀態可正確設為數值 0。問題發生於讀取回復階段。

## 3. 可重現的語言層測試

JavaScript 中：
```js
Number(0) || 1   // 1（錯誤：W0 被改成 W1）
Number("0") || 1 // 1（錯誤：字串 W0 被改成 W1）
Number(0) ?? 1   // 0（保留合法 W0）
```

| 存檔值 | 目前程式結果 | 正確結果 |
|---|---:|---:|
| `0` | 1 | 0 |
| `"0"` | 1 | 0 |
| `1` | 1 | 1 |
| `5` | 5 | 5 |
| 欄位不存在 | 不進入分支，保留既有預設 | 依產品預設處理 |

三條路徑都會在合法存檔值為 0 時回退為 1。這是程式可直接證明的狀態還原錯誤，不依賴遊戲機制。

## 4. 影響範圍
- 玩家在評分器選擇 W0，偏好設定保存後重新開啟，可能恢復為 W1。
- 匯入包含 `prefs.raterW: 0` 的 JSON 時，可能恢復為 W1。
- 桌面版原生存檔載入相同資料時，也可能恢復為 W1。
- `getVariant()` 使用 `state.raterW ?? 1`，可正確保留 0；W0 差值／替代音擎建議會依精煉狀態分流。因此讀檔回退可能使後續計算與顯示使用錯誤精煉假設。
- 角色 Box 的 `w ?? 1` 等 nullish fallback 可保留 0；本次問題集中在三個使用 `Number(...) || 1` 的偏好讀取位置。

## 5. 修正方向（本輪未授權修改產品）
將三處讀取改為明確檢查數值是否有限，並保留 0，例如：
```js
const w = Number(parsed.prefs.raterW);
state.raterW = Number.isFinite(w)
  ? Math.max(0, Math.min(5, w))
  : 1;
```
三條路徑應共用同一個正規化 helper，避免日後修一處漏兩處。對欄位不存在、空字串、非法字串的預設政策需明確定義；合法數字 0 不可使用 `||` 當預設判斷。

## 6. 建議驗收案例
1. 選擇 W0，重新整理／重新開啟，確認仍顯示 W0。
2. 匯出含 `prefs.raterW: 0` 的 JSON，再匯入，確認仍為 W0。
3. 桌面版存檔含 `prefs.raterW: 0`，關閉並重開，確認仍為 W0。
4. 同樣測試 W1、W5，確認沒有回歸。
5. W0 狀態還原後，確認 W0 專武差值／替代音擎分支正確，與 W1 結果不同且符合選定配置。

## 7. 驗證界線
- 已完成：三個讀取點靜態確認，並與 W0 選擇器 change handler、`getVariant()` nullish fallback 交叉核對。
- 已完成：JavaScript truthy/falsy 語意測試，證明 0 經 `Number(x) || 1` 變成 1。
- 尚未完成：產品修改、瀏覽器重新載入實機測試、JSON 匯入實機測試、桌面 EXE 原生存檔實機測試。
- 未執行：Google Sites 操作／發布。
- 不代表所有 W0 差值數據均已驗證；本文件只確認 W0 精煉狀態讀取錯誤。

## 8. 分類與優先級
- 類型：玩家設定持久化／狀態還原 Bug。
- 優先級：高。此錯誤會把無專武玩家狀態改成有精煉專武的狀態，影響基準假設及 W0 替代音擎資訊。
- 根因：以 truthy fallback 處理合法數值 0。
- 修正應一次處理三個讀取點，並新增共用測試，不可只修瀏覽器其中一條路徑。
