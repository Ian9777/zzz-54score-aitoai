"""
ZZZ 54 Score v71 (Hotfix 4｜第三輪整合版第二次修正) Desktop Builder
獨立副本建置腳本：
- P0-1: 搬遷紀錄同時核對來源 SHA-256 與正規化 destination_path，避免跨資料夾誤判
- P0-2: 嚴格驗證玩家存檔 JSON 根節點、Box records、notes、portraits、prefs 與版本（不猜測或改動欄位）
- P0-3: 存檔複製成功但 migration-state.json 寫入失敗時回傳獨立狀態 copied_but_state_write_failed
- P1: 增加 64 位元 Python 檢查、--preflight 環境預檢、WebView2 儲存與埠衝突診斷
"""
import argparse
import datetime
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
from pathlib import Path

BRANCH_TAG = "py315-preview-diag-r3"
BUILD_ID = "v71-py315-diag-r3-20261213"
REQUIRED_DEFAULT_HTML = "ZZZ54Score_v71_Hotfix4_Py315_Preview.html"
VERIFIED_PYTHON_VERSIONS = ((3, 15),)
TARGET_PYTHON_VERSION = "3.15.3"
PINNED_PYWEBVIEW_VERSION = "6.2.1"
PINNED_PYTHONNET_VERSION = "3.2.1"
PINNED_PYINSTALLER_VERSION = "6.22.3"
DIAG_MODE_NOTE = "Console 啟動診斷版（含最早階段 bootstrap.log、DLL 載入實測、分段匯入診斷與完整 traceback）。"
PREVIEW_WARNING_TEXT = (
    "Python 3.15.3 Preview 建置分支（pywebview 6.2.1 / pythonnet 3.2.1 / PyInstaller 6.22.3）。"
    "Windows onefile 暫列 Preview，未通過 Windows 實機測試前不得發布玩家用 EXE。"
)

