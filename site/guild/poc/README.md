# 測試者抽選核心 PoC

**狀態：純抽選核心原型；未部署、未連接 Google Sheets、未接收任何申請資料。**

## 檔案

- `TESTER_DRAW_CORE.gs)：Apps Script V8 可執行的候選角色抽選核心與合成資料自測。

## 此 PoC 做什麼

- 驗證候選 ID 格式、空清單與重複 ID。
- 固定排序候選清單，避免同一組角色因傳入順序不同而改變結果。
- 由 Apps Script 伺服端 `Utilities.getUuid()` 產生種子，再以 SHA-256 衍生 32-bit 樣本。
- 使用 rejection sampling 取得均勻索引，避免直接取模的偏差。
- 保存抽選演算法版本、快照摘要、候選池摘要、候選數、抽選索引與抽中角色；種子只能留在私人資料區，不可回傳給瀏覽器。
- 提供可在 Apps Script 編輯器執行的合成資料自測。

## 此 PoC 不做什麼

- 不含 `doPost`、Web App 入口、Google Sheet、Drive 上傳或使用者資料儲存。
- 不解析玩家 Box 分享連結，不判斷遊戲角色清單是否完整。
- 不決定候選角色是否已測定，也不計算 85% 面板分數。
- 不防止同一人用不同聯絡方式重複申請。
- 不取代正式的併發鎖、冪等紀錄、Tester Store、隱私告知或資料保存政策。

## 呼叫端正式接線前必須完成

1. 只由鎖定版本的 `THEORY_MEASURED_AGENT_IDS` 建立測定池；並先完成遊戲內持有角色清單與 Box 快照的完整性核對。
2. 呼叫 `testerDrawCore_()` 前，先取得 `LockService.getScriptLock()`。
3. 在同一個鎖定區段內先查詢同一申請者／招募批次是否已有抽選紀錄；若已有，回傳原紀錄，不再呼叫新抽選。
4. 第一次抽選時呼叫抽選核心，將結果及 `privateAuditSeed` 寫入私人 Tester Store；成功寫入後才釋放鎖。鎖取得失敗或寫入失敗時 fail-closed，不向申請者顯示抽選結果。
5. 對外回應必須移除 `privateAuditSeed`；不得讓瀏覽器傳入種子或抽中角色 ID。
6. 抽選完成後，分數仍須使用同一工具版本的單人純面板評分及實際局外面板證明核對。不可把 Box 的可編輯 `pct` 當資格成績。

## 自測方式

在 Apps Script 編輯器中開啟此檔案，執行 `testerDrawCoreSelfTest_()`。成功時回傳 `ok: true`。此自測只覆蓋純函式與合成輸入，不代表 LockService 併發、權限、圖片上傳或跨瀏覽器部署通過。

**不要將此 PoC 部署為 Web App，也不要接收真實玩家資料。**
