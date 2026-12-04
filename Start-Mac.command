#!/bin/bash
# Dobbeltklik for at starte Wi-Fi Survey paa Mac. Kraever kun Python 3 (ligger paa Macen eller installeres via Xcode Command Line Tools).
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 mangler. Skriv: xcode-select --install   (eller hent Python fra python.org) og proev igen."
  read -n 1 -s -r -p "Tryk en tast for at lukke ..."
  exit 1
fi
python3 wifi_diagnose.py "$@"
read -n 1 -s -r -p "Programmet er stoppet. Tryk en tast for at lukke ..."
