#!/usr/bin/env bash
# script: department entrypoint that refreshes json from script_src.
# Swap this for any shell/Make/Python entry your org prefers.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PERF_REVIEW_PACKAGE="$ROOT"

python3 "$ROOT/scripts/fetch_evidence.py"
