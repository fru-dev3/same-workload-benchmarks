#!/bin/bash
# Install ToolJet CE 4.0.18 LTS as in the film. Ubuntu 24.04, Docker with the compose plugin.
set -e
mkdir -p ~/kettle-tooljet && cd ~/kettle-tooljet
B=https://raw.githubusercontent.com/ToolJet/ToolJet/v4.0.18-lts/deploy/docker
curl -fsSL -o docker-compose.yaml $B/docker-compose-db.yaml
curl -fsSL -o .env $B/.env.internal.example
curl -fsSLO $B/internal.sh && chmod +x internal.sh
mkdir postgres_data && ls -A

# Pin the versions and let only this machine reach port 80
sed -i 's|tooljet/tooljet-ce:latest|tooljet/tooljet-ce:v4.0.18-lts|; s|image: postgres:13$|image: postgres:13.23|; s|- 80:80|- "127.0.0.1:80:80"|' docker-compose.yaml
grep -n "image:\|80:80" docker-compose.yaml

# App address and telemetry off
sed -i 's|^TOOLJET_HOST=.*|TOOLJET_HOST=http://localhost|' .env
echo 'DISABLE_TOOLJET_TELEMETRY=true' >> .env

# Writes random secrets and database passwords into .env. Never show or share that file.
./internal.sh
docker compose up -d
