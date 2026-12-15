# v71 Windows Builder｜穩定工具鏈候選規格

- 狀態：工具鏈候選與非破壞性 preflight 已建立；不是正式 Builder，也未編譯 EXE。
- 唯一 HTML 來源：`shared/app/ZZZ54Score_v70_Source.html`
- 預期 Git Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- 產物必須在 Manifest 記錄 source Blob SHA、source SHA-256、builder SHA-256、Python／套件版本、mode、build ID、EXE SHA-256 及測試結果。
- 不允許 fallback 到 FIX8、Hotfix 3、v70.15、Preview HTML 或任意同名檔案。

## 1. 工具鏈候選

| 元件 | 候選版本 | 選擇依據 | 限制 |
|---|---|---|---|
| CPython | 3.14.x–3.15.3 x64 | 不鎖單一 patch；Windows CI 矩陣實測 3.14.10 與 3.15.3 | 其他 patch 仍依套件相容與環境檢查 |
| pywebview | 6.2.1 | PyPI Requires-Python >=3.8，Windows 支援 | PyPI classifiers 目前列到 3.13，未明列 3.14；必須做 import／WebView2 實測 |
| pythonnet | 3.2.1 | PyPI wheel tags 包含 CPython 3.14 | 需驗證 .NET runtime 載入 |
| PyInstaller | 6.22.3 | PyInstaller 6.22.3 支援 Python 3.8+ | Windows onedir／onefile 均須實際驗收 |

這是一組**工具鏈候選**，不是已驗證的正式 Builder。預檢已在 Windows CPython 3.14.10 與 3.15.3 x64 通過；支援範圍依 Preflight 定義為 CPython >=3.14、<=3.15.3。其他 3.14.x patch 及 3.15.0–3.15.2 仍須各自通過套件與環境檢查。pywebview 6.2.1 的 classifiers 尚未明列 3.14，因此目前只證明 import／WebView2 Runtime 預檢成功，不代表 GUI 執行已驗收。

## 2. 已建立檔案

- `requirements-v71-windows.in`：三個直接依賴的精確版本候選。
- `python/ZZZ54Score_v71_Preflight.py`：只讀 canonical HTML、驗證 Git Blob SHA、Python／套件版本、pip check、import 與 WebView2 Runtime 登錄；不安裝套件、不改 PATH、不編譯 EXE、不接觸玩家資料。
- 預檢報告預設寫到 `desktop/build/reports/`，採獨占建立，不覆蓋舊報告。

注意：`requirements-v71-windows.in` 不是 transitive lock，也沒有 hash。正式建置前仍需在 Windows CPython 3.14.x 與 3.15.3 x64 環境產生完整鎖定檔（含 PyInstaller hooks、clr-loader、pywin32-ctypes、altgraph、pefile 等實際解析版本與雜湊），並保存 pip／uv lock 證據。

## 3. 建置安全規則

1. Preflight 先驗證 HTML Git Blob SHA；不符即停止，不得自動選用舊 HTML。
2. 只允許 Windows x64 CPython；禁止在 Linux/macOS 交叉編譯 Windows EXE。PyInstaller 官方文件明確不是 cross-compiler。
3. 預設先建 onedir，待啟動、WebView2、離線、資料保存與效能測試後才考慮 onefile。
4. 每次 Build ID 對應全新 dist/work 目錄；若目標目錄已存在就停止，不自動清除或覆蓋。
5. 不使用 `--clean` 清理共用工作目錄；不執行 `rmtree`、`del` 或覆蓋既有玩家資料。
6. Portable 資料只寫 EXE 同層 `ZZZ-54Score-Data`；System 資料只寫 `%LOCALAPPDATA%\\ZZZ-54Score`。
7. 搬遷前驗證 JSON schema、備份舊檔、核對 SHA-256；目標已存在時預設拒絕覆蓋。
8. Build 完成後產生 EXE SHA-256、Manifest、SHA256SUMS 與完整日誌；所有產物都要指回同一 canonical HTML SHA。
9. 不宣稱 EXE 可用，除非 Windows 10／11 啟動、WebView2、離線、長時間、資料 round-trip 與回退測試均有證據。

