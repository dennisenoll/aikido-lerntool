#!/usr/bin/env bash
# Start der CLI.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
python -m cli.main
