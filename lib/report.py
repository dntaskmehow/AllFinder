from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .probe import LiveHost


def write_summary(
    out_dir: Path,
    *,
    domain: str,
    total_raw: int,
    passive_count: int,
    active_count: int,
    live_hosts: list[LiveHost],
    takeover_count: int,
) -> Path:
    path = out_dir / "recon_summary.md"
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    live_n = len(live_hosts)
    body = f"""# AllFinder Reconnaissance Executive Summary

- **Target domain:** {domain}
- **Attribution:** @dntaskmehow
- **Total unique subdomains:** {total_raw}
- **Passive harvest:** {passive_count}
- **Active DNS hits:** {active_count}
- **Live HTTP(S) hosts:** {live_n}
- **Takeover/CNAME signals:** {takeover_count}
- **Timestamp:** {ts}

## Artifact files

1. `all_unfiltered_subdomains.txt` — compiled subdomain list
2. `passive_unique.txt` — passive-only merge
3. `active_cleaned.txt` — active DNS brute results
4. `live_hosts_clean.txt` — live URLs
5. `live_hosts_detailed.txt` — status, title, server metadata
6. `takeovers.json` / `cname_mappings.txt` — takeover analysis
7. `allfinder_report.json` — machine-readable full report

## Handoff to Tophat

```bash
# Example: probe a discovered API host (authorized targets only)
python3 master/tophat/tophat.py -u 'https://TARGET/' --shark --dump-dir ./tophat_evidence
```

Use only on systems you own or are explicitly authorized to test.
"""
    path.write_text(body, encoding="utf-8")
    return path