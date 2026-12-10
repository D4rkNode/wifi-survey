# Wi-Fi Survey: for developers and maintainers

Back to the [README](../README.md).

## Releasing a new version (for maintainers)

1. Change `VERSION` in `version.py`, for example to `"1.2.0"`.
2. Add a section with the same number at the top of `CHANGELOG.md`, for example `## 1.2.0`, with what is new. That text becomes the release notes.
3. Commit and push to `main`.

GitHub Actions runs the tests, creates the tag `v1.2.0`, builds `WifiSurvey.exe` and `WifiSurvey-mac` and publishes the release. It takes about five minutes. A push that does not change `VERSION` only runs the tests. If a run fails, open it under *Actions* to see the step that stopped; the tests run before the build, so broken code never reaches a release.

Use `1.2.1` for fixes, `1.3.0` for new features and `2.0.0` for big changes.

## Languages (for maintainers)

All interface text is written in Danish in the code. English is applied while the page is shown:

- The translations live in the JSON block `<script type="application/json" id="i18n-en">` near the top of the script in `dashboard.html`, as `"Danish": "English"` pairs.
- Use `{}` for numbers and names that change, e.g. `"{} rum klar": "{} rooms ready"`. Use `{0}`, `{1}` in the English text if the order must change.
- Text that has no translation is simply shown in Danish, so a missing entry never breaks anything. To find missing text, switch to EN and look for Danish words.
- Names the user types (projects, rooms, access points) are not translated, except common room names such as *Stue* and *Køkken*.
- The findings from *Find fejlen* come from `diagnose.py`, where each text is written as `L("dansk", "english")`.
- Default names created by the program (floors, rooms, access points) use the selected language.

## Files

- `wifi_diagnose.py` server and API
- `probes.py` measurements and parsers (Mac, Windows, Linux)
- `diagnose.py` the rules that find the cause
- `projects.py` project storage, export and import
- `unifi.py` optional UniFi import
- `dashboard.html` the user interface
- `version.py` version number: change it and push to `main` to release a new version
- `CHANGELOG.md` what is new in each version; becomes the release notes
- `WifiSurvey.spec`, `.github/` building and releasing the executable (see *Releasing a new version*)
- `tests/test_all.py` unit tests: `python tests/test_all.py`

## Licenses

Licensed under the [MIT License](../LICENSE). Bundled third-party files: the Inter font (SIL OFL, `assets/Inter-OFL.txt`), tesseract.js with Danish language data for reading room names (Apache-2.0, `assets/ocr/README.txt`), and Three.js for the 3D view (MIT, `assets/three/LICENSE-three.txt`) with furniture models adapted from [floorplan-3d](https://github.com/wy51ai/floorplan-3d) (MIT, `assets/three/LICENSE-floorplan-3d.txt`).
