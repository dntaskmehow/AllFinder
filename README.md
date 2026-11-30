# AllFinder

**Advanced autonomous subdomain enumeration & asset intelligence** — @dntaskmehow

Canonical path: `master/allfinder/` in [vault1x10111](https://github.com/dntaskmehow/vault1x10111).

## Five phases

| Phase | What it does |
|-------|----------------|
| 1 | Passive harvest — **crt.sh** (always) + optional **subfinder**, **assetfinder**, **findomain** |
| 2 | Active DNS — **gobuster** / **puredns** if installed, else **Python DNS brute** (vault `09_subdomain_prefixes.txt`) |
| 3 | Live probe — **ProjectDiscovery httpx** if installed, else **async Python httpx** (status, title, server) |
| 4 | Takeover — **subzy** if installed, else **dig CNAME** fingerprint fallback |
| 5 | Summary — `recon_summary.md`, `allfinder_report.json`, artifact txt files |

## Quick start

```bash
cd master/allfinder
pip install -r requirements.txt
chmod +x allfinder.sh

./allfinder.sh -d example.com --tui
python3 allfinder.py -d example.com -o ./AllFinder_Results_example.com
python3 allfinder.py -d example.com -w /path/to/subdomains.txt -p 127.0.0.1:8080
```

## Outputs

- `all_unfiltered_subdomains.txt`
- `passive_unique.txt` / `sub_crtsh.txt`
- `active_cleaned.txt`
- `live_hosts_clean.txt` / `live_hosts_detailed.txt`
- `takeovers.json` / `cname_mappings.txt`
- `recon_summary.md`

## Responsible use

Use only on domains you own or are **explicitly authorized** to test. Passive CT data is public; active DNS and HTTP probing still require permission.

## Handoff to Tophat

Feed live URLs from `live_hosts_clean.txt` into Tophat on authorized scopes:

```bash
python3 ../tophat/tophat.py -u 'https://api.target.tld/' --shark --dump-dir ./tophat_evidence
```