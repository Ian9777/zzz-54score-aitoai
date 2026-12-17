# Desktop Builder 程式碼靜態稽核（2026-12-14）

## 受檢對象

- `desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`
- Git Blob SHA：`a95ebc29c80dc1f88666efabe88109102c19c533`
- 狀態：只讀靜態審查；未執行 BAT／Builder、未安裝套件、未編譯 EXE。

## 發現

1. **僅支援 Python 3.15 Preview**：`VERIFIED_PYTHON_VERSIONS=((3,15),)`、目標版本 3.15.3；不能當作穩定 Python Builder。
2. **預設 HTML 不存在**：`ZZZ54Score_v71_Hotfix4_Py315_Preview.html` 不在目前 main 檔案樹。腳本會在預設來源缺失時停止，這個防止回退的行為是正確的。
3. **沒有鎖定 canonical source SHA**：Manifest 會在選定 HTML 後記錄 SHA-256，但沒有預期 SHA 比對；同名檔案或使用者指定的其他 HTML 可能被建置。
4. **固定路徑輸出可覆寫**：入口腳本 `_desktop_entry_v71_py315_diag_r3.py`、`build_manifest_py315_diag_r3.json` 使用 `write_text` 固定路徑；重跑可能覆寫既有診斷產物。
5. **PyInstaller 輸出目錄未做碰撞拒絕**：固定使用 `dist/<mode>-<bundle>` 與 `build/<mode>-<bundle>`，並使用 `--clean --noconfirm`；沒有先檢查目錄內是否已有其他 build 產物。
6. **預設是 Console／Onedir 診斷包**：這是為了啟動日誌與錯誤診斷，不等於玩家正式 GUI 發行包。
7. **輸出命名未含 canonical source SHA**：Manifest 有來源 SHA，但 EXE 名稱不能單獨識別精確來源版本。
8. **Windows 實測仍缺**：WebView2／pythonnet／DLL／埠／資料搬遷診斷雖存在於程式碼，但沒有對應本次候選 HTML 的 Windows 產物及實機測試證據。

## 安全判定

- 沒有執行該 Builder。
- 不把 R3 改名成 stable Builder，不把 Python 3.15 Preview 用作玩家建置環境。
- 不以歷史 FIX8、Hotfix 3 或 v70.15 HTML 補上缺少的預設檔。
- 保留 R3 原始檔作為診斷線參照，不覆寫。
- 已另建 `STABLE_BUILDER_SPEC.md`、`requirements-v71-py314.in` 與 `ZZZ54Score_v71_Preflight.py`。新 Preflight 會鎖定 v71 candidate Blob SHA，並檢查 Python／套件／WebView2；它只做預檢，不產生 EXE。

## 後續阻擋條件

正式 Builder 仍需在 Windows 3.14.11 x64 環境產生完整 transitive dependency lock（含 hashes），再實際建置 onedir，驗證產物 SHA、啟動、離線、Box 存檔、Portable／System 路徑及回退。pywebview 6.2.1 尚未在 package classifiers 明列 Python 3.14，需特別記錄 import／WebView2 實測結果。
