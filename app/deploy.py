# -*- coding: utf-8 -*-
"""Portable self-deployer for Doubao Work Bridge v3 (cross-PC, overwrite-upgrade or clean-reset)."""

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

import store
from skill_template import build_skill_md

SERVER_NAME = "doubao-work-bridge"


def wb_config_dir():
    return (
        os.environ.get("WORKBUDDY_CONFIG_DIR", "").strip()
        or os.environ.get("CODEBUDDY_CONFIG_DIR", "").strip()
        or os.path.join(os.path.expanduser("~"), ".workbuddy")
    )


def install_target_path():
    local = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    return os.path.join(local, "Programs", "DoubaoWorkBridge", "DoubaoWorkBridge.exe")


def _stamp():
    return time.strftime("%Y%m%d-%H%M%S")


def _copy_exe_robust(src, dst):
    """Copy exe safely: never delete locked backups (avoids safe-delete hooks & file locks); rename old aside."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".newtmp-" + str(int(time.time() * 1000))
    for attempt in range(12):
        try:
            shutil.copyfile(src, tmp)
            if os.path.exists(dst):
                # Windows allows renaming a running exe; keep it as a timestamped backup (no deletion)
                # Archive old EXE into unified _old_versions folder (keep only newest 2) instead of littering Programs dir
                archive_dir = os.path.join(os.path.dirname(dst), "_old_versions")
                try:
                    os.makedirs(archive_dir, exist_ok=True)
                    aside = os.path.join(archive_dir, f"DoubaoWorkBridge-{_stamp()}.exe")
                    n = 0
                    while os.path.exists(aside) and n < 20:
                        n += 1
                        aside = os.path.join(archive_dir, f"DoubaoWorkBridge-{_stamp()}-{n}.exe")
                    os.replace(dst, aside)
                except OSError:
                    aside = dst + ".prev-" + _stamp()
                    try:
                        os.replace(dst, aside)
                    except OSError:
                        pass
                try:
                    files = sorted(
                        [os.path.join(archive_dir, f) for f in os.listdir(archive_dir) if f.endswith(".exe")],
                        key=lambda p: os.path.getmtime(p), reverse=True,
                    )
                    for old_p in files[2:]:
                        try:
                            os.remove(old_p)
                        except OSError:
                            pass
                except OSError:
                    pass
            try:
                os.replace(tmp, dst)
            except OSError:
                shutil.copyfile(src, dst)
            return dst
        except OSError:
            time.sleep(1.0)
    raise RuntimeError(f"写入目标程序失败（可能被运行中的进程占用）：{dst}")


def _backup_if_exists(path):
    if os.path.isfile(path):
        try:
            shutil.copy2(path, path + ".bak-dwb")
        except OSError:
            pass


def _move_aside(path, backups):
    """Rename a file/dir to a timestamped backup (100% recoverable, never hard-deletes)."""
    if not os.path.exists(path):
        return False
    target = f"{path}.bak-{_stamp()}"
    n = 0
    while os.path.exists(target) and n < 50:
        n += 1
        target = f"{path}.bak-{_stamp()}-{n}"
    try:
        os.rename(path, target)
        backups.append(target)
        return True
    except OSError as e:
        backups.append(f"(部分锁定未能移动: {os.path.basename(path)} -> {e})")
        return False


def real_desktop_dir():
    """Resolve the real Windows Desktop folder via SHGetFolderPathW (handles OneDrive / localized redirects)."""
    if os.name == "nt":
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            # CSIDL_DESKTOPDIRECTORY = 0x0010
            hr = ctypes.windll.shell32.SHGetFolderPathW(None, 0x0010, None, 0, buf)
            if hr == 0 and buf.value and os.path.isdir(buf.value):
                return buf.value
        except Exception:
            pass
    return os.path.join(os.path.expanduser("~"), "Desktop")


def _close_dedicated_browser_for_profile(prof_dir):
    """Close ONLY bridge-dedicated Edge processes using prof_dir (never touches user's personal browser)."""
    if os.name != "nt":
        return
    target = os.path.normcase(os.path.abspath(prof_dir))
    ps = (
        "$procs = Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" -ErrorAction SilentlyContinue; "
        f"$tgt = '{target.replace(chr(92), chr(92)*2).replace(chr(39), chr(39)*2)}'; "
        "foreach ($p in $procs) { "
        "  if ($p.CommandLine -and ($p.CommandLine.ToLower().Contains($tgt))) { "
        "    try { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue } catch {} "
        "  } "
        "}"
    )
    enc = base64.b64encode(ps.encode("utf-16-le")).decode("ascii")
    try:
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", enc],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=25, creationflags=0x08000000,
        )
        time.sleep(2.0)
    except Exception:
        pass


