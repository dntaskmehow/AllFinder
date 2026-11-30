from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

DANGLING_HINTS = (
    "github.io",
    "herokuapp.com",
    "azurewebsites.net",
    "cloudfront.net",
    "s3.amazonaws.com",
    "fastly.net",
    "shopify.com",
    "pages.dev",
    "netlify.app",
    "vercel.app",
    "bitbucket.io",
    "ghost.io",
    "helpjuice.com",
    "helpscoutdocs.com",
    "pingdom.com",
    "readme.io",
    "surge.sh",
    "tumblr.com",
    "unbounce.com",
    "uservoice.com",
    "wordpress.com",
    "zendesk.com",
)


def _cname_via_dig(host: str) -> str:
    try:
        proc = subprocess.run(
            ["dig", "+short", "CNAME", host],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        return (proc.stdout or "").strip().lower()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def phase_takeover(hosts: list[str], out_dir: Path) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = out_dir / "takeover_targets.txt"
    cname_map = out_dir / "cname_mappings.txt"
    takeover_json = out_dir / "takeovers.json"
    findings: list[dict[str, str]] = []
    lines: list[str] = []

    if shutil.which("subzy"):
        lst = out_dir / "_subzy_input.txt"
        lst.write_text("\n".join(hosts) + "\n", encoding="utf-8")
        subprocess.run(
            ["subzy", "run", "--targets", str(lst), "--output", str(takeover_json)],
            capture_output=True,
            timeout=900,
            check=False,
        )
        if takeover_json.is_file():
            try:
                findings = json.loads(takeover_json.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                findings = []
        return {"tool": "subzy", "findings": findings, "cname_lines": lines}

    risky_hosts: list[str] = []
    for host in hosts:
        if host.startswith("http"):
            host = host.split("//", 1)[-1].split("/")[0]
        cname = _cname_via_dig(host)
        if cname:
            lines.append(f"{host} -> CNAME: {cname}")
            if any(h in cname for h in DANGLING_HINTS):
                findings.append({"subdomain": host, "cname": cname, "risk": "review_takeover"})
                risky_hosts.append(host)

    if risky_hosts:
        targets.write_text("\n".join(sorted(set(risky_hosts))) + "\n", encoding="utf-8")
    cname_map.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    takeover_json.write_text(json.dumps(findings, indent=2), encoding="utf-8")
    return {"tool": "dig_fallback", "findings": findings, "cname_lines": lines}