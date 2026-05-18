#!/usr/bin/env bash
# Start der Web-App (lokal, Port 5055).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
python -m app