ENTRY_TEMPLATE = r'''import datetime
import json
import os
import sys
import traceback
from pathlib import Path

HTML_FILE = __HTML_FILE__
APP_TITLE = "ZZZ 54-Score [Py3.15.3 Preview Diag]"
BUILD_MODE = __BUILD_MODE__      # "portable" | "system" | "auto"
BUNDLE_MODE = __BUNDLE_MODE__    # "onefile" | "onedir"

_BOOT_LOG_PATH = None
_LAST_COMPLETED_STAGE = "BOOT_0_MODULE_LOAD"
_EXIT_REASON = "not_exited"


def _boot_now_iso():
    return datetime.datetime.now().isoformat(timespec="milliseconds")


def _get_early_exe_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _init_bootstrap_log():
    global _BOOT_LOG_PATH
    exe_dir = _get_early_exe_dir()
    candidates = [
        exe_dir / "bootstrap_diag.log",
        Path.cwd() / "bootstrap_diag.log",
    ]
    for cand in candidates:
        try:
            cand.parent.mkdir(parents=True, exist_ok=True)
            with cand.open("a", encoding="utf-8", newline="\n") as h:
                h.write(f"\n=== BOOTSTRAP SESSION {_boot_now_iso()} pid={os.getpid()} ===\n")
                h.flush()
            _BOOT_LOG_PATH = cand
            return
        except Exception:
            continue


def _diag_emit(stage, status="OK", detail="", category="diag"):
    global _LAST_COMPLETED_STAGE
    if status == "OK" and category == "boot":
        _LAST_COMPLETED_STAGE = stage
    line = f"[{_boot_now_iso()}] [pid={os.getpid()}] [{category}] [{status}] [{stage}]"
    if detail:
        line += f" {detail}"
    try:
        print(line, flush=True)
    except Exception:
        pass
    if _BOOT_LOG_PATH is not None:
        try:
            with _BOOT_LOG_PATH.open("a", encoding="utf-8", newline="\n") as h:
                h.write(line + "\n")
                h.flush()
                try:
                    os.fsync(h.fileno())
                except OSError:
                    pass
        except Exception:
            pass


_init_bootstrap_log()
_diag_emit(
    "BOOT_1_STDLIB_ENTRY",
    "OK",
    (
        f"frozen={getattr(sys, 'frozen', False)} "
        f"executable={sys.executable} "
        f"meipass={getattr(sys, '_MEIPASS', '')} "
        f"cwd={os.getcwd()} "
        f"exe_dir={_get_early_exe_dir()} "
        f"build_mode={BUILD_MODE} bundle_mode={BUNDLE_MODE} "
        f"argv={sys.argv}"
    ),
    category="boot",
)

try:
    import ctypes
    from ctypes import wintypes
    import hashlib
    import shutil
    import tempfile
    import threading
    import time
    import urllib.parse
    import urllib.request
    _diag_emit("BOOT_2_STDLIB_EXT_IMPORTS", "OK", "ctypes/hashlib/shutil/threading/urllib imported", category="boot")
except Exception as _imp_exc:
    _diag_emit("BOOT_2_STDLIB_EXT_IMPORTS", "FAIL", traceback.format_exc(), category="error")
    raise

PROCESS_T0 = time.perf_counter()
PYTHON_MAIN_TID = None
WEBVIEW_MAIN_HWND = None
WEBVIEW_WINDOW_PID = None
WEBVIEW_UI_TID = None
WEBVIEW_UI_STATUS = "uninitialized"
_LOG_LOCK = threading.Lock()
_LOG_PATH = None
webview = None


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("hwndActive", wintypes.HWND),
        ("hwndFocus", wintypes.HWND),
        ("hwndCapture", wintypes.HWND),
        ("hwndMenuOwner", wintypes.HWND),
        ("hwndMoveSize", wintypes.HWND),
        ("hwndCaret", wintypes.HWND),
        ("rcCaret", wintypes.RECT),
    ]


def _get_target_rid():
    mach = (os.environ.get("PROCESSOR_ARCHITECTURE") or "").lower()
    if not mach:
        import platform as _pf
        mach = (_pf.machine() or "").lower()
    if "arm64" in mach or "aarch64" in mach:
        return "win-arm64", ("win-x64", "win-x86", "arm", "x86", "x64")
    if sys.maxsize > 2**32:
        return "win-x64", ("win-arm64", "win-x86", "arm64", "x86")
    return "win-x86", ("win-arm64", "win-x64", "arm64", "x64")


def _probe_webview2_runtime_and_assemblies():
    """P1: 記錄本機 Evergreen WebView2 Runtime 版本與 pywebview 攜帶之 WebView2 .NET 組件版本。"""
    rt_ver = "unknown"
    rt_source = "not_found"
    if os.name == "nt":
        try:
            import winreg  # type: ignore
            guid = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
            lookups = [
                (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{guid}", "HKLM_WOW6432Node"),
                (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}", "HKLM"),
                (winreg.HKEY_CURRENT_USER, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}", "HKCU"),
            ]
            for hive, subkey, label in lookups:
                try:
                    with winreg.OpenKey(hive, subkey) as k:
                        val, _ = winreg.QueryValueEx(k, "pv")
                        if val:
                            rt_ver = str(val)
                            rt_source = label
                            break
                except OSError:
                    continue
        except Exception as exc:
            rt_ver = f"error:{repr(exc)}"

    wv2_dlls = []
    search_roots = []
    exe_dir = _get_early_exe_dir()
    search_roots.append(exe_dir)
    meipass_str = getattr(sys, "_MEIPASS", "")
    if meipass_str:
        search_roots.append(Path(meipass_str))
    for root_dir in search_roots:
        if not root_dir.exists():
            continue
        for fpath in root_dir.rglob("Microsoft.Web.WebView2*.dll"):
            wv2_dlls.append(f"{fpath.name}@{fpath.parent.name}({fpath.stat().st_size}B)")
            if len(wv2_dlls) >= 6:
                break

    _diag_emit(
        "DIAG_WEBVIEW2_ENV",
        "INFO",
        f"evergreen_runtime_ver={rt_ver} source={rt_source} net_assemblies={wv2_dlls}",
        category="diag",
    )


def _diagnose_python_dlls():
    """P2: 依目前程序架構優先選取正確 DLL（x64->win-x64, x86->win-x86, ARM64->win-arm64），不誤載異架構 DLL。"""
    exe_dir = _get_early_exe_dir()
    meipass_str = getattr(sys, "_MEIPASS", "")
    search_dirs = [str(exe_dir)]
    if meipass_str and meipass_str not in search_dirs:
        search_dirs.append(meipass_str)
    internal_dir = exe_dir / "_internal"
    if internal_dir.exists() and str(internal_dir) not in search_dirs:
        search_dirs.append(str(internal_dir))

    target_rid, other_rids = _get_target_rid()
    path_env = os.environ.get("PATH", "")
    _diag_emit(
        "DIAG_DLL_SEARCH_PATHS",
        "INFO",
        f"target_rid={target_rid} search_dirs={search_dirs} sys_path_head={sys.path[:6]} path_len={len(path_env)}",
        category="diag",
    )

    dll_targets = ("python315.dll", "python3t.dll", "python315t.dll", "python3.dll", "Python.Runtime.dll", "WebView2Loader.dll")
    kernel32 = None
    if os.name == "nt":
        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
            kernel32.GetModuleHandleW.restype = wintypes.HMODULE
            kernel32.GetModuleFileNameW.argtypes = [wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD]
            kernel32.GetModuleFileNameW.restype = wintypes.DWORD
            kernel32.LoadLibraryW.argtypes = [wintypes.LPCWSTR]
            kernel32.LoadLibraryW.restype = wintypes.HMODULE
        except Exception as k_exc:
            _diag_emit("DIAG_KERNEL32_INIT", "FAIL", repr(k_exc), category="error")
            kernel32 = None

    for dll_name in dll_targets:
        matching_files = []
        skipped_other_arch = []
        for sdir in search_dirs:
            for root, _dirs, files in os.walk(sdir):
                for fn in files:
                    if fn.lower() == dll_name.lower():
                        full_p = os.path.join(root, fn)
                        low_p = full_p.lower().replace("\\", "/")
                        if f"/{target_rid}/" in low_p:
                            matching_files.insert(0, full_p)
                        elif any(f"/{rid}/" in low_p for rid in other_rids):
                            skipped_other_arch.append(full_p)
                        else:
                            matching_files.append(full_p)

        loaded_path = ""
        load_test = "skipped"
        if kernel32 is not None:
            hmod = kernel32.GetModuleHandleW(dll_name)
            if hmod:
                buf = ctypes.create_unicode_buffer(1024)
                kernel32.GetModuleFileNameW(hmod, buf, 1024)
                loaded_path = buf.value
                load_test = "already_loaded"
            elif matching_files:
                ctypes.set_last_error(0)
                h2 = kernel32.LoadLibraryW(matching_files[0])
                err_code = ctypes.get_last_error()
                if h2:
                    buf = ctypes.create_unicode_buffer(1024)
                    kernel32.GetModuleFileNameW(h2, buf, 1024)
                    loaded_path = buf.value
                    load_test = "load_library_ok"
                else:
                    load_test = f"load_library_failed_winerr={err_code}"
            else:
                ctypes.set_last_error(0)
                h3 = kernel32.LoadLibraryW(dll_name)
                err_code = ctypes.get_last_error()
                if h3:
                    buf = ctypes.create_unicode_buffer(1024)
                    kernel32.GetModuleFileNameW(h3, buf, 1024)
                    loaded_path = buf.value
                    load_test = "load_by_name_ok"
                else:
                    load_test = f"not_found_winerr={err_code}"
        _diag_emit(
            f"DIAG_DLL_{dll_name}",
            "OK" if ("ok" in load_test or load_test == "already_loaded") else "INFO",
            f"target_rid={target_rid} matched={matching_files[:3]} skipped_other_arch={skipped_other_arch[:3]} load_test={load_test} loaded_path={loaded_path}",
            category="diag",
        )
    _probe_webview2_runtime_and_assemblies()


def _diagnose_runtime_imports():
    """第6項：將 pywebview import、pythonnet import 與 CLR 載入分開診斷。"""
    global webview

    # 6a. pythonnet import
    try:
        import pythonnet  # type: ignore
        _diag_emit(
            "DIAG_IMPORT_PYTHONNET",
            "OK",
            f"version={getattr(pythonnet, '__version__', 'unknown')} file={getattr(pythonnet, '__file__', '')}",
            category="boot",
        )
    except Exception:
        _diag_emit("DIAG_IMPORT_PYTHONNET", "FAIL", traceback.format_exc(), category="error")

    # 6b. CLR load
    try:
        import clr  # type: ignore
        _diag_emit(
            "DIAG_LOAD_CLR",
            "OK",
            f"has_AddReference={hasattr(clr, 'AddReference')} file={getattr(clr, '__file__', '')}",
            category="boot",
        )
    except Exception:
        _diag_emit("DIAG_LOAD_CLR", "FAIL", traceback.format_exc(), category="error")

    # 6c. pywebview import
    try:
        import webview as _wv  # type: ignore
        webview = _wv
        _diag_emit(
            "DIAG_IMPORT_PYWEBVIEW",
            "OK",
            f"version={getattr(webview, '__version__', 'unknown')} file={getattr(webview, '__file__', '')}",
            category="boot",
        )
    except Exception:
        _diag_emit("DIAG_IMPORT_PYWEBVIEW", "FAIL", traceback.format_exc(), category="error")
        raise


def _now_iso():
    return datetime.datetime.now().isoformat(timespec="milliseconds")


def flush_window_saves_before_close(window, timeout=12.0):
    """Wait for the HTML native/linked save queues before allowing pywebview close."""
    completed = threading.Event()
    result = {"ok": False, "error": ""}

    def on_flush_complete(value):
        result["ok"] = value is True
        completed.set()

    try:
        window.evaluate_js(
            "window.__ZZZ54_FLUSH_SAVES ? window.__ZZZ54_FLUSH_SAVES() : true",
            on_flush_complete,
        )
    except Exception as exc:
        result["error"] = repr(exc)
        return False

    if not completed.wait(max(0.1, float(timeout))):
        result["error"] = "flush callback timed out"
        return False
    return result["ok"]


def init_log_path(data_dir):
    global _LOG_PATH
    _LOG_PATH = Path(data_dir) / "startup.log"


def log_stage(stage, detail="", category="boot"):
    """
    category:
    - "boot": 僅真正的啟動流程步驟，會更新 _LAST_COMPLETED_STAGE
    - "event" / "watchdog" / "diag" / "error": 只寫入日誌，絕不改寫 _LAST_COMPLETED_STAGE
    """
    global _LOG_PATH, _LAST_COMPLETED_STAGE
    if category == "boot":
        _LAST_COMPLETED_STAGE = stage
    elapsed_ms = int((time.perf_counter() - PROCESS_T0) * 1000)
    line = (
        f"[{_now_iso()}] [pid={os.getpid()}] [t=+{elapsed_ms}ms] "
        f"[bundle={BUNDLE_MODE}] [cat={category}] [stage={stage}]"
    )
    if detail:
        line += f" {detail}"
    line += "\n"
    if _LOG_PATH is None:
        return
    try:
        with _LOG_LOCK:
            _LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with _LOG_PATH.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(line)
                handle.flush()
                try:
                    os.fsync(handle.fileno())
                except OSError:
                    pass
    except Exception:
        pass


def get_exe_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resolve_app_mode(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    if "--portable" in args:
        return "portable", "cli:--portable"
    if "--system" in args:
        return "system", "cli:--system"
    if BUILD_MODE in ("portable", "system"):
        return BUILD_MODE, f"build:{BUILD_MODE}"
    flag_path = get_exe_dir() / "portable.flag"
    if flag_path.exists():
        return "portable", "flag:portable.flag"
    return "system", "default:system"


def resolve_data_dirs(mode):
    if mode == "portable":
        base_dir = get_exe_dir() / "ZZZ-54Score-Data"
    else:
        local_root = os.environ.get("LOCALAPPDATA")
        if local_root:
            base_dir = Path(local_root) / "ZZZ-54Score"
        else:
            base_dir = Path.home() / "AppData" / "Local" / "ZZZ-54Score"
    return {
        "base_dir": base_dir,
        "save_path": base_dir / "zzz-54score-save.json",
        "migration_state_path": base_dir / "migration-state.json",
        "log_path": base_dir / "startup.log",
        "runtime_dir": base_dir / "Runtime",
        "webview_dir": base_dir / "WebView2",
        "portraits_dir": base_dir / "ZZZ-Portraits",
    }


def verify_dir_writable(target_dir):
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    probe = target_dir / f".zzz_write_probe_{os.getpid()}.tmp"
    with probe.open("w", encoding="utf-8") as handle:
        handle.write("ok")
        handle.flush()
    probe.unlink()


def get_legacy_localappdata_save():
    local_root = os.environ.get("LOCALAPPDATA")
    if local_root:
        return Path(local_root) / "ZZZ-54Score" / "zzz-54score-save.json"
    return Path.home() / "AppData" / "Local" / "ZZZ-54Score" / "zzz-54score-save.json"


def _normalize_path_str(path):
    return os.path.normcase(os.path.normpath(str(Path(path).resolve())))


def _reject_nonstandard_json_constant(token):
    """Reject NaN/Infinity tokens accepted by Python's permissive json.loads default."""
    raise ValueError(f"Non-standard JSON constant is not permitted: {token}")


def _strict_json_loads(payload):
    """Parse RFC-compliant JSON; do not admit NaN or Infinity into player saves."""
    return json.loads(payload, parse_constant=_reject_nonstandard_json_constant)


def _is_valid_player_save_dict(data):
    """Validate the structural v70 player-save contract before native writes or migration."""
    if not isinstance(data, dict):
        return False
    allowed_root = {"version", "savedAt", "lang", "box", "notes", "portraits", "prefs"}
    if set(data) - allowed_root:
        return False
    if "version" in data and data["version"] != "v70":
        return False
    if not isinstance(data.get("box"), dict):
        return False

    for agent_id, record in data["box"].items():
        if not isinstance(agent_id, str) or not isinstance(record, dict):
            return False
        if set(record) - {"owned", "pct", "m", "w"}:
            return False
        if "owned" in record and not isinstance(record["owned"], bool):
            return False
        if "pct" in record:
            value = record["pct"]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 105:
                return False
        for key, upper in (("m", 6), ("w", 5)):
            if key in record:
                value = record[key]
                if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= upper:
                    return False

    if "savedAt" in data and not isinstance(data["savedAt"], str):
        return False
    if "lang" in data and data["lang"] not in ("zh-TW", "zh-CN", "en", "ja"):
        return False

    if "notes" in data:
        notes = data["notes"]
        if not isinstance(notes, dict) or any(
            not isinstance(key, str) or not isinstance(value, str) or len(value) > 500
            for key, value in notes.items()
        ):
            return False

    if "portraits" in data:
        portraits = data["portraits"]
        if not isinstance(portraits, dict) or any(
            not isinstance(key, str) or not isinstance(value, str)
            or not value.startswith("data:image/") or len(value) >= 2_200_000
            for key, value in portraits.items()
        ):
            return False

    if "prefs" in data:
        prefs = data["prefs"]
        allowed_prefs = {
            "view", "agent", "variantIdx", "raterM", "raterW", "raterStage",
            "teamSlots", "desktopLocMode", "uiFontScale", "miniFontScale", "w0ByVariant",
        }
        if not isinstance(prefs, dict) or set(prefs) - allowed_prefs:
            return False
        if "view" in prefs and prefs["view"] not in ("rater", "team", "box", "tier", "team-tier"):
            return False
        if "agent" in prefs and not isinstance(prefs["agent"], str):
            return False
        if "variantIdx" in prefs and (
            not isinstance(prefs.get("agent"), str)
            or isinstance(prefs["variantIdx"], bool) or not isinstance(prefs["variantIdx"], int)
            or prefs["variantIdx"] < 0
        ):
            return False
        for key, upper in (("raterM", 6), ("raterW", 5)):
            if key in prefs:
                value = prefs[key]
                if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= upper:
                    return False
        if "raterStage" in prefs and prefs["raterStage"] not in ("starter", "mid", "extreme"):
            return False
        if "desktopLocMode" in prefs and prefs["desktopLocMode"] not in ("localappdata", "portable"):
            return False
        for key, lower, upper in (("uiFontScale", 0.85, 1.4), ("miniFontScale", 0.85, 1.6)):
            if key in prefs:
                value = prefs[key]
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not lower <= value <= upper:
                    return False
        if "teamSlots" in prefs and prefs["teamSlots"] is not None:
            slots = prefs["teamSlots"]
            if not isinstance(slots, list) or len(slots) != 3:
                return False
            for slot in slots:
                if not isinstance(slot, dict) or not isinstance(slot.get("id"), str):
                    return False
                pct = slot.get("pct")
                m = slot.get("m", 0)
                w = slot.get("w", 1)
                if isinstance(pct, bool) or not isinstance(pct, (int, float)) or not math.isfinite(pct) or not 0 <= pct <= 105:
                    return False
                if isinstance(m, bool) or not isinstance(m, int) or not 0 <= m <= 6:
                    return False
                if isinstance(w, bool) or not isinstance(w, int) or not 0 <= w <= 5:
                    return False
        if "w0ByVariant" in prefs:
            contexts = prefs["w0ByVariant"]
            if not isinstance(contexts, dict) or len(contexts) > 128:
                return False
            for context_key, entry in contexts.items():
                if (
                    not isinstance(context_key, str)
                    or context_key.count("::") != 1
                    or not all(context_key.split("::", 1))
                    or not isinstance(entry, dict)
                ):
                    return False
                if set(entry) - {"tier", "custom"}:
                    return False
                if "tier" in entry and entry["tier"] not in ("sRank", "aRank", "f2pRank", "custom"):
                    return False
                if "custom" in entry:
                    custom = entry["custom"]
                    if not isinstance(custom, dict) or set(custom) - {"preset", "presetName", "deltas"}:
                        return False
                    if "preset" in custom and (not isinstance(custom["preset"], str) or len(custom["preset"]) > 64):
                        return False
                    if "presetName" in custom and (not isinstance(custom["presetName"], str) or len(custom["presetName"]) > 120):
                        return False
                    if "deltas" in custom:
                        deltas = custom["deltas"]
                        if not isinstance(deltas, dict) or len(deltas) > 32:
                            return False
                        if any(
                            not isinstance(key, str) or isinstance(value, bool)
                            or not isinstance(value, (int, float)) or not math.isfinite(value)
                            or abs(value) > 1000
                            for key, value in deltas.items()
                        ):
                            return False
    return True


def _inspect_player_save_file(path):
    p = Path(path)
    if not p.exists():
        return False, False
    try:
        parsed = _strict_json_loads(p.read_bytes().decode("utf-8"))
        return True, _is_valid_player_save_dict(parsed)
    except Exception:
        return True, False


def _atomic_write_verified_bytes(target_path, raw_bytes, expected_sha256):
    target = Path(target_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="zzz-atomic-", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, str(target))
    finally:
        if os.path.exists(temp_name):
            try:
                os.remove(temp_name)
            except OSError:
                pass
    written_bytes = target.read_bytes()
    actual_sha256 = hashlib.sha256(written_bytes).hexdigest()
    if actual_sha256 != expected_sha256:
        raise IOError(f"SHA-256 mismatch: expected={expected_sha256} actual={actual_sha256}")
    return actual_sha256


def _is_valid_sha256_hex(value):
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(ch in "0123456789abcdefABCDEF" for ch in value)
    )


def read_migration_state(state_path):
    """P0-2: 嚴格驗證 migration-state.json 型態；任何型態或格式錯誤皆安全視為無效紀錄。"""
    p = Path(state_path)
    if not p.exists():
        return None
    try:
        data = _strict_json_loads(p.read_bytes().decode("utf-8"))
        if not isinstance(data, dict):
            return None
        src_sha = data.get("source_sha256")
        dst_sha = data.get("destination_sha256")
        dst_path = data.get("destination_path")
        if not (_is_valid_sha256_hex(src_sha) and _is_valid_sha256_hex(dst_sha)):
            return None
        if not (isinstance(dst_path, str) and bool(dst_path.strip())):
            return None
        return data
    except Exception:
        return None


def write_migration_state(state_path, record):
    raw = json.dumps(record, ensure_ascii=False, indent=2).encode("utf-8")
    expected = hashlib.sha256(raw).hexdigest()
    _atomic_write_verified_bytes(state_path, raw, expected)


def evaluate_legacy_migration_status(legacy_path, destination_path, state_path):
    """
    P0-1: 必須同時核對：
    1) 來源 SHA-256 一致
    2) 正規化 destination_path 一致
    3) 目的存檔存在、為有效玩家存檔 JSON 且實際 destination SHA-256 與紀錄一致
    三者全部一致才允許判定 already_migrated_same_source=True；目的存檔內容被修改時回傳 destination_hash_mismatch=True。
    """
    legacy = Path(legacy_path)
    dst_path_obj = Path(destination_path)
    dst_norm = _normalize_path_str(dst_path_obj)
    dst_exists, dst_valid_save = _inspect_player_save_file(dst_path_obj)
    dst_corrupt = bool(dst_exists and not dst_valid_save)
    current_dst_sha = ""
    if dst_exists:
        try:
            current_dst_sha = hashlib.sha256(dst_path_obj.read_bytes()).hexdigest()
        except Exception:
            current_dst_sha = ""
    recorded = read_migration_state(state_path)

    if not legacy.exists():
        return {
            "legacy_exists": False,
            "destination_exists": dst_exists,
            "destination_valid_json": dst_valid_save,
            "destination_corrupt": dst_corrupt,
            "destination_path_mismatch": False,
            "destination_hash_mismatch": False,
            "migration_available": False,
            "already_migrated_same_source": False,
            "source_changed": False,
            "current_source_sha256": "",
            "current_destination_sha256": current_dst_sha,
            "recorded_state": recorded,
        }

    try:
        current_src_sha = hashlib.sha256(legacy.read_bytes()).hexdigest()
    except Exception:
        current_src_sha = ""

    recorded_dst_norm = ""
    if recorded:
        try:
            recorded_dst_norm = _normalize_path_str(recorded["destination_path"])
        except Exception:
            recorded_dst_norm = ""

    same_destination_path = bool(recorded and recorded_dst_norm and recorded_dst_norm == dst_norm)
    same_source = bool(recorded and current_src_sha and recorded["source_sha256"].lower() == current_src_sha.lower())
    same_destination_hash = bool(recorded and current_dst_sha and recorded["destination_sha256"].lower() == current_dst_sha.lower())
    dst_path_mismatch = bool(recorded and recorded_dst_norm and recorded_dst_norm != dst_norm)
    dst_hash_mismatch = bool(recorded and same_destination_path and dst_exists and recorded["destination_sha256"].lower() != current_dst_sha.lower())

    if same_source and same_destination_path and same_destination_hash and dst_exists and dst_valid_save:
        return {
            "legacy_exists": True,
            "destination_exists": True,
            "destination_valid_json": True,
            "destination_corrupt": False,
            "destination_path_mismatch": False,
            "destination_hash_mismatch": False,
            "migration_available": False,
            "already_migrated_same_source": True,
            "source_changed": False,
            "current_source_sha256": current_src_sha,
            "current_destination_sha256": current_dst_sha,
            "recorded_state": recorded,
        }

    source_changed = bool(recorded and current_src_sha and recorded["source_sha256"].lower() != current_src_sha.lower())
    return {
        "legacy_exists": True,
        "destination_exists": dst_exists,
        "destination_valid_json": dst_valid_save,
        "destination_corrupt": dst_corrupt,
        "destination_path_mismatch": dst_path_mismatch,
        "destination_hash_mismatch": dst_hash_mismatch,
        "migration_available": True,
        "already_migrated_same_source": False,
        "source_changed": source_changed,
        "current_source_sha256": current_src_sha,
        "current_destination_sha256": current_dst_sha,
        "recorded_state": recorded,
    }


def copy_and_verify_legacy_save(src_path, dst_path, overwrite=False, state_path=None):
    """
    安全搬遷：
    - 嚴格檢查來源是否為有效玩家存檔 JSON（dict + box:dict）。
    - 目的地已存在且 overwrite=False 時，預設永遠拒絕覆蓋。
    - overwrite=True 時，先建立微秒＋序號防碰撞備份並驗證 SHA-256，再複製與核對來源 SHA-256。
    - 若存檔複製成功但 migration-state.json 寫入失敗，回傳獨立狀態 copied_but_state_write_failed，
      保留來源、備份與 SHA-256 結果，絕不自動再次覆蓋目的存檔。
    """
    src = Path(src_path)
    dst = Path(dst_path)
    if not src.exists():
        return {"ok": False, "status": "source_not_found", "reason": "source_not_found"}

    try:
        raw_src = src.read_bytes()
        parsed_src = _strict_json_loads(raw_src.decode("utf-8"))
        if not _is_valid_player_save_dict(parsed_src):
            return {
                "ok": False,
                "status": "invalid_source_json",
                "reason": "invalid_source_schema",
                "error": "Root must be JSON object with dict 'box'",
                "source_preserved": src.exists(),
            }
    except Exception as exc:
        return {
            "ok": False,
            "status": "invalid_source_json",
            "reason": "invalid_source_json",
            "error": repr(exc),
            "source_preserved": src.exists(),
        }

    src_hash = hashlib.sha256(raw_src).hexdigest()
    backup_path = ""
    backup_sha256 = ""

    if dst.exists():
        raw_existing = dst.read_bytes()
        existing_hash = hashlib.sha256(raw_existing).hexdigest()
        if not overwrite:
            return {
                "ok": False,
                "status": "destination_exists",
                "reason": "destination_exists",
                "dst_sha256": existing_hash,
                "dst_bytes": len(raw_existing),
                "src_sha256": src_hash,
                "same_content": (existing_hash == src_hash),
                "source_preserved": src.exists(),
            }
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        seq = 0
        while True:
            candidate = dst.with_name(f"zzz-54score-save.backup.{ts}-{seq:02d}.json")
            if not candidate.exists():
                backup_file = candidate
                break
            seq += 1
        backup_sha256 = _atomic_write_verified_bytes(backup_file, raw_existing, existing_hash)
        backup_path = str(backup_file)

    try:
        dst_hash = _atomic_write_verified_bytes(dst, raw_src, src_hash)
    except IOError as exc:
        rollback_status = "not_required"
        quarantine_path = ""
        if backup_path and Path(backup_path).exists():
            try:
                backup_bytes = Path(backup_path).read_bytes()
                actual_backup_hash = hashlib.sha256(backup_bytes).hexdigest()
                if actual_backup_hash != backup_sha256:
                    raise IOError("Backup SHA-256 mismatch; refusing automatic restore")
                _atomic_write_verified_bytes(dst, backup_bytes, backup_sha256)
                rollback_status = "restored_previous_destination"
            except Exception as restore_exc:
                rollback_status = "restore_failed"
                log_stage("LEGACY_SAVE_ROLLBACK_ERR", repr(restore_exc), category="error")
                if dst.exists():
                    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
                    seq = 0
                    while True:
                        candidate = dst.with_name(f"zzz-54score-save.unverified.{ts}-{seq:02d}.json")
                        if not candidate.exists():
                            quarantine_path = str(candidate)
                            break
                        seq += 1
                    try:
                        os.replace(dst, quarantine_path)
                        rollback_status = "restore_failed_quarantined"
                    except Exception as quarantine_exc:
                        rollback_status = "restore_and_quarantine_failed"
                        log_stage("LEGACY_SAVE_QUARANTINE_ERR", repr(quarantine_exc), category="error")
        elif dst.exists():
            # First migration has no prior destination to restore. Preserve the
            # unverified replacement under a quarantine name instead of leaving
            # it at the active save path where the next launch might trust it.
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            seq = 0
            while True:
                candidate = dst.with_name(f"zzz-54score-save.unverified.{ts}-{seq:02d}.json")
                if not candidate.exists():
                    quarantine_path = str(candidate)
                    break
                seq += 1
            try:
                os.replace(dst, quarantine_path)
                rollback_status = "quarantined_unverified_destination"
            except Exception as quarantine_exc:
                rollback_status = "quarantine_failed"
                log_stage("LEGACY_SAVE_QUARANTINE_ERR", repr(quarantine_exc), category="error")
        return {
            "ok": False,
            "copy_ok": False,
            "status": "sha256_mismatch",
            "reason": "sha256_mismatch",
            "error": str(exc),
            "rollback_status": rollback_status,
            "quarantine_path": quarantine_path,
            "backup_path": backup_path,
            "backup_sha256": backup_sha256,
            "source_preserved": src.exists(),
            "destination_exists": dst.exists(),
        }

    completed_at = _now_iso()
    if state_path is not None:
        try:
            write_migration_state(
                state_path,
                {
                    "source_path": _normalize_path_str(src),
                    "source_sha256": src_hash,
                    "destination_path": _normalize_path_str(dst),
                    "destination_sha256": dst_hash,
                    "completed_at": completed_at,
                    "backup_path": backup_path,
                },
            )
        except Exception as state_exc:
            return {
                "ok": False,
                "copy_ok": True,
                "state_write_ok": False,
                "status": "copied_but_state_write_failed",
                "reason": "copied_but_state_write_failed",
                "sha256": dst_hash,
                "bytes": len(raw_src),
                "completed_at": completed_at,
                "backup_path": backup_path,
                "backup_sha256": backup_sha256,
                "source_preserved": src.exists(),
                "state_error": repr(state_exc),
            }

    return {
        "ok": True,
        "copy_ok": True,
        "state_write_ok": True,
        "status": "copied_verified",
        "sha256": dst_hash,
        "bytes": len(raw_src),
        "completed_at": completed_at,
        "backup_path": backup_path,
        "backup_sha256": backup_sha256,
        "source_preserved": src.exists(),
    }


def _configure_user32_signatures(user32):
    LONG_PTR = ctypes.c_ssize_t
    user32.GetCapture.argtypes = []
    user32.GetCapture.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetGUIThreadInfo.argtypes = [wintypes.DWORD, ctypes.POINTER(GUITHREADINFO)]
    user32.GetGUIThreadInfo.restype = wintypes.BOOL
    user32.GetClipCursor.argtypes = [ctypes.POINTER(wintypes.RECT)]
    user32.GetClipCursor.restype = wintypes.BOOL
    user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    user32.GetSystemMetrics.restype = ctypes.c_int
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.EnumWindows.argtypes = [ctypes.c_void_p, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    if hasattr(user32, "GetWindowLongPtrW"):
        user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.GetWindowLongPtrW.restype = LONG_PTR
    if hasattr(user32, "SetWindowLongPtrW"):
        user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, LONG_PTR]
        user32.SetWindowLongPtrW.restype = LONG_PTR
    user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetWindowLongW.restype = ctypes.c_long
    user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
    user32.SetWindowLongW.restype = ctypes.c_long
    user32.SetLayeredWindowAttributes.argtypes = [wintypes.HWND, wintypes.DWORD, wintypes.BYTE, wintypes.DWORD]
    user32.SetLayeredWindowAttributes.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT
    ]
    user32.SetWindowPos.restype = wintypes.BOOL


def _analyze_clip_rect(clip_rect, virtual_rect):
    """
    P1-4: 支援多螢幕與負座標虛擬桌面範圍。
    僅當 virtual_rect 寬高 > 0 且 clip_rect 嚴格小於 virtual_rect 時判定為 True（已受限）。
    """
    if not clip_rect or not virtual_rect or len(clip_rect) != 4 or len(virtual_rect) != 4:
        return None
    cl, ct, cr, cb = clip_rect
    vx, vy, vr, vb = virtual_rect
    if vr <= vx or vb <= vy or cr <= cl or cb <= ct:
        return None
    if cl == vx and ct == vy and cr == vr and cb == vb:
        return False
    return cl > vx or ct > vy or cr < vr or cb < vb


def resolve_webview_window_thread(find_hwnd_fn, user32_override=None):
    """
    P1-2: 回傳 (hwnd, pid, ui_tid, status) 并核對 pid == os.getpid()。
    PID 不符時回傳 status='pid_mismatch' 且不回傳有效 ui_tid，絕不假裝取得有效 UI thread。
    """
    if os.name != "nt" and user32_override is None:
        return None, None, None, "unsupported_os"
    try:
        hwnd = find_hwnd_fn()
        if not hwnd:
            return None, None, None, "hwnd_not_found"
        user32 = user32_override or ctypes.WinDLL("user32", use_last_error=True)
        _configure_user32_signatures(user32)
        pid = wintypes.DWORD(0)
        ui_tid = int(user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid)))
        owner_pid = int(pid.value)
        if owner_pid != os.getpid():
            return int(hwnd), owner_pid, None, "pid_mismatch"
        if not ui_tid:
            return int(hwnd), owner_pid, None, "tid_zero"
        return int(hwnd), owner_pid, ui_tid, "verified"
    except Exception as exc:
        return None, None, None, f"error:{repr(exc)}"


def inspect_pywebview_http_server(window_obj=None, expected_port=42001, probe_http=True):
    """
    P1-1: 針對 pywebview 實際運行期 HTTP Server 狀態進行診斷：
    - Server 是否啟動與執行緒是否存活
    - 實際使用的本機埠與 Origin（並標註是否因預設埠占用而改變 Origin）
    - 透過實際 HTTP GET 探測 HTML 是否可由該 Server 載入
    """
    diag = {
        "server_detected": False,
        "server_running": False,
        "server_thread_alive": False,
        "real_url": "",
        "actual_port": None,
        "actual_origin": "",
        "origin_changed_from_42001": None,
        "html_http_probe_ok": None,
        "html_http_status": None,
    }
    try:
        real_url = ""
        if window_obj is not None:
            real_url = str(getattr(window_obj, "real_url", "") or getattr(window_obj, "original_url", "") or "")
        http_mod = getattr(webview, "http", None)
        global_srv = getattr(http_mod, "global_server", None) if http_mod is not None else None
        if global_srv is not None:
            diag["server_detected"] = True
            diag["server_running"] = bool(getattr(global_srv, "running", True))
            srv_addr = getattr(global_srv, "address", None)
            if not real_url and srv_addr:
                real_url = str(srv_addr)
            srv_thread = getattr(global_srv, "thread", None)
            if srv_thread is not None and hasattr(srv_thread, "is_alive"):
                diag["server_thread_alive"] = bool(srv_thread.is_alive())
        if not diag["server_thread_alive"]:
            for th in threading.enumerate():
                tname = (th.name or "").lower()
                if any(k in tname for k in ("http", "bottle", "werkzeug", "wsgi")) and th.is_alive():
                    diag["server_thread_alive"] = True
                    break
        diag["real_url"] = real_url
        if real_url.startswith("http://") or real_url.startswith("https://"):
            parsed = urllib.parse.urlparse(real_url)
            diag["actual_port"] = parsed.port
            diag["actual_origin"] = f"{parsed.scheme}://{parsed.netloc}"
            if parsed.port is not None:
                diag["origin_changed_from_42001"] = (int(parsed.port) != int(expected_port))
            if probe_http:
                try:
                    req = urllib.request.Request(real_url, method="GET")
                    with urllib.request.urlopen(req, timeout=2.0) as resp:
                        status_code = int(getattr(resp, "status", 200))
                        body_head = resp.read(2048).decode("utf-8", errors="ignore").lower()
                        diag["html_http_status"] = status_code
                        diag["html_http_probe_ok"] = (status_code == 200 and "<html" in body_head)
                except Exception as http_exc:
                    diag["html_http_probe_ok"] = False
                    diag["html_http_status"] = repr(http_exc)
    except Exception as exc:
        diag["error"] = repr(exc)
    return diag


def inspect_win32_input_state(webview_hwnd=None, webview_ui_tid=None, caller_role="caller", user32_override=None, kernel32_override=None):
    """
    P1-4: 明確區分三種觀測（GetCapture / GetGUIThreadInfo / GetClipCursor）的狀態：
    normal | restricted | query_failed | unknown，絕不將查詢失敗或未知當成正常。
    """
    if os.name != "nt" and user32_override is None:
        return {"supported": False, "overall_status": "unknown"}
    try:
        user32 = user32_override or ctypes.WinDLL("user32", use_last_error=True)
        _configure_user32_signatures(user32)
        if kernel32_override is not None:
            caller_tid = int(kernel32_override.GetCurrentThreadId())
        else:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.GetCurrentThreadId.argtypes = []
            kernel32.GetCurrentThreadId.restype = wintypes.DWORD
            caller_tid = int(kernel32.GetCurrentThreadId())

        target_hwnd = int(webview_hwnd) if webview_hwnd else (int(WEBVIEW_MAIN_HWND) if WEBVIEW_MAIN_HWND else None)
        target_ui_tid = int(webview_ui_tid) if webview_ui_tid else (int(WEBVIEW_UI_TID) if WEBVIEW_UI_TID else None)

        # 1) Calling thread GetCapture()
        caller_cap_hwnd = user32.GetCapture()
        caller_cap_pid = wintypes.DWORD(0)
        if caller_cap_hwnd:
            user32.GetWindowThreadProcessId(caller_cap_hwnd, ctypes.byref(caller_cap_pid))
        caller_owned = bool(caller_cap_hwnd and caller_cap_pid.value == os.getpid())
        caller_cap_status = "restricted" if caller_owned else "normal"

        # 2) WebView UI Thread GetGUIThreadInfo()
        if target_ui_tid:
            gti = GUITHREADINFO()
            gti.cbSize = ctypes.sizeof(GUITHREADINFO)
            ctypes.set_last_error(0)
            gti_ok = bool(user32.GetGUIThreadInfo(target_ui_tid, ctypes.byref(gti)))
            gti_err = ctypes.get_last_error()
            if gti_ok:
                ui_cap_hwnd = int(gti.hwndCapture or 0)
                ui_cap_pid = wintypes.DWORD(0)
                if ui_cap_hwnd:
                    user32.GetWindowThreadProcessId(gti.hwndCapture, ctypes.byref(ui_cap_pid))
                ui_owned = bool(ui_cap_hwnd and ui_cap_pid.value == os.getpid())
                ui_gui_info = {
                    "status": "restricted" if ui_owned else "normal",
                    "query_status": "queried",
                    "target_ui_tid": target_ui_tid,
                    "hwnd_active": int(gti.hwndActive or 0),
                    "hwnd_focus": int(gti.hwndFocus or 0),
                    "hwnd_capture": ui_cap_hwnd,
                    "capture_pid": int(ui_cap_pid.value),
                    "owned_ui_capture": ui_owned,
                }
            else:
                ui_gui_info = {
                    "status": "query_failed",
                    "query_status": "get_gui_thread_info_failed",
                    "winerr": gti_err,
                    "target_ui_tid": target_ui_tid,
                }
        else:
            ui_gui_info = {
                "status": "unknown",
                "query_status": "unknown_ui_thread",
                "target_ui_tid": None,
            }

        # 3) GetClipCursor() vs Virtual Screen
        rect = wintypes.RECT()
        ctypes.set_last_error(0)
        clip_ok = bool(user32.GetClipCursor(ctypes.byref(rect)))
        clip_err = ctypes.get_last_error()
        clip_rect = [rect.left, rect.top, rect.right, rect.bottom] if clip_ok else None

        vx = int(user32.GetSystemMetrics(76))
        vy = int(user32.GetSystemMetrics(77))
        vw = int(user32.GetSystemMetrics(78))
        vh = int(user32.GetSystemMetrics(79))
        virtual_rect = [vx, vy, vx + vw, vy + vh]
        if not clip_ok:
            is_clipped = None
            clip_status = "query_failed"
        else:
            is_clipped = _analyze_clip_rect(clip_rect, virtual_rect)
            if is_clipped is True:
                clip_status = "restricted"
            elif is_clipped is False:
                clip_status = "normal"
            else:
                clip_status = "unknown"

        return {
            "supported": True,
            "self_pid": os.getpid(),
            "python_main_tid": PYTHON_MAIN_TID,
            "webview_hwnd": target_hwnd,
            "webview_window_pid": WEBVIEW_WINDOW_PID,
            "webview_ui_tid": target_ui_tid,
            "webview_ui_status": WEBVIEW_UI_STATUS,
            "caller_role": caller_role,
            "caller_tid": caller_tid,
            "caller_thread_capture": {
                "status": caller_cap_status,
                "scope": "calling_thread_only",
                "hwnd": int(caller_cap_hwnd or 0),
                "pid": int(caller_cap_pid.value),
                "owned_by_self": caller_owned,
            },
            "ui_thread_gui_info": ui_gui_info,
            "clip_cursor": {
                "status": clip_status,
                "clip_ok": clip_ok,
                "winerr": 0 if clip_ok else clip_err,
                "clip_rect": clip_rect,
                "virtual_screen_rect": virtual_rect,
                "is_cursor_clipped": is_clipped,
            },
        }
    except Exception as exc:
        return {"supported": True, "overall_status": "query_failed", "error": repr(exc)}


class ApiController:
    """內部控制物件：所有屬性（含 _window, _dirs）皆為私有，不直接交給 pywebview js_api 掃描。"""

    def __init__(self, mode, mode_source, dirs):
        self._mode = mode
        self._mode_source = mode_source
        self._dirs = dirs
        self._save_path = Path(dirs["save_path"])
        self._migration_state_path = Path(dirs["migration_state_path"])
        self._save_lock = threading.Lock()
        self._window = None
        self._hwnd = None
        self._normal_size = (1440, 900)

    def get_runtime_info(self):
        temp_meipass = getattr(sys, "_MEIPASS", "")
        if self._mode == "portable":
            notice = (
                "目前使用：隨身版。玩家存檔、設定、執行紀錄與 WebView2 資料夾皆儲存在隨身版資料夾（EXE資料夾\ZZZ-54Score-Data）。"
                + (
                    f"（注意：--onefile 執行時仍會由 PyInstaller 解壓暫存至 {temp_meipass}；若需完全不經過 _MEI 解壓請改用 --onedir。）"
                    if BUNDLE_MODE == "onefile" and temp_meipass
                    else "（--onedir 模式直接從 EXE 所在資料夾執行，不經過 onefile 的 %TEMP%\_MEI 解壓流程。）"
                )
            )
            mig_status = evaluate_legacy_migration_status(
                get_legacy_localappdata_save(), self._save_path, self._migration_state_path
            )
        else:
            notice = "目前使用：系統安裝版。設定、玩家資料、WebView2 資料夾與執行紀錄將儲存在 Windows 本機使用者資料夾 (%LOCALAPPDATA%\ZZZ-54Score)。"
            sys_exists, sys_valid = _inspect_player_save_file(self._save_path)
            mig_status = {
                "legacy_exists": False,
                "destination_corrupt": bool(sys_exists and not sys_valid),
                "destination_path_mismatch": False,
                "migration_available": False,
                "already_migrated_same_source": False,
                "source_changed": False,
            }
        legacy = get_legacy_localappdata_save()
        return {
            "mode": self._mode,
            "mode_source": self._mode_source,
            "bundle_mode": BUNDLE_MODE,
            "branch": "py315-preview",
            "build_id": "v71-py315-diag-r3-20261213",
            "preview_warning": "Python 3.15.3 Preview 分支（Console 診斷 R2）",
            "meipass_dir": str(temp_meipass),
            "data_dir": str(self._dirs["base_dir"]),
            "save_path": str(self._save_path),
            "log_path": str(self._dirs["log_path"]),
            "runtime_dir": str(self._dirs["runtime_dir"]),
            "webview_dir": str(self._dirs["webview_dir"]),
            "portraits_dir": str(self._dirs["portraits_dir"]) if self._mode == "portable" else "",
            "notice": notice,
            "legacy_localappdata_exists": mig_status["legacy_exists"],
            "legacy_migration_available": mig_status["migration_available"],
            "legacy_already_migrated_same_source": mig_status["already_migrated_same_source"],
            "legacy_source_changed": mig_status["source_changed"],
            "destination_corrupt": mig_status.get("destination_corrupt", False),
            "destination_path_mismatch": mig_status.get("destination_path_mismatch", False),
            "destination_hash_mismatch": mig_status.get("destination_hash_mismatch", False),
            "legacy_localappdata_path": str(legacy) if self._mode == "portable" else "",
        }

    def log_client_stage(self, stage, detail=""):
        log_stage(f"JS_{stage}", str(detail)[:300], category="event")
        return True

    def get_input_diag(self):
        return inspect_win32_input_state(caller_role="js_api")

    def get_http_diag(self):
        return inspect_pywebview_http_server(self._window)

    def migrate_legacy_save(self, overwrite=False):
        if self._mode != "portable":
            return {"ok": False, "status": "not_portable_mode", "reason": "not_portable_mode"}
        legacy = get_legacy_localappdata_save()
        if not legacy.exists():
            return {"ok": False, "status": "legacy_not_found", "reason": "legacy_not_found"}
        res = copy_and_verify_legacy_save(
            legacy, self._save_path, overwrite=bool(overwrite), state_path=self._migration_state_path
        )
        log_stage("LEGACY_SAVE_MIGRATION", json.dumps(res, ensure_ascii=False), category="diag")
        return res

    def load_save(self):
        try:
            with self._save_lock:
                if self._save_path.exists():
                    txt = self._save_path.read_text(encoding="utf-8")
                    log_stage("PY_LOAD_SAVE_OK", f"bytes={len(txt)}", category="diag")
                    return txt
        except Exception as exc:
            # A read failure is not an empty/new save. Propagate the error so the
            # HTML hydrate path keeps browser data and does not write it over the
            # unreadable native file.
            log_stage("PY_LOAD_SAVE_ERR", repr(exc), category="error")
            raise RuntimeError("Native player save could not be read") from exc
        return None

    def write_save(self, payload):
        """Reject non-standard JSON constants and require the existing root/box gate; keep atomic write."""
        if not isinstance(payload, str):
            log_stage("PY_WRITE_SAVE_INVALID_TYPE", f"type={type(payload).__name__}", category="error")
            return False
        try:
            parsed = _strict_json_loads(payload)
        except Exception as exc:
            log_stage("PY_WRITE_SAVE_INVALID_JSON", f"bytes={len(payload)} err={repr(exc)}", category="error")
            return False
        if not _is_valid_player_save_dict(parsed):
            box_type = type(parsed.get("box")).__name__ if isinstance(parsed, dict) else "n/a"
            log_stage(
                "PY_WRITE_SAVE_INVALID_SCHEMA",
                f"root_type={type(parsed).__name__} box_type={box_type}",
                category="error",
            )
            return False
        try:
            self._save_path.parent.mkdir(parents=True, exist_ok=True)
            with self._save_lock:
                fd, temp_name = tempfile.mkstemp(prefix="zzz-save-", suffix=".tmp", dir=str(self._save_path.parent))
                try:
                    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                        handle.write(payload)
                        handle.flush()
                        os.fsync(handle.fileno())
                    os.replace(temp_name, str(self._save_path))
                finally:
                    if os.path.exists(temp_name):
                        try:
                            os.remove(temp_name)
                        except OSError:
                            pass
            return True
        except Exception as exc:
            log_stage("PY_WRITE_SAVE_ERR", repr(exc), category="error")
            return False

    def set_mini_mode(self, enabled, width=1440, height=900):
        """
        P1-1: 透過 pywebview Window 公開方法（on_top / resize）派送至 WinForms UI Thread，
        並於退出迷你模式時還原視窗尺寸與透明度。
        """
        if self._window is None:
            log_stage("PY_SET_MINI_MODE_NO_WINDOW", f"enabled={enabled}", category="diag")
            return False
        try:
            if enabled:
                try:
                    cur_w = int(getattr(self._window, "width", 1440) or 1440)
                    cur_h = int(getattr(self._window, "height", 900) or 900)
                    if cur_w >= 800 and cur_h >= 600:
                        self._normal_size = (cur_w, cur_h)
                except Exception:
                    pass
                self._window.on_top = True
                self._window.resize(int(width), int(height))
            else:
                self._window.on_top = False
                restore_w, restore_h = self._normal_size if self._normal_size else (1440, 900)
                self._window.resize(int(restore_w), int(restore_h))
                self.set_mini_opacity(1.0)
            return True
        except Exception as exc:
            log_stage("PY_SET_MINI_MODE_FALLBACK", repr(exc), category="diag")
            return False

    def _is_valid_owned_hwnd(self, hwnd, user32):
        if not hwnd:
            return False
        try:
            if not user32.IsWindow(hwnd):
                return False
            pid = wintypes.DWORD(0)
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            return int(pid.value) == os.getpid()
        except Exception:
            return False

    def _find_main_hwnd(self):
        """
        P1-3: 優先驗證已快取之 self._hwnd（IsWindow + PID 核對）；
        若尚未快取則依 PID、可見性與視窗標題比對（優先完全相等），找不到時記錄診斷並回傳 None，絕不任意選取其他視窗。
        """
        if os.name != "nt":
            return None
        try:
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            _configure_user32_signatures(user32)
            if self._hwnd and self._is_valid_owned_hwnd(self._hwnd, user32):
                return int(self._hwnd)

            target_pid = os.getpid()
            exact_matches = []
            partial_matches = []
            visible_owned_count = 0
            WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

            @WNDENUMPROC
            def enum_callback(hwnd, lparam):
                nonlocal visible_owned_count
                if not user32.IsWindowVisible(hwnd):
                    return True
                pid = wintypes.DWORD(0)
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if int(pid.value) != target_pid:
                    return True
                visible_owned_count += 1
                buf = ctypes.create_unicode_buffer(256)
                user32.GetWindowTextW(hwnd, buf, 256)
                title = buf.value or ""
                if title == APP_TITLE:
                    exact_matches.append(int(hwnd))
                elif APP_TITLE in title:
                    partial_matches.append(int(hwnd))
                return True

            user32.EnumWindows(enum_callback, 0)
            if len(exact_matches) == 1:
                self._hwnd = exact_matches[0]
                return self._hwnd
            if len(exact_matches) > 1:
                log_stage("DIAG_FIND_MAIN_HWND_AMBIGUOUS", f"exact={len(exact_matches)} pid={target_pid}", category="diag")
                return None
            if len(partial_matches) == 1:
                self._hwnd = partial_matches[0]
                return self._hwnd
            log_stage(
                "DIAG_FIND_MAIN_HWND_NOT_FOUND",
                f"pid={target_pid} visible_owned={visible_owned_count} exact={len(exact_matches)} partial={len(partial_matches)}",
                category="diag",
            )
            return None
        except Exception as exc:
            log_stage("DIAG_FIND_MAIN_HWND_ERR", repr(exc), category="error")
            return None

    def set_mini_opacity(self, opacity=0.92):
        """
        P1-2: 優先使用 GetWindowLongPtrW / SetWindowLongPtrW，完整設定 ctypes argtypes/restype，
        配合 SetLastError(0) + GetLastError() 判斷 API 失敗，驗證 HWND 屬於本程序並以 SetWindowPos 更新樣式。
        """
        if os.name != "nt":
            return False
        try:
            hwnd = self._find_main_hwnd()
            if not hwnd:
                log_stage("PY_SET_MINI_OPACITY_NO_HWND", "hwnd_not_found", category="diag")
                return False
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            _configure_user32_signatures(user32)
            if not self._is_valid_owned_hwnd(hwnd, user32):
                log_stage("PY_SET_MINI_OPACITY_HWND_INVALID", f"hwnd={hwnd}", category="error")
                return False

            get_long = getattr(user32, "GetWindowLongPtrW", user32.GetWindowLongW)
            set_long = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
            GWL_EXSTYLE = -20
            WS_EX_LAYERED = 0x00080000
            LWA_ALPHA = 0x00000002
            SWP_NOSIZE = 0x0001
            SWP_NOMOVE = 0x0002
            SWP_NOZORDER = 0x0004
            SWP_NOACTIVATE = 0x0010
            SWP_FRAMECHANGED = 0x0020

            ctypes.set_last_error(0)
            style = int(get_long(hwnd, GWL_EXSTYLE))
            err_get = ctypes.get_last_error()
            if style == 0 and err_get != 0:
                log_stage("PY_SET_MINI_OPACITY_ERR", f"stage=GetWindowLongPtrW winerr={err_get} hwnd={hwnd}", category="error")
                return False

            if not (style & WS_EX_LAYERED):
                ctypes.set_last_error(0)
                prev_style = int(set_long(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED))
                err_set = ctypes.get_last_error()
                if prev_style == 0 and err_set != 0:
                    log_stage("PY_SET_MINI_OPACITY_ERR", f"stage=SetWindowLongPtrW winerr={err_set} hwnd={hwnd}", category="error")
                    return False
                ctypes.set_last_error(0)
                swp_ok = bool(
                    user32.SetWindowPos(
                        hwnd, None, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED,
                    )
                )
                if not swp_ok:
                    log_stage("PY_SET_MINI_OPACITY_SWP_WARN", f"winerr={ctypes.get_last_error()} hwnd={hwnd}", category="diag")

            alpha = max(80, min(255, int(float(opacity) * 255)))
            ctypes.set_last_error(0)
            ok = bool(user32.SetLayeredWindowAttributes(hwnd, 0, alpha, LWA_ALPHA))
            if not ok:
                log_stage("PY_SET_MINI_OPACITY_ERR", f"stage=SetLayeredWindowAttributes winerr={ctypes.get_last_error()} hwnd={hwnd}", category="error")
            return ok
        except Exception as exc:
            log_stage("PY_SET_MINI_OPACITY_FALLBACK", repr(exc), category="diag")
            return False


class JsApiFacade:
    """
    P0 / P1 修正：精簡獨立 Facade，無任何公開資料屬性（僅持有私有 _core），
    徹底避免 pywebview 掃描公開屬性時遞迴進入 window.native.AccessibilityObject 或從非 UI 執行緒觸碰 CoreWebView2 COM 物件。
    """

    def __init__(self, core):
        self._core = core

    def get_runtime_info(self):
        return self._core.get_runtime_info()

    def log_client_stage(self, stage, detail=""):
        return self._core.log_client_stage(stage, detail)

    def get_input_diag(self):
        return self._core.get_input_diag()

    def get_http_diag(self):
        return self._core.get_http_diag()

    def migrate_legacy_save(self, overwrite=False):
        return self._core.migrate_legacy_save(overwrite)

    def load_save(self):
        return self._core.load_save()

    def write_save(self, payload):
        return self._core.write_save(payload)

    def set_mini_mode(self, enabled, width=1440, height=900):
        return self._core.set_mini_mode(enabled, width, height)

    def set_mini_opacity(self, opacity=0.92):
        return self._core.set_mini_opacity(opacity)


def show_startup_error(message):
    try:
        if os.name == "nt":
            ctypes.windll.user32.MessageBoxW(None, str(message), "ZZZ 54-Score 啟動失敗", 0x10)
    except Exception:
        pass


def main():
    global PYTHON_MAIN_TID, WEBVIEW_MAIN_HWND, WEBVIEW_WINDOW_PID, WEBVIEW_UI_TID, WEBVIEW_UI_STATUS, _EXIT_REASON
    _diag_emit("STAGE_0_MAIN_ENTER", "OK", "entered main()", category="boot")
    if os.name == "nt":
        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.GetCurrentThreadId.argtypes = []
            kernel32.GetCurrentThreadId.restype = wintypes.DWORD
            PYTHON_MAIN_TID = int(kernel32.GetCurrentThreadId())
            _diag_emit("STAGE_0_MAIN_TID", "OK", f"python_main_tid={PYTHON_MAIN_TID}", category="boot")
        except Exception as tid_exc:
            PYTHON_MAIN_TID = None
            _diag_emit("STAGE_0_MAIN_TID", "FAIL", repr(tid_exc), category="error")

    try:
        _diagnose_python_dlls()
    except Exception as _dll_diag_exc:
        _diag_emit('DIAG_DLL_EXCEPTION', 'WARN', repr(_dll_diag_exc), category='diag')

    flag_candidate = get_exe_dir() / "portable.flag"
    _diag_emit(
        "STAGE_1A_PORTABLE_FLAG_CHECK",
        "OK",
        f"flag_path={flag_candidate} exists={flag_candidate.exists()} build_mode={BUILD_MODE}",
        category="boot",
    )

    mode, mode_source = resolve_app_mode()
    dirs = resolve_data_dirs(mode)
    _diag_emit(
        "STAGE_1B_DATA_DIRS_RESOLVED",
        "OK",
        f"mode={mode} source={mode_source} base_dir={dirs['base_dir']} log_path={dirs['log_path']}",
        category="boot",
    )

    try:
        verify_dir_writable(dirs["base_dir"])
        _diag_emit("STAGE_1C_BASE_DIR_WRITABLE", "OK", f"writable={dirs['base_dir']}", category="boot")
    except Exception as exc:
        _EXIT_REASON = f"base_dir_not_writable:{type(exc).__name__}"
        _diag_emit("STAGE_1C_BASE_DIR_WRITABLE", "FAIL", traceback.format_exc(), category="error")
        msg = (
            f"隨身版資料夾無法寫入：\n{dirs['base_dir']}\n\n"
            "為避免偷偷寫入 Windows 使用者資料夾，程式已停止啟動。\n"
            "請將隨身版移至桌面、D槽或其他有寫入權限的資料夾後再開啟。\n\n"
            f"錯誤類型：{type(exc).__name__}\n錯誤訊息：{str(exc)}"
            if mode == "portable"
            else f"無法建立系統資料夾：\n{dirs['base_dir']}\n\n錯誤類型：{type(exc).__name__}\n錯誤訊息：{str(exc)}"
        )
        show_startup_error(msg)
        raise SystemExit(1)

    init_log_path(dirs["base_dir"])
    _diag_emit("STAGE_2_STARTUP_LOG_INIT", "OK", f"startup_log_path={dirs['log_path']}", category="boot")
    log_stage(
        "STAGE_1_PROCESS_START",
        f"mode={mode} source={mode_source} python_main_tid={PYTHON_MAIN_TID} exe_dir={get_exe_dir()} boot_log={_BOOT_LOG_PATH}",
        category="boot",
    )
    log_stage(
        "STAGE_2_PATHS_RESOLVED",
        f"base={dirs['base_dir']} webview={dirs['webview_dir']} meipass={getattr(sys, '_MEIPASS', '')}",
        category="boot",
    )

    try:
        _diagnose_runtime_imports()

        sub_keys = ("runtime_dir", "webview_dir", "portraits_dir") if mode == "portable" else ("runtime_dir", "webview_dir")
        for sub_key in sub_keys:
            dirs[sub_key].mkdir(parents=True, exist_ok=True)
        verify_dir_writable(dirs["webview_dir"])
        log_stage("STAGE_3_WRITABILITY_VERIFIED", f"all subdirs + webview_dir writable ({dirs['webview_dir']})", category="boot")
        _diag_emit("STAGE_3_WRITABILITY_VERIFIED", "OK", f"webview_dir={dirs['webview_dir']}", category="boot")

        bundle_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)).resolve()
        html_path = bundle_dir / "app" / HTML_FILE
        if not html_path.exists():
            alt_path = bundle_dir / HTML_FILE
            if alt_path.exists():
                html_path = alt_path
            else:
                raise FileNotFoundError("Offline HTML payload not found: " + str(html_path))

        desktop_html_path = dirs["runtime_dir"] / "zzz-desktop-shell.html"
        shutil.copy2(str(html_path), str(desktop_html_path))
        log_stage("STAGE_4_RUNTIME_HTML_PREPARED", f"html={desktop_html_path}", category="boot")
        _diag_emit("STAGE_4_RUNTIME_HTML_PREPARED", "OK", f"html={desktop_html_path}", category="boot")

        api = ApiController(mode, mode_source, dirs)
        js_facade = JsApiFacade(api)
        _diag_emit("STAGE_5A_CREATE_WINDOW_ENTER", "INFO", f"title={APP_TITLE} js_api=JsApiFacade", category="boot")
        window = webview.create_window(
            APP_TITLE,
            str(desktop_html_path),
            width=1440,
            height=900,
            min_size=(900, 640),
            resizable=True,
            on_top=False,
            background_color="#0d0f14",
            js_api=js_facade,
        )
        api._window = window
        _diag_emit("STAGE_5B_CREATE_WINDOW_OK", "OK", f"window_type={type(window).__name__}", category="boot")

        diag_state = {"shown": False, "loaded": False, "exited": False}

        def _refresh_ui_thread_ids():
            global WEBVIEW_MAIN_HWND, WEBVIEW_WINDOW_PID, WEBVIEW_UI_TID, WEBVIEW_UI_STATUS
            hwnd, w_pid, ui_tid, w_status = resolve_webview_window_thread(api._find_main_hwnd)
            WEBVIEW_UI_STATUS = w_status
            if hwnd:
                WEBVIEW_MAIN_HWND = hwnd
            if w_pid is not None:
                WEBVIEW_WINDOW_PID = w_pid
            if ui_tid:
                WEBVIEW_UI_TID = ui_tid

        def _on_shown():
            diag_state["shown"] = True
            _refresh_ui_thread_ids()
            msg = f"hwnd={WEBVIEW_MAIN_HWND} pid={WEBVIEW_WINDOW_PID} tid={WEBVIEW_UI_TID} status={WEBVIEW_UI_STATUS} input_state={inspect_win32_input_state(caller_role='event_shown')}"
            log_stage("EVENT_WEBVIEW_SHOWN", msg, category="event")
            _diag_emit("EVENT_WEBVIEW_SHOWN", "OK", msg, category="event")

        def _on_loaded():
            diag_state["loaded"] = True
            _refresh_ui_thread_ids()
            msg = f"http_diag={inspect_pywebview_http_server(window)} input_state={inspect_win32_input_state(caller_role='event_loaded')}"
            log_stage("EVENT_DOM_LOADED", msg, category="event")
            _diag_emit("EVENT_DOM_LOADED", "OK", msg, category="event")

        def _on_closing():
            if not diag_state["loaded"]:
                return True
            flush_ok = flush_window_saves_before_close(window, timeout=12.0)
            if not flush_ok:
                log_stage("EVENT_CLOSE_FLUSH_BLOCKED", "pending native/linked save did not confirm success; close cancelled", category="error")
                _diag_emit("EVENT_CLOSE_FLUSH_BLOCKED", "FAIL", "close cancelled to protect player data", category="error")
                return False
            log_stage("EVENT_CLOSE_FLUSH_OK", "native/linked save queues drained", category="event")
            _diag_emit("EVENT_CLOSE_FLUSH_OK", "OK", "native/linked save queues drained", category="event")
            return True

        try:
            window.events.shown += _on_shown
            window.events.loaded += _on_loaded
            window.events.closing += _on_closing
        except Exception:
            pass

        def _webview_watchdog():
            for wait_s, tag in ((10.0, "WATCHDOG_10S"), (15.0, "WATCHDOG_25S")):
                time.sleep(wait_s)
                if diag_state["exited"] or (diag_state["shown"] and diag_state["loaded"]):
                    return
                _refresh_ui_thread_ids()
                try:
                    wv_entries = len(list(dirs["webview_dir"].iterdir())) if dirs["webview_dir"].exists() else -1
                except Exception:
                    wv_entries = -2
                msg = (
                    f"shown={diag_state['shown']} loaded={diag_state['loaded']} "
                    f"webview_entries={wv_entries} input_state={inspect_win32_input_state(caller_role='watchdog')}"
                )
                log_stage(tag, msg, category="watchdog")
                _diag_emit(tag, "INFO", msg, category="watchdog")

        threading.Thread(target=_webview_watchdog, daemon=True).start()

        log_stage("STAGE_5_WINDOW_CREATED", "calling webview.start(http_server=True)", category="boot")
        log_stage("STAGE_6_WEBVIEW_START_ENTER", f"storage_path={dirs['webview_dir']}", category="boot")
        _diag_emit("STAGE_6_WEBVIEW_START_ENTER", "INFO", f"storage_path={dirs['webview_dir']}", category="boot")
        try:
            webview.start(http_server=True, private_mode=False, storage_path=str(dirs["webview_dir"]))
            _EXIT_REASON = "webview_start_returned_normally"
            _diag_emit("STAGE_10_WEBVIEW_START_RETURNED", "OK", f"shown={diag_state['shown']} loaded={diag_state['loaded']}", category="boot")
        except OSError as port_exc:
            _EXIT_REASON = f"port_or_os_error:{repr(port_exc)}"
            log_stage(
                "STAGE_ERR_HTTP_OR_PORT_CONFLICT",
                f"errno={getattr(port_exc, 'errno', None)} winerror={getattr(port_exc, 'winerror', None)} detail={repr(port_exc)}",
                category="error",
            )
            _diag_emit("STAGE_ERR_HTTP_OR_PORT_CONFLICT", "FAIL", traceback.format_exc(), category="error")
            raise
        except Exception as wv_exc:
            _EXIT_REASON = f"webview_start_exception:{type(wv_exc).__name__}:{wv_exc}"
            log_stage("STAGE_ERR_WEBVIEW_START", traceback.format_exc(), category="error")
            _diag_emit("STAGE_ERR_WEBVIEW_START", "FAIL", traceback.format_exc(), category="error")
            raise
        finally:
            diag_state["exited"] = True
        log_stage("STAGE_11_CLEAN_EXIT", f"input_state={inspect_win32_input_state(caller_role='clean_exit')}", category="boot")
        _diag_emit("STAGE_11_CLEAN_EXIT", "OK", f"exit_reason={_EXIT_REASON}", category="boot")
    except Exception as exc:
        last_ok = _LAST_COMPLETED_STAGE
        err_type = type(exc).__name__
        err_msg = str(exc)
        tb = traceback.format_exc()
        _EXIT_REASON = f"exception:{err_type}:{err_msg}"
        log_stage(
            "STAGE_ERR_STARTUP_FAILED",
            f"last_completed_stage={last_ok} err_type={err_type} err_msg={err_msg}\n{tb}",
            category="error",
        )
        _diag_emit("STAGE_ERR_STARTUP_FAILED", "FAIL", f"last_completed_stage={last_ok}\n{tb}", category="error")
        webview_hint = ""
        if last_ok in ("STAGE_5_WINDOW_CREATED", "STAGE_6_WEBVIEW_START_ENTER") or "webview" in (err_msg + err_type).lower():
            webview_hint = "\n提示：若發生於 WebView2 啟動或本機 HTTP 埠階段，請確認 Microsoft Edge WebView2 Runtime 與本機防火牆/埠口權限。"
        details = (
            f"啟動失敗（最後成功階段：{last_ok}）\n"
            f"錯誤類型：{err_type}\n"
            f"錯誤訊息：{err_msg}{webview_hint}\n\n"
            f"診斷記錄：{dirs['log_path']}"
        )
        show_startup_error(details)
        raise
    finally:
        _diag_emit("DIAG_EXIT_SUMMARY", "INFO", f"exit_stage={_LAST_COMPLETED_STAGE} exit_reason={_EXIT_REASON}", category="diag")
        log_stage("DIAG_EXIT_INPUT_STATE", f"input_state={inspect_win32_input_state(caller_role='finally_exit')}", category="diag")


if __name__ == "__main__":
    try:
        main()
    except BaseException as _top_exc:
        _EXIT_REASON = f"top_level_exception:{type(_top_exc).__name__}:{_top_exc}"
        _diag_emit(
            "BOOT_FATAL_TOP_LEVEL",
            "FAIL",
            f"last_stage={_LAST_COMPLETED_STAGE} exit_reason={_EXIT_REASON}\n{traceback.format_exc()}",
            category="error",
        )
        raise
'''


