"""Generate simulated training/validation sites (in silico).

A 'site' = one parameter draw (family, theta, shared biology) in one environment.
Each site is run under all 8 virtual interventions with the same parameters.
Learner input (family-independent by construction): day-0 spatial state [S, I, m, X, defect] + environment.
Observation used by the observer: mean over replicates of regen_frac and Fd (disorganised fibre).
"""
import sys, json, hashlib, pathlib, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim import (simulate, sample_params, ENV_NAMES, INTERVENTIONS, FAMILIES, N, K)

ROOT = pathlib.Path(__file__).resolve().parents[1]
TRAIN_ENVS = {"chronic": 0.40, "post_inflammatory": 0.15, "acute": 0.10, "healthy_adult": 0.10,
              "ageing": 0.0625, "fibrotic": 0.0625, "hypoxia": 0.0625, "mechanical_stress": 0.0625}
OOD_ENVS = ["combined", "metabolic_dysfunction"]   # never used for training
OBS = ["regen_frac", "Fd"]


def day0_state(p, env_idx):
    """Family-independent day-0 state (history is driven by memory/matrix kinetics shared by all families)."""
    out = simulate(p, env_idx, np.zeros(len(env_idx), int), np.random.default_rng(0), T=0.0, record=True)
    r = out["rec"]
    defect = np.broadcast_to((np.arange(N) < K).astype(np.float32), (len(env_idx), N))
    return np.stack([r["S"][:, 0], r["I"][:, 0], r["m"][:, 0], r["X"][:, 0], defect], -1)


def run_sites(fam, env_names, rng, reps=1, ivs=range(8), wide=False, theta=None, ablate=()):
    """fam: (n,) family indices (-1 = mixed A+B). Returns dict with day0, outcomes (n, len(ivs), reps, ...)."""
    fam = np.asarray(fam); n = len(fam)
    env_idx = np.array([ENV_NAMES.index(e) for e in env_names])
    p = sample_params(n, fam, rng, wide=wide, theta=theta)
    # the sensitivity to thA in day-0 S (senescence) is removed from learner input by zeroing family thetas
    p0 = dict(p); p0["thA"] = p0["thA"] * 0; p0["thB"] = p0["thB"] * 0; p0["thC"] = p0["thC"] * 0
    d0 = day0_state(p0, env_idx)
    ivs = list(ivs); R = n * len(ivs) * reps
    rep_p = {k: np.repeat(np.repeat(v[:, None], len(ivs), 1)[:, :, None], reps, 2).reshape(R) for k, v in p.items()}
    iv_arr = np.repeat(np.repeat(np.array(ivs)[None, :], n, 0)[:, :, None], reps, 2).reshape(R)
    env_arr = np.repeat(np.repeat(env_idx[:, None], len(ivs), 1)[:, :, None], reps, 2).reshape(R)
    o = simulate(rep_p, env_arr, iv_arr, rng, ablate=ablate)
    shape = (n, len(ivs), reps)
    res = {k: o[k].reshape(shape) for k in ["cls", "regen_frac", "Fd", "Cm", "Fi", "Bn", "lje_frac", "mineral_frac", "X", "m"]}
    res.update(day0=d0, env=env_idx, fam=fam, theta=np.maximum.reduce([p["thA"], p["thB"], p["thC"]]),
               params={k: v for k, v in p.items()})
    return res


def make_training(n_per_family, seed, out):
    rng = np.random.default_rng(seed)
    envs, probs = list(TRAIN_ENVS), np.array(list(TRAIN_ENVS.values()))
    fam = np.repeat(np.arange(3), n_per_family)
    env_names = rng.choice(envs, size=len(fam), p=probs / probs.sum())
    t0 = time.time(); chunks = []
    for s in range(0, len(fam), 1500):
        chunks.append(run_sites(fam[s:s + 1500], env_names[s:s + 1500], rng))
    keys = ["cls", "regen_frac", "Fd", "Cm", "Fi", "Bn", "lje_frac", "mineral_frac", "X", "m", "day0", "env", "fam", "theta"]
    data = {k: np.concatenate([c[k] for c in chunks]) for k in keys}
    np.savez_compressed(out, **data)
    return {"file": str(out), "sites": int(len(fam)), "runs": int(len(fam) * 8), "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    (ROOT / "results" / "sim").mkdir(parents=True, exist_ok=True)
    simsha = hashlib.sha256((ROOT / "src" / "sim.py").read_bytes()).hexdigest()
    info = {"sim_sha256": simsha}
    info["train"] = make_training(2000, 101, ROOT / "results" / "sim" / "train.npz")
    info["val"] = make_training(400, 202, ROOT / "results" / "sim" / "val.npz")
    json.dump(info, open(ROOT / "results" / "sim" / "data_info.json", "w"), indent=1)
    print(json.dumps(info, indent=1))
