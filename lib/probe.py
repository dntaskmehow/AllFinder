from __future__ import annotations

import asyncio
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import httpx

from .passive import normalize_domain

TITLE_RE = re.compile(r"<title[^>]*>([^<]{1,200})", re.I)


@dataclass
class LiveHost:
    url: str
    host: str
    status: int
    title: str
    server: str
    length: int


def _probe_pd_httpx(hosts: list[str], out_detailed: Path, proxy: str | None) -> list[LiveHost]:
    if not shutil.which("httpx"):
        return []
    proc = subprocess.Popen(
        [
            "httpx",
            "-silent",
            "-status-code",
            "-title",
            "-location",
            "-content-length",
            "-server",
            *(["-http-proxy", f"http://{proxy}"] if proxy else []),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    assert proc.stdin and proc.stdout
    proc.stdin.write("\n".join(hosts) + "\n")
    proc.stdin.close()
    lines = proc.stdout.read().splitlines()
    proc.wait(timeout=600)
    lives: list[LiveHost] = []
    detailed: list[str] = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        detailed.append(ln)
        url = ln.split()[0]
        status = 0
        for part in ln.split():
            if part.startswith("[") and part.endswith("]") and part[1:-1].isdigit():
                status = int(part[1:-1])
        lives.append(
            LiveHost(url=url, host=url.split("//")[-1].split("/")[0], status=status, title="", server="", length=0)
        )
    out_detailed.write_text("\n".join(detailed) + "\n", encoding="utf-8")
    return lives


async def _probe_py_one(host: str, proxy: str | None, client: httpx.AsyncClient) -> LiveHost | None:
    host = host.strip().lower()
    if not host or " " in host:
        return None
    for scheme in ("https", "http"):
        url = f"{scheme}://{host}"
        try:
            r = await client.get(url, follow_redirects=True)
            title = ""
            m = TITLE_RE.search(r.text[:8000])
            if m:
                title = m.group(1).strip()[:120]
            return LiveHost(
                url=str(r.url),
                host=host,
                status=r.status_code,
                title=title,
                server=r.headers.get("server", "")[:80],
                length=len(r.content),
            )
        except httpx.HTTPError:
            continue
    return None


async def _probe_py_batch(hosts: list[str], proxy: str | None, concurrency: int = 25) -> list[LiveHost]:
    kw: dict = {"timeout": 12.0, "follow_redirects": True, "verify": False}
    if proxy:
        kw["proxy"] = f"http://{proxy}" if "://" not in proxy else proxy
    sem = asyncio.Semaphore(concurrency)
    lives: list[LiveHost] = []

    async with httpx.AsyncClient(**kw) as client:

        async def wrapped(h: str) -> None:
            async with sem:
                row = await _probe_py_one(h, proxy, client)
                if row:
                    lives.append(row)

        await asyncio.gather(*(wrapped(h) for h in hosts))

    return lives


def phase_probe(hosts: list[str], out_dir: Path, *, proxy: str | None) -> list[LiveHost]:
    out_dir.mkdir(parents=True, exist_ok=True)
    uniques = sorted({normalize_domain(h) if "." in h and not h.startswith("http") else h for h in hosts})
    fqdn_hosts = []
    for h in uniques:
        if h.startswith("http"):
            fqdn_hosts.append(h)
        else:
            fqdn_hosts.append(h)

    if shutil.which("httpx"):
        lives = _probe_pd_httpx(fqdn_hosts, out_dir / "live_hosts_detailed.txt", proxy)
    else:
        lives = asyncio.run(_probe_py_batch(fqdn_hosts, proxy))
        detailed = [
            f"{x.url} [{x.status}] [{x.length}] [{x.server}] {x.title}" for x in lives
        ]
        (out_dir / "live_hosts_detailed.txt").write_text("\n".join(detailed) + "\n", encoding="utf-8")

    clean = [x.url for x in lives]
    (out_dir / "live_hosts_clean.txt").write_text("\n".join(clean) + "\n", encoding="utf-8")
    return lives