def build_entry_source(html_filename, mode="portable", bundle_mode="onefile"):
    return (
        ENTRY_TEMPLATE
        .replace("__HTML_FILE__", repr(html_filename))
        .replace("__BUILD_MODE__", repr(mode))
        .replace("__BUNDLE_MODE__", repr(bundle_mode))
    )


def resolve_html_source(html_arg, version_label_arg):
    if html_arg is None:
        if not os.path.exists(REQUIRED_DEFAULT_HTML):
            raise SystemExit(
                f"[ERROR] 缺少預設 HTML：{REQUIRED_DEFAULT_HTML}。\n"
                "為防止自動退回舊版 HTML，已停止建置。"
                "若要為舊版建立測試包，請明確指定 --html <檔案> --version-label <版本名稱>。"
            )
        return REQUIRED_DEFAULT_HTML, "v71"
    if not os.path.exists(html_arg):
        raise SystemExit(f"[ERROR] 指定的 HTML 檔案不存在：{html_arg}")
    if os.path.basename(html_arg) != REQUIRED_DEFAULT_HTML and not version_label_arg:
        raise SystemExit(
            "[ERROR] 指定非預設 HTML 建置測試包時，必須同時提供 --version-label <版本名稱>。"
        )
    return html_arg, (version_label_arg or "v71")


