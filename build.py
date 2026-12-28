# -*- coding: utf-8 -*-
"""One-command build script for Doubao Work Bridge.

Usage:
    python build.py              # create/use .venv, install deps, decode icon, build EXE & clean zip
    python build.py --use-env    # install into current Python environment instead of .venv

No hardcoded user paths; icon is restored losslessly from assets/icon_parts/*.b64.
"""
import argparse
import base64
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def decode_icon(out_path):
    part_dir = os.path.join(ROOT, "assets", "icon_parts")
    parts = sorted(f for f in os.listdir(part_dir) if f.endswith(".b64"))
    if not parts:
        raise RuntimeError("assets/icon_parts 中未找到图标分片文件")
    b64 = "".join(open(os.path.join(part_dir, f), encoding="ascii").read().strip() for f in parts)
    data = base64.b64decode(b64)
    if data[:4] != b"\x00\x00\x01\x00":
        raise RuntimeError("还原后的图标头校验失败（非标准 ICO 文件）")
    with open(out_path, "wb") as f:
        f.write(data)
    print(f"Icon restored -> {out_path} ({len(data)} bytes)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--use-env", action="store_true", help="Use current Python environment directly")
    args = ap.parse_args()

    py = sys.executable
    if not args.use_env:
        venv_dir = os.path.join(ROOT, ".venv")
        if not os.path.isfile(os.path.join(venv_dir, "Scripts", "python.exe")):
            run([py, "-m", "venv", venv_dir])
        py = os.path.join(venv_dir, "Scripts", "python.exe")

    run([py, "-m", "pip", "install", "--upgrade", "pip"])
    run([py, "-m", "pip", "install", "-r", os.path.join(ROOT, "requirements-dev.txt")])
    decode_icon(os.path.join(ROOT, "icon.ico"))

    run([py, "-m", "PyInstaller", "--noconfirm", os.path.join(ROOT, "DoubaoWorkBridge.spec")], cwd=ROOT)

    exe_path = os.path.join(ROOT, "dist", "DoubaoWorkBridge.exe")
    if not os.path.isfile(exe_path):
        raise RuntimeError("PyInstaller 未生成预期的 EXE：" + exe_path)
    shutil.copyfile(os.path.join(ROOT, "icon.ico"), os.path.join(ROOT, "dist", "icon.ico"))

    # Package clean distribution zip (upgrade by default + clean reinstall scripts + docs)
    pkg_dir = os.path.join(ROOT, "dist", "package")
    os.makedirs(pkg_dir, exist_ok=True)
    shutil.copyfile(exe_path, os.path.join(pkg_dir, "DoubaoWorkBridge.exe"))
    shutil.copyfile(os.path.join(ROOT, "icon.ico"), os.path.join(pkg_dir, "icon.ico"))
    for doc in ("部署指南.md", "功能与省积分说明.md"):
        shutil.copyfile(os.path.join(ROOT, "docs", doc), os.path.join(pkg_dir, doc))
    for b in ("一键部署到WorkBuddy.bat", "一键部署-纯净重装.bat", "纯Skill最省模式-部署.bat"):
        shutil.copyfile(os.path.join(ROOT, "packaging", b), os.path.join(pkg_dir, b))

    import re
    st_txt = open(os.path.join(ROOT, "app", "store.py"), encoding="utf-8").read()
    ver = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', st_txt).group(1)
    zip_name = f"doubao-work-bridge-v{ver}-windows-setup.zip"
    zip_path = os.path.join(ROOT, "dist", zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fn in sorted(os.listdir(pkg_dir)):
            zf.write(os.path.join(pkg_dir, fn), arcname=fn)
    sha = hashlib.sha256(open(zip_path, "rb").read()).hexdigest()
    sha_path = zip_path + ".sha256.txt"
    open(sha_path, "w", encoding="ascii").write(f"{sha}  {zip_name}\n")
    print("\nBuild complete:")
    print("  EXE:", exe_path)
    print("  ZIP:", zip_path)
    print("  SHA256:", sha)


if __name__ == "__main__":
    main()
