# 2026-12-15｜1-2（Gemini Hydrogen）複核結果：Google Sites 與固定 Origin 持久化差異

> 狀態：已收到專案負責人轉交的 1-2 完整複核回覆；以下忠實整理其結論。這是診斷紀錄，不是產品修改或發布授權。

## 1. 根因分類與信心

### 主根因：Google Sites 內嵌 userHtmlFrame 的 Origin 動態變動（1-2 評估：高信心）

已知證據：
1. 同一份 canonical HTML（Blob SHA `239d95e7244ecfda3f68b6a319d623ab1dd4a45e`）在固定 Origin GitHub Pages，未修改程式碼，通過帶入示範 Box、重新整理、關閉瀏覽器重開三項實機驗收。
2. Google Sites 正確的 `userHtmlFrame` 在不同時間記錄到不同 Origin：
   - `https://1780516867-atari-embeds.googleusercontent.com`（02:22:18）
   - `https://1527179033-atari-embeds.googleusercontent.com`（另一筆重整前紀錄）
   - `https://1387129869-atari-embeds.googleusercontent.com`（02:56:39 重整後；`zzz_v34_box_v1` 讀不到）
3. 外層中介 `intermediate-frame-minified.html?r=` 的 query 曾在整頁重整前後變動（739195790 → 597317626）。此項僅為輔助證據，query 變動本身不等於 Origin 變動。

合理推論：Web Storage 依 Origin 隔離；若產品 iframe 被配置到不同子網域，新的 Origin 將讀取不同的 LocalStorage 儲存區，舊資料便無法直接取得。

待驗證：
- 尚未證明每一次立即 F5 都會取得新 Origin。
- 尚未完全排除瀏覽器清理、Storage Partitioning 或其他重設因素。
- IndexedDB、Cache Storage、同源 Cookie 同樣受 Origin／儲存分區影響，目前沒有證據證明改用 IndexedDB 可解決。

## 2. 已排除／未排除

- 已排除「LocalStorage 寫入即失敗」：正確 iframe context round-trip 成功；Box key `zzz_v34_box_v1` 589 bytes、Prefs key `zzz_v34_prefs_v1` 573 bytes 曾確實存在。
- 固定 Origin 下相同 HTML 可重整與重開後還原，支持保存與初始化流程在該環境正常；但不能單憑此項完全排除 Google Sites 特定啟動流程的覆寫可能。
- 尚未完全排除儲存區被清除及第三方 iframe Storage Partitioning 疊加影響。

## 3. 方案比較

### 方案 A（1-2 推薦）：正式工具改採固定 Origin 靜態託管
Google Sites 保留 FP／Ver-P 導覽，工具連結改在頂層視窗或新分頁開啟固定 Origin 靜態頁面，仍使用唯一 canonical HTML。

- 可行性：高；GitHub Pages 固定 Origin 三項實機驗收已通過。
- 限制：工具不再嵌在 Google Sites 外框。
- 資料遷移：舊動態 Origin 存檔無法自動搬移；需設計玩家自行匯出完整 JSON 備份，再匯入新網址的流程。
- 需專案負責人核准：正式部署架構改變，涉及 D-002 外殼決策。

### 方案 B（過渡）：保留 Google Sites 內嵌
只提供即時試算並引導下載完整 JSON 備份或離線 HTML；無法承諾 iframe 重整／重開後自動還原。

- 不符合現行自動持久化驗收條件。
- 若採用，需核准修改嵌入版驗收標準並明確告知玩家資料保存限制。

不得未經核准建立私人後端、Google Sheets、Apps Script API 或收集玩家資料。

## 4. 最小下一步實驗

在 Google Sites 候選頁帶入示範 Box，開啟 DevTools Console，執行環境必須切換至正確的 `userHtmlFrame`（`*-atari-embeds.googleusercontent.com`），而非 `top`。

重整前執行：
```js
console.log('BEFORE:', location.origin, localStorage.getItem('zzz_v34_box_v1')?.length)
```

立即 F5 整頁重整，重新切到正確的 `userHtmlFrame`，執行：
```js
console.log('AFTER:', location.origin, localStorage.getItem('zzz_v34_box_v1')?.length)
```

判讀：
- Origin 改變：進一步支持動態 Origin 根因。
- Origin 相同但 key 變 null：優先追查儲存區清除／分區或產品初始化流程。

這是最小實驗，不應將單次結果誇大為對所有重整情況的絕對證明。

## 5. 權限界線

本報告僅為診斷與方案建議。未授權修改 canonical HTML、Google Sites、正式頁面、PR 合併或發布。v70 FIX8 唯讀；只使用虛構測試資料。