def _pkg_version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not-installed"


def is_64bit_python():
    return bool(sys.maxsize > 2**32 and platform.architecture()[0] == "64bit")


def is_cpython():
    return platform.python_implementation() == "CPython"


def collect_installed_packages():
    pkgs = {}
    for dist in importlib.metadata.distributions():
        name = dist.metadata.get("Name") or dist.name
        if name:
            pkgs[name] = dist.version
    return dict(sorted(pkgs.items(), key=lambda kv: kv[0].lower()))


def run_pip_check():
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pip", "check"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        out_txt = (proc.stdout or "").strip()
        err_txt = (proc.stderr or "").strip()
        combined = "\n".join([x for x in (out_txt, err_txt) if x])
        return proc.returncode == 0, combined
    except Exception as exc:
        return False, repr(exc)


def probe_pywebview_and_toolchain():
    """第一階段：測試 pywebview / pythonnet / PyInstaller 匯入與基本 API 初始化能力。"""
    probe = {
        "pywebview_import_ok": False,
        "pywebview_api_ready": False,
        "pywebview_missing_attrs": [],
        "pywebview_error": "",
        "pythonnet_import_ok": False,
        "pythonnet_clr_loaded": False,
        "pythonnet_error": "",
        "pyinstaller_import_ok": False,
        "pyinstaller_error": "",
    }
    try:
        import webview  # type: ignore
        probe["pywebview_import_ok"] = True
        required_attrs = ("create_window", "start", "http", "screens")
        missing = [a for a in required_attrs if not hasattr(webview, a)]
        probe["pywebview_missing_attrs"] = missing
        probe["pywebview_api_ready"] = len(missing) == 0
    except Exception as exc:
        probe["pywebview_error"] = repr(exc)

    try:
        import pythonnet  # type: ignore
        probe["pythonnet_import_ok"] = True
        try:
            import clr  # type: ignore
            probe["pythonnet_clr_loaded"] = hasattr(clr, "AddReference")
        except Exception as clr_exc:
            probe["pythonnet_error"] = repr(clr_exc)
    except Exception as exc:
        probe["pythonnet_error"] = repr(exc)

    try:
        import PyInstaller  # type: ignore
        probe["pyinstaller_import_ok"] = hasattr(PyInstaller, "__version__")
    except Exception as exc:
        probe["pyinstaller_error"] = repr(exc)

    return probe


