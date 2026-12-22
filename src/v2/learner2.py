"""v2 learner: chain-graph network conditioned on environment, action (9 interventions + 2 assays) and hypothesis
(6 incl. mixtures). Predicts mean and sd of the 5 replicate-mean readouts. 5-member ensemble, 100 epochs.
Fixed rule for the observer's correlation matrices: R_g = correlation of standardised validation residuals,
pooled over hypotheses, per action group g (interventions, time-course assay, marker assay), shrunk 10% to identity."""
import sys, json, pathlib, time
import numpy as np, torch, torch.nn as nn
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim2 import ENV_NAMES, ACTIONS, INTERVENTIONS, FAMILIES

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "v2"; MOD = ROOT / "models" / "v2"; MOD.mkdir(parents=True, exist_ok=True)
NE, NA, NF = len(ENV_NAMES), len(ACTIONS), len(FAMILIES)
torch.set_num_threads(4)


class Learner2(nn.Module):
    def __init__(self, fin=5, h=48):
        super().__init__()
        self.enc = nn.Linear(fin, h)
        self.g = nn.ModuleList([nn.Linear(2 * h, h) for _ in range(3)])
        self.head = nn.Sequential(nn.Linear(2 * h + NE + NA + NF, 160), nn.ReLU(), nn.Linear(160, 160), nn.ReLU())
        self.mu = nn.Linear(160, 5); self.ls = nn.Linear(160, 5)

    def forward(self, x, env, act, fam):
        h = torch.relu(self.enc(x))
        for g in self.g:
            nb = torch.zeros_like(h); nb[:, 1:] += h[:, :-1]; nb[:, :-1] += h[:, 1:]; nb[:, 1:-1] /= 2
            h = h + torch.relu(g(torch.cat([h, nb], -1)))
        oh = nn.functional.one_hot
        z = self.head(torch.cat([h.mean(1), h.max(1)[0], oh(env, NE).float(), oh(act, NA).float(), oh(fam, NF).float()], -1))
        return self.mu(z), self.ls(z).clamp(-6, 1)


def flatten(d):
    n = len(d["fam"]); t = lambda a, dt=torch.float32: torch.tensor(np.asarray(a), dtype=dt)
    x = np.repeat(d["day0"][:, None], NA, 1).reshape(n * NA, *d["day0"].shape[1:])
    env = np.repeat(d["env"], NA); fam = np.repeat(d["fam"], NA); act = np.tile(np.arange(NA), n)
    return t(x), t(env, torch.long), t(act, torch.long), t(fam, torch.long), t(d["Y"].reshape(n * NA, 5))


def loss_fn(m, b):
    x, e, a, f, y = b
    mu, ls = m(x, e, a, f)
    return (ls + 0.5 * ((y - mu) / ls.exp()) ** 2).sum(1).mean()


def train_member(seed, tr, va, epochs=100):
    torch.manual_seed(seed)
    m = Learner2(); opt = torch.optim.Adam(m.parameters(), 2e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    n = len(tr[0]); hist = []
    for ep in range(epochs):
        m.train(); idx = torch.randperm(n); tot = 0.0
        for s in range(0, n, 1024):
            b = [a[idx[s:s + 1024]] for a in tr]; l = loss_fn(m, b)
            opt.zero_grad(); l.backward(); opt.step(); tot += l.item() * len(b[0])
        sch.step(); m.eval()
        with torch.no_grad():
            hist.append({"epoch": ep + 1, "train": tot / n, "val": loss_fn(m, va).item()})
    return m, hist


@torch.no_grad()
def ens(models, x, e, a, f):
    mus, sds = [], []
    for m in models:
        mu, ls = m(x, e, a, f); mus.append(mu); sds.append(ls.exp())
    mus, sds = torch.stack(mus), torch.stack(sds)
    return mus.mean(0), ((sds ** 2).mean(0) + mus.var(0)).sqrt(), mus.std(0)


def load_models():
    out = []
    for k in range(5):
        m = Learner2(); m.load_state_dict(torch.load(MOD / f"learner2_{k}.pt", weights_only=True)); m.eval(); out.append(m)
    return out


def correlation_groups(models, va):
    x, e, a, f, y = va
    mu, sd, _ = ens(models, x, e, a, f)
    z = ((y - mu) / sd).numpy(); a = a.numpy()
    groups = [a < len(INTERVENTIONS), a == len(INTERVENTIONS), a == len(INTERVENTIONS) + 1]
    Rs = []
    for g in groups:
        R = np.nan_to_num(np.corrcoef(z[g].T), nan=0.0); np.fill_diagonal(R, 1.0); R = 0.9 * R + 0.1 * np.eye(5); Rs.append(R)
    return Rs, mu, sd, y


if __name__ == "__main__":
    t0 = time.time()
    trd = dict(np.load(RES / "train.npz")); vad = dict(np.load(RES / "val.npz"))
    tr, va = flatten(trd), flatten(vad)
    models, logs = [], []
    for k in range(5):
        m, h = train_member(k, tr, va); torch.save(m.state_dict(), MOD / f"learner2_{k}.pt"); models.append(m); logs.append(h)
        print("member", k, h[-1], round(time.time() - t0), flush=True)
    Rs, mu, sd, y = correlation_groups(models, va)
    np.save(RES / "R_groups.npy", np.stack(Rs))
    z = ((y - mu) / sd).abs()
    a = va[2].numpy()
    met = {"val_rows": int(len(y)), "coverage_90": float((z < 1.645).float().mean()),
           "coverage_90_by_group": {g: float((z[torch.tensor(msk)] < 1.645).float().mean()) for g, msk in
                                    [("interventions", a < 9), ("timecourse", a == 9), ("markers", a == 10)]},
           "r2_by_readout": (1 - ((y - mu) ** 2).sum(0) / ((y - y.mean(0)) ** 2).sum(0)).tolist(),
           "convergence_rel_change_81_90_vs_91_100": float(np.mean([(np.mean([r["val"] for r in h[90:]]) - np.mean([r["val"] for r in h[80:90]]))
                                                                    / abs(np.mean([r["val"] for r in h[80:90]])) for h in logs])),
           "epochs": 100, "members": 5, "seconds": round(time.time() - t0, 1)}
    json.dump(met, open(RES / "learner2_metrics.json", "w"), indent=1)
    json.dump(logs, open(RES / "learner2_training_log.json", "w"))
    print(json.dumps(met, indent=1))
