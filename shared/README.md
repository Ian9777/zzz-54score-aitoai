# C｜網站與桌面共用核心

此處放網站、離線 HTML 與 Windows 桌面工具可能共用的核心來源及版本快照。

- `app/`：目前共用評分工具 HTML 的單一正式來源。
- `data/`：未來抽離的角色與計算資料；在未完成規格前，不要從 HTML 複製出第二份資料。
- `releases/`：經版本化保存的 stable、incomplete、previews、diagnostics 與 legacy 快照；分類規則見 [`releases/README.md`](releases/README.md)。目前沒有已核准的完整穩定版。

共用 HTML 的網站／桌面／診斷模式規則見 [D-001](../docs/DECISIONS.md)。切換模式只影響介面與功能入口，不得改變評分公式、資料、存檔格式或位置。

移動或拆解共用核心前，先檢查網站載入方式、Builder 的 HTML 路徑、localStorage／WebView 儲存行為與各版本差異。