def inspect_python315_host_dlls():
    """檢查宿主 Python 3.15 目錄中的關鍵 DLL（特別注意 PyInstaller 6.22.3 的 python3t.dll 收集問題）。"""
    dll_names = ("python315.dll", "python3t.dll", "python315t.dll", "python3.dll")
    search_dirs = []
    for cand in (sys.base_prefix, sys.exec_prefix, str(Path(sys.executable).resolve().parent)):
        p = Path(cand)
        if p.exists() and p not in search_dirs:
            search_dirs.append(p)
        dll_sub = p / "DLLs"
        if dll_sub.exists() and dll_sub not in search_dirs:
            search_dirs.append(dll_sub)

    found = {}
    for dname in dll_names:
        found[dname] = None
        for sdir in search_dirs:
            cand_file = sdir / dname
            if cand_file.exists():
                found[dname] = {
                    "path": str(cand_file),
                    "size": cand_file.stat().st_size,
                    "sha256": hashlib.sha256(cand_file.read_bytes()).hexdigest(),
                }
                break
    return found


def audit_onedir_py315_dlls(out_dir):
    """第二階段：實際檢查 --onedir 輸出資料夾是否完整收集 Python 3.15 Windows DLL。"""
    out_path = Path(out_dir)
    targets = ("python315.dll", "python3t.dll", "python315t.dll", "python3.dll", "WebView2Loader.dll", "Python.Runtime.dll")
    collected = {name: [] for name in targets}
    if out_path.exists():
        for fpath in out_path.rglob("*.dll"):
            lname = fpath.name.lower()
            for t in targets:
                if lname == t.lower():
                    collected[t].append(str(fpath.relative_to(out_path)))
    return collected


