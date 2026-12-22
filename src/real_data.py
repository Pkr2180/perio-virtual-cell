"""S2: parse real (non-GEO) datasets into component tables. Each study is analysed separately; never joined.

PXD055817 (rat PDL, 3 healthy vs 5 ligature periodontitis): recompute per-protein log2 fold change and
Welch t-test (BH-FDR) from the submitters' Proteome Discoverer areas (Sheet1), not from their DE sheet.
Output: results/real/pxd055817_protein_de.csv, results/real/real_modules.json
"""
import json, re, pathlib, hashlib
import numpy as np, pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results" / "real"; OUT.mkdir(parents=True, exist_ok=True)

# Marker sets per simulator module (gene symbols, rat GN= names upper-cased). Fixed before looking at results.
MODULES = {
    "inflammation": ["S100A8", "S100A9", "LCN2", "MPO", "C3", "CP", "HP", "LTF", "ELANE", "CAMP", "LYZ2", "ORM1"],
    "ligament_identity": ["POSTN", "TNMD", "SCX", "MKX", "ASPN", "COL12A1", "COL14A1", "FMOD", "LUM", "DCN", "THBS4"],
    "collagen_matrix": ["COL1A1", "COL1A2", "COL3A1", "COL5A1", "COL5A2", "COL6A1", "COL6A2", "COL6A3"],
    "mineral_bone_cementum": ["SPP1", "IBSP", "BGLAP", "ALPL", "SPARC", "DMP1", "MEPE", "PHEX", "CEMP1", "ENPP1", "ANKH"],
    "fibrosis_myofibroblast": ["ACTA2", "TAGLN", "FN1", "TNC", "LOX", "LOXL2", "CTGF", "CCN2", "SERPINE1", "VIM"],
    "remodelling_proteases": ["MMP2", "MMP8", "MMP9", "MMP13", "MMP14", "TIMP1", "TIMP2", "TIMP3", "CTSK"],
}


def bh(p):
    p = np.asarray(p); n = len(p); o = np.argsort(p); r = np.empty(n)
    q = p[o] * n / (np.arange(n) + 1); q = np.minimum.accumulate(q[::-1])[::-1]; r[o] = np.minimum(q, 1); return r


def pxd055817():
    f = RAW / "PXD055817" / "Multiconsensus_from_Reports_control_vs_perio.xlsx"
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    d = pd.read_excel(f, sheet_name="Sheet1")
    d = d[d["Description"].astype(str).str.contains("OS=") & d["Accession"].notna()].copy()
    ctrl = ["C2: Area", "D2: Area", "E2: Area"]; perio = ["F2: Area", "G2: Area", "H2: Area", "I2: Area", "J2: Area"]
    # SDRF order: C122,C123,C124 (normal) then P41..P47 (periodontitis); PD area columns C2..J2 follow the
    # submitters' own 'Distribution' sheet labels Ctrl1-3 = C2,D2,E2 and Perio1-5 = F2..J2.
    d["gene"] = d["Description"].str.extract(r"GN=(\S+)")[0].str.upper()
    X = d[ctrl + perio].apply(pd.to_numeric, errors="coerce").where(lambda v: v > 0)
    keep = (X[ctrl].notna().sum(1) >= 2) & (X[perio].notna().sum(1) >= 3)
    d, X = d[keep], np.log2(X[keep])
    # median normalisation per sample
    X = X - X.median() + X.median().mean()
    t, p = stats.ttest_ind(X[perio], X[ctrl], axis=1, equal_var=False, nan_policy="omit")
    res = pd.DataFrame({"accession": d["Accession"], "gene": d["gene"],
                        "log2fc_perio_vs_ctrl": X[perio].mean(1) - X[ctrl].mean(1),
                        "t": t, "p": np.asarray(p, float)})
    res = res.dropna(subset=["p"]); res["q_bh"] = bh(res["p"].values)
    res.sort_values("p").to_csv(OUT / "pxd055817_protein_de.csv", index=False)
    mods = {}
    for m, genes in MODULES.items():
        sub = res[res["gene"].isin(genes)]
        mods[m] = {"n_markers_quantified": int(len(sub)), "markers": sorted(sub["gene"].tolist()),
                   "mean_log2fc": float(sub["log2fc_perio_vs_ctrl"].mean()) if len(sub) else None,
                   "n_up_p05": int(((sub.p < .05) & (sub.log2fc_perio_vs_ctrl > 0)).sum()),
                   "n_down_p05": int(((sub.p < .05) & (sub.log2fc_perio_vs_ctrl < 0)).sum()),
                   "direction": (None if not len(sub) else ("up" if sub["log2fc_perio_vs_ctrl"].mean() > 0 else "down"))}
    return {"accession": "PXD055817", "species": "Rattus norvegicus", "tissue": "periodontal ligament",
            "design": "3 healthy vs 5 ligature-periodontitis animals (SDRF)", "file_sha256": sha,
            "n_proteins_tested": int(len(res)), "n_q05": int((res.q_bh < .05).sum()), "n_p05": int((res.p < .05).sum()),
            "modules": mods}


def sdrf_audit():
    out = {}
    for acc in ["PXD000420", "PXD020908", "PXD074161", "PXD055817"]:
        f = RAW / acc / f"{acc}_community_annotated.sdrf.tsv"
        if not f.exists():
            continue
        s = pd.read_csv(f, sep="\t", dtype=str)
        cols = {c: s[c].nunique() for c in s.columns if c.startswith("characteristics") or c.startswith("factor")}
        out[acc] = {"rows": int(len(s)), "source_names": int(s["source name"].nunique()),
                    "characteristics_unique_counts": cols,
                    "factor_values": {c: sorted(s[c].dropna().unique().tolist())[:20] for c in s.columns if c.startswith("factor")}}
    return out


if __name__ == "__main__":
    r = {"PXD055817": pxd055817(), "sdrf_audit": sdrf_audit(),
         "not_retrievable": {"PXD031905": "not in PRIDE; ProteomeCentral returned no record (checked 2026-12-14)",
                             "PXD030430": "not in PRIDE; ProteomeCentral returned no record (checked 2026-12-14)"},
         "excluded_by_protocol": "NCBI GEO and mirrors"}
    json.dump(r, open(OUT / "real_modules.json", "w"), indent=1)
    print(json.dumps(r["PXD055817"], indent=1)); print(json.dumps(r["sdrf_audit"], indent=1)[:3000])
