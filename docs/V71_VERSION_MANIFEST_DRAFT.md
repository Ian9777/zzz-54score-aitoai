# v71 版本識別 Manifest 草案

- 狀態：候選識別草案，非正式發布 Manifest。
- 日期：2026-12-14
- 唯一來源：`shared/app/ZZZ54Score_v70_Source.html`
- 來源 Git Blob SHA：`d797bf61764edfef4e2cd41874cb5080d088b937`

| 欄位 | 候選值 | 狀態／說明 |
|---|---|---|
| product_version | `v71-candidate` | 候選分支；未核准正式發版 |
| game_data_version | `pending-owner-confirmation` | 不從檔名推測；需確認遊戲版本與資料凍結時間 |
| score_baseline_version | `pending-independent-audit` | v70 FIX8 僅為唯讀回歸參照；候選公式需獨立複核 |
| save_schema_version | `2` | 桌面 payload 已標記 schemaVersion 2；需完成 v70 舊存檔遷移測試 |
| canonical_source_path | `shared/app/ZZZ54Score_v70_Source.html` | 唯一產品主程式，不另造平行 HTML |
| canonical_source_git_blob_sha | `d797bf61764edfef4e2cd41874cb5080d088b937` | 變更任何位元組均需更新 |
| html_sha256 | `generated-at-build-time` | 尚未建置產物；Preflight／Builder 需計算 |
| exe_sha256 | `not-built` | 沒有 v71 EXE |
| builder | `CPython 3.14.11 x64 candidate` | pywebview 3.14 相容性仍需 Windows 驗證 |
| distribution | `html+exe` | 目標；目前只有 HTML 候選，無 EXE 產物 |
| release_status | `pretest` | 不得列入 stable 或一般玩家下載 |

## 發版 Manifest 必須再補欄位

- 建置時間、Build ID、Git commit SHA、Builder SHA-256。
- 完整 Python／PyInstaller／pywebview／pythonnet／transitive dependency lock 版本與 hash。
- HTML SHA-256、EXE SHA-256、完整目錄／ZIP SHA-256。
- build mode（Portable／System）、bundle mode（Onedir／Onefile）。
- 測試 OS／架構／WebView2 版本／網路狀態。
- 測試報告位置、結果及已知限制。
- 正式核准者與核准時間。

## 不可混淆

- 產品版本、遊戲資料版本、計分基準版本、玩家存檔 schema 是四個不同欄位。
- v70 FIX8 唯讀；不因 v71 候選需要而改寫或重命名。
- v70.15 是 incomplete；v63 不會被自動當作 v71 回退版。
- GitHub PR 合併不代表 Google Sites、離線 HTML 或 EXE 已發布。