def validate_build_environment():
    py_ver = platform.python_version()
    if not is_64bit_python() or not is_cpython():
        raise SystemExit(
            f"[ERROR] 目前 Python 為 {platform.python_implementation()} {platform.architecture()[0]} ({sys.executable})。\n"
            "Python 3.15.3 Preview 分支要求 64 位元 CPython 3.15，已停止建置。"
        )
    if sys.version_info[:2] not in VERIFIED_PYTHON_VERSIONS:
        raise SystemExit(
            f"[ERROR] 目前 Python 版本為 {py_ver} ({sys.executable})。\n"
            "本分支僅供 Python 3.15.x Preview 建置，不修改您系統既有的 Python 或 PATH。"
        )
    mismatches = []
    wv_ver = _pkg_version("pywebview")
    pn_ver = _pkg_version("pythonnet")
    pi_ver = _pkg_version("pyinstaller")
    if wv_ver != PINNED_PYWEBVIEW_VERSION:
        mismatches.append(f"pywebview 需要 {PINNED_PYWEBVIEW_VERSION}，實際為 {wv_ver}")
    if pn_ver != PINNED_PYTHONNET_VERSION:
        mismatches.append(f"pythonnet 需要 {PINNED_PYTHONNET_VERSION}，實際為 {pn_ver}")
    if pi_ver != PINNED_PYINSTALLER_VERSION:
        mismatches.append(f"pyinstaller 需要 {PINNED_PYINSTALLER_VERSION}，實際為 {pi_ver}")
    if mismatches:
        raise SystemExit(
            "[ERROR] Preview 候選套件版本與固定規格不符，已停止建置：\n  - "
            + "\n  - ".join(mismatches)
        )
    pip_ok, pip_out = run_pip_check()
    if not pip_ok:
        raise SystemExit(f"[ERROR] pip check 未通過，已停止建置：\n{pip_out}")
    return wv_ver, pn_ver, pi_ver


