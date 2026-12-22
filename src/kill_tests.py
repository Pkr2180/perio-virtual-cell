"""Kill-tests KT1-KT3 (pass rules fixed in WORKPLAN.md before running). In silico only.

KT1 planted-cause recovery: hidden family in chronic sites; observer + learner must name it in >= 80% (chance 33%).
KT2 observer value: EIG-chosen comparisons vs fixed order vs random order, same sites and same outcomes (paired).
    Pass: fewer comparisons to the correct cause AND fewer confident-wrong conclusions than both; bootstrap 95% CI excludes 0.
KT3 robustness: other environments, out-of-distribution environments, wide parameter ranges, and mixed A+B truth.
"""
import sys, json, pathlib, time
import numpy as np, torch
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim import ENV_NAMES, INTERVENTIONS, FAMILIES
from gen_data import run_sites, day0_state, TRAIN_ENVS
from sim import sample_params
from learner import load_models, ensemble_predict
from observer import Observer, HYP

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIXED_ORDER = list(range(8))  # none, early_resolution, naive_progenitors, naive_matrix, barrier, cue, senolytic, hypoxia


def make_predictor(models):
    def predict_many(day0s, envs):
        n = len(day0s); rows = [(s, k, h) for s in range(n) for k in range(8) for h in range(3)]
        s_, k_, h_ = map(np.array, zip(*rows))
        x = torch.tensor(day0s[s_], dtype=torch.float32)
        mu, sd, p, ep = ensemble_predict(models, x, torch.tensor(envs[s_]), torch.tensor(k_), torch.tensor(h_))
        rs = lambda a: a.numpy().reshape(n, 8, 3, -1)
        return rs(mu), rs(sd), rs(ep), rs(p)
    return predict_many


def dev_reference(rng, trd):
    p = sample_params(400, 9, rng)
    d0 = day0_state(p, np.full(400, ENV_NAMES.index("development")))
    pooled = trd["day0"][:, :12, :4].reshape(-1, 4).std(0)
    return {f: (float(d0[:, :12, j].mean()), float(pooled[j])) for j, f in enumerate(["S", "I", "m", "X"])}


def hidden_sites(fam, envs, seed, wide=False):
    rng = np.random.default_rng(seed)
    return run_sites(np.asarray(fam), envs, rng, reps=3, wide=wide)


def run_policy(obs, H, pred, policy, budget, seed, stop=True):
    out = []
    mu, sd, ep, pc = pred
    for s in range(len(H["fam"])):
        y = np.stack([H["regen_frac"][s].mean(-1), H["Fd"][s].mean(-1)], -1)  # (8,2) replicate means
        obs.predict = (lambda d0, e, s=s: (mu[s], sd[s], ep[s], pc[s]))
        r = obs.run_case(H["day0"][s], H["env"][s], lambda k: y[k], policy=policy,
                         rng=np.random.default_rng(seed * 100003 + s), budget=budget, order=FIXED_ORDER, stop=stop)
        r["true"] = "mixed_A+B" if H["fam"][s] == -1 else FAMILIES[H["fam"][s]]
        out.append(r)
    return out


def summarise(reps, budget_main=4):
    correct = np.array([r["conclusion"] == r["true"] for r in reps])
    concluded = np.array([r["conclusion"] != "unresolved" for r in reps])
    n_used = np.array([r["n_comparisons"] for r in reps])
    within = correct & (n_used <= budget_main)
    steps_to_correct = np.where(correct, n_used, 9)
    return {"n": len(reps), "accuracy_within_%d" % budget_main: float(within.mean()),
            "accuracy_any": float(correct.mean()), "confident_wrong": float((concluded & ~correct).mean()),
            "unresolved": float((~concluded).mean()), "mean_comparisons_to_correct(9=never)": float(steps_to_correct.mean()),
            "_steps": steps_to_correct.tolist(), "_cw": (concluded & ~correct).astype(int).tolist()}


