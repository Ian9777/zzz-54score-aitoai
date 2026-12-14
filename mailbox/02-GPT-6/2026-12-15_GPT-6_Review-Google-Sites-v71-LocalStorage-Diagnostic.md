# 2026-12-15｜GPT-6 審核：Google Sites v71 LocalStorage 持久化診斷回報

## 1. 結論摘要

- 狀態：**已重現資料重整後遺失；根因尚未定案；修正尚未執行。**
- 初步嚴重度：S2 / P1（沿用先前候選驗收暫定分類；是否調整仍需專案負責人決定）。
- 本次 1-2 提供的結構觀察進一步證明工具經 Google Sites 的 gstatic 中介 iframe 載入，但尚未取得實際執行產品 HTML 的最內層 frame origin，也未取得該 frame 的 LocalStorage 寫入／讀取結果。
- 因此目前不能在 A（寫入遭拒）、B（寫入後儲存區消失）、C（origin／partition 不同）、D（啟動流程覆寫）之間定案。尤其「r= 隨機參數改變」本身不等於 origin 改變；HTTP origin 由 scheme、host、port 決定，query string 不構成 origin。
- 不得以「Google Sites 限制」直接結案，也不得只加警語；不得未經同環境測試就改用 IndexedDB 或宣稱可解決。

## 2. Repository／正式決策基線（本次重新核對）

- Repository：`SRVSZiwei/zzz-54score-aitoai`
- PR #8：Draft／Open，未合併。
- 工作分支：`work/2026-12-14-v71-rebuild-v70.15-reference`
- 本次報告提交前 HEAD：`8e35013485ecf123a55d681b031345ff1834d2e2`
- 唯一產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- canonical source Blob SHA：`239d95e7244ecfda3f68b6a319d623ab1dd4a45e`
- v70 FIX8／main／Google Sites 發布內容均不得修改。
- D-001 明確規定：網站模式／桌面模式切換只控制介面與功能入口，不得自行改變評分公式、角色資料、存檔格式或存檔位置；共用 HTML 核心維持單一正式來源。
- D-001 同時要求正式網站使用網站模式；模式切換不能成為把網站保存要求默默降級成桌面專屬的理由。
- `docs/V71_ACCEPTANCE_CHECKLIST.md` 將重新開啟、關閉瀏覽器／程式再啟動、存檔自動回復列為驗收項目；未驗收不可勾選。
- 來源程式直接以 LocalStorage 讀寫 Box、prefs、notes、portraits；pywebview 磁碟保存是額外桌面路徑，不代表共用 LocalStorage 是桌面專屬。

## 3. 1-2 本次實機觀察（由專案負責人轉交，尚未獨立複驗）

### 環境
- 測試時間：2026-12-15 01:30:15 首次載入；01:31:20 外層整頁重整後（台灣時間）。
- 登出／一般訪客；桌面瀏覽器代理；viewport 1280×937；Sites iframe 1030×880。
- User-Agent 回傳 `[Restricted]`，瀏覽器／OS 版本無法確認。

### 結構
- 外層：`https://sites.google.com/view/zzz-54score/v71_candidate`，origin `https://sites.google.com`。
- 可見 depth-0 iframe：`id/name=60d2820033c1b3d7_1`，title「自訂內嵌」。
- iframe src 指向 `https://www.gstatic.com/atari/embeds/.../intermediate-frame-minified.html?...&r=...`。
- 首次載入與整頁重整後，query 參數 `r` 不同；回報的 origin 均為 `https://www.gstatic.com`。
- sandbox：`allow-scripts allow-popups allow-forms allow-same-origin allow-popups-to-escape-sandbox allow-downloads allow-storage-access-by-user-activation`。
- allow：null。
- 內層巢狀 iframe 因跨來源同源政策不可讀；實際產品 HTML 的 frame URL、origin、sandbox 與 storage 狀態未知。

### 重整測試
- Box 示範資料載入後顯示 13 位、29 金、82.2%。
- 單人面板「挽晝」防禦力由 3023 改為虛構 2500，畫面顯示 2,500 / 3,023、82.7% S。
- 外層整頁重整後，單人面板回到 3023／100.0% EX；Box 回到 0 位／0 金／0.0%。
- 兩項資料遺失重現。
- 未能測試內層 LocalStorage set/get、DevTools Application Storage、關閉分頁及瀏覽器重啟。

## 4. 技術判讀與不能過度推論之處