def build_environment_manifest(html_file=None, mode=None, dist_mode=None, version_label=None):
    pip_ok, pip_out = run_pip_check()
    api_probe = probe_pywebview_and_toolchain()
    host_dlls = inspect_python315_host_dlls()
    installed_pkgs = collect_installed_packages()
    manifest = {
        "branch": BRANCH_TAG,
        "build_id": BUILD_ID,
        "support_status": "preview-not-formally-verified",
        "onefile_status": "preview-unverified-on-windows",
        "preview_warning": PREVIEW_WARNING_TEXT,
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "os_name": os.name,
        "platform": platform.platform(),
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "target_python_version": TARGET_PYTHON_VERSION,
        "is_target_315_3": platform.python_version() == TARGET_PYTHON_VERSION,
        "python_arch": platform.architecture()[0],
        "is_64bit": is_64bit_python(),
        "python_executable": sys.executable,
        "pinned_toolchain": {
            "pywebview": PINNED_PYWEBVIEW_VERSION,
            "pythonnet": PINNED_PYTHONNET_VERSION,
            "pyinstaller": PINNED_PYINSTALLER_VERSION,
        },
        "installed_toolchain": {
            "pywebview": _pkg_version("pywebview"),
            "pythonnet": _pkg_version("pythonnet"),
            "pyinstaller": _pkg_version("pyinstaller"),
        },
        "pip_check_ok": pip_ok,
        "pip_check_output": pip_out,
        "pywebview_api_probe": api_probe,
        "host_python315_dlls": host_dlls,
        "installed_packages": installed_pkgs,
        "default_html_present": os.path.exists(REQUIRED_DEFAULT_HTML),
        "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    if html_file and os.path.exists(html_file):
        manifest["html_file"] = os.path.basename(html_file)
        manifest["html_sha256"] = hashlib.sha256(Path(html_file).read_bytes()).hexdigest()
    if mode:
        manifest["mode"] = mode
    if dist_mode:
        manifest["dist_mode"] = dist_mode
    if version_label:
        manifest["version_label"] = version_label
    return manifest


def run_preflight():
    manifest = build_environment_manifest()
    manifest_path = Path("build_manifest_py315_diag_r3.json")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("=== ZZZ 54 Score v71 Python 3.15.3 Preview Console Diag Preflight ===")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"[Manifest] 已輸出至 {manifest_path}")
    inst = manifest["installed_toolchain"]
    probe = manifest["pywebview_api_probe"]
    ok = (
        manifest["os_name"] == "nt"
        and manifest["is_64bit"]
        and manifest["python_implementation"] == "CPython"
        and sys.version_info[:2] in VERIFIED_PYTHON_VERSIONS
        and inst["pywebview"] == PINNED_PYWEBVIEW_VERSION
        and inst["pythonnet"] == PINNED_PYTHONNET_VERSION
        and inst["pyinstaller"] == PINNED_PYINSTALLER_VERSION
        and manifest["pip_check_ok"]
        and probe["pywebview_api_ready"]
        and probe["pythonnet_import_ok"]
        and probe["pyinstaller_import_ok"]
        and manifest["default_html_present"]
    )
    raise SystemExit(0 if ok else 1)


