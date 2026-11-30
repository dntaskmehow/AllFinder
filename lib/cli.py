from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console

from .engine import run_allfinder
from .passive import normalize_domain, valid_host
from .tui import print_banner, run_tui

console = Console()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="AllFinder", add_help=False)
    p.add_argument("-h", "--help", action="store_true")
    p.add_argument("-d", "--domain", required=False, default="")
    p.add_argument("-w", "--wordlist", default="")
    p.add_argument("-p", "--proxy", default="")
    p.add_argument("-o", "--output", default="")
    p.add_argument("--tui", action="store_true", help="Rich live dashboard")
    p.add_argument("--no-external", action="store_true", help="Skip subfinder/assetfinder/findomain")
    p.add_argument("--no-brute", action="store_true", help="Skip active DNS brute")
    p.add_argument("--prefix-limit", type=int, default=0, help="Cap builtin prefix brute count")
    p.add_argument("--skip-takeover", action="store_true")
    p.add_argument("--json", action="store_true")
    return p


def _usage() -> None:
    console.print(
        """
[yellow]Usage:[/yellow] allfinder.py -d <domain> [-w wordlist] [-p proxy] [-o out] [--tui]

  -d   Root domain (required)
  -w   Wordlist for active DNS (optional; builtin vault prefixes if omitted)
  -p   HTTP proxy (127.0.0.1:8080)
  -o   Output directory
  --tui  Live Rich TUI

[d cyan]@dntaskmehow[/] — authorized targets only.
"""
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.help or not args.domain:
        if not args.domain:
            print_banner(console)
            console.print("[red]-d domain is mandatory[/red]")
        _usage()
        return 2 if not args.domain else 0

    domain = normalize_domain(args.domain)
    if not valid_host(domain):
        console.print(f"[red]invalid domain: {domain}[/red]")
        return 2

    wl = Path(args.wordlist).expanduser() if args.wordlist else None
    if wl and not wl.is_file():
        console.print(f"[red]wordlist not found: {wl}[/red]")
        return 1
    out = Path(args.output).expanduser() if args.output else None
    proxy = args.proxy.strip() or None

    if args.tui:
        report = run_tui(domain=domain, wordlist=wl, proxy=proxy, out_dir=out, console=console)
    else:
        print_banner(console)
        report = run_allfinder(
            domain,
            wordlist=wl,
            proxy=proxy,
            out_dir=out,
            use_external_passive=not args.no_external,
            always_brute=not args.no_brute,
            prefix_limit=args.prefix_limit,
            skip_takeover=args.skip_takeover,
            on_progress=lambda ph, lb, dt: console.print(f"[cyan][{ph}/5][/cyan] {lb}: {dt}"),
        )
        console.print(
            f"[green]AllFinder complete[/green] · subs={report.total_raw} live={report.live_count} → {report.out_dir}"
        )

    if args.json:
        import json
        from dataclasses import asdict

        console.print_json(data=asdict(report))
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())