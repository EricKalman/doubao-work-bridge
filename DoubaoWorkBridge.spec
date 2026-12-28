# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app/main.py'],
    pathex=['app'],
    binaries=[],
    datas=[],
    hiddenimports=[
        'websocket', 'gui_web', 'web_ui', 'mcp_server', 'handlers',
        'web_engine', 'credits', 'db', 'store', 'model_notes',
        'deploy', 'skill_template', 'session_manager', 'skill_plugin',
        'daemon', 'daemon_client', 'mcp_tools', 'local_tools', 'guardrails',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['gui', 'client_chan', 'openapi_chan', 'web_chan', 'cryptography', 'numpy', 'pandas', 'PIL'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='DoubaoWorkBridge',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)
