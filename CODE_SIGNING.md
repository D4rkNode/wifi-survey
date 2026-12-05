# Code signing policy

Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

This policy covers the Windows executable `WifiSurvey.exe` published under [Releases](https://github.com/D4rkNode/wifi-survey/releases). The Mac build (`WifiSurvey-mac`) is not signed.

## How releases are built and signed

- Every release is built by GitHub Actions on GitHub-hosted runners from the source in this public repository, using `.github/workflows/release.yml` and `WifiSurvey.spec`. No binaries are built on a personal computer.
- The program is a single file made with PyInstaller. It contains only the code in this repository and the Python runtime and standard library (Python Software Foundation License). There are no proprietary components.
- The unsigned build is sent to SignPath as a GitHub artifact. Each signing request is approved by hand before the signed file is published.
- File metadata is fixed: product name *Wi-Fi Survey* and the product version of the release.

## Team roles

| Role | Member |
| --- | --- |
| Author and committer | [D4rkNode](https://github.com/D4rkNode) |
| Reviewer | [D4rkNode](https://github.com/D4rkNode) |
| Approver of signing requests | [D4rkNode](https://github.com/D4rkNode) |

Changes from anyone who is not a committer are reviewed before they are merged. All team members use multi-factor authentication for GitHub and SignPath.

## What the program does

Wi-Fi Survey is a local tool for Wi-Fi surveys and planning. It reads the Wi-Fi signal of the computer it runs on, measures internet speed, draws heatmaps on a floor plan, predicts coverage, lists the devices on the local network and makes a report. See the [README](README.md) for details.

It does not install anything and does not change system settings. It reads information with built-in, read-only commands (`netsh`, `system_profiler`, `ping`, `arp`). To warn about insecure devices it makes a short connection attempt to four well-known ports (21, 23, 3389, 5900) on devices in the user's own network. It never sends data to those ports, never guesses passwords and never exploits anything.

## Privacy

Wi-Fi Survey does not transfer information to other networked systems unless the user asks for it or it is listed here:

- **Speed test:** when the user starts a measurement, data is downloaded from (and for Cloudflare uploaded to) the test server chosen in the settings: Cloudflare, Aalborg University (dotsrc.org), one.com or OVH. Only test data is sent, no measurements or personal data.
- **New version check:** at start the program asks the GitHub API for the latest release of this repository. No data about the user or the project is sent. It can be turned off under *Indstillinger / Settings*.
- **Manufacturer names:** the public IEEE list of network card manufacturers is downloaded once and cached.
- **UniFi:** only if the user enters the address of their own UniFi controller and imports from it.

All projects, measurements, floor plans and logos are stored locally on the computer. The program listens only on 127.0.0.1.

## Uninstall

The program is a single file and installs nothing. To remove it, delete `WifiSurvey.exe` and, if you also want to remove your projects, the folder `%LOCALAPPDATA%\WifiSurvey`.
