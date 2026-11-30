from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_PREFIXES = (
    ROOT / "docs" / "generated" / "toolkit_wordlists" / "09_subdomain_prefixes.txt"
)


def load_prefixes(path: Path | None, *, limit: int = 0) -> list[str]:
    src = path if path and path.is_file() else DEFAULT_PREFIXES
    if not src.is_file():
        return _builtin_fallback()
    out: list[str] = []
    for line in src.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip().lower()
        if not line or line.startswith("#"):
            continue
        out.append(line)
        if limit and len(out) >= limit:
            break
    return out


def _builtin_fallback() -> list[str]:
    return [
        "www",
        "api",
        "app",
        "dev",
        "staging",
        "stage",
        "test",
        "admin",
        "mail",
        "cdn",
        "static",
        "assets",
        "portal",
        "vpn",
        "git",
        "jenkins",
        "grafana",
    ]