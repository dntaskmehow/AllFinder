<div align="center">
  <img src="lib/banner_logo.png" alt="AllFinder banner" width="100%">
</div>
<div align="center">
  <h1>🔎 AllFinder</h1>
  <h3>Subdomain discovery, live asset probing, and reconnaissance reporting</h3>
  <p><strong>A standalone Python engine with a Bash launcher for authorized security assessment.</strong></p>

  [Quick start](#-quick-start) · [How it works](#-how-it-works) · [CLI reference](#-cli-reference) · [Troubleshooting](#-troubleshooting) · [Safety](#-authorization-and-safe-use)

  [![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
  [![Shell](https://img.shields.io/badge/Shell-Bash-4EAA25?style=flat&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
  [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat)](LICENSE)
  [![GitHub issues](https://img.shields.io/github/issues/dntaskmehow/AllFinder?style=flat)](https://github.com/dntaskmehow/AllFinder/issues)
</div>

---

> **🆕 AllFinder v2 update:** The project now uses a modular Python engine with a Bash launcher, optional Rich live dashboard, passive and active discovery phases, live HTTP probing, takeover-oriented CNAME checks, and Markdown/JSON reporting. See [What’s new](#-whats-new-in-v2) for the current feature overview.

> **MIT License:** AllFinder is distributed under the [MIT License](LICENSE). It is provided **“as is,” without warranty of any kind**. See the [Authorization and safe use](#-authorization-and-safe-use) section before running it.

## What is AllFinder?

AllFinder is a command-line asset-discovery workflow for collecting subdomains, checking which discovered hosts respond over HTTP(S), reviewing CNAMEs for potential dangling-service signals, and saving run artifacts for later analysis. It combines public Certificate Transparency results with optional external tools and active DNS enumeration.

⭐ If AllFinder is useful to you, please **star and fork the repository**. Watch the repository for updates and check this README for changes.

> **Authorized use only:** Run AllFinder only against domains you own or are explicitly authorized to assess. Active DNS enumeration, HTTP probing, and takeover-oriented checks can generate traffic. Passive discovery does not grant permission to test a domain.

## Contents

- [What’s new in v2](#-whats-new-in-v2)
- [Highlights](#-highlights)
- [Requirements](#-requirements)
- [Quick start](#-quick-start)
- [How it works](#-how-it-works)
- [CLI reference](#-cli-reference)
- [Outputs](#-outputs)
- [Troubleshooting](#-troubleshooting)
- [Authorization and safe use](#-authorization-and-safe-use)
- [Bug reports and contributions](#-bug-reports-and-contributions)
- [Project layout](#-project-layout)
- [License and disclaimer](#-license-and-disclaimer)

## 🆕 What’s new in v2

The current v2 codebase is organized into a Python CLI and separate phase modules, while retaining `allfinder.sh` as a convenient launcher.

| Update | What it provides |
|---|---|
| Modular execution engine | Separate passive, active DNS, HTTP probe, takeover-check, reporting, and terminal UI modules. |
| Passive discovery | Queries crt.sh; optionally incorporates `subfinder`, `assetfinder`, and `findomain` when installed. |
| Optional active DNS | Uses a supplied wordlist or available prefix list with Python DNS resolution; can use `gobuster` or `puredns` with a supplied wordlist when installed. |
| Live HTTP(S) probing | Uses ProjectDiscovery `httpx` when available, otherwise the built-in asynchronous Python HTTP client. Supports an optional HTTP proxy. |
| Takeover-oriented review | Uses `subzy` when available, otherwise checks CNAMEs for known service fingerprints. These are review signals, not confirmed vulnerabilities. |
| Rich terminal interface | `--tui` displays phase progress and a live-host preview. |
| Run artifacts | Writes text artifacts, a Markdown summary, and a structured JSON report to the output directory. |

**Implementation note:** When the generated prefix list is not available, the built-in fallback list is short. For broader active DNS coverage, provide a wordlist that you are authorized to use. Optional third-party utilities are detected at runtime; they are not installed by `requirements.txt`.

## ✨ Highlights

- **One workflow:** Collect, merge, resolve, probe, review, and summarize discovered hosts.
- **Graceful tool fallbacks:** Core behavior can run without the optional enumeration utilities.
- **Controls for scope and workload:** Choose a wordlist, cap built-in prefixes, skip active brute force, skip optional passive tools, or skip takeover checks.
- **Proxy support:** Route HTTP probing through an optional proxy such as a local intercepting proxy.
- **Readable and machine-readable reports:** Review `recon_summary.md` or consume `allfinder_report.json` in follow-on workflows.
- **Bash and Python entry points:** Run `./allfinder.sh` or invoke `python3 allfinder.py` directly.

## 📋 Requirements

### Required

- Python 3.10 or newer recommended.
- Bash for the `allfinder.sh` launcher (the Python entry point does not require the launcher).
- Internet/DNS connectivity appropriate to your authorized assessment.
- Python dependencies listed in [`requirements.txt`](requirements.txt): `httpx`, `rich`, and `dnspython`.

### Optional command-line tools

AllFinder checks for these tools and uses them when available. They are **not** installed by the Python requirements file.

| Tool | Used for | Fallback / behavior without it |
|---|---|---|
| `subfinder`, `assetfinder`, `findomain` | Additional passive subdomain sources | crt.sh remains the built-in passive source. |
| `gobuster` or `puredns` | Active DNS enumeration with a supplied wordlist | Built-in Python DNS resolution is used. |
| ProjectDiscovery `httpx` | HTTP(S) metadata probing | Built-in asynchronous Python HTTP probing is used. |
| `subzy` | Takeover-oriented checks | CNAME lookup and service-fingerprint hints are used. |
| `dig` | DNS resolution/CNAME fallback in environments without the Python resolver | Install a DNS utility package for these fallback paths. |

Tool behavior and options can vary between versions. Install optional tools using their official project instructions and ensure their names are on your `PATH`.

## ��� Quick start

### 1. Clone the repository

```bash
git clone https://github.com/dntaskmehow/AllFinder.git
cd AllFinder
```

### 2. Create an isolated Python environment and install dependencies

```bash
python3 -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell (use the Python entry point; allfinder.sh requires Bash)
# .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Check the CLI and launch

```bash
python3 allfinder.py --help
chmod +x allfinder.sh
```

Run against a domain you own or have explicit permission to assess. Replace the placeholder with your authorized target:

```bash
# Python CLI with the live Rich dashboard
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN --tui

# Bash launcher; forwards the same supported CLI options
./allfinder.sh -d YOUR_AUTHORIZED_DOMAIN --tui

# Specify an output directory
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN -o ./results
```

By default, the workflow includes active DNS enumeration and HTTP(S) probing. To avoid active DNS brute force and optional third-party passive tools, while retaining crt.sh discovery and the later workflow phases, use:

```bash
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN --no-brute --no-external --skip-takeover
```

This still performs HTTP(S) probing against discovered hosts. Review the [CLI reference](#-cli-reference) and ensure each enabled phase is within your authorization.

## 🧭 How it works

### End-to-end workflow

```mermaid
flowchart TD
    A[Operator selects an authorized root domain] --> B[Validate and normalize domain]
    B --> C[Passive harvest: crt.sh]
    C --> D{Optional passive tools enabled and installed?}
    D -- Yes --> E[Run subfinder / assetfinder / findomain]
    D -- No --> F[Merge available passive results]
    E --> F
    F --> G{Active DNS brute enabled?}
    G -- Yes --> H[Use supplied or built-in prefixes]
    H --> I{gobuster / puredns available with wordlist?}
    I -- Yes --> J[Run available DNS tool]
    I -- No --> K[Resolve candidates with Python DNS]
    J --> L[Merge and deduplicate candidates]
    K --> L
    G -- No --> L
    L --> M[Probe candidates over HTTP(S)]
    M --> N{Takeover checks enabled?}
    N -- Yes --> O[subzy or CNAME fingerprint fallback]
    N -- No --> P[Write reports and artifacts]
    O --> P
```

### Phases

| Phase | Function | Typical artifact(s) |
|---|---|---|
| 1. Passive harvest | crt.sh plus optional passive enumeration tools | `sub_crtsh.txt`, `sub_subfinder.txt`, `sub_assetfinder.txt`, `sub_findomain.txt`, `passive_unique.txt` |
| 2. Active DNS | Optional prefix/wordlist-based DNS resolution | `active_cleaned.txt`, `sub_python_dns.txt` (or tool-specific output) |
| 3. Live probe | HTTP(S) reachability and response metadata | `live_hosts_clean.txt`, `live_hosts_detailed.txt` |
| 4. Takeover-oriented checks | CNAME/service fingerprint review; optional `subzy` | `cname_mappings.txt`, `takeovers.json`, and potentially `takeover_targets.txt` |
| 5. Summary | Consolidated run statistics and report | `recon_summary.md`, `allfinder_report.json` |

A takeover signal requires manual validation and does not prove that a subdomain is claimable or vulnerable. Results can be incomplete or incorrect due to DNS state, network conditions, service changes, or tool limitations.

## 🧰 CLI reference

Run commands from the repository root. See the current parser output at any time with `python3 allfinder.py --help`.

| Option | Description |
|---|---|
| `-d`, `--domain` | Root domain to process. Required. |
| `-w`, `--wordlist` | Optional newline-separated DNS prefix wordlist. Blank lines and lines beginning with `#` are ignored. |
| `-p`, `--proxy` | Optional HTTP proxy, for example `127.0.0.1:8080` or `http://127.0.0.1:8080`. Applies to HTTP probing, not DNS enumeration. |
| `-o`, `--output` | Output directory. Defaults to `AllFinder_Results_<domain>` in the current directory. |
| `--tui` | Show the Rich live phase dashboard and results preview. |
| `--no-external` | Skip optional `subfinder`, `assetfinder`, and `findomain` passive sources. crt.sh is still used. |
| `--no-brute` | Skip active DNS brute force. |
| `--prefix-limit N` | Limit the number of built-in prefixes used for active DNS resolution. `0` (default) does not apply a cap. |
| `--skip-takeover` | Skip takeover-oriented checks. |
| `--json` | Print the structured run report as JSON after completion. |
| `-h`, `--help` | Display CLI usage and options. |

### Examples

```bash
# Use a custom wordlist and choose an output directory
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN \
  -w ./my-prefixes.txt -o ./results

# Route HTTP probes through a local proxy
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN -p 127.0.0.1:8080

# Limit built-in DNS prefix enumeration
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN --prefix-limit 100

# Skip optional passive sources, active DNS brute force, and takeover checks
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN \
  --no-external --no-brute --skip-takeover

# Print JSON report output
python3 allfinder.py -d YOUR_AUTHORIZED_DOMAIN --json
```

The `--no-brute` flag does not disable HTTP probing. The CLI does not currently expose a general “passive-only, no HTTP probe” option; use only targets for which the enabled phases are authorized.

## 📁 Outputs

AllFinder writes artifacts beneath the selected output directory (or its default directory). Files can be empty when an optional tool is unavailable or a phase returns no results.

| Artifact | Contents |
|---|---|
| `all_unfiltered_subdomains.txt` | Deduplicated merged candidate list, including the root domain and `www` candidate. |
| `sub_crtsh.txt` | crt.sh results. |
| `sub_subfinder.txt`, `sub_assetfinder.txt`, `sub_findomain.txt` | Results from optional passive tools, if enabled and installed. |
| `passive_unique.txt` | Merged, validated passive candidates. |
| `active_cleaned.txt` | Active DNS results. |
| `live_hosts_clean.txt` | Live URLs identified by the probe phase. |
| `live_hosts_detailed.txt` | Probe output, including available status and response details. |
| `takeover_targets.txt` | Hosts with CNAME fingerprints flagged for further review, when applicable. |
| `cname_mappings.txt` | CNAME mappings observed by the fallback checker. |
| `takeovers.json` | Takeover-tool findings or fallback review signals. |
| `recon_summary.md` | Human-readable run summary and artifact listing. |
| `allfinder_report.json` | Structured report with counts, phases, live-host records, and output path. |

Treat output as potentially sensitive: it contains target names, service metadata, and details of your assessment. Store, share, and retain it according to your authorization and data-handling requirements.

## 🛠️ Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| `-d domain is mandatory` | No target domain was supplied. | Add `-d YOUR_AUTHORIZED_DOMAIN`; use `--help` to see options. |
| `invalid domain` | Input is not a valid root domain. | Pass a hostname such as `example.org`, not a URL path, IP address, or trailing command argument. |
| `wordlist not found` | The path supplied to `-w` does not exist. | Check the path from the current working directory; use an absolute path if needed. |
| `No module named ...` | Dependencies were installed into a different Python environment. | Activate `.venv` and run `python -m pip install -r requirements.txt` using the same interpreter as the CLI. |
| No results from passive sources | crt.sh/network unavailable, no matching certificate records, or optional tools absent. | Check connectivity and try again later; install optional tools only if needed and in accordance with their documentation. |
| No active DNS results | Prefix list has no matches, DNS resolution is blocked, or DNS brute force was disabled. | Confirm authorization and network/DNS access; check the wordlist and whether `--no-brute` was supplied. |
| No live hosts | Hosts may not serve HTTP(S), may be unreachable, or a proxy/network issue may exist. | Check DNS and reachability independently; verify proxy syntax and inspect `live_hosts_detailed.txt`. |
| Optional tool is not used | The executable is not installed or is not on `PATH`. | Run `command -v TOOL_NAME` (Linux/macOS) or the appropriate executable lookup for your shell. Python fallbacks may be used. |
| Proxy connection errors | Proxy is unavailable or the address is malformed. | Confirm the proxy is listening and pass `127.0.0.1:8080` or a complete `http://` URL. |
| `dig` is unavailable | DNS utility is not installed; some fallback checks may not run. | Install `dig` using your OS package manager, or ensure `dnspython` is installed for Python DNS resolution. |
| Shell permission or interpreter error | Launcher is not executable or Bash is unavailable. | Run `chmod +x allfinder.sh`, then `./allfinder.sh ...`; otherwise invoke `python3 allfinder.py ...`. |
| A takeover signal appears | A CNAME matched a service fingerprint. | Treat it as a lead only; verify current DNS and provider state manually and only within authorized scope. |

When reporting a problem, include the command used with sensitive values redacted, operating system, Python version, expected and actual behavior, and sanitized error output. Do not post private target data, credentials, tokens, or unapproved assessment results.

## 🔐 Authorization and safe use

AllFinder is a dual-use reconnaissance tool. You are responsible for your use of it. Before running it:

1. Confirm that you own the target or have explicit, current authorization for the exact domains and activities involved.
2. Confirm that the authorization permits active DNS enumeration, HTTP(S) probing, proxy use, and takeover-oriented checks you intend to run.
3. Keep testing within the written scope and approved time window; use conservative limits and avoid unnecessary traffic.
4. Stop if the target is unstable, authorization is unclear, or unexpected sensitive information is exposed.
5. Protect reports and logs, which may contain sensitive infrastructure details.

**Disclaimer:** AllFinder is provided for lawful, authorized security assessment and educational use. The author and contributors are not responsible for misuse or for activity against targets without authorization. You are solely responsible for obtaining permission, complying with applicable laws and contracts, and any consequences of your use. Nothing in this README grants permission to test any system. The software is provided without warranty as described in the [MIT License](LICENSE).

## 🤝 Bug reports and contributions

- **Maintenance & bug reports:** Some things are being updated/upgraded regularly. Please report bugs or problems by [opening a GitHub issue](https://github.com/dntaskmehow/AllFinder/issues/new). Include a clear title and reproduction steps, expected vs. actual behavior, OS/Python versions, and sanitized logs; redact secrets and sensitive target details.
- **Updates:** Use GitHub’s **Watch** control on this repository to be notified about project updates, and check this README for the latest notes.
- **Support:** If AllFinder helped you, please leave a ⭐ and consider forking the repository.
- **Contributions:** Focused fixes, documentation improvements, and safe tests are welcome. Open a pull request with a concise description and validation notes; do not commit credentials, private target data, or sensitive reports.

## 🗂️ Project layout

```text
AllFinder/
├── README.md                 # Project landing page and usage guide
├── LICENSE                   # MIT License
├── allfinder.py              # Python CLI entry point
├── allfinder.sh              # Bash launcher
├── requirements.txt          # Python runtime dependencies
└── lib/
    ├── cli.py                # Argument parsing and CLI dispatch
    ├── engine.py             # Orchestrates the five workflow phases
    ├── passive.py            # crt.sh and optional passive tools
    ├── active.py             # Active DNS resolution and brute force
    ├── probe.py              # HTTP(S) probing and response metadata
    ├── takeover.py           # subzy / CNAME fingerprint checks
    ├── report.py             # Markdown summary generation
    ├── tui.py                # Rich terminal dashboard
    └── wordlists.py          # Built-in and file-based prefix loading
```

## 📄 License and disclaimer

Copyright © 2026 dntaskmehow. AllFinder is distributed under the [MIT License](LICENSE). The license permits use, copying, modification, merging, publication, distribution, sublicensing, and sale subject to its terms, including preservation of the copyright and permission notice. The software is provided **“as is,” without warranty of any kind**; see the full license text for details.

Use the project only on systems you own or are explicitly authorized to assess. The maintainer is not responsible for unauthorized use, damage, or other consequences arising from use of this software. You are responsible for your actions and for complying with applicable laws and agreements.
