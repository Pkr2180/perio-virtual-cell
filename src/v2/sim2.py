"""v2 simulator (copy of v1 sim.py + PREREG_v2 changes: mixture families, inflamed-donor progenitors, assays).
S3/S4: virtual periodontal tissue (in silico only).

Geometry: a 1-D strip of N segments along the root surface, coronal (0) to apical (N-1).
Segments 0..K-1 are the debrided defect; K..N-1 are intact PDL that supplies progenitors.
Each segment carries cell densities, cell-state variables and matrix/mineral fields.

Eight core populations: PDL progenitor (S), PDL fibroblast (F), cementoblast (Cb), osteoblast (Ob),
osteoclast (Oc), inflammatory macrophage/neutrophil (Mi), resolving macrophage (Mr), epithelium (front xep).
Endothelium enters as vascular field V. Cell state: inflammatory memory m (progenitors), senescence sen.
Matrix: fibrotic crosslinking X, new cementum Cm, new bone Bn, inserted fibres Fi, disorganised fibres Fd.

Three competing model families (structural hypotheses). All share the same biology; each adds ONE gate:
  A_intrinsic     : progenitor capacity falls with inflammatory memory  (capA = 1 - thA*m)
  B_environment   : differentiation and migration are restricted by fibrotic matrix (envB = 1 - thB*X)
  C_coordination  : inflammation delays the cementogenic cue, so cementum forms out of order
Memory, matrix crosslinking and cue timing exist in every family; only their causal role differs.
Repair is never coded as an outcome: classes are read out blind from final tissue state.
"""
import numpy as np

N, K, T, DT = 24, 12, 120.0, 0.5
FAMILIES = ["A_intrinsic", "B_environment", "C_coordination", "A+B", "A+C", "B+C"]
USES = {"A": (0, 3, 4), "B": (1, 3, 5), "C": (2, 4, 5)}
INTERVENTIONS = ["none", "early_resolution", "naive_progenitors", "naive_matrix",
                 "epithelial_barrier", "developmental_cue", "senolytic", "hypoxia_relief", "inflamed_progenitors"]
ASSAYS = ["assay_timecourse", "assay_markers"]
ACTIONS = INTERVENTIONS + ASSAYS
CLASSES = ["persistent_disease", "long_junctional_epithelium", "fibrous_repair",
           "partial_regeneration", "complete_regeneration", "ankylosis"]
# environment: (history days, history stim, residual stim, residual days, Vcap, prolif mult, sen0 add, m0 add, X0 add,
#               cue_onset_override(-1 none), epithelium present(1/0), mech, spatial noise)
ENVIRONMENTS = {
    "development":            (0,   0.0, 0.0, 0,  1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0, 0.0, 0.0),
    "healthy_adult":          (0,   0.0, 0.0, 0,  1.0, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.0),
    "acute":                  (0,   0.0, 1.0, 7,  1.0, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.0),
    "chronic":                (120, 0.25, 0.2, 30, 1.0, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.0),
    "post_inflammatory":      (120, 0.25, 0.0, 0,  1.0, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.0),
    "mechanical_stress":      (0,   0.0, 0.1, 60, 1.0, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.3, 0.0),
    "hypoxia":                (0,   0.0, 0.1, 14, 0.4, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.0),
    "metabolic_dysfunction":  (0,   0.0, 0.1, 14, 1.0, 0.5, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.0),
    "ageing":                 (0,   0.0, 0.1, 14, 1.0, 0.8, 0.4, 0.2, 0.1, -1, 1, 0.0, 0.0),
    "fibrotic":               (0,   0.0, 0.1, 14, 1.0, 1.0, 0.0, 0.0, 0.7, -1, 1, 0.0, 0.0),
    "developmental_like":     (0,   0.0, 0.0, 0,  1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1, 0.0, 0.0),
    "spatial_disorganization":(0,   0.0, 0.1, 14, 1.0, 1.0, 0.0, 0.0, 0.0, -1, 1, 0.0, 0.6),
    "combined":               (120, 0.25, 0.2, 30, 0.4, 0.8, 0.4, 0.2, 0.0, -1, 1, 0.0, 0.0),
}
ENV_NAMES = list(ENVIRONMENTS)
REC_DAYS = [0, 3, 7, 14, 21, 30, 45, 60, 90, 120]
REC_VARS = ["S", "F", "Cb", "Ob", "I", "m", "X", "Cm", "Bn", "Fi", "Fd", "Ep"]

