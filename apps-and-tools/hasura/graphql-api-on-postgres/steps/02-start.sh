#!/bin/bash
# Run from this folder: sh steps/02-start.sh
# Makes two random secrets in .env (keeps an existing .env), then starts both containers.
set -e
if [ ! -f .env ]; then
  (umask 077; printf 'PG_PASSWORD=%s\nHASURA_ADMIN_SECRET=%s\n' "$(openssl rand -hex 16)" "$(openssl rand -hex 24)" > .env)
fi
docker compose up -d
echo "Console: http://localhost:8080/console (the admin secret is in .env, keep it private)"
