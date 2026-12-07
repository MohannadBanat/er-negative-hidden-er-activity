"""Revision 1, second round (7 December 2026): Figures 1 and 3 redrawn. No data or numbers change.
Figure 1: the group "silent ESR1" is relabelled "ESR1 without activity" (descriptive label; Reviewer 1), and the threshold labels say what the thresholds are.
Figure 3: same relabelling; PAM50 subtypes get their own colours, so that a colour no longer means a group in Figure 1 and a subtype in Figure 3.
Usage: python3 35_figures_1_3_R1.py <data dir> <results dir> <scores.parquet> <out dir>"""
import sys, json, pathlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.stats.proportion import proportion_confint
from scipy import stats

D, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
FIG = pathlib.Path(sys.argv[4]); FIG.mkdir(exist_ok=True)
r = json.load(open(O / "results.json")); t = pd.read_csv(O / "neg_tumours_table.csv", index_col=0)
sc = pd.read_parquet(sys.argv[3]); s = pd.read_parquet(D / "sampdesc.parquet").set_index("title")
INK, INK2, MUTED, GRID, BASE = "#0b0b0b", "#52514e", "#6f6d68", "#e1e0d9", "#c3c2b7"
CM = 1 / 2.54; W = 13.8 * CM
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5,
                     "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.edgecolor": "#8a8984", "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white", "pdf.fonttype": 42})
GC = {"HEA": "#2a78d6", "silent_ESR1": "#eb6834", "act_wo_ESR1": "#1baf7a", "true_neg": "#eda100"}
GL = {"HEA": "Hidden ER activity", "silent_ESR1": "ESR1 without activity", "act_wo_ESR1": "Activity without ESR1", "true_neg": "Concordant ER-negative"}
GM = {"HEA": "o", "silent_ESR1": "s", "act_wo_ESR1": "^", "true_neg": "D"}
T = r["thresholds"]["5"]
def panel(ax, lab): ax.text(-0.13, 1.03, lab, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left")
def save(fig, name):
    for ext, kw in [("png", {"dpi": 600}), ("pdf", {}), ("tiff", {"dpi": 600, "pil_kwargs": {"compression": "tiff_lzw"}})]:
        fig.savefig(FIG / f"{name}.{ext}", **kw)  # constrained layout: page size is exactly the figsize (13.8 cm wide)
    plt.close(fig)

# Figure 1
u = s[~s.isRepl]; pos = u[u.er_Status == "1"].index
fig, ax = plt.subplots(layout="constrained", figsize=(W, 9.5 * CM))
ax.scatter(sc.loc[pos, "ESR1"], sc.loc[pos, "act_primary"], s=3, c=BASE, lw=0, alpha=.7, rasterized=True, label=f"IHC ER-positive (n = {len(pos):,})", zorder=1)
for g in ["true_neg", "act_wo_ESR1", "silent_ESR1", "HEA"]:
    m = t.group == g
    ax.scatter(t.loc[m, "ESR1"], t.loc[m, "act_primary"], s=16, c=GC[g], marker=GM[g], edgecolor="white", lw=.5, zorder=3, label=f"{GL[g]} (n = {m.sum()})")
ax.axvline(T["ESR1"], color=INK2, lw=.7, ls=(0, (4, 3)), zorder=2); ax.axhline(T["act_primary"], color=INK2, lw=.7, ls=(0, (4, 3)), zorder=2)
ax.set_xlabel("ESR1 expression (log2 FPKM)"); ax.set_ylabel("ER-activity score (rank-based, ESR1 excluded)")
ax.set_ylim(0.40, 0.73); ax.set_xlim(-1.6, 10)
ax.annotate("ESR1 threshold\n(5th percentile of\nIHC ER-positive)", (T["ESR1"], 0.41), xytext=(4, 0), textcoords="offset points", fontsize=7, color=INK2, va="bottom")
ax.annotate("Activity threshold (5th percentile of IHC ER-positive)", (9.95, T["act_primary"]), xytext=(0, 3), textcoords="offset points", fontsize=7, color=INK2, ha="right", va="bottom", bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=.85))
ax.grid(color=GRID, lw=.4); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", handletextpad=.3, borderaxespad=.2, markerscale=1.2)
save(fig, "Figure1")


# Figure 3: PAM50 by group
PAM = ["LumA", "LumB", "Her2", "Basal", "Normal"]; PC = dict(zip(PAM, ["#1f3a93", "#7fb2e5", "#d9619a", "#b5382a", "#5a9e6f"]))
PLAB = {"LumA": "Luminal A", "LumB": "Luminal B", "Her2": "HER2-enriched", "Basal": "Basal-like", "Normal": "Normal-like"}
order = ["HEA", "silent_ESR1", "act_wo_ESR1", "true_neg"]
ct = pd.crosstab(t.group, t.pam50_subtype).reindex(index=order, columns=PAM).fillna(0).astype(int); fr = ct.div(ct.sum(axis=1), axis=0)
fig, ax = plt.subplots(layout="constrained", figsize=(W, 5.6 * CM))
for i, g in enumerate(order):
    left = 0
    for p in PAM:
        w = fr.loc[g, p]
        if w > 0:
            ax.barh(i, w - .004, left=left + .002, color=PC[p], height=.64, edgecolor="none")
            if w >= .05:  # label inside when there is room
                ax.text(left + w / 2, i, int(ct.loc[g, p]), ha="center", va="center", fontsize=7, color="#0b0b0b" if p in ("LumB",) else "white")
            else:          # tiny segments: label just right of the bar end
                ax.text(1.012, i, f"{PLAB[p]} {int(ct.loc[g, p])}", ha="left", va="center", fontsize=6.5, color=INK2)
        left += w
ax.set_yticks(range(4)); ax.set_yticklabels([f"{GL[g]} (n = {int(ct.loc[g].sum())})" for g in order], color=INK)
ax.invert_yaxis(); ax.set_xlim(0, 1); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
h = [plt.Rectangle((0, 0), 1, 1, color=PC[p]) for p in PAM]
ax.legend(h, [PLAB[p] for p in PAM], ncol=5, frameon=False, loc="lower center", bbox_to_anchor=(.5, 1.0), handlelength=1.0, columnspacing=1.2)
ax.set_xlabel("Share of group (PAM50 subtype); numbers are tumour counts")
save(fig, "Figure3")
