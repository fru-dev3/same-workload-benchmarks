#!/usr/bin/env bash
# Removes Portainer and its settings. The settings cannot be recovered afterwards.
docker rm -f portainer
docker volume rm portainer_data
