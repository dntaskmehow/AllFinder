from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text

from .engine import AllFinderReport, run_allfinder


def print_banner(console: Console) -> None:
    art = Text.assemble(
        ("═" * 50 + "\n", "bright_magenta"),
        ("     ALLFINDER : ADVANCED RECON ENGINE\n", "bold white"),
        ("     @dntaskmehow · inspect · map · handoff\n", "cyan"),
        ("═" * 50, "bright_magenta"),
    )
    console.print(Panel(art, border_style="bright_magenta"))


def run_tui(
    *,
    domain: str,
    wordlist: Path | None,
    proxy: str | None,
    out_dir: Path | None,
    console: Console | None = None,
) -> AllFinderReport:
    c = console or Console()
    print_banner(c)
    log_lines: list[str] = []
    progress = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40),
        TextColumn("{task.completed}/5"),
        TimeElapsedColumn(),
        console=c,
    )
    task_id = progress.add_task("AllFinder", total=5)
    layout = Layout()
    layout.split_column(Layout(name="progress", size=3), Layout(name="log"))
    layout["progress"].update(Panel(progress, title="Phases", border_style="cyan"))

    phase_labels = {
        1: "Passive harvest",
        2: "Active DNS",
        3: "Live probe",
        4: "Takeover",
        5: "Summary",
    }

    def on_progress(phase: int, label: str, detail: str) -> None:
        log_lines.append(f"[{phase}/5] {label}: {detail}")
        if len(log_lines) > 18:
            log_lines.pop(0)
        progress.update(task_id, completed=phase, description=phase_labels.get(phase, label))
        tbl = Table.grid(expand=True)
        for ln in log_lines[-12:]:
            tbl.add_row(ln)
        layout["log"].update(Panel(tbl, title="Event log", border_style="dim"))

    report: AllFinderReport | None = None
    with Live(layout, console=c, refresh_per_second=8):
        report = run_allfinder(
            domain,
            wordlist=wordlist,
            proxy=proxy,
            out_dir=out_dir,
            on_progress=on_progress,
        )
        progress.update(task_id, completed=5, description="Done")

    assert report is not None
    results = Table(title="AllFinder results", border_style="green")
    results.add_column("Metric", style="cyan")
    results.add_column("Value", style="white")
    results.add_row("Domain", report.domain)
    results.add_row("Subdomains", str(report.total_raw))
    results.add_row("Live hosts", str(report.live_count))
    results.add_row("Takeover signals", str(report.takeover_signals))
    results.add_row("Output", report.out_dir)
    c.print(results)
    if report.live_hosts:
        live_tbl = Table(title="Live hosts (preview)", border_style="blue")
        live_tbl.add_column("URL")
        live_tbl.add_column("Status")
        live_tbl.add_column("Title")
        for row in report.live_hosts[:15]:
            live_tbl.add_row(row.get("url", ""), str(row.get("status", "")), row.get("title", "")[:50])
        c.print(live_tbl)
    c.print(f"[green]Executive summary:[/green] {Path(report.out_dir) / 'recon_summary.md'}")
    return report