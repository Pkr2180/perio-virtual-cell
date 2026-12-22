"""Metacognitive feedback test: does the observer's audit of the learner improve the learner more than the same
amount of random extra data? (Feedback rule written after the observer lock and before this test was run.)

1. Audit: per (environment, intervention, family) cell on the validation set, compute ensemble NLL; flag the 6
   worst cells with >= 20 rows.
2. Targeted arm: 1,200 new sites drawn from the flagged (environment, family) pairs.
   Control arm: 1,200 new sites drawn from the ordinary training distribution.
3. Retrain 3 members x 100 epochs per arm on base + extra; compare with 3 members trained on base only
   (original members 0-2) on a fresh test set (overall and flagged cells).
"""
import sys, json, pathlib, time
import numpy as np, torch
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim import ENV_NAMES, INTERVENTIONS, FAMILIES
from gen_data import run_sites, TRAIN_ENVS
from learner import Learner, flatten, train_member, ensemble_predict, MOD

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
KEYS = ["cls", "regen_frac", "Fd", "Cm", "Fi", "Bn", "lje_frac", "mineral_frac", "X", "m", "day0", "env", "fam", "theta"]


def nll_rows(models, D):
    x, e, i, f, y, c = D
    mu, sd, p, ep = ensemble_predict(models, x, e, i, f)
    return (sd.log() + 0.5 * ((y - mu) / sd) ** 2 + 0.9189).sum(1).numpy(), e.numpy(), i.numpy(), f.numpy()


def gen(fams, envs, seed):
    rng = np.random.default_rng(seed); chunks = []
    for s in range(0, len(fams), 600):
        chunks.append(run_sites(np.asarray(fams[s:s + 600]), list(envs[s:s + 600]), rng))
    return {k: np.concatenate([c[k] for c in chunks]) for k in KEYS}


def cat(a, b):
    return {k: np.concatenate([a[k], b[k]]) for k in KEYS}


def load(k):
    m = Learner(); m.load_state_dict(torch.load(MOD / f"learner_{k}.pt", weights_only=True)); m.eval(); return m


if __name__ == "__main__":
    t0 = time.time()
    trd = dict(np.load(RES / "sim" / "train.npz")); vad = dict(np.load(RES / "sim" / "val.npz"))
    tr, va = flatten(trd), flatten(vad)
    orig = [load(k) for k in range(3)]
    nll, e, i, f = nll_rows(orig, va)
    cells = {}
    for a, b, c, v in zip(e, i, f, nll):
        cells.setdefault((int(a), int(b), int(c)), []).append(v)
    ranked = sorted([(np.mean(v), k) for k, v in cells.items() if len(v) >= 20], reverse=True)[:6]
    flagged = [k for _, k in ranked]
    pairs = sorted({(a, c) for a, b, c in flagged})
    rng = np.random.default_rng(5)
    n_extra = 1200
    pick = rng.integers(0, len(pairs), n_extra)
    t_env = [ENV_NAMES[pairs[j][0]] for j in pick]; t_fam = [pairs[j][1] for j in pick]
    envs, probs = list(TRAIN_ENVS), np.array(list(TRAIN_ENVS.values()))
    c_env = list(rng.choice(envs, n_extra, p=probs / probs.sum())); c_fam = list(rng.integers(0, 3, n_extra))
    targeted = gen(t_fam, t_env, 301); control = gen(c_fam, c_env, 302)
    # fresh test: ordinary distribution + flagged pairs
    te_env = list(rng.choice(envs, 600, p=probs / probs.sum())) + [ENV_NAMES[pairs[j][0]] for j in rng.integers(0, len(pairs), 300)]
    te_fam = list(rng.integers(0, 3, 600))
    te_fam += [pairs[j][1] for j in rng.integers(0, len(pairs), 300)]
    test = flatten(gen(te_fam, te_env, 303))
    arms = {"original": orig}
    for name, extra in [("targeted", targeted), ("random_control", control)]:
        D = flatten(cat(trd, extra))
        arms[name] = [train_member(100 + k, D, va, 100) for k in range(3)]
        print(name, "trained", round(time.time() - t0), flush=True)
    out = {"flagged_cells": [{"env": ENV_NAMES[a], "intervention": INTERVENTIONS[b], "family": FAMILIES[c], "val_nll": float(v)}
                             for v, (a, b, c) in ranked], "n_extra_sites_per_arm": n_extra}
    for name, ms in arms.items():
        n_, e_, i_, f_ = nll_rows(ms, test)
        mask = np.array([(a, b, c) in flagged for a, b, c in zip(e_, i_, f_)])
        out[name] = {"nll_all": float(n_.mean()), "nll_flagged_cells": float(n_[mask].mean()), "n_flagged_rows": int(mask.sum())}
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(RES / "feedback_test.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
