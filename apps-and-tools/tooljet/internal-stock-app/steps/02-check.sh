#!/bin/bash
# Are the three containers up and has ToolJet started?
cd ~/kettle-tooljet
docker compose ps --format 'table {{.Name}}\t{{.Image}}\t{{.Status}}'
docker compose logs tooljet | grep -o 'Nest application successfully started' | tail -1
docker stats --no-stream
