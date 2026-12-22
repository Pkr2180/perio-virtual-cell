"""Additional manuscript figures, built from result files only. Does not train, and does not alter pass rules.

Fig 3  group-level separation: each account's signature rescue works, on average, in its own family
Fig 4  site-level overlap: the same rescues carry almost no information about one site
Fig 5  observer behaviour: confusion, questions chosen, stopping, confidence when right and when wrong
Fig 6  learner is well calibrated while attribution fails
Fig 7  when the ending becomes predictable, and when the window closes
Fig 8  component check on one public periodontal-ligament proteome
Run: python -P report/figures/make_figures2.py
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report" / "figures"
R = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
DER = R("results/v2/derived.json")
KT2 = R("results/v2/kill_tests2.json")
AN = R("results/analysis.json")
RM = R("results/real/real_modules.json")
FB = R("results/feedback_test.json")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42})
C = {"A": "#0072B2", "B": "#E69F00", "C": "#009E73", "wrong": "#D55E00", "ink": "#222222", "grey": "#888888"}
FAM3 = ["A_intrinsic", "B_environment", "C_coordination"]
SHORT = {"A_intrinsic": "A intrinsic", "B_environment": "B matrix", "C_coordination": "C timing"}
COL = {"A_intrinsic": C["A"], "B_environment": C["B"], "C_coordination": C["C"]}
SIG = {"naive_progenitors": "A_intrinsic", "naive_matrix": "B_environment", "developmental_cue": "C_coordination"}
LBL = {"naive_progenitors": "fresh progenitors", "naive_matrix": "fresh matrix", "developmental_cue": "developmental cue"}


def save(fig, name):
    fig.tight_layout(w_pad=1.3, h_pad=1.3)
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


# ---------------- Fig 3: group-level separation ----------------
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1.35, 1]})
ax = axes[0]
acts = ["none", "early_resolution", "naive_progenitors", "naive_matrix", "epithelial_barrier",
        "developmental_cue", "senolytic", "hypoxia_relief", "inflamed_progenitors"]
names = ["none", "early resolution", "fresh progenitors", "fresh matrix", "epithelial barrier",
         "developmental cue", "senolytic", "hypoxia relief", "inflamed progenitors"]
x = np.arange(len(acts)); w = 0.26
for i, f in enumerate(FAM3):
    v = [DER["response"][f]["by_action"][a]["regen_frac"] for a in acts]
    ax.bar(x + (i - 1) * w, v, w, color=COL[f], label=SHORT[f])
ax.set_xticks(x); ax.set_xticklabels(names, rotation=38, ha="right")
ax.set_ylabel("regenerating share of the strip")
ax.set_title("A  Group means separate the three accounts", loc="left", fontsize=9)
ax.legend(frameon=False, fontsize=8, loc="upper left")

ax = axes[1]
mat = np.array([[DER["site_overlap"][s]["effect_mean"][f] for s in SIG] for f in FAM3])
im = ax.imshow(mat, cmap="RdBu_r", vmin=-0.16, vmax=0.16)
ax.set_xticks(range(3)); ax.set_xticklabels([LBL[s] for s in SIG], rotation=38, ha="right")
ax.set_yticks(range(3)); ax.set_yticklabels([SHORT[f] for f in FAM3])
for i in range(3):
    for j in range(3):
        ax.text(j, i, f"{mat[i, j]:+.3f}", ha="center", va="center", fontsize=8,
                color="white" if abs(mat[i, j]) > 0.10 else C["ink"])
ax.set_title("B  Mean gain over no treatment", loc="left", fontsize=9)
fig.colorbar(im, ax=ax, fraction=0.046, label="change in regenerating share")
save(fig, "fig3_separation")

# ---------------- Fig 4: site-level overlap ----------------
fig, axes = plt.subplots(1, 4, figsize=(7.8, 2.9), gridspec_kw={"width_ratios": [1, 1, 1, 0.7]})
rng = np.random.default_rng(0)
for p, (sig, ax) in enumerate(zip(SIG, axes[:3])):
    o = DER["site_overlap"][sig]
    for i, f in enumerate(FAM3):
        e = np.array(o["effects"][f])
        ax.scatter(e, i + rng.uniform(-0.17, 0.17, len(e)), s=5, color=COL[f], alpha=0.45, linewidths=0)
        q = np.quantile(e, [0.25, 0.5, 0.75])
        ax.plot([q[0], q[2]], [i + 0.30] * 2, color=COL[f], linewidth=2.2, solid_capstyle="butt")
        ax.plot([q[1]], [i + 0.30], "|", color=C["ink"], markersize=7, markeredgewidth=1.2)
    ax.axvline(0, color=C["grey"], linewidth=0.7, linestyle=":")
    ax.set_yticks(range(3))
    ax.set_yticklabels([SHORT[f] for f in FAM3] if p == 0 else [])
    ax.set_ylim(-0.5, 2.7); ax.set_xlim(-0.3, 0.7)
    ax.set_title(f"{'ABC'[p]}  {LBL[sig]}", loc="left", fontsize=9)
    ax.set_xlabel("change in regenerating share" if p == 1 else "")
ax = axes[3]
au = [DER["site_overlap"][s]["auroc_target_vs_others"] for s in SIG]
ax.bar(range(3), au, color=[COL[SIG[s]] for s in SIG], width=0.6)
ax.axhline(0.5, color=C["grey"], linestyle=":", linewidth=0.8)
ax.axhline(0.8, color=C["wrong"], linestyle="--", linewidth=0.9)
ax.set_xticks(range(3)); ax.set_xticklabels(["A", "B", "C"]); ax.set_ylim(0, 1)
ax.set_ylabel("AUROC at one site")
ax.set_title("D  Separation", loc="left", fontsize=9)
for i, v in enumerate(au):
    ax.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=8)
save(fig, "fig4_site_overlap")

# ---------------- Fig 5: observer behaviour ----------------
fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4))
fig.subplots_adjust(hspace=0.55, wspace=0.42)
cf = DER["observer"]["confusion"]
cols = ["A_intrinsic", "B_environment", "C_coordination", "A+B", "A+C", "B+C", "unresolved"]
M = np.array([[cf[t_][c] for c in cols] for t_ in FAM3], float)
ax = axes[0, 0]
im = ax.imshow(M, cmap="Blues", vmin=0, vmax=M.max())
ax.set_xticks(range(len(cols))); ax.set_xticklabels(["A", "B", "C", "A+B", "A+C", "B+C", "none"], fontsize=7.5)
ax.set_yticks(range(3)); ax.set_yticklabels([SHORT[f] for f in FAM3], fontsize=8)
for i in range(3):
    for j in range(len(cols)):
        if M[i, j]:
            ax.text(j, i, int(M[i, j]), ha="center", va="center", fontsize=8,
                    color="white" if M[i, j] > M.max() * 0.6 else C["ink"])
ax.set_xlabel("named by the observer", fontsize=8)
ax.set_title("A  What it concluded, by planted cause", loc="left", fontsize=9)

ax = axes[0, 1]
us = DER["observer"]["action_usage"]
keys = sorted(us, key=us.get, reverse=True)
ax.barh(range(len(keys)), [us[k] for k in keys], color=C["grey"], height=0.7)
ax.set_yticks(range(len(keys))); ax.set_yticklabels([k.replace("_", " ") for k in keys], fontsize=7.5)
ax.invert_yaxis(); ax.set_xlabel("times chosen across 90 sites", fontsize=8)
ax.set_title("B  Which comparisons it asked for", loc="left", fontsize=9)

ax = axes[1, 0]
st = np.array(DER["observer"]["stopping_times"])
ax.hist(st, bins=np.arange(0.5, st.max() + 1.5), color=C["A"], rwidth=0.8)
ax.axvline(4.5, color=C["wrong"], linestyle="--", linewidth=0.9)
ax.set_xlabel("comparisons used", fontsize=8); ax.set_ylabel("sites", fontsize=8)
ax.set_title("C  When it stopped (dashed: budget)", loc="left", fontsize=9)

ax = axes[1, 1]
pc = DER["observer"]["posterior_of_named"]
ax.bar([0, 1], [pc["correct_mean"], pc["confident_wrong_mean"]], color=[C["C"], C["wrong"]], width=0.55)
ax.set_xticks([0, 1]); ax.set_xticklabels(["named correctly", "named wrongly"], fontsize=8)
ax.set_ylim(0.5, 1.0)
ax.axhline(0.90, color=C["grey"], linestyle=":", linewidth=0.8)
ax.set_ylabel("posterior at the moment it named", fontsize=8)
ax.set_title("D  Its confidence does not warn", loc="left", fontsize=9)
for i, v in enumerate([pc["correct_mean"], pc["confident_wrong_mean"]]):
    ax.text(i, v + 0.008, f"{v:.2f}", ha="center", fontsize=8)
save(fig, "fig5_observer")

# ---------------- Fig 6: calibration vs attribution ----------------
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7))
ax = axes[0]
cc = DER["learner"]["coverage_curve"]
ax.plot([c["nominal"] for c in cc], [c["empirical"] for c in cc], "o-", color=C["A"], linewidth=1.3, markersize=4)
ax.plot([0.45, 1.0], [0.45, 1.0], ":", color=C["grey"], linewidth=0.9)
ax.set_xlabel("stated interval"); ax.set_ylabel("observed coverage")
ax.set_title("A  The learner is honest", loc="left", fontsize=9)
ax = axes[1]
rm = DER["learner"]["rmse_by_readout"]
ks = list(rm)
ax.bar(range(len(ks)), [rm[k] for k in ks], color=C["grey"], width=0.65)
ax.set_xticks(range(len(ks))); ax.set_xticklabels(["regen", "Fd", "Cm", "LJE", "Fi"], fontsize=8)
ax.set_ylabel("root mean squared error")
ax.set_title("B  Prediction error", loc="left", fontsize=9)
ax = axes[2]
k1 = KT2["KT1prime"]
pf = k1["per_family_accuracy_within_4"]
ax.bar(range(3), [pf[f] for f in FAM3], color=[COL[f] for f in FAM3], width=0.6)
ax.axhline(0.60, color=C["wrong"], linestyle="--", linewidth=0.9)
ax.axhline(0.80, color=C["wrong"], linestyle="-", linewidth=0.9)
ax.set_xticks(range(3)); ax.set_xticklabels(["A", "B", "C"]); ax.set_ylim(0, 1)
ax.set_ylabel("named correctly")
ax.set_title("C  Attribution still fails", loc="left", fontsize=9)
save(fig, "fig6_calibration")

# ---------------- Fig 7: timing of divergence and the closing window ----------------
fig, axes = plt.subplots(1, 3, figsize=(7.6, 2.8), gridspec_kw={"width_ratios": [1.1, 1, 1]})
ax = axes[0]
for f in FAM3:
    by = AN["divergence"][f]["by_day"]
    ax.plot([b["day"] for b in by], [b["cv_auroc"] for b in by], "o-", color=COL[f], markersize=3,
            linewidth=1.2, label=SHORT[f])
ax.axhline(0.80, color=C["grey"], linestyle=":", linewidth=0.8)
ax.set_xlabel("day"); ax.set_ylabel("separation of endings (AUROC)")
ax.set_title("A  The ending is set early", loc="left", fontsize=9)
ax.legend(frameon=False, fontsize=8, loc="lower right")

ax = axes[1]
keys = ["early_naive_progenitors", "early_naive_matrix", "early_developmental_cue", "early_epithelial_barrier"]
lab = ["progenitors", "matrix", "cue", "barrier"]
xx = np.arange(len(keys)); w = 0.26
for i, f in enumerate(FAM3):
    ax.bar(xx + (i - 1) * w, [AN["hysteresis"][f][k]["share_regenerating"] for k in keys], w, color=COL[f])
ax.set_xticks(xx); ax.set_xticklabels(lab, rotation=20, ha="right"); ax.set_ylim(0, 1)
ax.set_ylabel("sites converted")
ax.set_title("B  Given early", loc="left", fontsize=9)

ax = axes[2]
keysl = ["late_naive_progenitors", "late_naive_matrix", "late_developmental_cue", "late_epithelial_barrier"]
for i, f in enumerate(FAM3):
    ax.bar(xx + (i - 1) * w, [AN["hysteresis"][f][k]["converted_to_regeneration"] for k in keysl], w, color=COL[f])
ax.set_xticks(xx); ax.set_xticklabels(lab, rotation=20, ha="right"); ax.set_ylim(0, 1)
ax.set_title("C  Given late (day 120)", loc="left", fontsize=9)
save(fig, "fig7_window")

# ---------------- Fig 8: real proteome component check ----------------
fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.8), gridspec_kw={"width_ratios": [1.1, 1]})
import csv
rows = list(csv.DictReader(open(ROOT / "results/real/pxd055817_protein_de.csv", encoding="utf-8")))
lfc = np.array([float(r["log2fc_perio_vs_ctrl"]) for r in rows])
pv = np.array([float(r["p"]) for r in rows])
ax = axes[0]
ax.scatter(lfc, -np.log10(pv), s=6, c=np.where(pv < 0.05, C["A"], C["grey"]), alpha=0.6, linewidths=0)
ax.axhline(-np.log10(0.05), color=C["grey"], linestyle=":", linewidth=0.8)
ax.set_xlabel("log2 fold change, periodontitis vs healthy"); ax.set_ylabel("-log10 p")
ax.set_title(f"A  {RM['PXD055817']['n_proteins_tested']} proteins, "
             f"{RM["PXD055817"]["n_q05"]} pass FDR", loc="left", fontsize=9)
ax = axes[1]
mods = RM["PXD055817"]["modules"]
mk = list(mods)
mv = [mods[m]["mean_log2fc"] for m in mk]
nn = [mods[m]["n_markers_quantified"] for m in mk]
ax.barh(range(len(mk)), mv, color=[C["A"] if v > 0.25 else (C["wrong"] if v < -0.25 else C["grey"]) for v in mv], height=0.65)
ax.axvline(0.25, color=C["grey"], linestyle=":", linewidth=0.8)
ax.axvline(-0.25, color=C["grey"], linestyle=":", linewidth=0.8)
ax.set_yticks(range(len(mk)))
ax.set_yticklabels([f"{m.replace('_', ' ')} (n={n})" for m, n in zip(mk, nn)], fontsize=8)
ax.invert_yaxis(); ax.set_xlabel("mean log2 fold change")
ax.set_title("B  Modules the simulator uses", loc="left", fontsize=9)
save(fig, "fig8_realdata")

# ---------------- Fig S3: feedback test ----------------
fig, ax = plt.subplots(figsize=(3.6, 2.6))
arms = ["original", "targeted", "random_control"]
labs = ["base members", "observer-chosen\nextra data", "random\nextra data"]
ax.bar(range(3), [FB[a]["nll_flagged_cells"] for a in arms], color=[C["grey"], C["C"], C["wrong"]], width=0.6)
ax.set_xticks(range(3)); ax.set_xticklabels(labs, fontsize=8)
ax.set_ylabel("held-out loss in flagged cells\n(lower is better)")
ax.set_title("Where the observer said the learner was weak", loc="left", fontsize=9)
save(fig, "figs3_feedback")
