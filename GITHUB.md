# Wi-Fi Survey på GitHub: sådan vedligeholder og udgiver du

Kort fortalt: versionsnummeret står ét sted, i `version.py`. Når du hæver det og pusher til main, laver GitHub selv tagget, bygger `WifiSurvey.exe` og `WifiSurvey-mac` og opretter udgivelsen under **Releases** med teksten fra `CHANGELOG.md`. Testerne henter bare exe-filen og dobbeltklikker. De skal ikke have Python.

## 1. Opret repoet (én gang)

1. Gå til github.com, og log ind. Brug netIP's organisation, hvis I har en, ellers din egen konto.
2. Tryk **New repository**. Navn: `wifi-survey`. Vælg **Private**. Sæt *ikke* hak i README, .gitignore eller licens (de findes allerede i mappen).
3. Tryk **Create repository**.

## 2. Læg koden op (én gang)

Det nemmeste er **GitHub Desktop** (desktop.github.com):

1. Pak zip-filen ud, fx til `Dokumenter\wifi-survey`.
2. I GitHub Desktop: **File > Add local repository**, og vælg mappen. Den siger, at mappen ikke er et repository endnu; tryk **create a repository** og derefter **Create repository**.
3. Tryk **Publish repository**, vælg den rigtige konto/organisation, behold **Keep this code private**, og tryk **Publish**.

Med kommandolinjen i stedet (PowerShell i mappen):

```powershell
git init
git add .
git commit -m "Første version"
git branch -M main
git remote add origin https://github.com/DIN-ORG/wifi-survey.git
git push -u origin main
```

Tjek bagefter på github.com, at mappen `.github` er kommet med (den er skjult i Stifinder). Den indeholder opskriften, der bygger exe-filen.

Mappen `data/` kommer aldrig med (står i `.gitignore`), så kundedata og plantegninger bliver på din egen computer.

## 3. Udgiv en version

1. Ret `VERSION` i `version.py`, fx til `"1.1.6"`.
2. Skriv øverst i `CHANGELOG.md` et afsnit med samme nummer, fx `## 1.1.6`, og punkterne under. Den tekst bliver til udgivelsesnoterne.
3. Commit og push til main (eller upload de to filer på github.com).
4. Gå til fanen **Actions**. Efter cirka 5 minutter er der et grønt flueben, og udgivelsen `v1.1.6` ligger under **Releases** med `WifiSurvey.exe` og `WifiSurvey-mac`.

Pusher du uden at ændre `VERSION`, kører kun testene; der kommer ingen ny udgivelse. Programmet viser altid tallet fra `version.py` nederst i menuen, også når det køres fra kildekoden med .bat-filen.

Laver du hellere udgivelsen i hånden under **Releases > Draft a new release**, så brug et tag med lille v, fx `v1.1.6`, og husk at rette `version.py` til samme tal. Store V virker også nu, men lille v er standarden.

Bliver noget rødt under Actions, så tryk på det for at se, hvor det stoppede. Testene kører før bygningen, så en fejl i koden når aldrig ud til testerne.

## 4. Giv testerne programmet

Der er to måder:

- **Uden GitHub-konto (anbefalet til testere):** hent `WifiSurvey.exe` fra udgivelsen, og læg den i en Teams- eller SharePoint-mappe, fx "Wi-Fi Survey". Testerne henter den derfra, og feedback kommer i en Teams-kanal.
- **Med GitHub-konto:** under **Settings > Collaborators** inviterer du testerne med rollen *Read*. De kan så hente exe-filen under Releases og skrive fejl og ideer under **Issues** (der er en færdig skabelon).

Et privat repo kan ikke tjekke for nye versioner automatisk. Programmet viser versionsnummeret nederst i menuen, så testerne kan se, om de har den nyeste. Bliver repoet en dag offentligt, viser programmet selv "Ny version", når der er en.

## 5. Det skal testerne vide første gang

- **Windows SmartScreen:** exe-filen er ikke signeret, så Windows siger "Windows beskyttede din pc". Tryk **Flere oplysninger > Kør alligevel**. Det sker kun første gang pr. version.
- **Placering skal være slået til** (Windows 11 24H2 og nyere): **Indstillinger > Privatliv og sikkerhed > Placering**, slå *Placeringstjenester* og *Lad skrivebordsapps få adgang til din placering* til. Ellers må programmet ikke læse Wi-Fi-signalet.
- **Der åbner et sort vindue** og derefter browseren. Det sorte vindue er selve programmet; luk det, når du er færdig.
- **Data** gemmes i `%LOCALAPPDATA%\WifiSurvey` og overlever, når man skifter til en ny version.
- **Mac:** `WifiSurvey-mac` er bygget til Mac med Apple-chip (M1 og nyere). Første gang: højreklik > Åbn. Er den blokeret, kør `xattr -d com.apple.quarantine WifiSurvey-mac` i Terminal.

## 6. Ny version (hver gang du har rettet noget)

1. Ret filerne i mappen.
2. Hæv `VERSION` i `version.py` og skriv et afsnit i `CHANGELOG.md`:
   - `1.1.6` for rettelser,
   - `1.2.0` for nye funktioner,
   - `2.0.0` for store ændringer.
3. Commit og push (eller upload filerne på github.com). Resten sker af sig selv, som i trin 3.
4. Læg den nye exe i Teams-mappen, eller sig til testerne, at den er klar.

Vil du kun køre testene, kan du under **Actions > Test og udgivelse > Run workflow** starte dem manuelt.

## 7. Senere, når det skal bredt ud i netIP

- **Signering** fjerner SmartScreen-advarslen og falske alarmer fra antivirus. Azure Trusted Signing er den billigste vej, men kræver at netIP bliver valideret som virksomhed.
- **Intune:** pak exe-filen som Win32-app, så alle får den i Firmaportal og altid har samme version.

## Filer, der hører til opsætningen

| Fil | Hvad den gør |
|---|---|
| `.github/workflows/release.yml` | Kører testene; bygger exe-filerne og udgiver, når `version.py` får et nyt nummer |
| `.github/ISSUE_TEMPLATE/fejl-eller-ide.md` | Skabelon til fejlmeldinger under Issues |
| `WifiSurvey.spec` | Opskriften på exe-filen (PyInstaller) |
| `version.py` | Versionsnummeret. Ret det her, så følger resten med |
| `CHANGELOG.md` | Hvad der er nyt i hver version; bliver til udgivelsesnoterne |
| `.gitignore` | Sørger for, at `data/` og byggefiler aldrig kommer op |