## 4. Preflight 執行方式

在 Repository 根目錄：

```powershell
py -3.14 desktop/build/python/ZZZ54Score_v71_Preflight.py
```

預檢不會自動安裝 Python 或套件。若套件、Python 版本、WebView2 Runtime 或 source SHA 不符，會輸出失敗報告並停止。不要為了讓預檢變綠而自動修改系統 PATH 或安裝使用者不知情的套件。

## 5. 官方套件／發行依據

- Python 3.14.11 Windows installer：https://www.python.org/getit/windows/
- PyInstaller 6.22.3：https://www.pyinstaller.org/en/stable/
- pythonnet 3.2.1：https://pypi.org/project/pythonnet/3.2.1/
- pywebview 6.2.1：https://pypi.org/project/pywebview/6.2.1/

## 6. 未完成／必須實測

- 完整 transitive dependency lock + hashes。
- Windows 10／11 CPython 3.14.x–3.15.3 x64 建置。
- pywebview 3.14 實際載入 Edge WebView2。
- pythonnet／.NET runtime 實際載入。
- onedir EXE 產物與啟動。
- Portable／System 路徑隔離、遷移及備份回退。
- onefile 與 onedir 啟動時間、長時間穩定性比較。
- 桌寵透明、滑鼠穿透、多螢幕與 DPI。


## 2026-12-15 驗證更新

- 最新 canonical HTML Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`。
- `requirements-v71-windows.in` 為目前實際存在的直接依賴清單；不存在的 `requirements-v71-py314.in` 已不再作為檔案引用。
- CPython 3.15.3 x64 Preflight：READY；CPython 3.14.11 x64：套件與 Python 檢查通過，但 runner 缺 WebView2 Runtime，尚不能宣稱完整 READY。
- 未建立正式 Builder 或 EXE；尚待完整 transitive lock、Windows GUI／WebView2 實測及資料保存回歸。


## Windows CI 的 WebView2 環境準備

- Windows Preflight workflow 先檢查 hosted runner 的 WebView2 Evergreen Runtime 登錄；缺少時使用 Microsoft 官方 Evergreen Bootstrapper 連結並以 `/silent /install` 安裝，安裝後再檢查登錄值。
- 此安裝只作用於 GitHub-hosted CI runner，不改動使用者電腦、不修改 Preflight 腳本，也不代表 Runtime 已被封裝進 EXE。
- Microsoft 說明 Evergreen Bootstrapper 會下載符合裝置架構的 Runtime，並支援靜默安裝；正式桌面交付仍須明確說明 Runtime 安裝需求或安裝流程。


### 最新 Windows Preflight 結果（2026-12-15）

- Run `49564718885`：CPython 3.14.10 x64 與 CPython 3.15.3 x64 均成功，`ready_for_windows_build=true`。
- WebView2 Runtime 只在 GitHub-hosted CI runner 缺少時安裝；Preflight 腳本本身仍唯讀，不安裝套件、不改 PATH、不建置 EXE。
- 目前實際通過的 Python 版本為 3.14.10 與 3.15.3；不可把它擴大宣稱成每個 3.14.x patch 均已測試。


## 7. EXE 本體驗證補強（2026-12-16）

- Artifact Verifier 現在要求明確提供 `--exe`，讀取最終 EXE 並計算 SHA-256。
- Build Manifest 必須包含 `artifact.exe_sha256`；缺少、格式不符或與 EXE 本體不一致時，驗證失敗。
- 驗證器同時保留 canonical source HTML、封裝 HTML 的 Git Blob SHA 與 SHA-256 比對。
- `tools/qa/test_v71_artifact_verifier.py` 使用合成測試檔，覆蓋正確產物、EXE 被竄改、Manifest 缺少 EXE digest、封裝 HTML 不一致四種情境。
- Windows CI workflow 已加入上述單元測試步驟；需等待 PR 更新後的 Actions 結果，才可標示測試通過。

此項只補強驗證器與自動化測試，尚未建立 Builder、尚未建置或簽署 EXE，也不代表 Windows 玩家實機驗收完成。
