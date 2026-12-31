"""Build manuscript figures from result files. Does not train or alter pass rules."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

KT2 = json.loads((ROOT / "results" / "v2" / "kill_tests2.json").read_text(encoding="utf-8"))
KT1 = json.loads((ROOT / "results" / "kill_tests.json").read_text(encoding="utf-8"))
AN = json.loads((ROOT / "results" / "analysis.json").read_text(encoding="utf-8"))
LOG = json.loads((ROOT / "results" / "v2" / "learner2_training_log.json").read_text(encoding="utf-8"))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.6,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

C = {
    "A": "#0072B2",
    "B": "#E69F00",
    "C": "#009E73",
    "eig": "#0072B2",
    "fixed": "#666666",
    "random": "#999999",
    "wrong": "#D55E00",
    "ink": "#222222",
    "line": "#B0B0B0",
}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig1():
    fig, ax = plt.subplots(figsize=(7.4, 8.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12.4)
    ax.axis("off")
    ax.set_title("In silico. Pre-registered identifiability design", loc="left", fontsize=12, color=C["ink"], pad=8)

    def box(x, y, w, h, text, fc, ec):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                           facecolor=fc, edgecolor=ec, linewidth=1.0)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.2, color=C["ink"], linespacing=1.35)

    box(0.4, 10.15, 9.2, 1.7,
        "Virtual root-surface strip\n24 segments, 120 days\n8 populations: periodontal-ligament progenitors and fibroblasts,\n"
        "cementoblasts, osteoblasts, osteoclasts, inflammatory pool,\nresolving macrophages, epithelial front\n"
        "Readout from cementum, inserted fibre, bone, ligament space, epithelium",
        "#F4F7FB", "#4C78A8")
    box(0.4, 7.85, 2.9, 1.85,
        "Family A\nIntrinsic loss\nProgenitor capacity\nfalls as memory rises",
        "#E8F1FA", C["A"])
    box(3.55, 7.85, 2.9, 1.85,
        "Family B\nMatrix restriction\nDifferentiation falls\nas crosslinking rises",
        "#FFF6E4", C["B"])
    box(6.7, 7.85, 2.9, 1.85,
        "Family C\nCoordination failure\nInflammation delays\nthe cementogenic cue",
        "#E7F6F1", C["C"])
    box(0.4, 6.15, 9.2, 1.25,
        "Version 2 also plants mixtures A+B, A+C and B+C\nMemory, crosslinking and cue timing exist in every family. Only the causal gate changes.",
        "#F7F7F7", "#888888")
    box(0.4, 4.15, 4.4, 1.6,
        "Learner\n5-member chain-graph ensemble\n100 epochs, simulated labels only\nPredicts five readout means and SDs",
        "#F4F7FB", "#4C78A8")
    box(5.2, 4.15, 4.4, 1.6,
        "Frozen observer\nNo trainable weights\nExpected information gain\nStops at posterior 0.90",
        "#F4F7FB", "#4C78A8")
    box(0.4, 0.35, 9.2, 3.3,
        "Kill tests, rules locked before version-2 results\n\n"
        "KT1′   90 chronic single-cause sites, budget 4\n"
        "Pass: ≥80% overall, ≥60% each family, confident wrong ≤5%\n\n"
        "KT1b   60 chronic mixture sites\n"
        "Pass: correct mixture or unresolved ≥80%; confident single cause ≤10%\n\n"
        "KT2   300 chronic single-cause sites vs fixed and random order\n"
        "Pass: fewer comparisons and fewer confident errors (95% CI below 0)\n\n"
        "KT3   other environments, 30 sites each, no pass bar",
        "#FFFaf5", "#C47B2B")
    ax.annotate("", xy=(2.6, 5.75), xytext=(2.6, 6.15),
                arrowprops=dict(arrowstyle="-|>", color="#666666", lw=1.0))
    ax.annotate("", xy=(7.4, 5.75), xytext=(7.4, 6.15),
                arrowprops=dict(arrowstyle="-|>", color="#666666", lw=1.0))
    ax.annotate("", xy=(5, 3.65), xytext=(5, 4.15),
                arrowprops=dict(arrowstyle="-|>", color="#666666", lw=1.0))
    save(fig, "fig1_design")


def pct(x):
    return 100 * x


def fig2():
    k1 = KT2["KT1prime"]
    k1b = KT2["KT1b"]
    k2 = KT2["KT2"]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.6))

    ax = axes[0]
    labels = [
        "KT1′ intrinsic loss",
        "KT1′ matrix restriction",
        "KT1′ coordination failure",
        "KT1′ overall",
        "KT1b mixture or unresolved",
        "KT2 observer",
        "KT2 fixed order",
        "KT2 random order",
    ]
    vals = [
        pct(k1["per_family_accuracy_within_4"]["A_intrinsic"]),
        pct(k1["per_family_accuracy_within_4"]["B_environment"]),
        pct(k1["per_family_accuracy_within_4"]["C_coordination"]),
        pct(k1["accuracy_within_4"]),
        pct(k1b["correct_mixture_or_unresolved"]),
        pct(k2["eig"]["accuracy_within_4"]),
        pct(k2["fixed"]["accuracy_within_4"]),
        pct(k2["random"]["accuracy_within_4"]),
    ]
    colors = [C["A"], C["B"], C["C"], "#4C78A8", "#009E73", C["eig"], C["fixed"], C["random"]]
    y = list(range(len(labels)))[::-1]
    ax.barh(y, vals, color=colors, height=0.72, zorder=2)
    for yi, v in zip(y, vals):
        ax.text(min(v + 1.2, 92), yi, f"{v:.1f}", va="center", fontsize=7, color="#333333")
    ax.axvline(80, color="#333333", ls="--", lw=0.7)
    ax.axvline(60, color="#333333", ls=":", lw=0.7)
    ax.text(80, -0.75, "80", ha="center", fontsize=7, color="#333333")
    ax.text(60, -0.75, "60", ha="center", fontsize=7, color="#333333")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("Percent of sites")
    ax.set_xlim(0, 100)
    ax.set_title("A  Naming accuracy", loc="left", fontsize=10)

    ax = axes[1]
    labels2 = [
        "KT1′ confident wrong",
        "KT1′ ceiling (5%)",
        "KT1b confident single cause",
        "KT1b ceiling (10%)",
        "KT2 observer",
        "KT2 fixed order",
        "KT2 random order",
    ]
    vals2 = [
        pct(k1["confident_wrong"]),
        5,
        pct(k1b["confident_single_cause"]),
        10,
        pct(k2["eig"]["confident_wrong"]),
        pct(k2["fixed"]["confident_wrong"]),
        pct(k2["random"]["confident_wrong"]),
    ]
    colors2 = [C["wrong"], "#F1D0C2", C["wrong"], "#F1D0C2", C["eig"], C["fixed"], C["random"]]
    y2 = list(range(len(labels2)))[::-1]
    ax.barh(y2, vals2, color=colors2, height=0.72, zorder=2)
    for yi, v in zip(y2, vals2):
        ax.text(v + 1.2, yi, f"{v:.1f}", va="center", fontsize=7, color="#333333")
    ax.set_yticks(y2)
    ax.set_yticklabels(labels2, fontsize=8)
    ax.set_xlabel("Confident error (%)")
    ax.set_xlim(0, 70)
    ax.set_title("B  Confident error", loc="left", fontsize=10)
    fig.tight_layout()
    save(fig, "fig2_killtests")


def fig3():
    order = [
        ("post_inflammatory", "Post-inflammatory"),
        ("acute", "Acute"),
        ("ageing", "Ageing"),
        ("fibrotic", "Fibrotic"),
        ("hypoxia", "Hypoxia"),
        ("combined", "Combined"),
        ("metabolic_dysfunction", "Metabolic dysfunction"),
        ("chronic_wider_than_trained", "Chronic, wider than training"),
    ]
    labels = [lab for _, lab in order]
    acc = [pct(KT2["KT3"][k]["accuracy_within_4"]) for k, _ in order]
    cw = [pct(KT2["KT3"][k]["confident_wrong"]) for k, _ in order]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    y = list(range(len(order)))[::-1]
    ax.barh([i + 0.16 for i in y], acc, height=0.32, color="#0072B2", label="Correct within 4 comparisons")
    ax.barh([i - 0.16 for i in y], cw, height=0.32, color="#D55E00", label="Confident wrong")
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Sites (%)")
    ax.set_xlim(0, 100)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("KT3, 30 single-cause sites per setting, budget 4. In silico.", loc="left", fontsize=10)
    fig.tight_layout()
    save(fig, "fig3_kt3")


def figs1():
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    colors = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9"]
    rows = []
    for i, h in enumerate(LOG):
        ep = [r["epoch"] for r in h]
        val = [r["val"] for r in h]
        ax.plot(ep, val, color=colors[i], lw=1.2, label=f"Member {i + 1}")
        rows.append({
            "member": i + 1,
            "val_epoch_1": h[0]["val"],
            "val_epoch_50": h[49]["val"],
            "val_epoch_100": h[99]["val"],
            "train_epoch_100": h[99]["train"],
        })
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Validation loss")
    ax.set_title("Version-2 learner. Validation loss by ensemble member. In silico.", loc="left", fontsize=10)
    ax.legend(frameon=False, ncol=5, fontsize=8)
    fig.tight_layout()
    save(fig, "figs1_learner_loss")
    (OUT / "s1_loss_points.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


def figs2():
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.7))
    # Panel A: within-4, v1 vs v2 where both exist
    ax = axes[0]
    # v1 KT1 overall, v2 KT1' overall; v1 KT2 eig/fixed/random within 4; v2 same
    names = ["KT1\nsingle cause", "KT2\nobserver", "KT2\nfixed", "KT2\nrandom"]
    v1 = [
        pct(KT1["KT1"]["accuracy_within_4"]),
        pct(KT1["KT2"]["eig"]["accuracy_within_4"]),
        pct(KT1["KT2"]["fixed"]["accuracy_within_4"]),
        pct(KT1["KT2"]["random"]["accuracy_within_4"]),
    ]
    v2 = [
        pct(KT2["KT1prime"]["accuracy_within_4"]),
        pct(KT2["KT2"]["eig"]["accuracy_within_4"]),
        pct(KT2["KT2"]["fixed"]["accuracy_within_4"]),
        pct(KT2["KT2"]["random"]["accuracy_within_4"]),
    ]
    import numpy as np
    x = np.arange(4)
    ax.bar(x - 0.18, v1, width=0.36, color="#8DA0CB", label="Version 1")
    ax.bar(x + 0.18, v2, width=0.36, color="#0072B2", label="Version 2")
    ax.axhline(80, color="#333333", ls="--", lw=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Correct within 4 comparisons (%)")
    ax.set_title("A  Within-four accuracy", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=8)

    ax = axes[1]
    fams = ["A_intrinsic", "B_environment", "C_coordination"]
    labs = ["Intrinsic\nloss", "Matrix\nrestriction", "Coordination\nfailure"]
    rescues = ["early_naive_progenitors", "early_naive_matrix", "early_developmental_cue"]
    rlab = ["Naive\nprogenitors", "Naive\nmatrix", "Developmental\ncue"]
    rcol = ["#0072B2", "#E69F00", "#009E73"]
    x = np.arange(3)
    width = 0.22
    for j, (key, lab, col) in enumerate(zip(rescues, rlab, rcol)):
        vals = [100 * AN["hysteresis"][f][key]["share_regenerating"] for f in fams]
        ax.bar(x + (j - 1) * width, vals, width=width, color=col, label=lab.replace("\n", " "))
    ax.set_xticks(x)
    ax.set_xticklabels(labs, fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Share regenerating (%)")
    ax.set_title("B  Version-1 early rescue", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    save(fig, "figs2_v1_comparison")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    figs1()
    figs2()
    print("wrote", list(OUT.glob("fig*")))
