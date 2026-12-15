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


## 六、2026-12-16 追加核對：BAT payload、PR #8 工具鏈與 CI 證據

### DSK-05｜BAT 內嵌 Python 與獨立 PY 已完成位元組比對

本次實際讀取並解碼 main 上 BAT 的 PowerShell -EncodedCommand 與 PYTHON_BUILDER_B64 區塊：

- PowerShell 只從 BAT 標記區抽取 _build_exe.py，另將 PNG 圖示包成 ICO；之後 BAT 呼叫該抽出的 Python 建置程式。
- 獨立 PY UTF-8 位元組數：82,000。
- BAT 內嵌 Python payload：82,001 bytes。
- 內嵌 payload 的前 82,000 bytes 與獨立 PY 完全一致；最後額外多一個 LF（0x0A）。
- 因末尾換行差異，兩者原始檔案 SHA 不會相同；內容本體一致，並非兩份不同版本的 Builder。

因此，原先「尚未解碼／比對」的敘述已由本次檢查更新。後續若保留單檔 BAT，應將 payload SHA、來源 PY SHA 與生成程序納入自動化驗證，避免人工維護兩份內容。

### DSK-06｜PR #8 已有較新的 Preflight 候選，但尚未成為 main Builder

PR #8 候選分支 work/2026-12-14-v71-rebuild-v70.15-reference 已包含：

- desktop/build/python/ZZZ54Score_v71_Preflight.py：鎖定 canonical HTML Git Blob SHA a0749c9caadf4e1acdcff00ea109d5c0ca36933e，支援範圍設定為 64-bit CPython 3.14.x 至 3.15.3，並檢查套件、import、pip check、WebView2 Runtime。
- desktop/build/python/ZZZ54Score_v71_Artifact_Verifier.py：比對來源 HTML、封裝 HTML、Manifest 的 Git Blob SHA 與 SHA-256。
- desktop/build/requirements-v71-windows.in：pywebview 6.2.1、pythonnet 3.2.1、PyInstaller 6.22.3。
- .github/workflows/v71-windows-exe-preflight.yml：Windows CPython 3.14 與 3.15.3 矩陣預檢。
- 另有 requirements-v71-py314.in，其直接依賴與 windows.in 相同；README 又表示目前只保留 windows.in。此檔案定位不一致，應在 PR #8 內確認是否為多餘重複輸入，不應現在直接刪除。

以上均在 PR #8 Draft 分支，未合併 main。main 的舊 R3 Builder 仍只接受 Python 3.15.x，兩者不可混稱同一套已完成 Builder。

### DSK-07｜Windows CI 有實際 Preflight 成功證據，但不是 EXE 建置

PR #8 head commit 158dec5727a26536f3e4070b328abe795e0ebc6e 的 Windows workflow run 49564718885：

- Windows CPython 3.14 job：成功，Preflight 輸出 READY。
- Windows CPython 3.15.3 job：成功，Preflight 輸出 READY。
- 兩個 job 均安裝相同候選依賴、檢查／準備 CI runner 的 WebView2 Evergreen Runtime，並完成 canonical source 與環境預檢。
- 3.14 job artifact ID：16892668103；3.15.3 job artifact ID：16892868036。
- Workflow run 摘要曾回報整體 conclusion=failure，但取得的兩個 job 均為 success，兩份 log 均輸出 READY。第二個 job 的 pip cache 保存出現「another job may be creating this cache」警告；該警告位於 Post-job cache cleanup，不影響該 job 的 READY 結果。整體 run 狀態與 jobs 狀態不一致，仍需在 GitHub Actions 頁面釐清，不將整體 workflow 標成通過。

這項證據只支持 CPython 3.14.10 x64 與 3.15.3 x64 的依賴／環境 Preflight 成功，不支持其他所有 patch 版本，也不代表 PyInstaller 已成功產生 EXE、GUI 已啟動或 Box 存檔已回歸。

### 本次追加操作界線

- 僅讀取 main 與 PR #8／PR #10 的 Builder、BAT、Preflight、規格及 CI 記錄。
- 尚未修改 Builder、BAT、HTML、requirements、工作流程或任何玩家資料。
- 本次追加核對已寫入本 PR #10 稽核文件；PR 仍未合併，產品亦未發布。


### DSK-08｜Artifact Verifier 尚未驗證 EXE 本體 SHA-256

對 PR #8 的 ZZZ54Score_v71_Artifact_Verifier.py 逐段檢查後確認：

