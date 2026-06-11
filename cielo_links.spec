# cielo_links.spec
# Gerado para PyInstaller — execute com: pyinstaller cielo_links.spec

from PyInstaller.building.build_main import Analysis, PYZ, EXE

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),   # ícones
        ('.env', '.'),          # credenciais
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CieloLinks',           # nome do .exe gerado
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                    # comprime o executável (instale o UPX para ativar)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,               # sem janela de console
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',      # ícone do .exe
)
