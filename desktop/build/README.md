# v71 Windows 建置區

目前狀態：**尚無核准的 v71 EXE Builder 或 EXE 成品。**

## 唯一產品來源

- HTML：`shared/app/ZZZ54Score_v70_Source.html`
- 最新 Git Blob SHA：`783243d531847a1fb76f256c3285bf48667aeb79`
- Git Blob SHA：`76a3503cbdf3afb24686a3dc8ba22a747e785b63`
- 來源路徑與 SHA 由 `tools/qa/v71-source-config.json` 統一管理。
- v70.15 原始 HTML 與 v70 FIX8 均唯讀。

## 目前可用的檔案

- `python/ZZZ54Score_v71_Preflight.py`：唯讀檢查來源 SHA、CPython、套件、import、pip check、WebView2；不安裝、不編譯、不修改玩家資料。
- `requirements-v71-py314.in`：直接依賴候選版本，不是完整 transitive/hash lock。
- `python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py`：舊 Py3.15 Preview 診斷參考，不是正式 Builder，不得交給一般玩家執行。

## Python 範圍

Preflight 候選範圍：CPython 3.14.x 至 3.15.3（含），Windows x64。這只是檢查範圍，不代表所有版本與套件組合都已完成相容性驗證。

候選直接依賴：
- pywebview 6.2.1
- pythonnet 3.2.1
- PyInstaller 6.22.3

## 執行 Preflight

在 Repository 根目錄開啟 PowerShell：

```powershell
py -3 desktop/build/python/ZZZ54Score_v71_Preflight.py
```

Preflight 只產生報告，不會建立 EXE。

## 發布限制

穩定 Builder、完整依賴鎖、Windows onedir EXE、WebView2 啟動、Box schema v2 存檔、Portable/System 隔離、桌寵與回退測試尚未完成。完成 Windows 10/11 實測前，不得提供 EXE 下載連結或宣稱可用。

v71 桌面存檔使用 `zzz54score.desktop` schema v2；不提供 v70/FIX8/舊 EXE 存檔相容保證，也不會自動搬遷舊版玩家存檔。
