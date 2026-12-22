"""S8/S9: fate divergence, hysteresis/irreversibility, bifurcation sweeps, ablations, sensitivity,
developmental-reference contrast and real-data component check. In silico except the real-data table."""
import sys, json, pathlib, time
import numpy as np
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sim
from sim import simulate, sample_params, ENV_NAMES, FAMILIES, REC_DAYS, REC_VARS, K, SHARED_RANGES

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
CH = ENV_NAMES.index("chronic")


def regen_bin(cls):
    return (cls >= 3) & (cls <= 4)


def divergence(n=600, seed=11):
    out = {}
    for f in range(3):
        rng = np.random.default_rng(seed + f)
        p = sample_params(n, f, rng); o = simulate(p, np.full(n, CH), np.zeros(n, int), rng, record=True)
        y = regen_bin(o["cls"]).astype(int)
        res = {"n": n, "share_regenerating": float(y.mean()), "by_day": []}
        for ti, d in enumerate(REC_DAYS[1:], 1):
            X = np.stack([o["rec"][v][:, ti, :K].mean(1) for v in REC_VARS], 1)
            Xs = StandardScaler().fit_transform(X)
            if y.min() == y.max():
                continue
            pr = cross_val_predict(LogisticRegression(max_iter=2000, C=0.5), Xs, y, cv=5, method="predict_proba")[:, 1]
            auc = roc_auc_score(y, pr)
            coef = LogisticRegression(max_iter=2000, C=0.5).fit(Xs, y).coef_[0]
            top = sorted(zip(REC_VARS, coef), key=lambda t: -abs(t[1]))[:4]
            res["by_day"].append({"day": d, "cv_auroc": round(float(auc), 3),
                                  "top_variables": [(v, round(float(c), 2)) for v, c in top]})
        first = next((r for r in res["by_day"] if r["cv_auroc"] >= 0.80), None)
        res["divergence_day_auroc_0.80"] = first["day"] if first else None
        res["variables_at_divergence"] = first["top_variables"] if first else None
        out[FAMILIES[f]] = res
    return out


def hysteresis(n=300, seed=21):
    out = {}
    for f in range(3):
        row = {}
        rng0 = np.random.default_rng(seed + f); p = sample_params(n, f, rng0)
        base = simulate(p, np.full(n, CH), np.zeros(n, int), np.random.default_rng(seed + 10 + f))
        repair = ~regen_bin(base["cls"])
        row["n_repair_at_day120"] = int(repair.sum())
        for post_iv in [None, "naive_progenitors", "naive_matrix", "developmental_cue", "epithelial_barrier"]:
            o = simulate(p, np.full(n, CH), np.zeros(n, int), np.random.default_rng(seed + 10 + f), post_days=120, post_iv=post_iv)
            conv = regen_bin(o["cls"]) & repair
            row["late_" + (post_iv or "inflammation_removed_only")] = {
                "converted_to_regeneration": float(conv.sum() / max(repair.sum(), 1)),
                "mean_regen_frac_day240_in_repaired": float(o["regen_frac"][repair].mean())}
        # early versions of the same rescues (day 7) on the same parameter draws for comparison
        for iv in [2, 3, 5, 4]:
            o = simulate(p, np.full(n, CH), np.full(n, iv), np.random.default_rng(seed + 10 + f))
            row["early_" + sim.INTERVENTIONS[iv]] = {"share_regenerating": float(regen_bin(o["cls"]).mean())}
        out[FAMILIES[f]] = row
    return out


def sweeps(n=200, seed=31):
    out = {"residual_inflammation_days": {}, "history_days": {}}
    base = list(sim.ENVIRONMENTS["chronic"])
    for f in range(3):
        for key, idx, vals in [("residual_inflammation_days", 3, [0, 7, 14, 30, 60]), ("history_days", 0, [0, 30, 60, 120, 240])]:
            row = {}
            for v in vals:
                e = base.copy(); e[idx] = v
                if key == "history_days" and v == 0:
                    e[1] = 0.0
                sim.ENVIRONMENTS["_sweep"] = tuple(e)
                if "_sweep" not in sim.ENV_NAMES:
                    sim.ENV_NAMES.append("_sweep")
                rng = np.random.default_rng(seed + f); p = sample_params(n, f, rng)
                o = simulate(p, np.full(n, sim.ENV_NAMES.index("_sweep")), np.zeros(n, int), rng)
                row[str(v)] = round(float(regen_bin(o["cls"]).mean()), 3)
            out[key][FAMILIES[f]] = row
    sim.ENVIRONMENTS.pop("_sweep", None)
    if "_sweep" in sim.ENV_NAMES:
        sim.ENV_NAMES.remove("_sweep")
    return out


def ablations(n=300, seed=41):
    out = {}
    for f in range(3):
        row = {}
        for abl in [(), ("memory",), ("matrix",), ("timing",), ("spatial",)]:
            rng = np.random.default_rng(seed + f); p = sample_params(n, f, rng)
            o = simulate(p, np.full(n, CH), np.zeros(n, int), rng, ablate=abl)
            row["full_model" if not abl else "no_" + abl[0]] = {"share_regenerating": round(float(regen_bin(o["cls"]).mean()), 3),
                                                                 "mean_regen_frac": round(float(o["regen_frac"].mean()), 3)}
        out[FAMILIES[f]] = row
    return out


