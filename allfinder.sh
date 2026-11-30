#!/usr/bin/env bash
# allfinder.sh - Advanced Autonomous Subdomain Enumeration & Asset Intelligence Engine
# Delegates to Python engine (crt.sh + tools + TUI). @dntaskmehow

set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
PURPLE='\033[0;35m'
NC='\033[0m'

print_banner() {
    echo -e "${PURPLE}"
    echo "=================================================="
    echo "     ALLFINDER : ADVANCED RECON ENGINE            "
    echo "     @dntaskmehow · vault1x10111                  "
    echo "=================================================="
    echo -e "${NC}"
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
    print_banner
    exec python3 "$ROOT/allfinder.py" --help
fi

# Forward all flags to Python (supports --tui and native crt.sh fallbacks)
if [[ $# -eq 0 ]]; then
    echo -e "${RED}[-] Error: Target domain (-d) is mandatory.${NC}"
    echo -e "${YELLOW}Usage:${NC} $0 -d example.com [-w wordlist] [-p proxy] [-o out] [--tui]"
    exit 1
fi

print_banner
exec python3 "$ROOT/allfinder.py" "$@"