def main():
    parser = argparse.ArgumentParser(description="Build ZZZ 54 Score v71 Python 3.15.3 Preview Desktop App")
    parser.add_argument("--html", default=None, help="Explicit HTML path (default requires Py3.15 Preview HTML)")
    parser.add_argument("--version-label", default=None, help="Required when building a non-default HTML")
    parser.add_argument("--mode", choices=["portable", "system", "auto"], default="portable", help="Data storage mode")
    parser.add_argument("--dist-mode", choices=["onefile", "onedir"], default="onedir", help="PyInstaller distribution mode (default: onedir)")
    parser.add_argument("--icon", default="ZZZ-54Score.ico", help="Optional .ico path")
    parser.add_argument("--generate-entry-only", action="store_true", help="Write _desktop_entry_v71_py315_preview.py without invoking PyInstaller")
    parser.add_argument("--preflight", action="store_true", help="Run Phase 1 preflight, pip check, API probe & write manifest only")
    args = parser.parse_args()

    if args.preflight:
        run_preflight()

    html_file, version_label = resolve_html_source(args.html, args.version_label)
    html_name = os.path.basename(html_file)
    entry_code = build_entry_source(html_name, mode=args.mode, bundle_mode=args.dist_mode)
    entry_path = Path("_desktop_entry_v71_py315_diag_r3.py")
    entry_path.write_text(entry_code, encoding="utf-8")

    env_manifest = build_environment_manifest(
        html_file=html_file,
        mode=args.mode,
        dist_mode=args.dist_mode,
        version_label=f"{version_label}-py315-preview",
    )
    manifest_root_path = Path("build_manifest_py315_diag_r3.json")
    manifest_root_path.write_text(json.dumps(env_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {entry_path} (mode={args.mode}, dist_mode={args.dist_mode}, html={html_name})")
    print("Build Environment:", json.dumps({
        "branch": env_manifest["branch"],
        "python_version": env_manifest["python_version"],
        "python_arch": env_manifest["python_arch"],
        "python_executable": env_manifest["python_executable"],
        "installed_toolchain": env_manifest["installed_toolchain"],
        "pip_check_ok": env_manifest["pip_check_ok"],
    }, ensure_ascii=False))

    if args.generate_entry_only:
        return

    if os.name != "nt":
        raise SystemExit(
            "[ERROR] 此工具必須在 Windows (os.name == 'nt') 環境下建置 Windows EXE。"
            "若僅需產生入口腳本供測試，請加上 --generate-entry-only。"
        )

    validate_build_environment()

    mode_title = "Portable" if args.mode == "portable" else ("System" if args.mode == "system" else "Auto")
    dist_title = "Onedir" if args.dist_mode == "onedir" else "Onefile"
    dist_root = Path("dist") / f"{mode_title}-{dist_title}"
    work_root = Path("build") / f"{mode_title}-{dist_title}"
    dist_root.mkdir(parents=True, exist_ok=True)
    work_root.mkdir(parents=True, exist_ok=True)

    app_name = f"ZZZ-54Score-{version_label}-py315-diag-r3-{args.mode}-{args.dist_mode}"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean", "--noconfirm",
        "--distpath", str(dist_root),
        "--workpath", str(work_root),
        f"--{args.dist_mode}", "--console",
        "--collect-all", "webview",
        "--collect-all", "pythonnet",
        "--hidden-import", "webview.platforms.edgechromium",
        "--name", app_name,
        "--add-data", f"{html_file};app",
    ]
    host_dlls = env_manifest.get("host_python315_dlls", {})
    for dll_key in ("python3t.dll", "python315t.dll"):
        dll_info = host_dlls.get(dll_key)
        if dll_info and dll_info.get("path"):
            print(f"[Py3.15 DLL Guard] 偵測到宿主 {dll_key}，主動加入 --add-binary：{dll_info['path']}")
            cmd.extend(["--add-binary", f"{dll_info['path']};."])

    if args.icon and os.path.exists(args.icon):
        cmd.extend(["--icon", args.icon])
    cmd.append(str(entry_path))
    subprocess.check_call(cmd)

    out_dir = (dist_root / app_name) if args.dist_mode == "onedir" else dist_root
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.dist_mode == "onedir":
        dll_audit = audit_onedir_py315_dlls(out_dir)
        env_manifest["onedir_dll_audit"] = dll_audit
        print("[Py3.15 DLL Audit]", json.dumps(dll_audit, ensure_ascii=False))

    if args.mode == "portable":
        (out_dir / "portable.flag").write_text("portable=1\n", encoding="utf-8")

    # P0-1: 建置完成後驗證 EXE 輸出位置與實際模式標記隔離，不允許殘留或跨模式污染
    expected_exe = out_dir / f"{app_name}.exe"
    flag_present = (out_dir / "portable.flag").exists()
    entry_has_expected_mode = f"BUILD_MODE = {repr(args.mode)}" in entry_code
    mode_verified = bool(
        expected_exe.exists()
        and entry_has_expected_mode
        and ((args.mode == "portable" and flag_present) or (args.mode == "system" and not flag_present))
    )
    env_manifest["post_build_mode_verification"] = {
        "out_dir": str(out_dir),
        "expected_exe": str(expected_exe),
        "exe_exists": expected_exe.exists(),
        "portable_flag_present": flag_present,
        "entry_mode_match": entry_has_expected_mode,
        "verified": mode_verified,
    }
    if not mode_verified:
        raise SystemExit(
            f"[ERROR] 建置後模式驗證失敗：{json.dumps(env_manifest['post_build_mode_verification'], ensure_ascii=False)}"
        )

    (out_dir / f"{app_name}-build-env.json").write_text(
        json.dumps(env_manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    manifest_root_path.write_text(json.dumps(env_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Build finished (Preview R3): {out_dir}")


if __name__ == "__main__":
    main()