def sensitivity(n=1000, seed=51):
    out = {}
    for f in range(3):
        rng = np.random.default_rng(seed + f); p = sample_params(n, f, rng)
        o = simulate(p, np.full(n, CH), np.zeros(n, int), rng)
        y = o["regen_frac"]; keys = list(SHARED_RANGES) + [["thA", "thB", "thC"][f]]
        X = np.stack([p[k] for k in keys], 1)
        # partial rank correlation coefficients
        Rk = np.apply_along_axis(stats.rankdata, 0, X); ry = stats.rankdata(y)
        prcc = {}
        for j, k in enumerate(keys):
            others = np.delete(Rk, j, 1); A = np.c_[np.ones(n), others]
            rx = Rk[:, j] - A @ np.linalg.lstsq(A, Rk[:, j], rcond=None)[0]
            rr = ry - A @ np.linalg.lstsq(A, ry, rcond=None)[0]
            prcc[k] = float(np.corrcoef(rx, rr)[0, 1])
        top = sorted(prcc.items(), key=lambda t: -abs(t[1]))[:6]
        out[FAMILIES[f]] = {"top_prcc": [(k, round(v, 3)) for k, v in top]}
    return out


def developmental_contrast(n=300, seed=61):
    """Day-14 state: development vs chronic (all families pooled) - which developmental features are missing."""
    out = {}
    for env in ["development", "chronic"]:
        rng = np.random.default_rng(seed)
        fam = np.repeat(np.arange(3), n // 3)
        p = sample_params(len(fam), fam, rng)
        o = simulate(p, np.full(len(fam), ENV_NAMES.index(env)), np.zeros(len(fam), int), rng, record=True)
        ti = REC_DAYS.index(14)
        out[env] = {v: o["rec"][v][:, ti, :K].mean(1) for v in REC_VARS}
        out[env + "_regen"] = float(regen_bin(o["cls"]).mean())
    diff = {}
    for v in REC_VARS:
        a, b = out["development"][v], out["chronic"][v]
        sd = max(np.sqrt((a.var() + b.var()) / 2), 0.05)  # floor: development has ~zero variance in I
        diff[v] = round(float((b.mean() - a.mean()) / sd), 2)
    return {"share_regenerating": {"development": out["development_regen"], "chronic": out["chronic_regen"]},
            "day14_standardised_difference_chronic_minus_development": dict(sorted(diff.items(), key=lambda t: -abs(t[1])))}


def real_data_check():
    real = json.load(open(RES / "real" / "real_modules.json"))["PXD055817"]["modules"]
    call = lambda v: None if v is None else ("no clear change" if abs(v) < 0.25 else ("up" if v > 0 else "down"))
    # simulator: intact-PDL disease history (chronic env pre-phase) is family-independent for I and X
    rng = np.random.default_rng(71); p = sample_params(300, 9, rng)
    m, X, sen = sim._history(p, np.full(300, 120.0), np.full(300, 0.25))
    simdir = {"inflammation": "up (I > 0 throughout history)", "collagen_matrix": f"crosslinking X up to mean {X.mean():.2f}",
              "fibrosis_myofibroblast": "not modelled as cell abundance (X is crosslinking)",
              "ligament_identity": "fibroblast density unchanged in intact PDL", "mineral_bone_cementum": "not changed in intact PDL",
              "remodelling_proteases": "not modelled"}
    rows = {k: {"real_mean_log2fc": None if v["mean_log2fc"] is None else round(v["mean_log2fc"], 3),
                "real_call": call(v["mean_log2fc"]), "n_markers": v["n_markers_quantified"], "simulator": simdir.get(k)}
            for k, v in real.items()}
    return {"dataset": "PXD055817 rat PDL 3 healthy vs 5 periodontitis; no protein passes FDR 0.05",
            "modules": rows, "interpretation_rule": "|mean log2FC| < 0.25 = no clear change; component check only, cannot rank families"}


if __name__ == "__main__":
    t0 = time.time(); out = {}
    for name, fn in [("developmental_contrast", developmental_contrast), ("divergence", divergence),
                     ("hysteresis", hysteresis), ("sweeps", sweeps), ("ablations", ablations),
                     ("sensitivity", sensitivity), ("real_data_check", real_data_check)]:
        out[name] = fn(); print(name, "done", round(time.time() - t0), "s", flush=True)
    import hashlib
    out["sim_sha256_training_data"] = json.load(open(RES / "sim" / "data_info.json"))["sim_sha256"]
    out["sim_sha256_analysis"] = hashlib.sha256((ROOT / "src" / "sim.py").read_bytes()).hexdigest()
    out["sim_change_note"] = "after training data: post-hoc developmental cue (hysteresis test only) fixed; training/KT code paths unchanged"
    json.dump(out, open(RES / "analysis.json", "w"), indent=1)
    print(json.dumps(out, indent=1)[:6000])
