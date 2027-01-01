# Answer Key: Gemini and Google for Life Sciences (Free)

Core question across all tools:
> In mouse single-cell RNA-seq QC, what mitochondrial read cutoff is common, and when is it too strict? (Deep Research: cite the papers with DOIs.)

## 1. Reference Notebook (`notebooks/check.ipynb` / `code/qc_check.py`)

Dataset: Mouse prostate stromal cells, CZ CELLxGENE Discover, 1,647 cells, CC BY 4.0, raw counts (`.raw`), Scanpy (`mt-` prefix on `var["feature_name"]`).

- **Mitochondrial genes detected:** 13
- **Median mitochondrial share per cell:** `6.76%`
- **Data-based cutoff (`median + 3 MAD`):** `12.35%`
  - Flags: `117` cells (`7.1%`)
  - Keeps: `1,530` of `1,647` cells (`92.9%`)
- **Fixed `8%` cutoff:**
  - Flags: `558` cells (`33.9%`)
  - Keeps: `1,089` of `1,647` cells (`66.1%`)

## 2. Measured Tool Results (Free Plan, Single Run Each)

### Plain Chat (signed out)
- **References:** 4 of 4 DOIs exist in Crossref (`Galow 2021`, `Hippen 2021`, `Ilicic 2016`, `McCarthy 2017`); authors, years, and journals match.
- **Claims checked against abstracts:** 1 supported, 2 partly supported, 2 not in the cited abstract (the `5%` default rule was credited to McCarthy 2017, but the sentence appears in Galow 2021; Hippen 2021 was cited for stress and immune activation, which does not appear in its abstract).

### Deep Research (Gemini free plan)
- **Output:** ~2,140 words, 149 websites read, finished in under 30 minutes, 21 papers in the reference table.
- **DOI check (Crossref):** 21 of 21 DOIs exist and authors match; 3 publication years differ by 1 (online vs print year).
- **6 key claims checked:** 5 supported (2 from abstract alone, 3 confirmed in free full text), 1 behind a paywall (not checked), 0 contradicted.
- **Correction vs plain chat:** Credits the `5%` rule to Osorio and Cai; lists `scater` only as a tool.
- **Export to Google Docs:** Works, but keeps raw markdown characters (`**` and backticks).

### Google Scholar Labs
- **Output:** 10 indexed papers with relevance notes. First result: Osorio and Cai.
- **Discrepancy noted:** The note mentions 7 of 74 mouse cell types above `5%`, Quick read mentions 3 of 121 mouse tissues clearly above `5%`, while Deep Research stated the text does not itemize this. Open the full paper to verify.

### Gemini in Google Colab (Gemini 3.5 Flash, free CPU runtime)
- **Errors hit and resolved inside Colab:** (1) `scanpy` not preinstalled (resolved by adding `pip install`), (2) cells executed out of order causing `NameError` (resolved with `Run all`).
- **Measured numbers:** `12.35%` data-based limit, `558` cells removed by fixed `8%`, `117` cells removed by data-based limit, histogram plotted with both thresholds. Matches the reference notebook on all three numbers.

## Disclaimer

Not medical advice. Research assistance on public data only; verify every citation and output yourself.
