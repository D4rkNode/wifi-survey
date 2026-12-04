# Maintaining and releasing Wi-Fi Survey on GitHub

In short: the version number lives in one place, `version.py`. When you raise it and push to `main`, GitHub creates the tag, builds `WifiSurvey.exe` and `WifiSurvey-mac`, and publishes the release under **Releases** with the text from `CHANGELOG.md`. Testers download the executable and double-click it. They do not need Python.

## 1. Release a new version

1. Change `VERSION` in `version.py`, for example to `"1.1.8"`.
2. At the top of `CHANGELOG.md`, add a section with the same number, for example `## 1.1.8`, with the changes below it. That text becomes the release notes.
3. Commit and push to `main` (or upload the files on github.com).
4. Open the **Actions** tab. After about 5 minutes there is a green check mark, and the release `v1.1.8` is under **Releases** with `WifiSurvey.exe` and `WifiSurvey-mac`.

Version numbers:

- `1.1.8` for fixes,
- `1.2.0` for new features,
- `2.0.0` for big changes.

If you push without changing `VERSION`, only the tests run and no release is made. The app always shows the number from `version.py` at the bottom of the menu, also when it is run from source with the .bat file.

If you prefer to create the release by hand under **Releases > Draft a new release**, use a tag with a lowercase v, for example `v1.1.8`, and set `version.py` to the same number.

If something turns red under **Actions**, click it to see where it stopped. The tests run before the build, so a bug in the code never reaches the testers.

**Good to know:** GitHub does not let the workflow create a tag on a commit that changes `.github/workflows/release.yml` itself. If you change the workflow, do it in a separate commit, and raise the version in the next one.

## 2. Give the program to testers

The repository is public, so testers do not need a GitHub account:

- Send them the link to the [latest release](https://github.com/D4rkNode/wifi-survey/releases/latest), or put `WifiSurvey.exe` in a Teams or SharePoint folder.
- Bugs and ideas can be reported under **Issues** (there is a ready-made template), or in a Teams channel.
- The app checks for new versions itself and shows **New version** at the bottom of the menu when one is available.

## 3. What testers need to know the first time

- **Windows SmartScreen:** the executable is not signed, so Windows says "Windows protected your PC". Click **More info > Run anyway**. This only happens once per version.
- **Blocked by Defender or a company policy:** on managed PCs the attack surface reduction rule *Block executable files from running unless they meet a prevalence, age, or trusted list criterion* can block the new, unsigned file. Then download **Source code (zip)** from the release, unzip it and double-click `Start-Windows.bat`. It installs Python the first time if it is missing.
- **Location must be on** (Windows 11 24H2 and later): **Settings > Privacy & security > Location**, turn on *Location services* and *Let desktop apps access your location*. Otherwise the program cannot read the Wi-Fi signal. The app shows a quiet notice with *Show me how* if it is off.
- **A black console window opens**, then the browser. The console window is the program itself; close it when you are done.
- **Data** is stored in `%LOCALAPPDATA%\WifiSurvey` and survives updates. The source version stores it in `data/` next to the program. Use *Export* and *Import* under *All projects* to move a project between them.
- **Mac:** `WifiSurvey-mac` is built for Macs with Apple silicon (M1 and later). The first time: right-click > Open. If it is still blocked, run `xattr -d com.apple.quarantine WifiSurvey-mac` in Terminal.

## 4. Setting up from scratch (already done)

Only needed if the repository is ever moved, for example to a netIP organisation.

1. On github.com: **New repository**, name `wifi-survey`. Do *not* add a README, .gitignore or licence (they already exist).
2. Easiest with **GitHub Desktop** (desktop.github.com): **File > Add local repository**, choose the folder, then **Publish repository**.
3. Or from PowerShell in the folder:

```powershell
git init
git add .
git commit -m "First version"
git branch -M main
git remote add origin https://github.com/YOUR-ORG/wifi-survey.git
git push -u origin main
```

4. Check on github.com that the `.github` folder was included (it is hidden in Explorer). It contains the workflow that builds the executables.
5. Set `REPO` in `version.py` to the new `owner/name`.

The `data/` folder is never uploaded (it is in `.gitignore`), so customer data and floor plans stay on your own computer.

## 5. Later, for a wider roll-out in netIP

- **Code signing** removes the SmartScreen warning and most Defender blocks. Azure Trusted Signing is the cheapest route, but netIP has to be validated as a company first.
- **Intune:** package the executable as a Win32 app, so everyone gets it from Company Portal and always has the same version. If the ASR rule above is active, add a per-rule exclusion for the install path.

## Files that belong to the setup

| File | What it does |
|---|---|
| `.github/workflows/release.yml` | Runs the tests; builds the executables and publishes a release when `version.py` gets a new number |
| `.github/ISSUE_TEMPLATE/bug-or-idea.md` | Template for bug reports and ideas under Issues |
| `WifiSurvey.spec` | Build recipe for the executable (PyInstaller) |
| `version.py` | The version number. Change it here and the rest follows |
| `CHANGELOG.md` | What is new in each version; becomes the release notes |
| `.gitignore` | Makes sure `data/` and build files are never uploaded |
