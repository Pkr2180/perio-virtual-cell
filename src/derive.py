"""Derived quantities for the manuscript figures and text, computed once from the saved results so that
figures and prose share a single source. Writes results/v2/derived.json.

Blocks:
  response      mean readout per action x family on chronic validation sites (group-level separation)
  site_overlap  per-site rescue effect distributions and the overlap between families (why naming fails)
  learner       calibration (z-score coverage curve) and error by readout
  observer      confusion matrix, action usage, stopping times, elimination order (KT1' log)
Run: python -P src/derive.py
"""
import json, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "v2"))
from sim2 import ACTIONS, FAMILIES, ENV_NAMES                     # noqa: E402

RES = ROOT / "results"
READOUTS = ["regen_frac", "Fd", "Cm", "lje_frac", "Fi"]
SINGLE = ["A_intrinsic", "B_environment", "C_coordination"]
# the rescue that each single-cause account predicts should work (pre-registered signature)
SIGNATURE = {"A_intrinsic": "naive_progenitors", "B_environment": "naive_matrix", "C_coordination": "developmental_cue"}
out = {"readouts": READOUTS, "actions": ACTIONS, "families": FAMILIES}

d = dict(np.load(RES / "v2" / "val.npz"))
Y, fam, env = d["Y"], d["fam"], d["env"]
chronic = env == ENV_NAMES.index("chronic")

# ---- 1. group-level response: mean readout by action and family ----
resp = {}
for f, fname in enumerate(FAMILIES):
    m = chronic & (fam == f)
    resp[fname] = {"n_sites": int(m.sum()),
                   "by_action": {a: {r: float(Y[m, k, j].mean()) for j, r in enumerate(READOUTS)}
                                 for k, a in enumerate(ACTIONS)}}
out["response"] = resp

# ---- 2. site-level overlap: does the signature rescue separate families site by site? ----
base = ACTIONS.index("none")
ov = {}
for sig_name, sig_action in SIGNATURE.items():
    k = ACTIONS.index(sig_action)
    eff = {}
    for f, fname in enumerate(SINGLE):
        m = chronic & (fam == f)
        e = (Y[m, k, 0] - Y[m, base, 0]).astype(float)      # change in regenerating share
        eff[fname] = e
    tgt = eff[sig_name]
    others = np.concatenate([v for n, v in eff.items() if n != sig_name])
    # AUROC of "this site belongs to the family this rescue is a signature of", from the rescue effect alone
    allv = np.concatenate([tgt, others]); lab = np.r_[np.ones(len(tgt)), np.zeros(len(others))]
    order = np.argsort(allv); ranks = np.empty(len(allv)); ranks[order] = np.arange(1, len(allv) + 1)
    auroc = (ranks[lab == 1].sum() - len(tgt) * (len(tgt) + 1) / 2) / (len(tgt) * len(others))
    ov[sig_action] = {
        "signature_of": sig_name,
        "effect_mean": {n: float(v.mean()) for n, v in eff.items()},
        "effect_sd": {n: float(v.std()) for n, v in eff.items()},
        "effect_quantiles": {n: [float(q) for q in np.quantile(v, [0.1, 0.25, 0.5, 0.75, 0.9])] for n, v in eff.items()},
        "share_above_zero": {n: float((v > 0).mean()) for n, v in eff.items()},
        "auroc_target_vs_others": float(auroc),
        "effects": {n: [float(x) for x in v] for n, v in eff.items()},
    }
out["site_overlap"] = ov
out["site_overlap_summary"] = {
    "mean_auroc": float(np.mean([v["auroc_target_vs_others"] for v in ov.values()])),
    "note": "AUROC 0.5 = the signature rescue carries no site-level information about which account is active",
}

