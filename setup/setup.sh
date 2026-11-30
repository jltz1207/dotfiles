#!/bin/sh
# WSL / macOS / Linux wrapper for setup.py. Dry-run by default; pass --apply to write.
# Usage: sh setup/setup.sh [--apply] [extra setup.py args]
set -e
exec python3 "$(dirname "$0")/setup.py" "$@"