def boot_diff(a, b, seed=0, B=4000):
    a, b = np.asarray(a, float), np.asarray(b, float); rng = np.random.default_rng(seed); n = len(a)
    d = [(a[i] - b[i]).mean() for i in (rng.integers(0, n, (B, n)))]
    return {"mean_diff": float((a - b).mean()), "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}


def strip(s):
    return {k: v for k, v in s.items() if not k.startswith("_")}


if __name__ == "__main__":
    t0 = time.time()
    models = load_models(); predict_many = make_predictor(models)
    trd = dict(np.load(RES / "sim" / "train.npz"))
    obs = Observer(None, INTERVENTIONS, dev_reference(np.random.default_rng(7), trd))
    out = {"observer_lock": json.load(open(RES / "observer_rules.lock"))}

    # KT1: 60 blinded chronic sites (20 per family), budget 4
    fam = np.repeat(np.arange(3), 20); H1 = hidden_sites(fam, ["chronic"] * 60, 901)
    P1 = predict_many(H1["day0"], H1["env"])
    r1 = run_policy(obs, H1, P1, "eig", 4, 1)
    s1 = summarise(r1)
    s1["per_family_accuracy"] = {f: float(np.mean([r["conclusion"] == f for r in r1 if r["true"] == f])) for f in FAMILIES}
    s1["pass_rule"] = "accuracy_within_4 >= 0.80 (chance 0.33)"; s1["PASS"] = bool(s1["accuracy_within_4"] >= 0.80)
    out["KT1"] = strip(s1)
    with open(RES / "observer_log.jsonl", "w") as f:
        for r in r1:
            f.write(json.dumps(r) + "\n")
    print("KT1", strip(s1), flush=True)

    # KT2: 300 chronic sites, three policies on identical outcomes, budget up to 8
    fam = np.repeat(np.arange(3), 100); H2 = hidden_sites(fam, ["chronic"] * 300, 902)
    P2 = predict_many(H2["day0"], H2["env"])
    pol = {p: summarise(run_policy(obs, H2, P2, p, 8, 2)) for p in ["eig", "fixed", "random"]}
    kt2 = {p: strip(v) for p, v in pol.items()}
    for b in ["fixed", "random"]:
        kt2[f"eig_minus_{b}_comparisons"] = boot_diff(pol["eig"]["_steps"], pol[b]["_steps"])
        kt2[f"eig_minus_{b}_confident_wrong"] = boot_diff(pol["eig"]["_cw"], pol[b]["_cw"])
    fewer = all(kt2[f"eig_minus_{b}_comparisons"]["ci95"][1] < 0 for b in ["fixed", "random"])
    safer = all(kt2[f"eig_minus_{b}_confident_wrong"]["mean_diff"] <= 0 for b in ["fixed", "random"])
    safer_sig = all(kt2[f"eig_minus_{b}_confident_wrong"]["ci95"][1] < 0 for b in ["fixed", "random"])
    kt2["pass_rule"] = "fewer comparisons (CI<0 vs both) AND fewer confident-wrong (CI<0 vs both)"
    kt2["fewer_comparisons_significant"] = bool(fewer); kt2["confident_wrong_not_higher"] = bool(safer)
    kt2["confident_wrong_lower_significant"] = bool(safer_sig); kt2["PASS"] = bool(fewer and safer_sig)
    out["KT2"] = kt2
    print("KT2", json.dumps({k: v for k, v in kt2.items()}, indent=0)[:1500], flush=True)

    # KT3: robustness
    kt3 = {}
    cases = [(e, False, None) for e in ["post_inflammatory", "acute", "ageing", "fibrotic", "hypoxia",
                                        "combined", "metabolic_dysfunction"]] + [("chronic", True, None), ("chronic", False, "mixed")]
    for j, (env, wide, mode) in enumerate(cases):
        fam = np.full(30, -1) if mode == "mixed" else np.repeat(np.arange(3), 10)
        H = hidden_sites(fam, [env] * 30, 1000 + j, wide=wide)
        P = predict_many(H["day0"], H["env"])
        rr = run_policy(obs, H, P, "eig", 4, 3)
        key = env + ("_wide_theta" if wide else "") + ("_mixed_A+B_truth" if mode else "")
        s = strip(summarise(rr)); s["in_training_distribution"] = env in TRAIN_ENVS and not wide and mode is None
        if mode == "mixed":
            s["conclusions"] = {c: int(sum(r["conclusion"] == c for r in rr)) for c in HYP + ["unresolved"]}
        kt3[key] = s
        print("KT3", key, s, flush=True)
    out["KT3"] = kt3
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(RES / "kill_tests.json", "w"), indent=1)
