"""v2 frozen observer (PREREG_v2). No trainable weights. Locked (results/v2/observer2.lock) before v2 learner training.

Hypotheses: A, B, C, A+B, A+C, B+C. Actions: 9 interventions + 2 assays, each usable once.
Evidence: replicate-mean 5-readout vector y_k vs learner N(mu_kh, Sigma_kh) with
Sigma_kh = diag(sd_kh) R_g diag(sd_kh); R_g = residual correlation of action group g measured on the validation set
(passed in as data, estimated by a fixed rule in learner2.py). No tempering.
"""
import numpy as np

HYP = ["A_intrinsic", "B_environment", "C_coordination", "A+B", "A+C", "B+C"]
PRIOR = np.ones(6) / 6
STOP_POSTERIOR = 0.90
ELIMINATE = 0.05
BUDGET = 4
EIG_SAMPLES = 256
EPISTEMIC_FLAG = 0.08
SINGLE = {0, 1, 2}


def group_of(k, n_iv):
    return 0 if k < n_iv else (1 if k == n_iv else 2)


def mvn_logpdf(y, mu, sd, R):
    """y (...,5), mu (...,5), sd (...,5), R (5,5) -> (...)"""
    z = (y - mu) / sd
    Ri = np.linalg.inv(R); _, logdet = np.linalg.slogdet(R)
    return -0.5 * np.einsum("...i,ij,...j->...", z, Ri, z) - np.log(sd).sum(-1) - 0.5 * logdet - 0.5 * len(R) * 1.8378771


class Observer2:
    def __init__(self, actions, n_interventions, R_groups):
        self.A = actions; self.niv = n_interventions; self.R = R_groups

    def _ll(self, y, mu, sd, k):
        return mvn_logpdf(y, mu, sd, self.R[group_of(k, self.niv)])

    def eig(self, post, mu, sd, k, rng):
        h = rng.choice(6, size=EIG_SAMPLES, p=post)
        L = np.linalg.cholesky(self.R[group_of(k, self.niv)])
        y = mu[h] + sd[h] * (rng.normal(size=(EIG_SAMPLES, 5)) @ L.T)
        ll = self._ll(y[:, None, :], mu[None], sd[None], k)
        lp = ll + np.log(post + 1e-300)[None]; lp -= lp.max(1, keepdims=True)
        q = np.exp(lp); q /= q.sum(1, keepdims=True)
        return -(post * np.log(post + 1e-300)).sum() + (q * np.log(q + 1e-300)).sum(1).mean()

    def run_case(self, pred, oracle, policy="eig", rng=None, budget=BUDGET, order=None, stop=True):
        mu, sd, ep = pred  # (n_actions, 6, 5)
        rng = rng or np.random.default_rng(0)
        post = PRIOR.copy(); done, trace, ledger = [], [], []
        remaining = list(range(len(self.A)))
        if policy == "random":
            order = list(rng.permutation(len(self.A)))
        for step in range(budget):
            if policy == "eig":
                gains = {k: self.eig(post, mu[k], sd[k], k, rng) for k in remaining}
                k = max(gains, key=gains.get)
            else:
                k = [j for j in order if j in remaining][0]; gains = None
            remaining.remove(k); done.append(k)
            y = oracle(k)
            lp = np.log(post + 1e-300) + self._ll(y[None], mu[k], sd[k], k)
            lp -= lp.max(); post = np.exp(lp); post /= post.sum()
            for h in range(6):
                if post[h] < ELIMINATE and HYP[h] not in [L["hypothesis"] for L in ledger]:
                    ledger.append({"hypothesis": HYP[h], "eliminated_by": self.A[k], "step": step + 1})
            trace.append({"step": step + 1, "action": self.A[k], "posterior": post.round(4).tolist(),
                          "eig": None if gains is None else round(float(gains[k]), 4)})
            if stop and post.max() >= STOP_POSTERIOR:
                break
        top = int(post.argmax()); concluded = bool(post.max() >= STOP_POSTERIOR)
        second = int(np.argsort(-post)[1])
        sep = [(float(np.abs((mu[k, top] - mu[k, second]) / np.sqrt(sd[k, top] ** 2 + sd[k, second] ** 2)).max()), k)
               for k in range(len(self.A))]
        fs, fk = max(sep)
        return {"posterior": dict(zip(HYP, post.round(4).tolist())), "conclusion": HYP[top] if concluded else "unresolved",
                "n_comparisons": len(done), "trace": trace, "failed_explanations": ledger,
                "alternatives": [HYP[i] for i in range(6) if i != top and post[i] >= 0.10],
                "unsupported_flag": bool(np.mean([ep[k, top].max() for k in done]) > EPISTEMIC_FLAG),
                "falsifier": {"action": self.A[fk], "max_separation_z": round(fs, 2)}}