SHARED_RANGES = {  # biology shared by all families (ranges, not tuned values)
    "vEp": (0.08, 0.18), "aEpI": (0.2, 0.8), "Dmig": (0.5, 0.9), "gS": (0.3, 0.6),
    "kCb": (0.08, 0.15), "kOb": (0.08, 0.15), "kF": (0.05, 0.10), "kCm": (0.08, 0.15), "kBn": (0.08, 0.15),
    "kFi": (0.10, 0.20), "kFd": (0.04, 0.08), "mu_m": (0.02, 0.05), "lam_m": (0.002, 0.006),
    "kX": (0.01, 0.03), "lam_X": (0.001, 0.004), "kappaI": (0.05, 0.2), "sig_sen": (0.0003, 0.001),
}
FAMILY_RANGE = (0.6, 0.95)


def sample_params(R, family, rng, wide=True, wider=False):
    """family: (R,) indices into FAMILIES (mixtures 3-5); 9 = no family gate. v2 trains on the v1 'wide' range;
    'wider' (KT3 only) goes beyond it. Each active gate gets its own independent strength."""
    p = {}
    for k, (lo, hi) in SHARED_RANGES.items():
        if wider:
            lo, hi = lo * 0.4, hi * 2.0
        elif wide:
            lo, hi = lo * 0.6, hi * 1.5
        p[k] = rng.uniform(lo, hi, R)
    fam = np.broadcast_to(np.asarray(family), (R,))
    lo, hi = (0.2, 1.0) if wider else ((0.3, 1.0) if wide else FAMILY_RANGE)
    for g in "ABC":
        p["th" + g] = np.where(np.isin(fam, USES[g]), rng.uniform(lo, hi, R), 0.0)
    return p


def _history(p, hdays, hstim):
    """0-D pre-phase of disease history on intact PDL: returns m, X, sen at time of debridement."""
    R = len(hdays); I = np.zeros(R); Mi = np.zeros(R); Mr = np.zeros(R); m = np.zeros(R); X = np.zeros(R); sen = np.zeros(R)
    for i in range(int(max(hdays.max(), 0) / 1.0)):
        on = (i < hdays).astype(float); stim = hstim * on
        I += (stim + 0.4 * Mi - 0.5 * I - 0.5 * Mr * I)
        Mi += (0.2 * I * (1 - Mi) - 0.2 * Mi - 0.3 * Mr * Mi)
        Mr += (0.08 * Mi * (1 - Mr) - 0.05 * Mr)
        I, Mi, Mr = np.clip(I, 0, 3), np.clip(Mi, 0, 1), np.clip(Mr, 0, 1)
        m += on * (p["mu_m"] * I * (1 - m) - p["lam_m"] * m)
        X += on * (p["kX"] * 0.6 * (0.3 + I) * (1 - X) - p["lam_X"] * X)
        sen += on * ((p["sig_sen"] + 0.005 * p["thA"]) * I * (1 - sen))  # senescence is part of intrinsic loss (A)
    return m, X, sen


