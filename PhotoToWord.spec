# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.building.build_main import Analysis, EXE, PYZ, COLLECT

a = Analysis(['app.py'], pathex=['src'], binaries=[], datas=[], hiddenimports=[], hookspath=[], hooksconfig={}, excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='PhotoToWord', console=False)
coll = COLLECT(exe, a.binaries, a.datas, name='PhotoToWord')
