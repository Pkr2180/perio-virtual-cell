"""S6: AI 2 - the frozen metacognitive observer (in silico). No trainable weights.

This file is hashed (results/observer_rules.lock) before any learner prediction is shown to it.
It never updates. It reads the learner's predictions, chooses virtual comparisons, keeps a ledger of failed
explanations, and answers ten fixed questions about the learner's account of each site.

Hypotheses H = {A_intrinsic, B_environment, C_coordination}.
Evidence per comparison: replicate-mean readouts y = [regen_frac, Fd] vs learner N(mu_h, sd_h) for each h.
"""
import numpy as np, torch

# ---- frozen rules (any change invalidates the lock) ----
PRIOR = np.ones(3) / 3
STOP_POSTERIOR = 0.90        # conclude when one hypothesis reaches this
ELIMINATE = 0.05             # hypothesis enters failed-explanation ledger below this
BUDGET = 4                   # virtual comparisons per site in the main test
TEMPER = 0.5                 # readouts are correlated; halve log-likelihood to avoid overconfidence
EIG_SAMPLES = 256
EPISTEMIC_FLAG = 0.08        # learner ensemble disagreement that makes evidence 'unsupported'
DOMINANCE_FLAG = 0.80        # one comparison carrying >80% of log-evidence is flagged
HYP = ["A_intrinsic", "B_environment", "C_coordination"]
MECH = {"A_intrinsic": "progenitors have lost capacity (inflammatory memory, senescence)",
        "B_environment": "the wound-bed matrix restricts progenitors (fibrotic crosslinked ECM)",
        "C_coordination": "cementum forms too late relative to fibres and epithelium (delayed cementogenic cue)"}
QUESTION_TESTS = {"memory": "naive_progenitors", "matrix": "naive_matrix", "timing": "developmental_cue"}
DAY0_FEATURES = ["S", "I", "m", "X"]


def _logpdf(y, mu, sd):
    return -np.log(sd) - 0.5 * ((y - mu) / sd) ** 2 - 0.9189385