def simulate(p, env_idx, iv_idx, rng, T=T, record=False, ablate=(), post_days=0, post_iv=None):
    """Vectorised over R runs. env_idx, iv_idx: (R,) int arrays.
    ablate: subset of {"memory","matrix","timing","spatial"} (structural ablations, shared by all families).
    post_days: continue after T with inflammation removed (hysteresis test); post_iv applied at T.
    """
    R = len(env_idx)
    E = np.array([ENVIRONMENTS[ENV_NAMES[e]] for e in env_idx], float)
    (hdays, hstim, rstim, rdays, Vcap, pmult, sen0, m0, X0, cue_ovr, ep_on, mech, snoise) = E.T
    iv = np.asarray(iv_idx)
    mh, Xh, senh = _history(p, hdays, hstim)
    if "memory" in ablate:
        mh = mh * 0
    m_hist = np.clip(mh + m0, 0, 1); X_hist = np.clip(Xh + X0, 0, 1); sen_hist = np.clip(senh + sen0, 0, 1)
    seg = np.arange(N)[None, :]; defect = (seg < K).astype(float); intact = 1 - defect
    col = lambda v: np.asarray(v, float)[:, None]
    S = intact * 0.3 * (1 - col(sen_hist)) + defect * 0.05
    F = intact * 0.6; Cb = intact * 0.1; Ob = intact * 0.1; Oc = np.zeros((R, N))
    Mi = np.zeros((R, N)); Mr = np.zeros((R, N)); I = defect * col(0.3 * (rstim > 0) + 0.3 * (hdays > 0))
    m = np.ones((R, N)) * col(m_hist); sen = np.ones((R, N)) * col(sen_hist)
    X = intact * col(X_hist) + defect * col(X_hist)  # inflamed wound bed keeps altered matrix
    if "matrix" in ablate:
        X = X * 0
    V = intact * 1.0 + defect * 0.5
    Cm = intact * 1.0; Bn = intact * 1.0; Fi = intact * 1.0; Fd = np.zeros((R, N)); ank = np.zeros((R, N))
    xep = np.where(ep_on > 0, 0.0, -1.0)  # epithelial front position (segments); -1 = no epithelium
    cumI = np.zeros(R)
    scaffold = np.zeros((R, N), bool)
    cue_force = False  # set only by post_iv developmental_cue (hysteresis test)
    onset = np.full(R, 5.0)
    Vc = col(np.where(iv == 7, 1.0, Vcap))
    total = T + post_days
    rec = {v: [] for v in REC_VARS} if record else None
    Ihist = []
    nsteps = int(round(total / DT))
    for k in range(nsteps + 1):
        t = k * DT
        if record and any(abs(t - d) < 1e-9 for d in REC_DAYS):
            ep_cov = (seg < col(xep)).astype(float)
            for v, a in zip(REC_VARS, [S, F, Cb, Ob, I, m, X, Cm, Bn, Fi, Fd, ep_cov]):
                rec[v].append(np.broadcast_to(a, (R, N)).astype(np.float32).copy())
        if k == nsteps:
            break
        # --- interventions (virtual comparisons) ---
        if abs(t - 7.0) < 1e-9:
            sel = iv == 2  # naive progenitors: fresh cells, no memory, no senescence
            if sel.any():
                Snew = 0.15 * defect
                m[sel] = (m[sel] * S[sel]) / (S[sel] + Snew[0] + 1e-9)
                sen[sel] = sen[sel] * S[sel] / (S[sel] + Snew[0] + 1e-9)
                S[sel] = S[sel] + Snew[0]
            sel = iv == 8  # inflamed-donor progenitors: equal number, carry the history's memory/senescence
            if sel.any():
                Snew = 0.15 * defect
                mh_c, sh_c = col(m_hist)[sel], col(sen_hist)[sel]
                m[sel] = (m[sel] * S[sel] + mh_c * Snew[0]) / (S[sel] + Snew[0] + 1e-9)
                sen[sel] = (sen[sel] * S[sel] + sh_c * Snew[0]) / (S[sel] + Snew[0] + 1e-9)
                S[sel] = S[sel] + Snew[0]
            sel = iv == 3  # naive matrix scaffold: crosslinking reset in defect
            if sel.any():
                X[sel] = X[sel] * intact[0]
            scaffold = (iv == 3)[:, None] & (defect > 0)
            sel = iv == 5  # developmental cue (EMD-like priming): cue available now
            onset[sel] = np.minimum(onset[sel], 7.0)
        if abs(t - 14.0) < 1e-9:
            sel = iv == 6
            sen[sel] *= 0.2
        if post_iv is not None and abs(t - T) < 1e-9:
            if post_iv == "naive_matrix":
                X = X * intact
            elif post_iv == "naive_progenitors":
                m = m * S / (S + 0.15 * defect + 1e-9); S = S + 0.15 * defect
            elif post_iv == "developmental_cue":
                cue_force = True
            elif post_iv == "epithelial_barrier":
                xep = np.where(xep > 0, 0.0, xep)  # re-open root surface (surgical removal of LJE)
        # --- stimulus ---
        stim = col(rstim * (t < rdays))
        stim = np.where((iv == 1)[:, None] & (t >= 3.0), 0.0, stim)
        if t >= T:
            stim = stim * 0.0
        stim = stim * defect + col(mech) * 0.5 * defect
        # --- immune / inflammation ---
        dI = stim + 0.4 * Mi - 0.5 * I - 0.5 * Mr * I
        dMi = 0.2 * I * (1 - Mi) - 0.2 * Mi - 0.3 * Mr * Mi
        dMr = 0.08 * Mi * (1 - Mr) - 0.05 * Mr + np.where((iv == 1)[:, None] & (t >= 3.0), 0.05, 0.0) * (1 - Mr)
        I = np.clip(I + DT * dI, 0, 3); Mi = np.clip(Mi + DT * dMi, 0, 1); Mr = np.clip(Mr + DT * dMr, 0, 1)
        Id = (I * defect).sum(1) / K
        cumI += DT * Id
        if t >= T - 10 and t < T:
            Ihist.append(Id)
        # --- cell state ---
        if "memory" not in ablate:
            m = np.clip(m + DT * (col(p["mu_m"]) * I * (1 - m) - col(p["lam_m"]) * m), 0, 1)
        sen = np.clip(sen + DT * col(p["sig_sen"] + 0.005 * p["thA"]) * I * (1 - sen), 0, 1)
        if "matrix" not in ablate:
            kx = col(p["kX"]) * np.where(scaffold, 0.3, 1.0)
            X = np.clip(X + DT * (kx * (F + 0.5 * Fd) * (0.3 + I) * (1 - X) - col(p["lam_X"]) * X), 0, 1)
        V = np.clip(V + DT * 0.1 * (Vc - V), 0, 1)
        # --- gates ---
        capA = 1 - col(p["thA"]) * m
        envB = 1 - col(p["thB"]) * X
        gen = 1 - col(p["kappaI"]) * np.minimum(I, 1)
        if "timing" in ablate:
            on_t = onset
        else:
            on_t = np.maximum(onset, 5.0 + col(p["thC"])[:, 0] * 60 * np.minimum(cumI / 30.0, 1))
            on_t = np.where(iv == 5, np.minimum(on_t, np.maximum(7.0, onset)), on_t)
        on_t = np.where(cue_ovr >= 0, cue_ovr, on_t)
        if cue_force:
            on_t = np.minimum(on_t, T)
        W = 1 / (1 + np.exp(-(t - on_t) / 3.0))
        Wb = 1 / (1 + np.exp(-(t - 5.0) / 3.0))
        ep_cov = (seg < col(xep)).astype(float)
        rootfree = (1 - ep_cov) * (1 - np.minimum(Fd, 1))
        noise = lambda: np.exp(rng.normal(0, 0.3, (R, N)))
        free = np.clip(1 - (S + F + Cb + Ob), 0, 1)
        # --- progenitors: migration + proliferation ---
        if "spatial" in ablate:
            S = np.repeat(S.mean(1, keepdims=True), N, 1)
        lap = np.zeros_like(S); lap[:, 1:-1] = S[:, :-2] + S[:, 2:] - 2 * S[:, 1:-1]
        lap[:, 0] = S[:, 1] - S[:, 0]; lap[:, -1] = S[:, -2] - S[:, -1]
        mig = col(p["Dmig"]) * lap * envB * (1 + col(snoise) * rng.normal(0, 1, (R, N)))
        Sm = S * m
        lapm = np.zeros_like(Sm); lapm[:, 1:-1] = Sm[:, :-2] + Sm[:, 2:] - 2 * Sm[:, 1:-1]
        lapm[:, 0] = Sm[:, 1] - Sm[:, 0]; lapm[:, -1] = Sm[:, -2] - Sm[:, -1]
        migm = col(p["Dmig"]) * lapm * envB
        prol = col(p["gS"] * pmult) * V * (1 - sen) * (1 - 0.5 * col(p["thA"]) * m) * S * free
        dCb = col(p["kCb"]) * S * capA * envB * gen * col(W) * rootfree * noise()
        dOb = col(p["kOb"]) * S * capA * envB * gen * Wb * noise()
        dF = col(p["kF"]) * S * (1 + 2 * col(p["thB"]) * X) * noise()
        out = dCb + dOb + dF
        Snew = np.clip(S + DT * (mig + prol - out - 0.02 * I * S), 0, 1)
        Sm_new = np.clip(Sm + DT * (migm + prol * m - out * m - 0.02 * I * Sm), 0, None)
        m = np.where(Snew > 1e-6, np.clip(Sm_new / np.maximum(Snew, 1e-6), 0, 1), m)
        S = Snew
        F = np.clip(F + DT * (dF - 0.02 * I * F), 0, 1)
        Cb = np.clip(Cb + DT * (dCb - 0.02 * I * Cb - 0.01 * Cb), 0, 1)
        Ob = np.clip(Ob + DT * (dOb - 0.02 * I * Ob - 0.01 * Ob), 0, 1)
        Oc = np.clip(Oc + DT * (0.2 * I * (1 - Oc) - 0.1 * Oc + col(mech) * 0.05), 0, 1)
        # --- matrix and mineral ---
        Cm = np.clip(Cm + DT * col(p["kCm"]) * Cb * (1 - Cm), 0, 1)
        Bn = np.clip(Bn + DT * (col(p["kBn"]) * Ob * (1 - Bn) - 0.05 * Oc * Bn), 0, 1)
        anchor = np.minimum(Cm, Bn)
        room = np.clip(1 - Fi - Fd, 0, 1)
        Fi = np.clip(Fi + DT * col(p["kFi"]) * F * anchor * room, 0, 1)
        Fd = np.clip(Fd + DT * (col(p["kFd"]) * F * (1 - anchor) * room * (1 + col(mech))
                               - 0.01 * Fd * (1 - X) - 0.02 * Fd * anchor), 0, 1)
        ank = np.maximum(ank, ((Bn > 0.6) & (Cm > 0.3) & (F < 0.12) & (defect > 0)).astype(float))
        # --- epithelial downgrowth (race for the root surface) ---
        front = np.clip(np.floor(xep).astype(int), 0, N - 1)
        Ifront = I[np.arange(R), front]
        attach = np.maximum.reduce([2 * Cb[np.arange(R), front], Cm[np.arange(R), front], Fi[np.arange(R), front]])
        barrier = (iv == 4) & (t < 42)
        v = p["vEp"] * (1 + p["aEpI"] * np.minimum(Ifront, 1)) * np.clip(1 - 3 * attach, 0, 1)
        xep = np.where((xep >= 0) & ~barrier, np.minimum(xep + DT * v, K), xep)
    out = readout(S, F, Cb, Ob, I, m, X, Cm, Bn, Fi, Fd, ank, xep, np.array(Ihist).mean(0) if Ihist else (I * defect).sum(1) / K)
    if record:
        out["rec"] = {v: np.stack(a, 1) for v, a in rec.items()}  # (R, times, N)
    out["sen_hist"] = sen_hist; out["m_hist"] = m_hist
    return out


