"""Versionsnummer og hvor nye versioner hentes.

Ny version: ret VERSION herunder, skriv hvad der er nyt i CHANGELOG.md, og push til main.
GitHub Actions laver så selv tagget (v + VERSION), bygger exe-filerne og opretter udgivelsen.
REPO er GitHub-repoet som "ejer/navn"; det sættes også automatisk, når exe-filerne bygges.
"""
VERSION = "1.1.6"
REPO = "D4rkNode/wifi-survey"
