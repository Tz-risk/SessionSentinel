<div align="center">

# 🛡️ SessionSentinel

**Dual-Layer Endpoint Defense Against Modern Infostealers and Session Hijacking**

[![CI & Security](https://img.shields.io/github/actions/workflow/status/Tz-risk/SessionSentinel/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%20%26%20Security)](https://github.com/Tz-risk/SessionSentinel/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-818cf8?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Manifest V3](https://img.shields.io/badge/Chrome-Manifest%20V3-c084fc?style=for-the-badge&logo=googlechrome&logoColor=white)](https://developer.chrome.com/docs/extensions/mv3/)
[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20Linux-38bdf8?style=for-the-badge&logo=linux&logoColor=white)](#)
[![Docker](https://img.shields.io/badge/Docker-Hardened%20Sandbox-2496ed?style=for-the-badge&logo=docker&logoColor=white)](#-docker-linux-sandbox-isolated-demo)
[![License: MIT](https://img.shields.io/badge/License-MIT-4ade80?style=for-the-badge)](LICENSE)
[![Creator](https://img.shields.io/badge/Created%20by-Om%20Patel-f472b6?style=for-the-badge)](#author)

*Shred authentication tokens on tab closure and neutralize unauthorized SQLite credential harvesting in under 500ms.*

</div>

## ✨ Overview

**SessionSentinel** is a zero-trust, dual-layer endpoint defense architecture created by **Om Patel**. While traditional endpoint protections often ignore passive file reads inside a user's local profile directory, modern infostealers (*Lumma*, *RedLine*, *Stealc*, *Vidar*) exploit this gap by directly reading Chromium SQLite cookie stores (`Cookies`) or hijacking long-lived authentication tokens left on disk.

SessionSentinel closes this gap by synchronizing **real-time browser token lifecycle shredding** (Manifest V3 Service Worker) with an **out-of-band host OS process interceptor** (`watchdog` + `psutil`) across Windows and Linux.

```text
┌──────────────────────┐           ┌──────────────────────┐
│   Layer 1: Browser   │           │   Layer 2: Host OS   │
│  (Manifest V3 Ext.)  │           │   (Python Daemon)    │
└──────────┬───────────┘           └──────────┬───────────┘
           │                                  │
  [User Closes Tab]               [Malware Reads Cookies DB]
           │                                  │
           ▼                                  ▼
┌──────────────────────┐           ┌──────────────────────┐
│  Shred Auth Tokens   │           │  Terminate Process   │
│  (chrome.cookies)    │           │ (psutil.kill / kill) │
└──────────────────────┘           └──────────────────────┘
```

## 🌟 Key Features

- **🔥 Automated Tab-Close Token Shredding (Layer 1)**
  Actively tracks tab lifecycles and domain mappings in real time via a Manifest V3 Service Worker (`background.js`). The instant a tab is closed, SessionSentinel queries the browser cookie store, reconstructs the exact `http://` or `https://` origin URL, and purges every associated session token from disk.
- **⚡ Sub-500ms Infostealer Process Neutralization (Layer 2)**
  Operates out-of-band on Windows (`monitor_win.py`) and Linux (`monitor_linux.py`). Any unauthorized non-browser process that opens a read handle to the Chrome `Cookies` database is immediately identified by PID and terminated via `proc.kill()` / `SIGKILL`.
- **🔬 Hybrid NTFS & Handle-Polling Detection Engine**
  Windows NTFS suppresses passive `on_accessed` timestamps for performance, allowing silent `open('rb')` infostealer reads to bypass standard `ReadDirectoryChangesW` listeners. SessionSentinel pairs `watchdog` file-event hooks with an active 0.5-second `psutil` process handle table sweep to guarantee 100% detection of silent reads.
- **🎯 Surgical Canonical Path Normalization (Zero Electron False Positives)**
  Desktop apps built on Electron (*VS Code*, *Discord*, *Spotify*, *Steam*) maintain their own internal Chromium `Cookies` files. SessionSentinel enforces strict canonical path normalization (`os.path.normcase(os.path.abspath(...))`) against the exact primary browser database path so everyday desktop apps are never interrupted.
- **🐳 Hardened Docker Sandbox & Automated DevSecOps Pipeline**
  Includes a non-root, read-only Linux container sandbox (`Dockerfile`) for one-command attack simulations, mocked cross-platform `pytest` unit tests, automated GitHub Releases with SHA-256 checksums, and continuous security gates (Ruff, Bandit, `pip-audit`, Trivy, and Dependabot).
- **🧪 Built-In Cross-Platform Attack Simulator (`rogue_stealer.py`)**
  Ships with a safe, read-only Proof of Concept (PoC) infostealer simulator in `tests/rogue_stealer.py` so security engineers and reviewers can validate live process termination on both Windows and Linux.

## 🛡️ Defense Matrix & Threat Coverage

| Layer | Component | Target Vector | Mitigation Mechanism | Response Time |
| :-: | :--- | :--- | :--- | :-: |
| `1` | **🌐 Browser Extension** | Post-Session Offline Theft | Hooks `chrome.tabs.onRemoved` & shreds domain tokens via `chrome.cookies.remove` | Instant (`<10ms`) |
| `2` | **🪟 Windows Daemon** | Live SQLite Handle Exfiltration | `watchdog` observer + 500ms `psutil` handle-table sweep & `proc.kill()` | `<500ms` |
| `3` | **🐧 Linux Daemon** | Unauthorized `/proc` File Reads | `inotify` directory hooks + `/proc` descriptor inspection & `SIGKILL` | `<500ms` |
| `4` | **🧪 PoC Simulator** | Defense Validation | Simulates `open(target, 'rb')` credential exfiltration across Windows & Linux | 10s Window |

## 🚀 Installation & Quick Start

### Prerequisites

- **Python 3.11+** (`watchdog==7.1.1`, `psutil==7.2.2`)
- **Google Chrome** or Chromium-based browser (Manifest V3 support)
- **Docker** *(optional — for running the isolated Linux attack sandbox)*

### 1. Clone the Repository

```bash
git clone [https://github.com/Tz-risk/SessionSentinel.git](https://github.com/Tz-risk/SessionSentinel.git)
cd SessionSentinel
```

### 2. Load the Browser Layer (Chrome Extension)

1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Toggle on **Developer mode** in the top-right corner.
3. Click **Load unpacked** in the top-left corner and select the `extension/` directory.
4. Click the blue **service worker** link on the SessionSentinel card to watch real-time cookie shredding logs.

*(Alternatively, download the pre-packaged `sessionsentinel-extension-v*.zip` and verify its hash against `SHA256SUMS.txt` on the [Releases](https://github.com/Tz-risk/SessionSentinel/releases) page.)*

### 3. Run the Host OS Layer (Daemon)

#### Windows (One-Step Launcher)

```powershell
.\daemon\windows\install.bat
```

*(Automatically installs dependencies from `requirements.txt` and launches the Windows protection daemon.)*

#### Cross-Platform (Windows PowerShell & Linux Bash via `.venv`)

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r daemon\requirements.txt

python daemon\windows\monitor_win.py
```

```bash
# Linux (Bash)
python3 -m venv .venv
source .venv/bin/activate
pip install -r daemon/requirements.txt

python3 daemon/linux/monitor_linux.py
```

## 🐳 Docker Linux Sandbox (Isolated Demo)

Test `monitor_linux.py` against `rogue_stealer.py` inside a non-root (`sentinel`), read-only container without modifying your host OS or closing your browser.

```bash
# 1. Build the hardened Linux sandbox image
docker build -t sessionsentinel:linux .

# 2. Terminal 1: Start the Linux daemon in a read-only container
docker run --rm --name sentinel-sandbox --read-only sessionsentinel:linux
```

In **Terminal 2**, execute the mock infostealer inside the running container:

```bash
docker exec -it sentinel-sandbox python3 tests/rogue_stealer.py
```

**Terminal 1** immediately intercepts the unauthorized read and sends `SIGKILL`:

```text
[*] SessionSentinel OS Daemon (Linux) started.
[*] Monitoring exact target: /home/sentinel/.config/google-chrome/Default/Cookies

[ALERT] Unauthorized infostealer read detected on Linux!
 -> Process: python3 (PID: 11)
 -> Target:  /home/sentinel/.config/google-chrome/Default/Cookies
 -> Action:  Sending SIGKILL to rogue process...
 -> Status:  Process terminated successfully.
```

## 🧪 Live Verification & Automated Testing

### 1. Verify Browser Token Shredding
Open a test tab (e.g., `https://reddit.com`), allow it to load, and close the tab. Inspect the Extension Service Worker console:

```text
[SessionSentinel] Tab closed. Purging session data for: reddit.com
[SessionSentinel] Shredded token: loid for [https://reddit.com/](https://reddit.com/)
[SessionSentinel] Shredded token: csv for [https://reddit.com/](https://reddit.com/)
[SessionSentinel] Shredded token: edgebucket for [https://reddit.com/](https://reddit.com/)
[SessionSentinel] Shredded token: ads_cookie for [http://www.reddit.com/](http://www.reddit.com/)
```

### 2. Verify Native Host Daemon Neutralization
Run the OS daemon in **Terminal 1**, release Chrome's exclusive kernel file lock on Windows (`taskkill /F /IM chrome.exe /T`), and launch the mock infostealer in **Terminal 2**:

```powershell
# Terminal 2: Launch the simulated credential stealer
python tests\rogue_stealer.py
```

Within 500ms, **Terminal 1** spots the unauthorized handle and terminates the process:

```text
[*] SessionSentinel OS Daemon (Windows) started.
[*] Monitoring exact target: C:\Users\Risk\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies

[ALERT] Unauthorized infostealer read detected!
 -> Process: python.exe (PID: 26840)
 -> Action: Attempting to terminate rogue process...
 -> Status: Process terminated successfully.
```

### 3. Run the Unit Test Suite (`pytest`)
Mocked unit tests validate rogue process termination, browser allowlisting, Electron false-positive immunity, and Linux `SIGKILL` dispatch without touching live browser profiles:

```bash
pip install -r daemon/requirements.txt pytest
pytest -v tests/
```

## ⚙️ DevSecOps & CI/CD Pipeline

Every push and pull request runs automated quality, functional, and security gates via GitHub Actions with least-privilege token permissions (`contents: read`):

| Pipeline Stage | Tooling | Purpose |
| :--- | :--- | :--- |
| **Lint & Syntax Validation** | `ruff`, `json.tool`, `node --check` | Enforces Python code quality and validates `manifest.json` + `background.js` |
| **SAST & SCA Scanning** | `bandit`, `pip-audit` | Detects unsafe Python patterns and audits pinned dependencies for CVEs |
| **Cross-Platform Matrix Tests** | `pytest` (`ubuntu-latest`, `windows-latest`) | Verifies Windows and Linux daemon detection logic in clean CI runners |
| **Container CVE Scanning** | Docker + `aquasecurity/trivy-action` | Builds the sandbox image and blocks `HIGH`/`CRITICAL` OS & library CVEs |
| **Automated Releases & Patching** | `release.yml`, Dependabot | Packages versioned extension `.zip` + `SHA256SUMS.txt` on `v*` tags; checks `pip`, Actions, and Docker weekly |

## 🏗️ Project Structure

```text
SessionSentinel/
├── .github/
│   ├── dependabot.yml       # Weekly security updates for pip, GitHub Actions, and Docker
│   └── workflows/
│       ├── ci.yml           # Ruff, Bandit, pip-audit, cross-platform pytest, and Trivy scan
│       └── release.yml      # Automated GitHub Release packaging & SHA-256 checksum generation
├── extension/
│   ├── manifest.json        # Manifest V3 configuration & host permissions
│   ├── background.js        # Service Worker for tab-to-domain mapping & token shredding
│   ├── content.js           # DOM-level session context hooks
│   └── icons/               # Extension assets
├── daemon/
│   ├── requirements.txt     # Runtime dependencies (watchdog==7.1.1, psutil==7.2.2)
│   ├── windows/
│   │   ├── monitor_win.py   # Windows hybrid NTFS watcher & 500ms handle-polling daemon
│   │   └── install.bat      # Windows one-step dependency installer & launcher
│   └── linux/
│       ├── monitor_linux.py # Linux inotify watcher & /proc descriptor scanner
│       └── sentinel.service # systemd background service unit
├── tests/
│   ├── rogue_stealer.py     # Cross-platform PoC infostealer simulator
│   └── test_daemon.py       # Mocked cross-platform pytest unit tests
├── Dockerfile               # Hardened non-root Linux sandbox image (python:3.13-slim)
├── .dockerignore            # Keeps build context minimal and free of local artifacts
├── .gitignore               # Excludes .venv/, .pytest_cache/, __pycache__/, and OS artifacts
└── README.md                # Project documentation
```

## 🔒 Monitored Credential Stores

SessionSentinel automatically resolves and monitors the canonical SQLite cookie store for your active OS:

- **Windows:**
  - `%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network\Cookies`
- **Linux:**
  - `~/.config/google-chrome/Default/Cookies`
  - `~/.config/google-chrome/Default/Network/Cookies`
  - `~/.config/chromium/Default/Cookies`

## 👨‍💻 Author
**Om Patel**  
*Cybersecurity (Honours) Undergraduate | Carleton University*
- **LinkedIn:** [www.linkedin.com/in/om-patel-1806-bcyber](https://www.linkedin.com/in/om-patel-1806-bcyber)
- **Email:** [ompatel14@cmail.carleton.ca](mailto:ompatel14@cmail.carleton.ca)
- **Personal Email:** [om1806patel@gmail.com](mailto:om1806patel@gmail.com)

## 📄 License

This project is licensed under the [MIT License](LICENSE). © Om Patel.