class Observer:
    def __init__(self, predict_fn, interventions, dev_reference):
        """predict_fn(day0 (N,5), env_idx) -> mu (n_iv, 3, 2), sd (n_iv, 3, 2), epistemic (n_iv, 3, 2), pcls (n_iv,3,6)
        dev_reference: dict feature -> (mean, sd) of day-0 state under 'development'."""
        self.predict = predict_fn; self.IV = interventions; self.dev = dev_reference

    def eig(self, post, mu, sd, rng):
        h = rng.choice(3, size=EIG_SAMPLES, p=post)
        y = mu[h] + sd[h] * rng.normal(size=(EIG_SAMPLES, mu.shape[-1]))
        ll = TEMPER * _logpdf(y[:, None, :], mu[None], sd[None]).sum(-1)  # (S,3)
        lp = ll + np.log(post + 1e-300)[None]
        lp -= lp.max(1, keepdims=True); q = np.exp(lp); q /= q.sum(1, keepdims=True)
        Hpost = -(q * np.log(q + 1e-300)).sum(1).mean()
        H0 = -(post * np.log(post + 1e-300)).sum()
        return H0 - Hpost

    def run_case(self, day0, env_idx, oracle, policy="eig", rng=None, budget=BUDGET, order=None, stop=True):
        rng = rng or np.random.default_rng(0)
        mu, sd, ep, pc = self.predict(day0, env_idx)
        post = PRIOR.copy(); done = []; trace = []; ledger = []; contrib = []
        remaining = list(range(len(self.IV)))
        if policy == "random":
            order = list(rng.permutation(len(self.IV)))
        for step in range(budget):
            if policy == "eig":
                gains = {k: self.eig(post, mu[k], sd[k], rng) for k in remaining}
                k = max(gains, key=gains.get)
            else:
                k = [j for j in order if j in remaining][0]
                gains = None
            remaining.remove(k); done.append(k)
            y = oracle(k)
            ll = TEMPER * _logpdf(y[None], mu[k], sd[k]).sum(-1)
            contrib.append(ll - ll.max())
            lp = np.log(post + 1e-300) + ll; lp -= lp.max(); post = np.exp(lp); post /= post.sum()
            for h in range(3):
                if post[h] < ELIMINATE and HYP[h] not in [L["hypothesis"] for L in ledger]:
                    ledger.append({"hypothesis": HYP[h], "eliminated_by": self.IV[k], "step": step + 1,
                                   "observed": y.round(3).tolist(), "predicted_under_h": mu[k, h].round(3).tolist()})
            trace.append({"step": step + 1, "comparison": self.IV[k], "observed": y.round(3).tolist(),
                          "posterior": post.round(4).tolist(),
                          "eig": None if gains is None else round(float(gains[k]), 4)})
            if stop and post.max() >= STOP_POSTERIOR:
                break
        return self.report(day0, mu, sd, ep, post, done, trace, ledger, contrib)

    def report(self, day0, mu, sd, ep, post, done, trace, ledger, contrib):
        top = int(post.argmax()); order = np.argsort(-post); second = int(order[1])
        concluded = bool(post.max() >= STOP_POSTERIOR)
        # Q2: day-0 deviation from the developmental reference (correlate, not cause)
        dev = {}
        for j, f in enumerate(DAY0_FEATURES):
            m, s = self.dev[f]; v = float(day0[:12, j].mean())
            dev[f] = round((v - m) / (s + 1e-3), 2)
        # Q8: is the conclusion resting on an uncertain learner region or a single comparison?
        epi = float(np.mean([ep[k, top].max() for k in done]))
        ev = np.array([c[top] - np.max(np.delete(c, top)) for c in contrib]) if contrib else np.array([0.0])
        pos = np.clip(ev, 0, None); dom = float(pos.max() / pos.sum()) if pos.sum() > 0 else 0.0
        # Q9: falsifier = untested-or-tested comparison that best separates top-2 hypotheses
        sep = [(abs(mu[k, top, 0] - mu[k, second, 0]) / np.sqrt(sd[k, top, 0] ** 2 + sd[k, second, 0] ** 2), k)
               for k in range(len(self.IV))]
        fs, fk = max(sep)
        tested = {self.IV[k] for k in done}
        q5_7 = {}
        for q, ivname in QUESTION_TESTS.items():
            k = self.IV.index(ivname)
            q5_7[q] = {"tested": ivname in tested,
                       "predicted_regen_gain_if_causal": round(float(mu[k, {"memory": 0, "matrix": 1, "timing": 2}[q], 0]
                                                                     - mu[0, {"memory": 0, "matrix": 1, "timing": 2}[q], 0]), 3)}
        return {
            "posterior": dict(zip(HYP, post.round(4).tolist())), "conclusion": HYP[top] if concluded else "unresolved",
            "n_comparisons": len(done), "trace": trace, "failed_explanations": ledger,
            "Q1_why_repair": MECH[HYP[top]] if concluded else "not resolved: " + " vs ".join(HYP[i] for i in order[:2]),
            "Q2_deviation_from_developmental_reference_z": dev,
            "Q3_alternative_explanations": [HYP[i] for i in range(3) if i != top and post[i] >= 0.10],
            "Q4_mineral_vs_regeneration": "audited globally on validation set (learner_metrics.json)",
            "Q5_Q7_memory_matrix_timing": q5_7,
            "Q8_unsupported_assumption": {"mean_epistemic_sd_on_used_comparisons": round(epi, 3),
                                          "single_comparison_dominance": round(dom, 3),
                                          "flag": bool(epi > EPISTEMIC_FLAG or (dom > DOMINANCE_FLAG and len(done) > 1))},
            "Q9_falsifier": {"comparison": self.IV[fk], "separation_z": round(float(fs), 2),
                             "predicted_regen_frac": {HYP[top]: round(float(mu[fk, top, 0]), 3),
                                                      HYP[second]: round(float(mu[fk, second, 0]), 3)}},
            "Q10_next_comparison": None if concluded else "highest expected information gain among untested comparisons",
        }
