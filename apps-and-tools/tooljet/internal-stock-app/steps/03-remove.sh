#!/bin/bash
# Removes the containers, their volumes, the install folder and ALL data in it.
# In the film these lines are shown but not run.
cd ~/kettle-tooljet || exit 1
docker compose down -v
cd ~ && sudo rm -rf ~/kettle-tooljet