def readout(S, F, Cb, Ob, I, m, X, Cm, Bn, Fi, Fd, ank, xep, Ilate):
    """Blinded virtual histology over the defect segments."""
    d = slice(0, K)
    seg = np.arange(K)[None, :]
    lje = (seg < xep[:, None])
    regen = (Cm[:, d] > 0.5) & (Fi[:, d] > 0.4) & (Bn[:, d] > 0.5) & (ank[:, d] < 1) & ~lje
    regen_frac = regen.mean(1); lje_frac = lje.mean(1); ank_n = ank[:, d].sum(1)
    cls = np.full(len(xep), 2)  # fibrous repair by default
    cls = np.where(lje_frac >= 0.5, 1, cls)
    cls = np.where(regen_frac >= 0.3, 3, cls)
    cls = np.where(regen_frac >= 0.8, 4, cls)
    cls = np.where(ank_n >= 3, 5, cls)
    cls = np.where(Ilate > 0.3, 0, cls)
    mineral_frac = ((Cm[:, d] > 0.5) | (Bn[:, d] > 0.5)).mean(1)
    return {"cls": cls, "regen_frac": regen_frac, "lje_frac": lje_frac, "mineral_frac": mineral_frac,
            "Cm": Cm[:, d].mean(1), "Bn": Bn[:, d].mean(1), "Fi": Fi[:, d].mean(1), "Fd": Fd[:, d].mean(1),
            "X": X[:, d].mean(1), "m": m[:, K:].mean(1), "I_late": Ilate, "ank_n": ank_n}
