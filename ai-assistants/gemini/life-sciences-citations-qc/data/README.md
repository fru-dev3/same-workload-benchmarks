# Public Single-Cell Dataset

- **Dataset:** Mouse Fibromuscular Stromal Cells (prostate), Joseph et al. 2020
- **Source:** CZ CELLxGENE Discover
- **Size:** 1,647 cells (raw counts stored in `.raw`, gene symbols in `var["feature_name"]`, mouse mitochondrial genes prefixed with `mt-`)
- **License:** CC BY 4.0
- **Patient data:** None (public mouse dataset only)

## Download

```bash
curl -L -o mouse-stroma.h5ad \
  https://datasets.cellxgene.cziscience.com/41752470-e014-4f5b-a2a9-65aa06c66a98.h5ad
```
