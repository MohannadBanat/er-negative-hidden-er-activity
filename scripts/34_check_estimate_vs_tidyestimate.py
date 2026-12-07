"""Check the Python ESTIMATE implementation of script 08 against tidyestimate's own published output.
tidyestimate (commit 7f98f86) prints stromal and immune scores for its bundled `ov` example data in its README.
This script runs the scoring code of script 08 on the same `ov` data, after the package's gene filter (with alias matching),
and compares the scores with the README values. No study data are used.
Usage: python3 -I check_estimate.py <tidyestimate repo> <estimate_gene_sets.json> <out.json>"""
import sys, json, re, pathlib
import numpy as np, pandas as pd, pyreadr
from scipy.stats import rankdata
TE, GS, OUT = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
ov = next(iter(pyreadr.read_r(str(TE / "data/ov.rda")).values()))
cg = next(iter(pyreadr.read_r(str(TE / "data/common_genes.rda")).values()))
sets = json.load(open(GS))
pkg_sets = next(iter(pyreadr.read_r(str(TE / "data/gene_sets.rda")).values()))
same_sets = all(set(sets[c]) == set(pkg_sets[c].dropna().astype(str)) for c in pkg_sets.columns)
ov = ov.copy(); ov.index = ov.index.astype(str)
sym = set(cg["hgnc_symbol"].dropna().astype(str))
filtered = ov.loc[[g for g in ov.index if g in sym]]
missing = sym - set(ov.index)
# alias matching, as in tidyestimate::find_alias: keep one-to-one matches only
m = cg[cg["hgnc_symbol"].isin(missing) & cg["external_synonym"].isin(ov.index)][["hgnc_symbol", "external_synonym"]].drop_duplicates()
m = m[m.groupby("hgnc_symbol")["external_synonym"].transform("size") == 1]
m = m[m.groupby("external_synonym")["hgnc_symbol"].transform("size") == 1]
al = ov.loc[m["external_synonym"].values].copy(); al.index = m["hgnc_symbol"].values
df = pd.concat([filtered, al])
genes = list(df.index); X = df.values.astype(float)
R = np.apply_along_axis(rankdata, 0, X); R = 10000 * R / R.shape[0]
def es(setname):                                             # identical to script 08
    gs = set(sets[setname]); hit = np.array([g in gs for g in genes]); out = np.empty(R.shape[1])
    for j in range(R.shape[1]):
        o = np.argsort(-R[:, j], kind="stable"); v = R[o, j] ** 0.25; h = hit[o]
        reward = np.cumsum(h * v) / v[h].sum(); pen = np.cumsum(~h) / (~h).sum()
        out[j] = (reward - pen).sum()
    return out, int(hit.sum())
st, ns = es("stromal_signature"); im, ni = es("immune_signature")
readme = (TE / "README.md").read_text()
rows = re.findall(r"#>\s+\d+\s+(s\d+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+([\d.]+)", readme)
ref = pd.DataFrame(rows, columns=["sample", "stromal", "immune", "estimate", "purity"]).set_index("sample").astype(float)
mine = pd.DataFrame({"stromal": st, "immune": im}, index=[str(c) for c in df.columns]).loc[ref.index]
d = (mine - ref[["stromal", "immune"]]).abs()
res = {"tidyestimate_commit": "7f98f86", "n_samples": len(ref), "genes_after_filter": len(genes), "genes_reported_by_package": 10364,
       "aliases_matched": len(al), "aliases_reported_by_package": 461, "n_stromal": ns, "n_immune": ni, "gene_sets_identical_to_package": bool(same_sets),
       "max_abs_diff_stromal": float(d.stromal.max()), "max_abs_diff_immune": float(d.immune.max()),
       "max_rel_diff": float((d / ref[["stromal", "immune"]].abs()).values.max()),
       "pearson_stromal": float(np.corrcoef(mine.stromal, ref.stromal)[0, 1]), "pearson_immune": float(np.corrcoef(mine.immune, ref.immune)[0, 1])}
json.dump(res, open(OUT, "w"), indent=1); print(json.dumps(res, indent=1)); print(pd.concat([mine.round(5), ref[["stromal", "immune"]]], axis=1, keys=["python", "package"]))