# ---- 3. learner calibration ----
try:
    import torch
    from learner2 import Learner2, load_models, ens                                  # noqa: E402
    ms = load_models()
    n = len(fam)
    zs, errs = [], []
    with torch.no_grad():
        for k in range(len(ACTIONS)):
            x = torch.tensor(d["day0"]); e = torch.tensor(env); a = torch.full((n,), k); h = torch.tensor(fam)
            mu, sd, _ = ens(ms, x, e, a, h)
            y = torch.tensor(Y[:, k, :])
            zs.append(((y - mu) / sd).numpy()); errs.append((y - mu).numpy())
    z = np.concatenate(zs); err = np.concatenate(errs)
    levels = [0.5, 0.8, 0.9, 0.95, 0.99]
    from math import erf, sqrt
    crit = {0.5: 0.674, 0.8: 1.282, 0.9: 1.645, 0.95: 1.960, 0.99: 2.576}
    out["learner"] = {
        "n_predictions": int(z.size),
        "coverage_curve": [{"nominal": L, "empirical": float((np.abs(z) <= crit[L]).mean())} for L in levels],
        "coverage_by_readout": {r: [{"nominal": L, "empirical": float((np.abs(z[:, j]) <= crit[L]).mean())} for L in levels]
                                for j, r in enumerate(READOUTS)},
        "rmse_by_readout": {r: float(np.sqrt((err[:, j] ** 2).mean())) for j, r in enumerate(READOUTS)},
        "z_abs_mean_by_readout": {r: float(np.abs(z[:, j]).mean()) for j, r in enumerate(READOUTS)},
    }
except Exception as exc:                                    # models absent: skip, do not fabricate
    out["learner"] = {"error": repr(exc)}

# ---- 4. observer behaviour on the KT1' log ----
log = [json.loads(l) for l in open(RES / "v2" / "observer2_log.jsonl", encoding="utf-8")]
labels = FAMILIES + ["unresolved"]
conf = {t: {c: 0 for c in labels} for t in SINGLE}
for r in log:
    if r["true"] in conf:
        conf[r["true"]][r["conclusion"]] = conf[r["true"]].get(r["conclusion"], 0) + 1
first = {}
usage = {}
for r in log:
    first[r["trace"][0]["action"]] = first.get(r["trace"][0]["action"], 0) + 1
    for s in r["trace"]:
        usage[s["action"]] = usage.get(s["action"], 0) + 1
elim = {}
for r in log:
    for f in r["failed_explanations"]:
        key = f"{f['hypothesis']}|step{f['step']}"
        elim[key] = elim.get(key, 0) + 1
correct = [r for r in log if r["conclusion"] == r["true"]]
wrong = [r for r in log if r["conclusion"] not in ("unresolved", r["true"])]
unres = [r for r in log if r["conclusion"] == "unresolved"]
out["observer"] = {
    "n_sites": len(log),
    "confusion": conf,
    "first_action": first,
    "action_usage": usage,
    "eliminations": elim,
    "comparisons": {"correct_mean": float(np.mean([r["n_comparisons"] for r in correct])) if correct else None,
                    "confident_wrong_mean": float(np.mean([r["n_comparisons"] for r in wrong])) if wrong else None,
                    "unresolved_mean": float(np.mean([r["n_comparisons"] for r in unres])) if unres else None},
    "posterior_of_named": {"correct_mean": float(np.mean([max(r["posterior"].values()) for r in correct])) if correct else None,
                           "confident_wrong_mean": float(np.mean([max(r["posterior"].values()) for r in wrong])) if wrong else None},
    "n_correct": len(correct), "n_confident_wrong": len(wrong), "n_unresolved": len(unres),
    "stopping_times": [int(r["n_comparisons"]) for r in log],
}

json.dump(out, open(RES / "v2" / "derived.json", "w", encoding="utf-8"), indent=1)
small = {k: v for k, v in out.items() if k not in ("site_overlap",)}
print(json.dumps({"site_overlap_summary": out["site_overlap_summary"],
                  "learner_coverage": out["learner"].get("coverage_curve"),
                  "observer": {k: v for k, v in out["observer"].items() if k != "stopping_times"},
                  "auroc_per_signature": {k: v["auroc_target_vs_others"] for k, v in out["site_overlap"].items()},
                  "effect_means": {k: v["effect_mean"] for k, v in out["site_overlap"].items()}}, indent=1))