1. gstatic depth-0 iframe origin 與產品 HTML 最內層 frame origin 未必相同；目前無法判斷實際 LocalStorage 存在哪個 origin。
2. `r=` query 變更不代表 origin 變更。只有最內層 frame 的 scheme／host／port 改變，才是 origin 改變的證據。
3. `allow-storage-access-by-user-activation` 只表示 sandbox token／能力許可之一，不能證明 Storage Access API 已授權，也不能證明 LocalStorage 一定可寫。
4. sandbox 同時含 `allow-same-origin`，但這不足以單獨推斷最內層 frame 儲存一定可用；仍須在實際 frame 執行讀寫與 reload 測試。
5. 目前 1-2 的分類「高度指向 A 或 C」可作為待驗證假說，不是根因結論。B、D 仍不能排除。
6. 本機 HTTP origin 的 Chromium reload PASS 只證明該測試 origin 下的保存流程，不代表 Sites 巢狀 iframe 的儲存行為。

## 5. 專案負責人最後一哩 DevTools 測試（需要實際桌面瀏覽器）

請在 Chrome／Edge 桌面瀏覽器以登出一般訪客開啟候選頁，僅用虛構資料。測試前先開 DevTools：

1. 開啟 DevTools → Console；使用 Console execution context 下拉選單，選擇實際載入 ZZZ 54 Score HTML 的最內層 frame（不要留在 top／sites.google.com／gstatic 中介 frame）。
2. 在該 frame 執行唯讀環境檢查與專用診斷 key round-trip：
   ```js
   (() => {
     const key = '__diag_v71_storage_probe__';
     const value = 'probe-' + Date.now();
     const out = { href: location.href, origin: location.origin };
     try {
       localStorage.setItem(key, value);
       out.writeRead = localStorage.getItem(key) === value;
       out.valueBeforeReload = localStorage.getItem(key);
       localStorage.removeItem(key);
       out.removeVerified = localStorage.getItem(key) === null;
     } catch (e) {
       out.error = { name: e.name, message: e.message };
     }
     return out;
   })()
   ```
   這個測試只建立並刪除專用診斷 key，不讀取或輸出玩家 Box。
3. 在 Application → Storage → Local Storage 確認最內層 frame origin 是否列出；只查看是否存在 `zzz_v34_box_v1`、`zzz_v34_prefs_v1` 這些 key，不要複製或貼出其 value。
4. 回到工具，使用虛構值修改 Box 與單人面板；記錄上述兩個 key 是否存在／是否更新。整頁 reload 後再次檢查同一 origin 與 key 是否存在；不得清除或手動修改正式存檔 key。
5. 若可行，另測 iframe 內 reload、外層整頁 reload、關閉分頁重開、瀏覽器完全關閉後重開。每步記錄實際 frame origin。
6. 若 DevTools 無法選取內層 frame，回報 frame tree 截圖與限制；不要以外層 origin 代替內層證據。

### 判讀表
- **A：寫入遭拒** — round-trip 立即拋 `SecurityError`／`QuotaExceededError`，或 set 後讀回失敗。
- **B：重整後儲存區遺失** — 寫入讀回成功，reload 後同一 origin 的診斷 key／正式 key 不存在。
- **C：origin／partition 改變** — reload 前後實際產品 frame 的 origin 不同，或同一 origin 但瀏覽器顯示不同 storage partition／嵌入儲存區；須有 frame／DevTools 證據。
- **D：程式啟動覆寫／未還原** — reload 後同一 origin 的正式 key 仍存在且內容仍有測試值，但 UI 回預設；再比對啟動讀取、hydrate、初始化、預設值寫回順序。
- **E：其他** — 提供可重現步驟與錯誤證據。

注意：診斷 key 可以在測試後刪除；正式玩家資料 key 不得清除、匯出或貼到回報。

## 6. 修正路徑評估（依證據決策，不先改產品）

- 若 D：檢查 `shared/app/ZZZ54Score_v70_Source.html` 的啟動／hydrate／預設初始化順序，修正讀寫競態或覆寫，補自動化回歸測試。
- 若 A／B／C：先確認是否能在 Google Sites 核准的嵌入／部署方式下取得穩定、可持久化的產品 frame origin。IndexedDB 同樣受 origin／partition／sandbox 規則影響，不能當成繞過方案。
- 可評估由 Google Sites 工具入口導向經核准的獨立 HTTPS 靜態頁，但這會涉及正式網站導覽、網址、嵌入體驗及部署方式的決策；必須先提出方案與影響，取得專案負責人核准後才可實作。不得自行建立或發布新站點。
- 不新增私人 Google Sheets、Apps Script、遠端資料庫、登入或玩家資料收集。
- JSON 匯出只能作備份／救援，不等於原定自動保存功能通過。

## 7. 本輪狀態

- 已完成：接收並整理 1-2 實機結構／重整報告；重新核對 D-001、v71 驗收清單及 canonical source。
- 尚未完成：內層 frame LocalStorage 讀寫與 reload 證據；根因分類；修正方案核准；產品程式修改；實機重驗。
- 本輪不修改 canonical HTML、不改 Google Sites、不合併 PR #8、不觸碰 v70 FIX8／main。
