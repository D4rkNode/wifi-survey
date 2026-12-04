@echo off
rem Dobbeltklik for at starte Wi-Fi Survey. Kraever kun Python (ingen pakker).
cd /d "%~dp0"
title Wi-Fi Survey

set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>nul && set "PY=python"
)
if not defined PY goto nopython

echo.
echo  Starter Wi-Fi Survey. Browseren aabner af sig selv paa http://127.0.0.1:8765
echo  Luk dette vindue (eller tryk Ctrl+C) for at stoppe programmet.
echo.
%PY% wifi_diagnose.py %*
echo.
echo  Programmet er stoppet. Hvis der staar en fejl ovenfor, send et billede af den.
pause
exit /b

:nopython
echo.
echo  Python er ikke installeret endnu. Installerer Python 3.12 (kun foerste gang) ...
echo.
winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
if errorlevel 1 (
  echo.
  echo  Installationen lykkedes ikke. Hent Python fra https://www.python.org/downloads/
  echo  og husk at saette flueben ved "Add python.exe to PATH". Dobbeltklik derefter paa denne fil igen.
  pause
  exit /b 1
)
echo.
echo  Python er installeret. Luk dette vindue og dobbeltklik paa Start-Windows.bat igen.
pause