- 目前會核對 canonical source HTML、封裝目錄內 app/ZZZ54Score_v70_Source.html 與 Manifest 的 Git Blob SHA／SHA-256。
- 會確認 Manifest product_version 為 v71。
- **目前沒有讀取或計算 EXE 檔案本體 SHA-256，也沒有比對 Manifest 中的 EXE SHA-256。**
- 因此工具名稱雖為 Artifact Verifier，現階段實際證明的是「封裝內 HTML 與來源／Manifest 一致」，不是「EXE 本體完整性已驗證」。

正式 Builder 候選應另行輸出 EXE SHA-256，並讓驗證器讀取指定 EXE、比對 Manifest 預期值；同時保留 HTML source identity 驗證。此項先列缺口，不在本次直接修改候選程式。


## 七、v71 候選分支 EXE 完整性閘門補強（2026-12-16）

本次在 PR #8 候選分支 `work/2026-12-14-v71-rebuild-v70.15-reference` 進行可回退的工具程式與測試補強；未修改 main、唯一產品 HTML、v70 FIX8、玩家資料或 Google Sites。

### 已新增／修改
- `desktop/build/python/ZZZ54Score_v71_Artifact_Verifier.py`
  - 新增必要參數 `--exe`。
  - 讀取最終 EXE 本體並串流計算 SHA-256。
  - 要求 Manifest 提供 `artifact.exe_sha256`；缺少或不符即驗證失敗。
  - 保留來源 HTML 與封裝 HTML 的 Git Blob SHA、SHA-256 核對。
  - 缺檔或 Manifest JSON 無效時回傳明確失敗狀態。
- `tools/qa/test_v71_artifact_verifier.py`
  - 新增合成測試：正確產物通過、EXE 修改後拒絕、Manifest 缺少 EXE SHA 拒絕、封裝 HTML 錯配拒絕。
- `.github/workflows/v71-windows-exe-preflight.yml`
  - 在 Windows Python 矩陣預檢前加入上述單元測試。
- `desktop/build/STABLE_BUILDER_SPEC.md` 與 `desktop/build/README.md`
  - 補上 EXE SHA-256 驗證規則及尚未建置／尚未實測的限制。

### 候選分支最新提交（逐檔更新）
- Verifier：Commit `f25a77ab4e8a65fcfd0cf477e58847f50e385a42`；Blob `07fe4195c591ce72a1fcc8b6f220461c77955561`。
- 測試：Commit `4f08f9c393fa5877361680f68b2a86a06b2e6ba9`；Blob `32f3deb1ce223751942ae2383527a1706b873d78`。
- Workflow：Commit `8e8f3861850ab63b61acbe365b9f0e215202d0df`；Blob `a6232864d99a368eddf0f4d5cd34140482993e82`。
- Spec：Commit `e9faa56e221a36594a70b7d4b66146d7da2d6ef2`；Blob `a4c6093d106ed35273f6fa4046945b136805e5b9`。
- README：Commit `c43f128c98679a7e9c6909e30acd1faee75357d5`；Blob `5ba4f3590820a8406ab6d779bda76b54863ff2ab`。

### 驗證狀態
- GitHub API 已確認 PR #8 head 更新至 `c43f128c98679a7e9c6909e30acd1faee75357d5`，仍為 Draft／未合併。
- 查詢該 head SHA 的 pull_request workflow runs 時，尚未取得新的 run 記錄；新增單元測試尚未有 CI 成功證據。
- 本次未在本機執行 Windows 測試；未建置 EXE；未驗證 WebView2 GUI、.NET runtime、存檔 round-trip、Windows 10／11 或 onefile。
- Manifest 欄位已在規格中定義，但正式 Builder 尚未產生 Manifest；待 Builder 實作時必須輸出相同 `artifact.exe_sha256` 欄位，否則驗證器會拒絕。

因此本次狀態為「候選工具程式修改已提交，CI 待驗證」，不是「EXE 建置完成」或「玩家版可交付」。


### DSK-09｜CI 測試指令修正與最新提交狀態

- 為避免依賴 `tools.qa` 是否被環境辨識為一般套件，Windows workflow 的測試呼叫已改為標準 unittest discovery：`python -m unittest discover -s tools/qa -p "test_v71_artifact_verifier.py" -v`。
- 最新 workflow Blob SHA：`4550fb2c552b081e6883b31e366c14722c97c318`；提交 Commit：`6fa5db4811230f1e268407c4f7abdf4527b0d6d5`。
- PR #8 最新 head：`6fa5db4811230f1e268407c4f7abdf4527b0d6d5`，仍 Draft／未合併；main 仍為 `cbe7fb3cc7103749773ecb3d8c2656efff41a042`。
- 再次查詢最新 PR #8 head 的 pull_request workflow runs，尚未取得新 run。故單元測試仍標示「已加入 CI、待執行」，不可宣稱已通過。
