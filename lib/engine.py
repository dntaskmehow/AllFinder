from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

from .active import phase_active
from .passive import normalize_domain, phase_passive, valid_host
from .probe import LiveHost, phase_probe
from .report import write_summary
from .takeover import phase_takeover

ProgressFn = Callable[[int, str, str], None]


@dataclass
class AllFinderReport:
    domain: str
    out_dir: str
    passive_count: int = 0
    active_count: int = 0
    total_raw: int = 0
    live_count: int = 0
    takeover_signals: int = 0
    live_hosts: list[dict] = field(default_factory=list)
    phases: list[dict] = field(default_factory=list)
    ok: bool = False


def default_out_dir(domain: str, base: Path | None) -> Path:
    if base:
        return base
    safe = domain.replace(":", "_").replace("/", "_")
    return Path(f"AllFinder_Results_{safe}")


def run_allfinder(
    domain: str,
    *,
    wordlist: Path | None = None,
    proxy: str | None = None,
    out_dir: Path | None = None,
    use_external_passive: bool = True,
    always_brute: bool = True,
    prefix_limit: int = 0,
    skip_takeover: bool = False,
    on_progress: ProgressFn | None = None,
) -> AllFinderReport:
    domain = normalize_domain(domain)
    if not valid_host(domain):
        raise ValueError(f"invalid domain: {domain!r}")

    root = default_out_dir(domain, out_dir)
    root.mkdir(parents=True, exist_ok=True)
    report = AllFinderReport(domain=domain, out_dir=str(root.resolve()))

    def prog(phase: int, label: str, detail: str) -> None:
        report.phases.append({"phase": phase, "label": label, "detail": detail})
        if on_progress:
            on_progress(phase, label, detail)

    # Phase 1
    prog(1, "Passive harvest", "crt.sh + optional subfinder/assetfinder/findomain")
    passive_src = phase_passive(domain, root, use_tools=use_external_passive)
    passive = passive_src.get("_merged", [])
    report.passive_count = len(passive)

    # Phase 2
    prog(2, "Active DNS", "builtin prefixes and/or wordlist brute")
    active: list[str] = []
    if wordlist or always_brute:
        active = phase_active(
            domain,
            root,
            wordlist=wordlist,
            use_builtin=wordlist is None,
            prefix_limit=prefix_limit,
        )
    report.active_count = len(active)

    merged = sorted(set(passive) | set(active) | {domain, f"www.{domain}"})
    (root / "all_unfiltered_subdomains.txt").write_text("\n".join(merged) + "\n", encoding="utf-8")
    report.total_raw = len(merged)
    prog(2, "Merged candidates", f"{report.total_raw} subdomains")

    # Phase 3
    prog(3, "Live probe", "httpx CLI or Python httpx metadata")
    lives: list[LiveHost] = phase_probe(merged, root, proxy=proxy)
    report.live_count = len(lives)
    report.live_hosts = [asdict(x) for x in lives]

    # Phase 4
    takeover_n = 0
    if not skip_takeover:
        prog(4, "Takeover scan", "subzy or CNAME fingerprint fallback")
        tk = phase_takeover(merged, root)
        findings = tk.get("findings") or []
        takeover_n = len(findings) if isinstance(findings, list) else 0
    report.takeover_signals = takeover_n

    # Phase 5
    prog(5, "Summary", "recon_summary.md + JSON")
    write_summary(
        root,
        domain=domain,
        total_raw=report.total_raw,
        passive_count=report.passive_count,
        active_count=report.active_count,
        live_hosts=lives,
        takeover_count=takeover_n,
    )
    (root / "allfinder_report.json").write_text(
        json.dumps(asdict(report), indent=2),
        encoding="utf-8",
    )
    report.ok = report.total_raw > 0
    prog(5, "Complete", str(root))
    return report