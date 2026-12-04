# Wi-Fi Survey på GitHub: sådan vedligeholder og udgiver du

Kort fortalt: koden ligger i et privat GitHub-repo. Hver gang du laver et nyt versionsnummer (et "tag" som `v1.0.1`), bygger GitHub selv `WifiSurvey.exe` og lægger den under **Releases**. Testerne henter bare exe-filen og dobbeltklikker. De skal ikke have Python.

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

## 3. Lav den første udgivelse

1. På github.com, i repoet: **Releases > Draft a new release**.
2. **Choose a tag**: skriv `v1.0.0`, og vælg **Create new tag**.
3. Titel: `1.0.0`. Tryk **Publish release**.
4. Gå til fanen **Actions**. Efter cirka 5 minutter er bygningen færdig (grønt flueben), og udgivelsen har fået filerne `WifiSurvey.exe` (Windows) og `WifiSurvey-mac`.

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
2. GitHub Desktop: skriv en kort beskrivelse nederst til venstre, tryk **Commit to main** og derefter **Push origin**. (Eller `git add .`, `git commit -m "..."`, `git push`.) Testene kører automatisk under Actions.
3. Lav en ny udgivelse som i trin 3 med et nyt tag:
   - `v1.0.1` for rettelser,
   - `v1.1.0` for nye funktioner,
   - `v2.0.0` for store ændringer.
4. Læg den nye exe i Teams-mappen, eller sig til testerne, at den er klar.

Vil du prøve en bygning uden at udgive, kan du under **Actions > Test og udgivelse > Run workflow** køre testene manuelt.

## 7. Senere, når det skal bredt ud i netIP

- **Signering** fjerner SmartScreen-advarslen og falske alarmer fra antivirus. Azure Trusted Signing er den billigste vej, men kræver at netIP bliver valideret som virksomhed.
- **Intune:** pak exe-filen som Win32-app, så alle får den i Firmaportal og altid har samme version.

## Filer, der hører til opsætningen

| Fil | Hvad den gør |
|---|---|
| `.github/workflows/release.yml` | Kører testene og bygger exe-filerne ved et nyt tag |
| `.github/ISSUE_TEMPLATE/fejl-eller-ide.md` | Skabelon til fejlmeldinger under Issues |
| `WifiSurvey.spec` | Opskriften på exe-filen (PyInstaller) |
| `version.py` | Versionsnummer; sættes automatisk ud fra tagget |
| `.gitignore` | Sørger for, at `data/` og byggefiler aldrig kommer op |
