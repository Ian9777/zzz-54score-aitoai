# 桌面建置工具

- Python Builder 原始碼位於 `python/`。
- BAT 的純文字檢查副本位於 `bat-review-only/`。

**建置輸入注意：** Python Builder 目前預設尋找 `ZZZ54Score_v71_Hotfix4_Py315_Preview.html`；此檔目前未納入這份整理後的主線目錄。若要建置其他版本，必須明確提供 HTML 路徑與相應版本標籤，不能假設資料夾內已有可直接使用的 v71 HTML。

不要將 .txt 檢查副本直接改名成 .bat 後執行。需要實際執行時，必須先完成程式碼審查，另行明確交付可執行檔並附上執行步驟。未完成 Windows 建置與實測前，不得標示為已驗證。


## 目前主線 Builder 的實際限制（2026-12-14）

目前主線 Python Builder 是 `py315-preview-diag-r3` 診斷預覽線，不是一般玩家正式建置器：

- BUILD_ID：`v71-py315-diag-r3-20261213`。
- 僅允許 Python 3.15.3 Preview。
- 固定工具版本：pywebview 6.2.1、pythonnet 3.2.1、PyInstaller 6.22.3。
- 預設輸入檔：`ZZZ54Score_v71_Hotfix4_Py315_Preview.html`；此檔未存在於目前 main 追蹤檔案清單。
- 內含啟動、DLL、WebView2、埠、輸入狀態、存檔搬遷等診斷能力，包含診斷日誌；這些是排錯用途，不是正式玩家功能或已通過 Windows 驗收的證據。

因此目前只能標示為「診斷預覽 Builder 原始碼」。沒有提供缺少的 HTML、沒有完成 Windows 建置／啟動／離線／存檔回歸前，不得要求一般玩家執行，也不得把它做成正式下載入口。不要以此 Builder 反向認定某個 v71 HTML 已整合完成。


## v71 穩定工具鏈候選（2026-12-14）

已新增：
- `STABLE_BUILDER_SPEC.md`：唯一 canonical HTML SHA、Python／套件候選、建置安全規則與實測閘門。
- `requirements-v71-py314.in`：直接依賴版本候選；不是完整 transitive lock。
- `python/ZZZ54Score_v71_Preflight.py`：唯讀檢查 canonical source SHA、CPython／套件版本、pip check、套件 import 與 WebView2 Runtime 登錄；不安裝、不編譯、不碰玩家資料。

候選工具鏈為 CPython 3.14.11 x64、pywebview 6.2.1、pythonnet 3.2.1、PyInstaller 6.22.3。pywebview 6.2.1 的 classifiers 尚未明列 Python 3.14，因此仍須 Windows 實機確認。此 Preflight 不是 Builder，不能產生 EXE。

原有 Python 3.15.3 Preview R3 保持原樣、僅供診斷參照；不得改名或當作穩定建置器。v71 canonical HTML Blob SHA 鎖定為 `239d95e7244ecfda3f68b6a319d623ab1dd4a45e`；任何來源修改都必須更新 SHA 鎖與驗收記錄。

- `BUILDER_AUDIT.md`：R3 Preview Builder 靜態風險盤點（固定路徑覆寫、無 canonical SHA 鎖、Python 3.15 Preview 限制等）。


## v70.15-based v71 source alignment

- Canonical HTML path: `shared/app/ZZZ54Score_v70_Source.html`.
- Current source Git Blob SHA: `f8a64097120ae001dea5d8dce28bfd868ebcc542`.
- Source path and expected SHA are read from `tools/qa/v71-source-config.json`; the preflight no longer carries a stale, separately hard-coded candidate SHA.
- `ZZZ54Score_v71_Preflight.py` is still a read-only preflight, not a Builder. It accepts CPython 3.14.x through 3.15.3, subject to exact package/import/WebView2 checks.
- The existing Py3.15 Preview R3 Builder remains diagnostic-only and is not aligned or approved for this canonical HTML.
- No new EXE has been built or Windows-tested. Do not distribute or execute a purported v71 EXE from this branch.
