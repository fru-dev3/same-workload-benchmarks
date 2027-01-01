# Gemini and Google for Life Sciences (Free): Citation Check and Single-Cell QC

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/ai-assistants/gemini/life-sciences-citations-qc
```

Companion code, prompts, notebook, and answer key for the tutorial "Gemini and Google for Life Sciences, Free: Deep Research, Scholar Labs and a Colab Single-Cell QC".

Not medical advice. Research help on public mouse data only; no patient data is used.

## What is in this folder

- `notebooks/check.ipynb`: Reference Jupyter notebook that checks plain-chat DOIs via Crossref and OpenAlex, then runs mouse single-cell RNA-seq mitochondrial QC in Scanpy and plots the fixed 8% vs data-based (median + 3 MAD) histogram.
- `code/cite_check.py`: Standalone Python script to verify DOIs against Crossref and fetch abstracts from OpenAlex.
- `code/qc_check.py`: Standalone Python script reproducing the Scanpy mitochondrial QC check.
- `data/README.md`: Dataset details, license (CC BY 4.0), and download command.
- `prompts/`: Exact prompts used in plain Gemini chat, Deep Research, Google Scholar Labs, and Gemini in Google Colab.
- `answer-key.md`: Measured reference counts, citation check results, and Colab comparison.

## Quick start

```bash
pip install -r requirements.txt
curl -L -o mouse-stroma.h5ad https://datasets.cellxgene.cziscience.com/41752470-e014-4f5b-a2a9-65aa06c66a98.h5ad
python3 code/cite_check.py
python3 code/qc_check.py
```

To run the notebook instead:

```bash
jupyter lab notebooks/check.ipynb
```

Place `mouse-stroma.h5ad` in the same folder where you launch the script or notebook.
