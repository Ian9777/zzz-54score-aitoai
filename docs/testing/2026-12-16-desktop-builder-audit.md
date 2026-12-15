# 桌面 Builder／BAT／EXE 階段盤點

- 核查時間：2026-12-16 01:38（Asia/Taipei）
- Repository：`SRVSZiwei/zzz-54score-aitoai`
- 核查基準 main Commit：`cbe7fb3cc7103749773ecb3d8c2656efff41a042`
- 本文件為靜態檔案核查，不是 Windows 實機建置或 EXE 驗收。

## 一、目前檔案與 SHA

| 路徑 | Git Blob SHA | 大小 |
|---|---|---:|
| `desktop/build/python/Zzz_54score_Desktop_Builder_V71_Hotfix4_Py315_Diag_R3.py` | `a95ebc29c80dc1f88666efabe88109102c19c533` | 82,000 bytes |
| `desktop/build/bat-review-only/Zzz_54score_Build_Exe_Hotfix4_Py315_Diag_R3_Bat.txt` | `1bb1192d408a8a403c21c1c0f23f282d7dcdf4b3` | 161,072 bytes |
| `desktop/build/README.md` | `8cb0ebceb56e447a57e4715f059a4efb0f0a3ff9` | 1,620 bytes |
| `desktop/build/bat-review-only/README.md` | `6ab09f1a382273923f0ac4b7f02f116b1c0158fa` | 650 bytes |
| `desktop/releases/README.md` | `9eac0df6e10ccd3bd324aced33742874002b4699` | 746 bytes |

目前 main 只有 Builder 原始碼、不可執行 BAT 純文字副本及說明文件；沒有正式 EXE／安裝包發行檔。

## 二、已確認問題

### DSK-01｜Python 版本限制與專案需求不一致

Builder：
- `VERIFIED_PYTHON_VERSIONS = ((3, 15),)`，只接受 CPython 3.15.x。
- 要求 64 位元 CPython。
- `TARGET_PYTHON_VERSION = "3.15.3"`，但實際環境 gate 只檢查 major/minor（3.15），因此程式檢查並未鎖定 3.15.3 patch 版本。
- Python 3.14 被拒絕；3.14–3.15.3 的相容性尚未建立。

BAT 純文字副本：
- 只探測 `py -3.15` 或 `python` 是否為 64 位元 CPython 3.15。
- 虛擬環境固定命名 `.venv-315`。
- 依賴固定為 pywebview 6.2.1、pythonnet 3.2.1、PyInstaller 6.22.3。

結論：目前 Builder 並未符合「盡量不限制 Python 版本」的方向。不能只把 3.14 加入允許清單便宣稱相容；pywebview、pythonnet、PyInstaller 與 Python 3.14 的實際 wheel／ABI／建置支援仍需獨立確認。建議後續建立支援矩陣，至少分別核對 CPython 3.14.x 與 3.15.x，再決定可支援範圍。不得修改使用者系統 PATH 或既有 Python 環境。

### DSK-02｜Builder 預設 HTML 缺失，無法直接產生對應 v71 EXE

- Builder 預設輸入：`ZZZ54Score_v71_Hotfix4_Py315_Preview.html`。
- 此檔不在 main 追蹤檔案清單。
- 未指定 `--html` 時，Builder 會明確停止，避免自動退回舊版 HTML。
- 指定其他 HTML 時，必須同時提供 `--version-label`。
- `--preflight` 也會檢查預設 HTML 是否存在，缺失時回報失敗。

結論：這份 Builder 是診斷預覽原始碼，不能視為可直接使用的 v71 EXE 建置流程。v71 唯一產品主程式仍須遵守專案決策，不能為桌面版另造平行產品 HTML。

### DSK-03｜BAT 是檢查副本，不是可執行交付物

- `*.bat.txt` 只供檢查，README 明確禁止改名或執行。
- BAT 內嵌 PowerShell Base64 區塊，用於抽取 `_build_exe.py` 與圖示；BAT 不只是短啟動器。
- BAT 約 161 KB，Python Builder 約 82 KB。檔案體積及重複內嵌程式碼增加維護成本。
- 本次未解碼、重建或比對 BAT 內嵌 Builder 與獨立 Python Builder 的逐位元一致性。

結論：不可把此 TXT 改名成 BAT 交給負責人執行。未來若保留單檔 BAT，應產生可追溯的內嵌來源版本與 SHA；若改為分離式交付，則需明確提供 BAT、PY、HTML、圖示及相對路徑結構，避免版本錯配。

### DSK-04｜診斷輸出與玩家正式版定位不同

Builder 的 BUILD_ID 為 `v71-py315-diag-r3-20261213`，屬 Console 診斷預覽：
- 會輸出 bootstrap／startup 診斷日誌及環境 manifest。
- 有 DLL、WebView2、埠、匯入階段與存檔搬遷診斷。
- 預設使用 onedir；onefile 狀態標示為 Windows 尚未驗證。
- Builder 文件已明示不得提供一般玩家或作為正式下載入口。

結論：診斷版本可用於定位問題，但不可直接改名當作正式玩家 EXE。

## 三、尚未驗證

- 未在 Windows 建置任何 EXE。
- 未測試 Python 3.14.x 或 3.15.x 各 patch 版本。
- 未驗證 pywebview／pythonnet／PyInstaller 固定版本在 Python 3.14 的相容性。
- 未測試 WebView2 Runtime、DLL 收集、portable／system 存檔路徑、資料搬遷、更新與回退。
- 未比對 BAT 內嵌 Builder 與獨立 PY 的 SHA／內容一致性。
- 未取得可對應同一核心 HTML 的正式 EXE、build manifest 與 SHA-256。

## 四、建議修正順序

1. 先確認唯一 v71 產品 HTML 的候選 SHA 與允許使用的版本標籤；不複製成第二份產品主程式。
2. 建立 Python 支援矩陣：3.14.x、3.15.x（以可用穩定／預覽 patch 為準），逐項檢查三個依賴套件與 PyInstaller 支援，不預先假定相容。
3. 將 Builder 改成明確選擇 Python 執行環境與獨立 venv；不改系統 PATH、不移除使用者既有 Python。
4. 將診斷 Builder 與玩家正式 Builder 分開標示；正式線需降低不必要診斷資料收集，並有清楚的資料位置與退出行為。
5. 決定 BAT 是分離式啟動器或可追溯的單檔包裝；不再保留無法核對來源版本的巨大重複 payload。
6. 取得 Windows 實機測試後，才產生對應 EXE、manifest、SHA-256、安裝／更新／回退指引。

## 五、本次操作界線

- 僅建立本稽核文件；沒有修改 Python Builder、BAT TXT、產品 HTML、玩家資料、v70 FIX8、Google Sites 或任何 EXE。
- 未產生 EXE，未宣稱 Windows 測試通過。
- 本文件不取代 D-023 正式發版核准，也不授權發布任何桌面版本。
