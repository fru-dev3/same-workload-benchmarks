#!/usr/bin/env bash
# Portainer Community Edition, pinned, reachable from this machine only.
docker run --rm hello-world
docker volume create portainer_data
docker run -d --name portainer --restart=always -p 127.0.0.1:9443:9443 -v /var/run/docker.sock:/var/run/docker.sock -v portainer_data:/data portainer/portainer-ce:2.45.6
docker ps
