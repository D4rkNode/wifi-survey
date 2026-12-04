# PyInstaller-opskrift: bygger én fil (WifiSurvey.exe på Windows) med dashboard.html indbygget.
# Bruges af GitHub Actions. Lokalt: pip install pyinstaller  og  pyinstaller WifiSurvey.spec
a = Analysis(["wifi_diagnose.py"], datas=[("dashboard.html", ".")], hiddenimports=[], excludes=["tkinter", "unittest", "pydoc"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="WifiSurvey", console=True, upx=False)
