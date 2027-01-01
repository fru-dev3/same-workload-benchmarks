#!/bin/zsh
# Double-click to open the DuckDB Local UI on the taxi views (browser opens by itself).
cd "$(dirname "$0")/.."
DUCKDB="${DUCKDB_BIN:-duckdb}"
[ -x ../tools/duckdb-1.5.6/duckdb ] && DUCKDB=../tools/duckdb-1.5.6/duckdb
[ -f notebooks/taxi.duckdb ] || "$DUCKDB" notebooks/taxi.duckdb < notebooks/duckdb_ui_setup.sql
exec "$DUCKDB" -ui notebooks/taxi.duckdb
