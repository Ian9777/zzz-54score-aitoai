# B｜Windows 桌面工具工作區

此處放桌面版建置與發布相關原始碼、文件和經核准公開的發行資訊。

- `build/python/`：Python Builder 原始碼。
- `build/bat-review-only/`：只供檢查的 BAT 文字副本。
- `releases/`：桌面版本發行說明與下載位置說明。

目前沒有把 EXE 成品提交到此 Repository。正式 EXE 建議透過 GitHub Releases 附件發布；不要把本機 build、dist、玩家存檔或診斷 log 當成原始碼提交。

Python Builder／BAT 的移動只改路徑，不代表已在 Windows 實際建置或測試。


## 目前 Builder 狀態

目前 `build/python/` 中的唯一 Builder 是 Python 3.15.3 Preview 診斷建置線（BUILD_ID `v71-py315-diag-r3-20261213`），不是正式版建置器；它要求的預設 HTML 尚未放入 main。固定的 pywebview／pythonnet／PyInstaller 版本與 Windows 實測門檻見 [build/README.md](build/README.md)。未完成 Windows 建置及完整測試前，不應提供給玩家或宣稱 EXE 可用。
