# v71 WP-08 舊版存檔搬遷回復保護

日期：2026-12-19  
分支：`audit/w0-custom-state-flow-2026-12-18`  
Builder：`desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`

## 修正內容

1. 搬遷覆蓋前已存在目的存檔時，先建立並 SHA-256 驗證備份。
2. 目的存檔寫入後 SHA-256 核對失敗，現在會重新讀取備份並核對備份 SHA，成功後將原目的存檔原子還原。
3. 若備份還原也失敗，會嘗試把目前不可信的目的檔移出正式存檔路徑，改名為 `zzz-54score-save.unverified.*.json`；原始備份仍保留。
4. 首次搬遷沒有舊目的檔可還原時，若目的檔已被寫入但驗證失敗，會隔離該未驗證檔案，避免下次啟動把它當成有效存檔。
5. 回傳結果增加 `rollback_status`、`quarantine_path`、`destination_exists` 等診斷資訊；來源檔不刪除。

## 回歸測試

新增 `docs/testing/2026-12-19-v71-wp08-migration-rollback-tests.py`，以 AST 抽取並執行正式 Builder 的 helper 與 `copy_and_verify_legacy_save()`，使用合成暫存檔注入 post-replace SHA 失敗，涵蓋：

- 已有目的檔：還原到原始備份。
- 首次搬遷：隔離未驗證目的檔。
- 備份還原也失敗：隔離 active destination 並保留備份。
- 正常首次搬遷：目的檔核對成功。

執行方式（Repository 根目錄）：

`python docs/testing/2026-12-19-v71-wp08-migration-rollback-tests.py`

**本輪尚未在實際 Python 執行環境執行此 AST 測試檔**，因此只記錄已新增測試，不宣稱通過。尚未完成 Windows / portable / LOCALAPPDATA 真實搬遷測試。

## SHA

- Builder Blob SHA：`f564865e5bbf68e3ced55860520abd02db6f0003`
- 測試檔 Blob SHA：`9727c1be102f01573b1975bbcfb29be0e14a872b`

此修正仍在 audit branch，沒有 merge、部署或發布。
