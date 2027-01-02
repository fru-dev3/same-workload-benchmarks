#!/bin/bash
# Ubuntu 24.04. Install Docker and the tools used here. Log out and in afterwards.
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2 openssl curl
sudo usermod -aG docker "$USER"
