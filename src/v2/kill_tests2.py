"""v2 kill-tests exactly as in PREREG_v2.md (locked). Fresh seeds (5000+) never used before."""
import sys, json, pathlib, time
import numpy as np, torch
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim2 import ACTIONS, INTERVENTIONS, FAMILIES
from gen_data2 import run_sites
from learner2 import load_models, ens
from observer2 import Observer2, HYP

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "v2"
NA = len(ACTIONS)


def predict(models, H):
    n = len(H["fam"]); s = np.repeat(np.arange(n), NA * 6); k = np.tile(np.repeat(np.arange(NA), 6), n); h = np.tile(np.arange(6), n * NA)
    mu, sd, ep = ens(models, torch.tensor(H["day0"][s]), torch.tensor(H["env"][s]), torch.tensor(k), torch.tensor(h))
    rs = lambda a: a.numpy().reshape(n, NA, 6, 5)
    return rs(mu), rs(sd), rs(ep)


def sites(fam, env, seed, wider=False):
    rng = np.random.default_rng(seed); out = []
    for s in range(0, len(fam), 150):
        out.append(run_sites(np.asarray(fam[s:s + 150]), [env] * len(fam[s:s + 150]), rng, wider=wider))
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]}


def run(obs, H, P, policy, budget, seed):
    out = []
    for s in range(len(H["fam"])):
        r = obs.run_case((P[0][s], P[1][s], P[2][s]), lambda k, s=s: H["Y"][s, k], policy=policy,
                         rng=np.random.default_rng(seed * 100003 + s), budget=budget, order=list(range(NA)))
        r["true"] = FAMILIES[H["fam"][s]]; out.append(r)
    return out


def summ(reps, cap):
    true = [r["true"] for r in reps]; conc = [r["conclusion"] for r in reps]; n_used = np.array([r["n_comparisons"] for r in reps])
    correct = np.array([c == t for c, t in zip(conc, true)]); concluded = np.array([c != "unresolved" for c in conc])
    return {"n": len(reps), "accuracy_within_4": float((correct & (n_used <= 4)).mean()), "accuracy_any": float(correct.mean()),
            "confident_wrong": float((concluded & ~correct).mean()), "unresolved": float((~concluded).mean()),
            "mean_comparisons_to_correct": float(np.where(correct, n_used, cap).mean()),
            "_steps": np.where(correct, n_used, cap).tolist(), "_cw": (concluded & ~correct).astype(int).tolist()}


def boot(a, b, B=4000):
    a, b = np.asarray(a, float), np.asarray(b, float); rng = np.random.default_rng(0); n = len(a)
    d = [(a[i] - b[i]).mean() for i in rng.integers(0, n, (B, n))]
    return {"mean_diff": float((a - b).mean()), "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}


strip = lambda s: {k: v for k, v in s.items() if not k.startswith("_")}

if __name__ == "__main__":
    t0 = time.time()
    models = load_models(); Rg = np.load(RES / "R_groups.npy")
    obs = Observer2(ACTIONS, len(INTERVENTIONS), Rg)
    out = {"prereg_lock": json.load(open(RES / "prereg.lock")), "observer_lock": json.load(open(RES / "observer2.lock"))}

    H = sites(np.repeat([0, 1, 2], 30), "chronic", 5001); P = predict(models, H); r = run(obs, H, P, "eig", 4, 1)
    s = summ(r, 12); s["per_family_accuracy_within_4"] = {f: float(np.mean([x["conclusion"] == f and x["n_comparisons"] <= 4 for x in r if x["true"] == f])) for f in FAMILIES[:3]}
    s["PASS"] = bool(s["accuracy_within_4"] >= 0.80 and min(s["per_family_accuracy_within_4"].values()) >= 0.60 and s["confident_wrong"] <= 0.05)
    s["rule"] = ">=80% overall, >=60% each family, confident-wrong <=5%"
    s["actions_used"] = {a: int(sum(t["action"] == a for x in r for t in x["trace"])) for a in ACTIONS}
    out["KT1prime"] = strip(s); print("KT1'", strip(s), flush=True)
    with open(RES / "observer2_log.jsonl", "w") as f:
        for x in r:
            f.write(json.dumps(x) + "\n")

    H = sites(np.repeat([3, 4, 5], 20), "chronic", 5002); P = predict(models, H); r = run(obs, H, P, "eig", 4, 2)
    ok = np.mean([x["conclusion"] in (x["true"], "unresolved") for x in r])
    single_wrong = np.mean([x["conclusion"] in FAMILIES[:3] for x in r])
    out["KT1b"] = {"n": len(r), "correct_mixture_or_unresolved": float(ok), "confident_single_cause": float(single_wrong),
                   "correct_mixture": float(np.mean([x["conclusion"] == x["true"] for x in r])),
                   "conclusions": {c: int(sum(x["conclusion"] == c for x in r)) for c in HYP + ["unresolved"]},
                   "rule": "correct mixture or unresolved >=80%; confident single cause <=10%",
                   "PASS": bool(ok >= 0.80 and single_wrong <= 0.10)}
    print("KT1b", out["KT1b"], flush=True)

    H = sites(np.repeat([0, 1, 2], 100), "chronic", 5003); P = predict(models, H)
    pol = {p: summ(run(obs, H, P, p, NA, 3), 12) for p in ["eig", "fixed", "random"]}
    kt2 = {p: strip(v) for p, v in pol.items()}
    for b in ["fixed", "random"]:
        kt2[f"eig_minus_{b}_comparisons"] = boot(pol["eig"]["_steps"], pol[b]["_steps"])
        kt2[f"eig_minus_{b}_confident_wrong"] = boot(pol["eig"]["_cw"], pol[b]["_cw"])
    kt2["PASS"] = bool(all(kt2[f"eig_minus_{b}_comparisons"]["ci95"][1] < 0 and kt2[f"eig_minus_{b}_confident_wrong"]["ci95"][1] < 0
                           for b in ["fixed", "random"]))
    kt2["rule"] = "fewer comparisons AND fewer confident-wrong than fixed and random (95% CI < 0)"
    out["KT2"] = kt2; print("KT2", json.dumps(kt2)[:1500], flush=True)

    kt3 = {}
    for j, (env, wider) in enumerate([("post_inflammatory", False), ("acute", False), ("ageing", False), ("fibrotic", False),
                                      ("hypoxia", False), ("combined", False), ("metabolic_dysfunction", False), ("chronic", True)]):
        H = sites(np.repeat([0, 1, 2], 10), env, 5100 + j, wider=wider); P = predict(models, H)
        kt3[env + ("_wider_than_trained" if wider else "")] = strip(summ(run(obs, H, P, "eig", 4, 4), 12))
        print("KT3", env, wider, kt3[list(kt3)[-1]], flush=True)
    out["KT3"] = kt3; out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(RES / "kill_tests2.json", "w"), indent=1)
