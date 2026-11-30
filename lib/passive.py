from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import httpx

DOMAIN_RE = re.compile(r"^[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?)+$", re.I)


def normalize_domain(domain: str) -> str:
    d = domain.strip().lower().removeprefix("http://").removeprefix("https://").split("/")[0]
    if d.startswith("*."):
        d = d[2:]
    return d


def valid_host(host: str, root: str = "") -> bool:
    h = host.strip().lower()
    if not h or " " in h or len(h) > 253:
        return False
    if root and not (h == root or h.endswith("." + root)):
        return False
    return "." in h and bool(DOMAIN_RE.match(h) or h.replace("_", "").replace("-", "").replace(".", "").isalnum())


def _run_lines(cmd: list[str], timeout: float = 300.0) -> list[str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode not in (0, 1):
            return []
        return [ln.strip() for ln in (proc.stdout or "").splitlines() if ln.strip()]
    except (OSError, subprocess.TimeoutExpired):
        return []


def harvest_crtsh(domain: str, *, timeout: float = 45.0) -> list[str]:
    """Certificate Transparency (crt.sh) — no API key."""
    domain = normalize_domain(domain)
    found: set[str] = set()
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            r = client.get(url)
            if r.status_code != 200:
                return []
            data = r.json()
            if not isinstance(data, list):
                return []
            for row in data:
                name = str(row.get("name_value", ""))
                for part in name.replace("\n", " ").split():
                    part = part.strip().lower().removeprefix("*.")
                    if part.endswith("." + domain) or part == domain:
                        if valid_host(part, domain):
                            found.add(part)
    except (httpx.HTTPError, json.JSONDecodeError, ValueError):
        return []
    return sorted(found)


def harvest_subfinder(domain: str, out: Path) -> list[str]:
    if not shutil.which("subfinder"):
        out.write_text("", encoding="utf-8")
        return []
    lines = _run_lines(["subfinder", "-d", normalize_domain(domain), "-silent"])
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return lines


def harvest_assetfinder(domain: str, out: Path) -> list[str]:
    if not shutil.which("assetfinder"):
        out.write_text("", encoding="utf-8")
        return []
    lines = _run_lines(["assetfinder", "--subs-only", normalize_domain(domain)])
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return lines


def harvest_findomain(domain: str, out: Path) -> list[str]:
    if not shutil.which("findomain"):
        out.write_text("", encoding="utf-8")
        return []
    lines = _run_lines(["findomain", "-t", normalize_domain(domain), "-q"])
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return lines


def phase_passive(domain: str, out_dir: Path, *, use_tools: bool = True) -> dict[str, list[str]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    sources: dict[str, list[str]] = {}
    sources["crtsh"] = harvest_crtsh(domain)
    (out_dir / "sub_crtsh.txt").write_text("\n".join(sources["crtsh"]) + "\n", encoding="utf-8")

    if use_tools:
        sources["subfinder"] = harvest_subfinder(domain, out_dir / "sub_subfinder.txt")
        sources["assetfinder"] = harvest_assetfinder(domain, out_dir / "sub_assetfinder.txt")
        sources["findomain"] = harvest_findomain(domain, out_dir / "sub_findomain.txt")
    else:
        for name in ("subfinder", "assetfinder", "findomain"):
            (out_dir / f"sub_{name}.txt").write_text("", encoding="utf-8")
            sources[name] = []

    merged: set[str] = set()
    for vals in sources.values():
        merged.update(v.lower() for v in vals if valid_host(v, domain))
    passive = sorted(merged)
    (out_dir / "passive_unique.txt").write_text("\n".join(passive) + "\n", encoding="utf-8")
    sources["_merged"] = passive
    return sources