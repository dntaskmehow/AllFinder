from __future__ import annotations

import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import dns.resolver

    HAS_DNS = True
except ImportError:
    HAS_DNS = False

from .passive import normalize_domain
from .wordlists import load_prefixes


def _resolve_one(fqdn: str) -> str | None:
    if HAS_DNS:
        try:
            dns.resolver.resolve(fqdn, "A", lifetime=3.0)
            return fqdn.lower()
        except Exception:
            return None
    try:
        proc = subprocess.run(
            ["dig", "+short", "A", fqdn],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.stdout and proc.stdout.strip():
            return fqdn.lower()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def _brute_python(domain: str, prefixes: list[str], *, workers: int = 40) -> list[str]:
    domain = normalize_domain(domain)
    found: list[str] = []

    def task(pre: str) -> str | None:
        fqdn = f"{pre.strip().lower()}.{domain}"
        return _resolve_one(fqdn)

    with ThreadPoolExecutor(max_workers=min(workers, 80)) as pool:
        for res in pool.map(task, prefixes):
            if res:
                found.append(res)
    return sorted(set(found))


def _brute_gobuster(domain: str, wordlist: Path, out: Path) -> list[str]:
    domain = normalize_domain(domain)
    proc = subprocess.run(
        [
            "gobuster",
            "dns",
            "-d",
            domain,
            "-w",
            str(wordlist),
            "-t",
            "50",
            "--quiet",
            "--no-color",
        ],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    lines = []
    for ln in (proc.stdout or "").splitlines():
        ln = ln.strip()
        if not ln:
            continue
        token = ln.split()[-1].lower()
        if "." in token:
            lines.append(token)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return lines


def _brute_puredns(domain: str, wordlist: Path, out: Path) -> list[str]:
    domain = normalize_domain(domain)
    proc = subprocess.run(
        ["puredns", "bruteforce", str(wordlist), domain, "--quiet"],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    lines = [ln.strip().lower() for ln in (proc.stdout or "").splitlines() if ln.strip()]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return lines


def phase_active(
    domain: str,
    out_dir: Path,
    *,
    wordlist: Path | None,
    use_builtin: bool = True,
    prefix_limit: int = 0,
) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    active: list[str] = []
    prefixes = load_prefixes(wordlist if wordlist and wordlist.is_file() else None, limit=prefix_limit)
    if not prefixes and wordlist is None and not use_builtin:
        return active

    if wordlist and wordlist.is_file() and shutil.which("gobuster"):
        active = _brute_gobuster(domain, wordlist, out_dir / "sub_gobuster.txt")
        cleaned = active
        (out_dir / "active_cleaned.txt").write_text("\n".join(cleaned) + "\n", encoding="utf-8")
    elif wordlist and wordlist.is_file() and shutil.which("puredns"):
        active = _brute_puredns(domain, wordlist, out_dir / "active_cleaned.txt")
    else:
        active = _brute_python(domain, prefixes)
        (out_dir / "active_cleaned.txt").write_text("\n".join(active) + "\n", encoding="utf-8")
        (out_dir / "sub_python_dns.txt").write_text("\n".join(active) + "\n", encoding="utf-8")
    return active