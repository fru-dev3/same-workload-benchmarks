# marimo vs JupyterLab: same data, same four tasks

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --filter=blob:none --sparse https://github.com/fru-dev3/frudevplus.git
cd frudevplus
git sparse-checkout set apps-and-tools/marimo/marimo-vs-jupyterlab
cd apps-and-tools/marimo/marimo-vs-jupyterlab
```

Companion files for the video "marimo vs JupyterLab: Same Data, Same Four Tasks, Measured". Kettle Ridge is a made-up company and all data is made up.

## What is in this folder

| File | What it is |
|---|---|
| `data/kettle_ridge_returns.csv` | Twelve rows of product returns |
| `code/marimo_returns.py` | The marimo notebook |
| `code/jupyter_cells_reference.py` | The four cells to paste into a JupyterLab notebook |
| `answer-key.md` | The numbers you should get |

## Install

Filmed with Python 3.12, marimo 0.26.1 and JupyterLab 4.7.0. Newer versions may look different.

```bash
mkdir work
cp data/kettle_ridge_returns.csv code/marimo_returns.py code/jupyter_cells_reference.py work/
cd work
python3 -m venv .venv
source .venv/bin/activate
pip install marimo jupyterlab pandas matplotlib ipywidgets
```

## Open both

In two terminal tabs, each in the `work` folder with the environment active:

```bash
jupyter lab
```

```bash
marimo edit marimo_returns.py
```

In JupyterLab, make a new notebook named `jupyter_returns.ipynb` and paste the four cells from `jupyter_cells_reference.py`, one per cell.

## The four tasks

1. **Load and summarize.** Run the notebook in each tool.
2. **Change one threshold.** Set `min_return_days` from 30 to 45 and run only the first cell. marimo updates the cells that depend on it. In JupyterLab, run cells 2 and 3 yourself.
3. **Live slider.** Drag the return-rate slider from 12 to 15 to 16 percent.
4. **Commit a one-line edit.** With 45 saved and both notebooks run and saved, commit them. Then change 45 back to 30, run, save, and compare:

```bash
git init
git add marimo_returns.py jupyter_returns.ipynb
git commit -m "threshold 45"
# now change 45 back to 30 in both notebooks, run and save them
git diff --stat
```

## Share as an app

```bash
marimo run marimo_returns.py
```

It opens a read-only web app with the code hidden and the slider live. JupyterLab has no built-in app mode; use a tool such as [Voilà](https://voila.readthedocs.io), or export.

## Docs

- marimo: https://docs.marimo.io
- JupyterLab: https://jupyterlab.readthedocs.io
