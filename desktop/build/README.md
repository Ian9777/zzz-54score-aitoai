# 桌面建置工具

- Python Builder 原始碼位於 `python/`。
- BAT 的純文字檢查副本位於 `bat-review-only/`。

**建置輸入注意：** 目前穩定工具鏈僅有 Preflight，尚無可交付的正式 Builder。唯一產品 HTML 為 `shared/app/ZZZ54Score_v70_Source.html`；任何未來 EXE 必須鎖定該檔的 Git Blob SHA 與 SHA-256，不得回退或自動挑選 Hotfix／Preview HTML。

不要將 .txt 檢查副本直接改名成 .bat 後執行。需要實際執行時，必須先完成程式碼審查，另行明確交付可執行檔並附上執行步驟。未完成 Windows 建置與實測前，不得標示為已驗證。


## 目前主線 Builder 的實際限制（2026-12-14）

既有 `py315-preview-diag-r3` 是歷史診斷預覽線，不是一般玩家正式建置器：

- BUILD_ID：`v71-py315-diag-r3-20261213`。
- 僅允許 Python 3.15.3 Preview。
- 固定工具版本：pywebview 6.2.1、pythonnet 3.2.1、PyInstaller 6.22.3。
- 預設輸入檔：`ZZZ54Score_v71_Hotfix4_Py315_Preview.html`；此檔未存在於目前 main 追蹤檔案清單。
- 內含啟動、DLL、WebView2、埠、輸入狀態、存檔搬遷等診斷能力，包含診斷日誌；這些是排錯用途，不是正式玩家功能或已通過 Windows 驗收的證據。

因此目前只能標示為「診斷預覽 Builder 原始碼」。沒有提供缺少的 HTML、沒有完成 Windows 建置／啟動／離線／存檔回歸前，不得要求一般玩家執行，也不得把它做成正式下載入口。不要以此 Builder 反向認定某個 v71 HTML 已整合完成。


## v71 穩定工具鏈候選（2026-12-14）

已新增：
- `STABLE_BUILDER_SPEC.md`：唯一 canonical HTML SHA、Python／套件候選、建置安全規則與實測閘門。
- `requirements-v71-windows.in`：直接依賴版本候選；不是完整 transitive lock。
- `python/ZZZ54Score_v71_Preflight.py`：唯讀檢查 canonical source SHA、CPython／套件版本、pip check、套件 import 與 WebView2 Runtime 登錄；不安裝、不編譯、不碰玩家資料。

候選工具鏈範圍為 CPython 3.14.x–3.15.3 x64，搭配 pywebview 6.2.1、pythonnet 3.2.1、PyInstaller 6.22.3。2026-12-15 Windows CI run `49564718885`：CPython 3.14.10 x64 與 3.15.3 x64 Preflight 均完整 READY。CI 先檢查 hosted runner 的 WebView2 Runtime，缺少時以 Microsoft Evergreen Bootstrapper 安裝後再執行唯讀 Preflight。較早 run 中 CPython 3.14.11 的 Python／套件檢查通過但 runner 缺 Runtime；不代表 Python 3.14 不相容。此 Preflight 不是 Builder，不能產生 EXE。

原有 Python 3.15.3 Preview R3 保持原樣、僅供診斷參照；不得改名或當作穩定建置器。v71 canonical HTML Blob SHA 鎖定為 `a0749c9caadf4e1acdcff00ea109d5c0ca36933e`；任何來源修改都必須更新 SHA 鎖與驗收記錄。

- `BUILDER_AUDIT.md`：R3 Preview Builder 靜態風險盤點（固定路徑覆寫、無 canonical SHA 鎖、Python 3.15 Preview 限制等）。


## 2026-12-15 最新狀態補充

- 唯一 canonical HTML Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`。
- 目前仍是 Preflight／工具鏈相容性驗證階段，沒有正式 Builder、沒有 EXE 產物、沒有 Windows 玩家實機驗收。
- CPython 3.14.10 與 3.15.3 x64 Windows Preflight 均 READY（run `49564718885`）；CI 在缺少 Runtime 時會先於 hosted runner 安裝 WebView2 Evergreen Runtime。
- 依賴清單只保留 `requirements-v71-windows.in` 作為直接依賴輸入；它不是完整鎖檔，不可當成可重現的正式發行依賴清單。

- Windows CI 的 Preflight workflow 會先檢查 hosted runner 是否已有 WebView2 Evergreen Runtime；缺少時只在該次 CI runner 下載並靜默安裝，再執行唯讀 Preflight。這不會修改專案負責人的電腦，也不會自動把 Runtime 併入玩家 EXE。

- 最新 Windows Preflight run `49564718885`：CPython 3.14.10 x64、3.15.3 x64 兩個 job 均成功，兩者 `ready_for_windows_build=true`；這只代表工具鏈預檢，不代表 EXE 已建置或 GUI／存檔已驗收。


## EXE 產物完整性驗證（2026-12-16）

正式 Builder 未建立前，先補齊驗證閘門：
- Artifact Verifier 必須同時比對 canonical HTML、封裝 HTML、Manifest，以及最終 EXE 本體 SHA-256。
- Manifest 的 `artifact.exe_sha256` 不可缺漏。
- Windows CI 以合成檔測試正確產物、EXE 被修改、缺少 EXE digest、封裝 HTML 錯配。
- 這些測試不會建立正式 EXE，也不構成玩家實機驗收。
