#!/bin/zsh
# Double-click to open the taxi showdown notebook in JupyterLab (browser opens by itself).
# Starts in the dark theme. Set JUPYTER_THEME="JupyterLab Light" for the light one.
cd "$(dirname "$0")"
JUPYTER="${JUPYTER_BIN:-jupyter}"
[ -x ../../.venv/bin/jupyter ] && JUPYTER=../../.venv/bin/jupyter
export JUPYTERLAB_SETTINGS_DIR="$PWD/.jupyter-settings"
mkdir -p "$JUPYTERLAB_SETTINGS_DIR/@jupyterlab/apputils-extension"
printf '{"theme": "%s"}\n' "${JUPYTER_THEME:-JupyterLab Dark}" \
  > "$JUPYTERLAB_SETTINGS_DIR/@jupyterlab/apputils-extension/themes.jupyterlab-settings"
exec "$JUPYTER" lab taxi_showdown.ipynb
