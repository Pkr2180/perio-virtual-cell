"""S5: AI 1 - the trainable learner (in silico).

Graph neural network over the chain of root-surface segments (message passing between neighbours),
conditioned on environment, intervention and a mechanism hypothesis (family token).
Outputs: Gaussian mean/sd for observed readouts [regen_frac, Fd] and outcome-class logits.
Deep ensemble of 5 members gives epistemic uncertainty. 100 epochs with convergence log.
"""
import sys, json, pathlib, time
import numpy as np, torch, torch.nn as nn
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sim import ENV_NAMES, INTERVENTIONS, FAMILIES, CLASSES

ROOT = pathlib.Path(__file__).resolve().parents[1]
MOD = ROOT / "models"; MOD.mkdir(exist_ok=True)
NE, NI, NF, NC = len(ENV_NAMES), len(INTERVENTIONS), len(FAMILIES), len(CLASSES)
OBS = ["regen_frac", "Fd"]
torch.set_num_threads(4)


class Learner(nn.Module):
    def __init__(self, fin=5, h=48):
        super().__init__()
        self.enc = nn.Linear(fin, h)
        self.g = nn.ModuleList([nn.Linear(2 * h, h) for _ in range(3)])
        self.head = nn.Sequential(nn.Linear(2 * h + NE + NI + NF, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU())
        self.mu = nn.Linear(128, len(OBS)); self.ls = nn.Linear(128, len(OBS)); self.cls = nn.Linear(128, NC)

    def forward(self, x, env, iv, fam):
        h = torch.relu(self.enc(x))
        for g in self.g:  # chain-graph message passing
            nb = torch.zeros_like(h)
            nb[:, 1:] += h[:, :-1]; nb[:, :-1] += h[:, 1:]
            nb[:, 1:-1] /= 2
            h = h + torch.relu(g(torch.cat([h, nb], -1)))
        z = torch.cat([h.mean(1), h.max(1)[0], nn.functional.one_hot(env, NE).float(),
                       nn.functional.one_hot(iv, NI).float(), nn.functional.one_hot(fam, NF).float()], -1)
        z = self.head(z)
        return self.mu(z), self.ls(z).clamp(-5, 1), self.cls(z)


def flatten(d):
    """npz site arrays -> one row per (site, intervention)."""
    n, ni = d["regen_frac"].shape[:2]
    x = np.repeat(d["day0"][:, None], ni, 1).reshape(n * ni, *d["day0"].shape[1:])
    env = np.repeat(d["env"][:, None], ni, 1).reshape(-1)
    fam = np.repeat(d["fam"][:, None], ni, 1).reshape(-1)
    iv = np.repeat(np.arange(ni)[None], n, 0).reshape(-1)
    y = np.stack([d[k][:, :, 0].reshape(-1) for k in OBS], -1)
    c = d["cls"][:, :, 0].reshape(-1)
    t = lambda a, dt=torch.float32: torch.tensor(np.asarray(a), dtype=dt)
    return t(x), t(env, torch.long), t(iv, torch.long), t(fam, torch.long), t(y), t(c, torch.long)


def loss_fn(m, batch):
    x, e, i, f, y, c = batch
    mu, ls, lg = m(x, e, i, f)
    nll = (ls + 0.5 * ((y - mu) / ls.exp()) ** 2).sum(1).mean()
    return nll + nn.functional.cross_entropy(lg, c)


def train_member(seed, tr, va, epochs=100, log=None, weights=None):
    torch.manual_seed(seed); np.random.seed(seed)
    m = Learner(); opt = torch.optim.Adam(m.parameters(), 2e-3)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    n = len(tr[0]); hist = []
    for ep in range(epochs):
        m.train()
        idx = torch.multinomial(weights, n, replacement=True) if weights is not None else torch.randperm(n)
        tot = 0.0
        for s in range(0, n, 1024):
            b = [a[idx[s:s + 1024]] for a in tr]
            l = loss_fn(m, b); opt.zero_grad(); l.backward(); opt.step(); tot += l.item() * len(b[0])
        sch.step()
        m.eval()
        with torch.no_grad():
            vl = loss_fn(m, va).item()
        hist.append({"epoch": ep + 1, "train_loss": tot / n, "val_loss": vl})
    if log is not None:
        log.append({"seed": seed, "history": hist})
    return m


@torch.no_grad()
def ensemble_predict(models, x, env, iv, fam):
    mus, sds, ps = [], [], []
    for m in models:
        m.eval(); mu, ls, lg = m(x, env, iv, fam)
        mus.append(mu); sds.append(ls.exp()); ps.append(torch.softmax(lg, -1))
    mus, sds, ps = torch.stack(mus), torch.stack(sds), torch.stack(ps)
    mu = mus.mean(0); var = (sds ** 2).mean(0) + mus.var(0)  # aleatoric + epistemic
    return mu, var.sqrt(), ps.mean(0), mus.std(0)


def evaluate(models, va, vd):
    x, e, i, f, y, c = va
    mu, sd, p, ep = ensemble_predict(models, x, e, i, f)
    z = ((y - mu) / sd).abs()
    cover90 = (z < 1.645).float().mean(0).tolist()
    nll = (sd.log() + 0.5 * ((y - mu) / sd) ** 2 + 0.9189).sum(1).mean().item()
    acc = (p.argmax(1) == c).float().mean().item()
    r2 = (1 - ((y - mu) ** 2).sum(0) / ((y - y.mean(0)) ** 2).sum(0)).tolist()
    # Observer question 4: does the learner confuse mineralisation with regeneration?
    mineral = torch.tensor(vd["mineral_frac"][:, :, 0].reshape(-1)); regen = y[:, 0]
    probe = (mineral > 0.5) & (regen < 0.1)
    regen_cls_prob = p[:, 3:5].sum(1)
    q4 = {"n_mineral_without_regeneration": int(probe.sum()),
          "mean_predicted_regen_frac_on_probe": float(mu[probe, 0].mean()) if probe.any() else None,
          "mean_prob_regeneration_class_on_probe": float(regen_cls_prob[probe].mean()) if probe.any() else None,
          "mean_prob_regeneration_class_on_true_regeneration": float(regen_cls_prob[c >= 3].mean()) if (c >= 3).any() else None}
    return {"val_rows": int(len(y)), "nll_per_row": nll, "class_accuracy": acc, "r2": dict(zip(OBS, r2)),
            "coverage_90pct_interval": dict(zip(OBS, cover90)),
            "mean_epistemic_sd": dict(zip(OBS, ep.mean(0).tolist())), "q4_mineral_vs_regeneration": q4}


def load_models(tag="learner"):
    ms = []
    for k in range(5):
        m = Learner(); m.load_state_dict(torch.load(MOD / f"{tag}_{k}.pt", weights_only=True)); m.eval(); ms.append(m)
    return ms


if __name__ == "__main__":
    t0 = time.time()
    trd = dict(np.load(ROOT / "results" / "sim" / "train.npz")); vad = dict(np.load(ROOT / "results" / "sim" / "val.npz"))
    tr, va = flatten(trd), flatten(vad)
    log = []; models = []
    for k in range(5):
        m = train_member(k, tr, va, 100, log); torch.save(m.state_dict(), MOD / f"learner_{k}.pt"); models.append(m)
        print("member", k, "final", log[-1]["history"][-1], flush=True)
    met = evaluate(models, va, vad)
    last10 = [np.mean([h["val_loss"] for h in L["history"][-10:]]) for L in log]
    first10 = [np.mean([h["val_loss"] for h in L["history"][80:90]]) for L in log]
    met["convergence"] = {"epochs": 100, "members": 5,
                          "val_loss_mean_epochs_81_90": float(np.mean(first10)), "val_loss_mean_epochs_91_100": float(np.mean(last10)),
                          "relative_change": float((np.mean(last10) - np.mean(first10)) / abs(np.mean(first10)))}
    met["seconds"] = round(time.time() - t0, 1)
    json.dump(met, open(ROOT / "results" / "learner_metrics.json", "w"), indent=1)
    json.dump(log, open(ROOT / "results" / "learner_training_log.json", "w"))
    print(json.dumps(met, indent=1))
