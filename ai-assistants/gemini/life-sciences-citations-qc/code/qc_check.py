# Single-cell QC check, Mouse Fibromuscular Stromal Cells (CZ CELLxGENE, CC BY 4.0)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, scanpy as sc
a = sc.read_h5ad("mouse-stroma.h5ad")
a = a.raw.to_adata()  # raw counts; .X holds log-normalized values
a.var_names = a.var["feature_name"].astype(str)
a.var_names_make_unique()
a.var["mt"] = a.var_names.str.startswith("mt-")
sc.pp.calculate_qc_metrics(a, qc_vars=["mt"], percent_top=None, log1p=True, inplace=True)
o = a.obs
print("cells:", a.n_obs, "genes:", a.n_vars, "mt genes:", int(a.var["mt"].sum()))
print("median counts %.0f, median genes %.0f, median mt %.2f%%" % (o.total_counts.median(), o.n_genes_by_counts.median(), o.pct_counts_mt.median()))
def mad_out(x, n):
    m = np.median(x); d = np.median(np.abs(x - m))
    return (x < m - n*d) | (x > m + n*d)
out_counts = mad_out(o.log1p_total_counts, 5)
out_genes  = mad_out(o.log1p_n_genes_by_counts, 5)
mt = o.pct_counts_mt
mt_lim = np.median(mt) + 3*np.median(np.abs(mt - np.median(mt)))
out_mt_mad = mt > mt_lim
out_mt8 = mt > 8
print("flags: counts %d, genes %d, mt>MAD(%.2f%%) %d, mt>8%% %d" % (out_counts.sum(), out_genes.sum(), mt_lim, out_mt_mad.sum(), out_mt8.sum()))
keep_a = ~(out_counts | out_genes | out_mt_mad | out_mt8)
keep_b = ~(out_counts | out_genes | out_mt_mad)
print("keep with fixed 8%% limit: %d of %d (%.1f%%)" % (keep_a.sum(), a.n_obs, 100*keep_a.mean()))
print("keep, data-based limit only: %d of %d (%.1f%%)" % (keep_b.sum(), a.n_obs, 100*keep_b.mean()))
print(o.loc[~keep_a, "cell_type"].value_counts().head(4).to_string())
