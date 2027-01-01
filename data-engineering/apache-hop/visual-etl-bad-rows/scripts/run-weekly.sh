#!/usr/bin/env bash
set -euo pipefail

# Example wrapper script for scheduling weekly-refunds.hwf via cron or systemd.
# Crontab example (Mondays at 06:00):
#   0 6 * * 1 /path/to/kettle-ridge-etl/scripts/run-weekly.sh

HOP_HOME="${HOP_HOME:-$HOME/apps/hop}"
PROJECT_HOME="${PROJECT_HOME:-$HOME/kettle-ridge-etl}"

mkdir -p "$PROJECT_HOME/out"

"$HOP_HOME/hop-run.sh" \
  -j kettle-ridge-etl \
  -r local \
  -f "$PROJECT_HOME/weekly-refunds.hwf" \
  -l BASIC \
  -lf "$PROJECT_HOME/out/weekly.log"
