#!/bin/bash
# Written for this folder (the film's own init script was not kept).
# Creates the two databases and two users that compose.yaml and the seed file expect.
set -e
psql -v ON_ERROR_STOP=1 -v app_pass="$MB_APP_PASS" -v reader_pass="$READER_PASS" --username "${POSTGRES_USER:-postgres}" --dbname postgres <<'SQL'
CREATE ROLE metabase_app LOGIN PASSWORD :'app_pass';
CREATE DATABASE metabase_app OWNER metabase_app;
CREATE ROLE metabase_reader LOGIN PASSWORD :'reader_pass';
CREATE DATABASE kettle_ridge;
GRANT CONNECT ON DATABASE kettle_ridge TO metabase_reader;
SQL