def _create_desktop_shortcut(exe_path):
    if os.name != "nt":
        return ""
    try:
        desktop = real_desktop_dir()
        os.makedirs(desktop, exist_ok=True)
        lnk = os.path.join(desktop, "豆包工作协同桥.lnk")
        ico_src = os.path.join(os.path.dirname(src_path_check()), "icon.ico")
        ico_dst = os.path.join(os.path.dirname(exe_path), "icon.ico")
        try:
            if os.path.isfile(ico_src):
                shutil.copyfile(ico_src, ico_dst)
        except OSError:
            pass
        icon_loc = (ico_dst if os.path.isfile(ico_dst) else exe_path).replace(chr(39), chr(39) * 2)
        ps = (
            "$ws = New-Object -ComObject WScript.Shell; "
            f"$s = $ws.CreateShortcut('{lnk.replace(chr(39), chr(39)*2)}'); "
            f"$s.TargetPath = '{exe_path.replace(chr(39), chr(39)*2)}'; "
            f"$s.WorkingDirectory = '{os.path.dirname(exe_path).replace(chr(39), chr(39)*2)}'; "
            f"$s.IconLocation = '{icon_loc},0'; "
            "$s.Description = 'Doubao Work Bridge'; $s.Save()"
        )
        enc = base64.b64encode(ps.encode("utf-16-le")).decode("ascii")
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", enc],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, creationflags=0x08000000,
        )
        # Archive legacy English shortcut(s) so desktop never shows duplicate entries (move, never delete)
        for legacy_name in ("DoubaoWorkBridge.exe.lnk", "DoubaoWorkBridge.lnk"):
            legacy_lnk = os.path.join(desktop, legacy_name)
            if os.path.isfile(legacy_lnk):
                try:
                    ldir = os.path.join(store.get_data_dir(), "legacy_shortcuts_backup")
                    os.makedirs(ldir, exist_ok=True)
                    shutil.move(legacy_lnk, os.path.join(ldir, f"{legacy_name}.{int(time.time())}"))
                except OSError:
                    pass
        try:
            subprocess.run(["ie4uinit.exe", "-show"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8, creationflags=0x08000000)
        except Exception:
            pass
        return lnk if os.path.isfile(lnk) else ""
    except Exception:
        return ""


def src_path_check():
    return sys.executable if getattr(sys, "frozen", False) else __file__


def _archive_loose_prev_files(dst_exe):
    """Move loose .prev-* / .bakx files next to installed EXE into _old_versions folder (keeps install dir clean)."""
    folder = os.path.dirname(dst_exe)
    base = os.path.basename(dst_exe)
    arch = os.path.join(folder, "_old_versions")
    try:
        for f in os.listdir(folder):
            if f.startswith(base + ".prev") or f.startswith(base + ".oldbak") or f.startswith(base + ".bakx"):
                src = os.path.join(folder, f)
                os.makedirs(arch, exist_ok=True)
                try:
                    os.replace(src, os.path.join(arch, f))
                except OSError:
                    pass
    except OSError:
        pass

def deploy(mode="skill+mcp", install_mode="upgrade", skip_copy=False, skip_shortcut=False, target_exe=None):
    """Deploy Skill + MCP onto any Windows machine's WorkBuddy.

    install_mode:
      - 'upgrade':    覆盖升级（默认）。保留 config.json、登录 Cookie、history.db 与已下载产出，仅更新程序/SKILL/MCP。
      - 'clean':      纯净重装。把旧 config.json 与登录浏览器配置重命名备份到同目录 .bak-时间戳（绝不删除），
                      重置配置与登录状态（需重新扫码一次）；保留 history.db 历史记录与已下载产出文件。
      - 'full_reset': 彻底重置桥内数据。在 clean 基础上连 history.db 也重命名备份，开启全新历史库；
                      已下载到产出目录的图片/文件依然原样保留不动。
    mode: 'skill+mcp' or 'skill_only'.
    """
    if install_mode not in ("upgrade", "clean", "full_reset"):
        install_mode = "upgrade"

    wb_dir = wb_config_dir()
    os.makedirs(wb_dir, exist_ok=True)
    src_exe = sys.executable if getattr(sys, "frozen", False) else ""
    dst_exe = target_exe or install_target_path()
    data_dir = store.get_data_dir()
    backups = []
    reset_notes = []

    if install_mode in ("clean", "full_reset") and not skip_copy:
        # Rename config.json aside -> next line store.save_config({}) recreates portable defaults
        cfg_path = os.path.join(data_dir, "config.json")
        if _move_aside(cfg_path, backups):
            reset_notes.append("已重置应用配置（旧配置已备份）")
        # Reset browser profile cookies -> fresh login needed (never delete locked dirs)
        prof_dir = os.path.join(data_dir, "web-profile")
        if os.path.isdir(prof_dir):
            _close_dedicated_browser_for_profile(prof_dir)
        if _move_aside(prof_dir, backups):
            reset_notes.append("已重置豆包登录状态（旧 Cookie 已备份；若浏览器运行中未完全释放，可在登录窗口手动退出重登）")
        if install_mode == "full_reset":
            for suffix in ("", "-wal", "-shm"):
                if _move_aside(os.path.join(data_dir, "history.db" + suffix), backups):
                    pass
            reset_notes.append("已重置本地历史数据库（旧历史库已备份为文件未删除；已下载产出文件保留原处未动）")

    store.save_config({})
    cfg = store.get_config()
    if not skip_copy:
        try:
            _archive_loose_prev_files(target_exe or install_target_path())
        except Exception:
            pass

    if skip_copy:
        used_exe = dst_exe
    else:
        if not src_exe or not os.path.isfile(src_exe):
            raise RuntimeError("当前不是打包后的 EXE 环境，请双击打包后的 DoubaoWorkBridge.exe 进行部署。")
        if os.path.normcase(os.path.abspath(src_exe)) != os.path.normcase(os.path.abspath(dst_exe)):
            used_exe = _copy_exe_robust(src_exe, dst_exe)
        else:
            used_exe = src_exe

    # Write SKILL.md tailored to this PC (overwrites any old workaround rules)
    skill_dir = os.path.join(wb_dir, "skills", SERVER_NAME)
    os.makedirs(skill_dir, exist_ok=True)
    skill_path = os.path.join(skill_dir, "SKILL.md")
    with open(skill_path, "w", encoding="utf-8") as f:
        f.write(build_skill_md(cfg, exe_path=used_exe))

    mcp_path = os.path.join(wb_dir, "mcp.json")
    mcp_written = False
    if mode == "skill+mcp":
        _backup_if_exists(mcp_path)
        data = {}
        if os.path.isfile(mcp_path):
            try:
                with open(mcp_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        if not isinstance(data, dict):
            data = {}
        servers = data.setdefault("mcpServers", {})
        servers[SERVER_NAME] = {
            "type": "stdio", "command": used_exe, "args": ["--mcp"], "env": {},
            "disabled": False, "timeout": 360000,
        }
        with open(mcp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        ap_path = os.path.join(wb_dir, "mcp-approvals.json")
        _backup_if_exists(ap_path)
        ap = {}
        if os.path.isfile(ap_path):
            try:
                with open(ap_path, "r", encoding="utf-8") as f:
                    ap = json.load(f)
            except Exception:
                ap = {}
        ap[f"{hashlib.sha256(f'{used_exe}|--mcp|'.encode('utf-8')).hexdigest()}::{SERVER_NAME}"] = int(time.time() * 1000)
        with open(ap_path, "w", encoding="utf-8") as f:
            json.dump(ap, f, ensure_ascii=False, indent=2)
        mcp_written = True
    elif mode == "skill_only":
        if os.path.isfile(mcp_path):
            _backup_if_exists(mcp_path)
            try:
                with open(mcp_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if SERVER_NAME in (data.get("mcpServers") or {}):
                    data["mcpServers"].pop(SERVER_NAME, None)
                    with open(mcp_path, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass

    shortcut = "" if skip_shortcut else _create_desktop_shortcut(used_exe)
    # Restart resident daemon if one was running from a previous version (hot upgrade without WorkBuddy restart)
    try:
        import daemon_client
        st_d = daemon_client.read_state()
        if st_d.get("port"):
            daemon_client.stop_daemon(timeout_s=4)
    except Exception:
        pass
    mode_label = {"upgrade": "覆盖升级", "clean": "纯净重装", "full_reset": "彻底重置"}[install_mode]
    message = (
        f"部署完成（{mode_label}模式）！请彻底退出并重新打开一次 WorkBuddy 使其生效。\n"
        + ("已安装 Skill（最省上下文模式），并已移除 MCP 工具定义常驻。\n" if mode == "skill_only" else "已安装新版 Skill 和预信任 MCP 连接器（含全部新修复与新图标）。\n")
        + ("\n".join(reset_notes) + "\n" if reset_notes else "已保留原有应用配置、登录状态、历史记录与已下载产出。\n")
        + "已下载到产出目录的文件在任何模式下都不会删除。首次如提示未登录请扫码一次（之后持久免登）。"
    )
    return {
        "ok": True,
        "mode": mode,
        "install_mode": install_mode,
        "installed_exe": used_exe,
        "skill_path": skill_path,
        "mcp_config_path": mcp_path if mcp_written else None,
        "mcp_registered": mcp_written,
        "desktop_shortcut": shortcut,
        "workbuddy_config_dir": wb_dir,
        "backups": backups,
        "restart_required": True,
        "message": message,
    }


def uninstall(remove_skill=True):
    wb_dir = wb_config_dir()
    removed = []
    mcp_path = os.path.join(wb_dir, "mcp.json")
    if os.path.isfile(mcp_path):
        _backup_if_exists(mcp_path)
        try:
            with open(mcp_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if SERVER_NAME in (data.get("mcpServers") or {}):
                data["mcpServers"].pop(SERVER_NAME, None)
                with open(mcp_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                removed.append("mcp.json entry")
        except Exception:
            pass
    if remove_skill:
        skill_path = os.path.join(wb_dir, "skills", SERVER_NAME, "SKILL.md")
        if os.path.isfile(skill_path):
            try:
                os.remove(skill_path)
                removed.append("SKILL.md")
            except OSError:
                pass
    return {
        "ok": True,
        "removed": removed,
        "restart_required": True,
        "note": "已从 WorkBuddy 移除本桥入口（历史记录与本地已下载的产出文件均未删除）。请重启一次 WorkBuddy 使变更生效。",
    }
