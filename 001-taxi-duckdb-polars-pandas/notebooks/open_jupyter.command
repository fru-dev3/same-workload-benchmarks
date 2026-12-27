#!/bin/zsh
# Double-click to open the taxi showdown notebook in JupyterLab (browser opens by itself).
cd "$(dirname "$0")"
JUPYTER="${JUPYTER_BIN:-jupyter}"
[ -x ../../.venv/bin/jupyter ] && JUPYTER=../../.venv/bin/jupyter
exec "$JUPYTER" lab taxi_showdown.ipynb
