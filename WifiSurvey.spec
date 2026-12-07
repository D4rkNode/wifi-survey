# PyInstaller-opskrift: bygger én fil (WifiSurvey.exe på Windows) med dashboard.html indbygget.
# Bruges af GitHub Actions. Lokalt: pip install pyinstaller  og  pyinstaller WifiSurvey.spec
import os, sys
a = Analysis(["wifi_diagnose.py"], datas=[("dashboard.html", "."), ("CHANGELOG.md", "."), ("CHANGELOG.da.md", "."), ("assets", "assets")], hiddenimports=[], excludes=["tkinter", "unittest", "pydoc"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="WifiSurvey", console=True, upx=False, icon="assets/icon.ico" if sys.platform == "win32" else None,
          version="version_info.txt" if sys.platform == "win32" and os.path.exists("version_info.txt") else None)
