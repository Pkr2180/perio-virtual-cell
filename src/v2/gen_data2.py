"""v2 data: every site run under 9 interventions x 6 replicates; two assays read from the untreated replicates.
Observation per action = mean over 6 replicates of 5 readouts (matches what the observer sees at test time)."""
import sys, json, hashlib, pathlib, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim2 import simulate, sample_params, ENV_NAMES, INTERVENTIONS, ACTIONS, FAMILIES, N, K, REC_DAYS

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUTD = ROOT / "results" / "v2"
TRAIN_ENVS = {"chronic": 0.40, "post_inflammatory": 0.15, "acute": 0.10, "healthy_adult": 0.10,
              "ageing": 0.0625, "fibrotic": 0.0625, "hypoxia": 0.0625, "mechanical_stress": 0.0625}
READ_IV = ["regen_frac", "Fd", "Cm", "lje_frac", "Fi"]
READ_TC = ["S_d7", "S_d14", "Cb_d14", "Cm_d30", "Ep_d14"]
READ_MK = ["sen_apical_d0", "m_apical_d0", "X_d0", "S_apical_d0", "I_d0"]
REPS = 6
ASSAY_NOISE = 0.10  # relative measurement noise per replicate for assays


def day0_state(p, env_idx):
    p0 = dict(p)
    for g in "ABC":
        p0["th" + g] = p0["th" + g] * 0
    r = simulate(p0, env_idx, np.zeros(len(env_idx), int), np.random.default_rng(0), T=0.0, record=True)["rec"]
    defect = np.broadcast_to((np.arange(N) < K).astype(np.float32), (len(env_idx), N))
    return np.stack([r["S"][:, 0], r["I"][:, 0], r["m"][:, 0], r["X"][:, 0], defect], -1)


def run_sites(fam, env_names, rng, wider=False, reps=REPS):
    fam = np.asarray(fam); n = len(fam)
    env_idx = np.array([ENV_NAMES.index(e) for e in env_names])
    p = sample_params(n, fam, rng, wider=wider)
    d0 = day0_state(p, env_idx)
    rp = lambda v, m: np.repeat(v, m)
    # (a) interventions 1..8, reps each
    ivs = np.arange(1, len(INTERVENTIONS)); m = len(ivs) * reps
    o = simulate({k: rp(v, m) for k, v in p.items()}, rp(env_idx, m), np.tile(np.repeat(ivs, reps), n), rng)
    Y = np.zeros((n, len(ACTIONS), 5), np.float32)
    regen_share = np.zeros((n, len(INTERVENTIONS)), np.float32)
    for j, key in enumerate(READ_IV):
        Y[:, 1:len(INTERVENTIONS), j] = o[key].reshape(n, len(ivs), reps).mean(-1)
    regen_share[:, 1:] = ((o["cls"] >= 3) & (o["cls"] <= 4)).reshape(n, len(ivs), reps).mean(-1)
    # (b) untreated, recorded -> 'none' outcome + assays
    o0 = simulate({k: rp(v, reps) for k, v in p.items()}, rp(env_idx, reps), np.zeros(n * reps, int), rng, record=True)
    for j, key in enumerate(READ_IV):
        Y[:, 0, j] = o0[key].reshape(n, reps).mean(-1)
    regen_share[:, 0] = ((o0["cls"] >= 3) & (o0["cls"] <= 4)).reshape(n, reps).mean(-1)
    rec = o0["rec"]; d = lambda day: REC_DAYS.index(day)
    tc = np.stack([rec["S"][:, d(7), :K].mean(1), rec["S"][:, d(14), :K].mean(1), rec["Cb"][:, d(14), :K].mean(1),
                   rec["Cm"][:, d(30), :K].mean(1), rec["Ep"][:, d(14), :K].mean(1)], -1)
    mk = np.stack([np.asarray(o0["sen_hist"]), np.asarray(o0["m_hist"]), rec["X"][:, 0, K:].mean(1),
                   rec["S"][:, 0, K:].mean(1), rec["I"][:, 0, :K].mean(1)], -1)
    noisy = lambda a: a * np.exp(rng.normal(0, ASSAY_NOISE, a.shape))
    Y[:, len(INTERVENTIONS)] = noisy(tc).reshape(n, reps, 5).mean(1)
    Y[:, len(INTERVENTIONS) + 1] = noisy(mk).reshape(n, reps, 5).mean(1)
    return {"Y": Y, "regen_share": regen_share, "day0": d0.astype(np.float32), "env": env_idx, "fam": fam}


def make(n_per_family, seed, out, envs=TRAIN_ENVS):
    rng = np.random.default_rng(seed)
    names, probs = list(envs), np.array(list(envs.values()))
    fam = np.repeat(np.arange(len(FAMILIES)), n_per_family)
    env_names = rng.choice(names, size=len(fam), p=probs / probs.sum())
    t0 = time.time(); ch = []
    for s in range(0, len(fam), 300):
        ch.append(run_sites(fam[s:s + 300], env_names[s:s + 300], rng))
        print(out.name, s + 300, "/", len(fam), round(time.time() - t0), "s", flush=True)
    data = {k: np.concatenate([c[k] for c in ch]) for k in ch[0]}
    np.savez_compressed(out, **data)
    return {"sites": int(len(fam)), "runs": int(len(fam) * len(INTERVENTIONS) * REPS), "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    OUTD.mkdir(parents=True, exist_ok=True)
    info = {"sim2_sha256": hashlib.sha256((ROOT / "src" / "v2" / "sim2.py").read_bytes()).hexdigest(),
            "prereg_sha256": json.load(open(OUTD / "prereg.lock"))["sha256"]}
    info["train"] = make(1000, 1101, OUTD / "train.npz")
    info["val"] = make(200, 1202, OUTD / "val.npz")
    json.dump(info, open(OUTD / "data_info.json", "w"), indent=1)
    print(json.dumps(info, indent=1))
