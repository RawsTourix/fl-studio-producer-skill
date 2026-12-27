"""Read-only workstation candidate inventory. No DAW changes, network or subprocesses."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import platform
import shutil
import sys
from typing import Iterable

TOOLS = ("codex", "git", "uv", "python", "py", "node", "ffmpeg", "fl-mcp", "loopMIDI")
PLUGIN_NAMES = ("serum", "fabfilter", "valhalla")
INSTALL_NAMES = ("fl studio", "flstudio", "loopmidi", "serum", "fabfilter", "valhalla")


def unique_paths(paths: Iterable[Path]) -> list[Path]:
    result = {}
    for path in paths:
        result.setdefault(os.path.normcase(str(path)), path)
    return list(result.values())


def safe_entries(root: Path) -> list[Path]:
    """Only read this directory, avoiding symlink/junction traversal."""
    try:
        if root.is_symlink() or getattr(root, "is_junction", lambda: False)():
            return []
        return sorted(root.iterdir(), key=lambda p: p.name.casefold())
    except OSError:
        return []


def safe_dir(path: Path) -> bool:
    try:
        # On Python <3.12, Windows reparse-point directories may be junctions.
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            return False
        if os.name == "nt" and getattr(path.lstat(), "st_file_attributes", 0) & 0x400:
            return False
        return path.is_dir()
    except OSError:
        return False


def plugin_candidates(roots: Iterable[Path]) -> list[dict]:
    """Search only named roots and one vendor-folder level; no recursive tree scan."""
    matches = []
    for root in unique_paths(roots):
        if not safe_dir(root):
            continue
        for entry in safe_entries(root):
            if entry.name.casefold().endswith((".dll", ".vst3")):
                candidates = [entry]
            elif safe_dir(entry):
                candidates = safe_entries(entry)
            else:
                continue
            for candidate in candidates:
                name = candidate.name.casefold()
                suffix = candidate.suffix.casefold()
                if suffix not in (".dll", ".vst3"):
                    continue
                if not any(token in name or token in entry.name.casefold() for token in PLUGIN_NAMES):
                    continue
                if candidate.is_symlink():
                    continue
                matches.append({
                    "path": str(candidate),
                    "format_candidate": "VST3" if suffix == ".vst3" else "VST2 DLL candidate"
                })
    by_path = {os.path.normcase(row["path"]): row for row in matches}
    return [by_path[key] for key in sorted(by_path)]


def fl_candidates(program_roots: Iterable[Path]) -> list[str]:
    result = []
    for root in unique_paths(program_roots):
        vendor = root / "Image-Line"
        if not safe_dir(vendor):
            continue
        for folder in safe_entries(vendor):
            if not folder.name.casefold().startswith("fl studio") or not safe_dir(folder):
                continue
            for name in ("FL64.exe", "FL.exe", "FL64 (scaled).exe"):
                exe = folder / name
                if exe.is_file() and not exe.is_symlink():
                    result.append(str(exe))
    return sorted(set(result))


def relevant_registry_installs() -> list[dict]:
    if os.name != "nt":
        return []
    import winreg
    result = []
    uninstall = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            try:
                with winreg.OpenKey(hive, uninstall, 0, winreg.KEY_READ | view) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        try:
                            with winreg.OpenKey(key, winreg.EnumKey(key, i), 0, winreg.KEY_READ) as sub:
                                display = winreg.QueryValueEx(sub, "DisplayName")[0]
                                if not isinstance(display, str) or not any(x in display.casefold() for x in INSTALL_NAMES):
                                    continue
                                row = {"name": display}
                                for field, property_name in (("version", "DisplayVersion"), ("install_location", "InstallLocation")):
                                    try:
                                        value = winreg.QueryValueEx(sub, property_name)[0]
                                        if isinstance(value, str) and value:
                                            row[field] = value
                                    except OSError:
                                        pass
                                result.append(row)
                        except OSError:
                            pass
            except OSError:
                pass
    return list({json.dumps(row, sort_keys=True): row for row in result}.values())


def windows_documents() -> Path:
    if os.name == "nt":
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(32768)
            # CSIDL_PERSONAL, current path; does not create the folder.
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                return Path(buf.value)
        except (AttributeError, OSError):
            pass
    return Path.home() / "Documents"


def windows_ram() -> dict:
    if os.name != "nt":
        return {"total_bytes": None, "available_bytes": None}
    try:
        import ctypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (key, ctypes.c_ulonglong)
                for key in ("total_phys", "avail_phys", "total_page", "avail_page",
                            "total_virtual", "avail_virtual", "avail_extended_virtual")
            ]

        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return {"total_bytes": status.total_phys, "available_bytes": status.avail_phys}
    except (AttributeError, OSError):
        pass
    return {"total_bytes": None, "available_bytes": None}


def collect(work_dir: Path) -> dict:
    docs = windows_documents()
    home = Path.home()
    program_roots = unique_paths(Path(v) for k in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)")
                                 if (v := os.environ.get(k)))
    vst_roots = []
    for root in program_roots:
        vst_roots.extend(root / folder for folder in ("Common Files/VST3", "Common Files/VST2",
                                                       "VstPlugins", "Steinberg/VstPlugins"))
    if os.environ.get("LOCALAPPDATA"):
        vst_roots.append(Path(os.environ["LOCALAPPDATA"]) / "Programs/Common/VST3")
    disk = shutil.disk_usage(work_dir)
    fl_data = docs / "Image-Line/FL Studio"
    codex_home = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    return {
        "kind": "private_read_only_candidate_inventory",
        "collected_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "platform": {"os": platform.system(), "release": platform.release(), "architecture": platform.machine(),
                     "logical_cpus": os.cpu_count(), "python": platform.python_version(),
                     "windows_ram": windows_ram(), "working_disk": {"total_bytes": disk.total, "free_bytes": disk.free}},
        "tools": {name: shutil.which(name) for name in TOOLS},
        "codex_config_exists": (codex_home / "config.toml").is_file(),
        "fl": {"exe_candidates": fl_candidates(program_roots),
               "default_user_data_candidate": str(fl_data),
               "default_user_data_exists": fl_data.is_dir()},
        "registry_install_candidates": relevant_registry_installs(),
        "plugin_search_roots": [str(p) for p in unique_paths(vst_roots) if safe_dir(p)],
        "plugin_candidates": plugin_candidates(vst_roots),
        "limitations": [
            "No external commands run; tool paths are not versions or confirmed working executables.",
            "No FL instance, MIDI ports, licensing, plugin parameters or active project were queried.",
            "Common bounded paths and uninstall entries only; custom plugin/user-data roots may be absent.",
            "Plugin filename and extension are candidates, not confirmed format, version or availability.",
            "Private: contains local paths; do not commit or upload this file."
        ]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write a new private JSON file; parent must exist; refuses overwrite.")
    args = parser.parse_args()
    # Inventory the destination volume if an output is specified. Do not create folders.
    expected_root = args.out.parent if args.out else Path.cwd()
    if not expected_root.is_dir():
        parser.error("Output parent must already exist.")
    result = collect(expected_root)
    blob = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        try:
            with args.out.open("x", encoding="utf-8") as stream:
                stream.write(blob)
        except FileExistsError:
            parser.error("Output already exists; choose a new path.")
        print("Private inventory written to requested path.")
    else:
        # This output contains local paths; only run locally.
        print(blob, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
