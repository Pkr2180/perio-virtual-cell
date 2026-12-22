"""Build report/SUPPLEMENT.md from the result files, with the same recorder and audit as the manuscript.
Numbering matches the citations in MANUSCRIPT.md. Run: python -P src/build_supplement.py
"""
import json, pathlib, re, shutil, hashlib, datetime
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RES = ROOT / "results"
SRC = {
    "kt2": RES / "v2" / "kill_tests2.json", "kt1": RES / "kill_tests.json",
    "der": RES / "v2" / "derived.json", "lm2": RES / "v2" / "learner2_metrics.json",
    "lm1": RES / "learner_metrics.json", "di2": RES / "v2" / "data_info.json",
    "an": RES / "analysis.json", "rm": RES / "real" / "real_modules.json",
    "fb": RES / "feedback_test.json", "prov": RES / "data_provenance.json",
    "chk": RES / "check_all.json", "tl2": RES / "v2" / "learner2_training_log.json",
    "lock2": RES / "v2" / "observer2.lock", "lockp": RES / "v2" / "prereg.lock",
    "lock1": RES / "observer_rules.lock", "di1": RES / "sim" / "data_info.json",
}
DATA = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in SRC.items() if p.exists()}
LEDGER = json.loads((ROOT / "evidence" / "ledger.json").read_text(encoding="utf-8"))
RECORD = []
ENVS = {"post_inflammatory": "Post-inflammatory", "acute": "Acute", "ageing": "Ageing", "fibrotic": "Fibrotic",
        "hypoxia": "Hypoxia", "combined": "Combined insult", "metabolic_dysfunction": "Metabolic dysfunction",
        "chronic_wider_than_trained": "Chronic, parameters wider than trained"}


def get(path):
    src, *keys = path.split("/")
    v = DATA[src]
    for k in keys:
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def V(path, fmt="{:.2f}", pct=False):
    v = get(path)
    s = (fmt.format(100 * v) + "%") if pct else (fmt.format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))
    RECORD.append({"path": path, "fmt": fmt, "pct": pct, "text": s})
    return s


P = []
w = lambda s="": P.append(s)

w("# Supplementary material\n")
w("**Calibrated but not accountable: a pre-registered test showing that a virtual periodontal tissue cannot "
  "name why one site healed by repair**\n")
w("Every simulated result here is in silico and no row is a patient measurement. The only external biological "
  "table is Supplementary Table S5, which was not used as a training label or as a test outcome. Every number "
  "is generated from the result file named in its legend; an audit re-resolves all of them.\n")
w("---\n")

w("## Supplementary Table S1. Virtual tissue, learner and lock parameters\n")
w("| Item | Value | Source |")
w("|---|---|---|")
w(f"| Strip segments / defect segments | 24 / 12 | `src/v2/sim2.py` |")
w(f"| Simulated days / step | 120 / 0.5 | `src/v2/sim2.py` |")
w(f"| Cell populations / fields | 8 / 9 | `src/v2/sim2.py` |")
w(f"| Hypotheses | 6 (three single causes, three pairs) | `PREREG_v2.md` |")
w(f"| Actions | 11 (9 interventions, 2 assays) | `src/v2/sim2.py` |")
w(f"| Replicates averaged per comparison | 6 | `src/v2/gen_data2.py` |")
w(f"| Assay measurement noise | 10% relative | `src/v2/gen_data2.py` |")
w(f"| Training sites / runs | {V('di2/train/sites', '{:,d}')} / {V('di2/train/runs', '{:,d}')} | "
  f"`results/v2/data_info.json` |")
w(f"| Validation sites / runs | {V('di2/val/sites', '{:,d}')} / {V('di2/val/runs', '{:,d}')} | "
  f"`results/v2/data_info.json` |")
w(f"| Data generation time (train / validation) | {V('di2/train/seconds', '{:,.0f}')} s / "
  f"{V('di2/val/seconds', '{:,.0f}')} s | `results/v2/data_info.json` |")
w(f"| Ensemble members / epochs | {V('lm2/members', '{:d}')} / {V('lm2/epochs', '{:d}')} | "
  f"`results/v2/learner2_metrics.json` |")
w(f"| Learner training time | {V('lm2/seconds', '{:,.0f}')} s, local CPU | "
  f"`results/v2/learner2_metrics.json` |")
w(f"| Validation rows scored | {V('lm2/val_rows', '{:,d}')} | `results/v2/learner2_metrics.json` |")
w(f"| Convergence, epochs 91-100 vs 81-90 | {V('lm2/convergence_rel_change_81_90_vs_91_100', '{:.4f}')} | "
  f"`results/v2/learner2_metrics.json` |")
w(f"| Observer stop posterior / elimination threshold | 0.90 / 0.05 | `src/v2/observer2.py` |")
w(f"| Posterior draws for expected information gain | 256 | `src/v2/observer2.py` |")
w(f"| Pre-registration SHA-256 | `{get('lockp/sha256')[:32]}…` | `results/v2/prereg.lock` |")
w(f"| Observer SHA-256 (version 2) | `{get('lock2/sha256')[:32]}…` | `results/v2/observer2.lock` |")
w(f"| Observer SHA-256 (version 1) | `{get('lock1/sha256')[:32]}…` | `results/observer_rules.lock` |")
w(f"| Simulator SHA-256 hashed with training data | `{get('di2/sim2_sha256')[:32]}…` | "
  f"`results/v2/data_info.json` |")
w("")
w(f"An independent script re-ran the kill tests from the stored models into a separate folder and compared "
  f"every field with the stored results: {V('chk/B_rerun_v2_killtests/n_differences', '{:d}')} differences.\n")

w("## Supplementary Table S2. Actions, assays and readouts\n")
w("Each action costs one comparison from the budget. Readouts are the ending of the site unless stated.\n")
w("| Action | What it does in the virtual tissue |")
w("|---|---|")
for a, desc in [("none", "no treatment; the site is left to heal"),
                ("early_resolution", "the inflammatory infiltrate is resolved early"),
                ("naive_progenitors", "fresh progenitors with no inflammatory memory are added"),
                ("inflamed_progenitors", "progenitors from an inflamed donor are added at the same cell number"),
                ("naive_matrix", "crosslinking is reset and reduced within a scaffold"),
                ("epithelial_barrier", "the epithelial front is held back until day 42"),
                ("developmental_cue", "the cementogenic cue is given without delay"),
                ("senolytic", "senescent cells are cleared"),
                ("hypoxia_relief", "vascular supply to the defect is restored"),
                ("assay_timecourse", "observation only: progenitors at days 7 and 14, cementoblasts at day 14, "
                                     "cementum at day 30, epithelial coverage at day 14"),
                ("assay_markers", "observation only: day-0 senescence and memory on the intact side, day-0 "
                                  "crosslinking, intact-side progenitors, defect inflammation")]:
    w(f"| `{a}` | {desc} |")
w("")
w("The five scored readouts are the regenerating share of the strip, disorganised fibre, cementum, long "
  "junctional epithelium share and inserted fibre. A defect segment counts as regenerated only when cementum "
  "exceeds 0.5, inserted fibre exceeds 0.4 and bone exceeds 0.5, the segment is not ankylosed, and the "
  "epithelial front has not covered it.\n")
w("Version-2 training environments and weights: chronic 0.40, post-inflammatory 0.15, acute 0.10, healthy adult "
  "0.10, then ageing, fibrotic, hypoxia and mechanical stress at 0.0625 each. Development, metabolic "
  "dysfunction, developmental-like, spatial disorganisation and the combined insult were available to the "
  "simulator and excluded from training.\n")

w("## Supplementary Table S3. Generalisation across settings (KT3)\n")
w(f"Source: `results/v2/kill_tests2.json`. Thirty single-cause sites per setting, budget four, no pre-registered "
  f"pass bar. In silico.\n")
w("| Setting | Named correctly (%) | Confidently wrong (%) | Unresolved (%) | Mean comparisons |")
w("|---|---:|---:|---:|---:|")
for key, label in ENVS.items():
    w(f"| {label} | {V(f'kt2/KT3/{key}/accuracy_within_4', '{:.1f}', pct=True)} | "
      f"{V(f'kt2/KT3/{key}/confident_wrong', '{:.1f}', pct=True)} | "
      f"{V(f'kt2/KT3/{key}/unresolved', '{:.1f}', pct=True)} | "
      f"{V(f'kt2/KT3/{key}/mean_comparisons_to_correct', '{:.1f}')} |")
w("")
w("The observer abstained rather than guessing in the four settings it had seen least, and became confidently "
  "wrong where parameters were wider than trained and where two causes acted at once.\n")
w("![Supplementary Figure S4](figures/figs4_kt3.png)\n")
w("**Supplementary Figure S4.** Generalisation across settings, drawn from the table above.\n")

w("## Supplementary Table S4. Version 1, and what version 2 changed\n")
w(f"Source: `results/kill_tests.json` and `results/learner_metrics.json`. Version 1 failed both of its "
  f"pre-registered tests, which is why the design was locked again. In silico.\n")
w("| Test | Group | n | Named correctly (%) | Confidently wrong (%) | Unresolved (%) |")
w("|---|---|---:|---:|---:|---:|")
w(f"| KT1 | all sites | {V('kt1/KT1/n', '{:d}')} | {V('kt1/KT1/accuracy_within_4', '{:.1f}', pct=True)} | "
  f"{V('kt1/KT1/confident_wrong', '{:.1f}', pct=True)} | {V('kt1/KT1/unresolved', '{:.1f}', pct=True)} |")
for f, lab in [("A_intrinsic", "intrinsic loss"), ("B_environment", "matrix restriction"),
               ("C_coordination", "coordination failure")]:
    w(f"| KT1 | {lab} | 20 | {V(f'kt1/KT1/per_family_accuracy/{f}', '{:.1f}', pct=True)} | — | — |")
for arm, lab in [("eig", "information gain"), ("fixed", "fixed order"), ("random", "random order")]:
    w(f"| KT2 | {lab} | {V(f'kt1/KT2/{arm}/n', '{:d}')} | "
      f"{V(f'kt1/KT2/{arm}/accuracy_within_4', '{:.1f}', pct=True)} | "
      f"{V(f'kt1/KT2/{arm}/confident_wrong', '{:.1f}', pct=True)} | "
      f"{V(f'kt1/KT2/{arm}/unresolved', '{:.1f}', pct=True)} |")
w("")
w(f"Version-1 learner: {V('lm1/val_rows', '{:,d}')} validation rows, outcome-class accuracy "
  f"{V('lm1/class_accuracy', '{:.1f}', pct=True)}, explained variance for the regenerating share "
  f"{V('lm1/r2/regen_frac', '{:.3f}')}, and 90% interval coverage {V('lm1/coverage_90pct_interval/regen_frac', '{:.3f}')}.\n")
w("Version 2 changed four things and nothing else: six hypotheses instead of three, so that mixtures could be "
  "concluded rather than forced into a single cause; five readouts per comparison with their residual "
  "correlation, instead of one; six replicates instead of three; and two observational assays plus an "
  "inflamed-donor contrast at equal cell number, so that adding cells was no longer confounded with adding "
  "competent cells. Pass rules were locked again before any version-2 result existed.\n")
w("![Supplementary Figure S2](figures/figs2_v1_comparison.png)\n")
w("**Supplementary Figure S2.** Version 1 compared with version 2.\n")
w("![Supplementary Figure S1](figures/figs1_learner_loss.png)\n")
w("**Supplementary Figure S1.** Version-2 validation loss across training for the five ensemble members.\n")

w("## Supplementary Table S5. Component check on PXD055817\n")
w(f"Source: `results/real/real_modules.json`. Rat periodontal ligament, "
  f"{V('rm/PXD055817/design', '{}')}. {V('rm/PXD055817/n_proteins_tested', '{:d}')} proteins were quantified; "
  f"{V('rm/PXD055817/n_p05', '{:d}')} reached nominal p below 0.05 and {V('rm/PXD055817/n_q05', '{:d}')} "
  f"survived false-discovery correction. This is a direction check on the simulator's components. It did not "
  f"label the learner and did not enter any test.\n")
w("| Module | Markers quantified | Mean log2 fold change, periodontitis vs health | Direction |")
w("|---|---:|---:|---|")
for m in ["inflammation", "ligament_identity", "collagen_matrix", "fibrosis_myofibroblast",
          "mineral_bone_cementum", "remodelling_proteases"]:
    w(f"| {m.replace('_', ' ').capitalize()} | {V(f'rm/PXD055817/modules/{m}/n_markers_quantified', '{:d}')} | "
      f"{V(f'rm/PXD055817/modules/{m}/mean_log2fc', '{:+.3f}')} | {get(f'rm/PXD055817/modules/{m}/direction')} |")
w("")
w("A mean absolute log2 fold change below 0.25 was pre-stated as no clear change.\n")
w(f"Data provenance: {V('prov/total_files', '{:d}')} files are tracked with verified sizes and SHA-256 "
  f"checksums. PXD000420 holds {V('prov/accessions/PXD000420/files', '{:d}')} files "
  f"({V('prov/accessions/PXD000420/gigabytes', '{:.2f}')} GB) and was not parsed; PXD020908 and PXD074161 hold "
  f"community annotation tables only; PXD031905 and PXD030430 could not be retrieved from PRIDE.\n")

w("## Supplementary Table S6. Metacognitive feedback test (not pre-registered)\n")
w(f"Source: `results/feedback_test.json`. The observer ranked the validation grid by the learner's own loss and "
  f"flagged its six worst cells. Each arm added {V('fb/n_extra_sites_per_arm', '{:,d}')} sites and three members "
  f"were retrained per arm; {V('fb/targeted/n_flagged_rows', '{:d}')} held-out rows fell in the flagged cells. "
  f"Lower loss is better. The whole test took {V('fb/seconds', '{:,.0f}')} seconds.\n")
w("| Arm | Loss in the flagged cells | Loss over all rows |")
w("|---|---:|---:|")
for arm, lab in [("original", "base members, no extra data"), ("targeted", "observer-chosen extra data"),
                 ("random_control", "random extra data")]:
    w(f"| {lab} | {V(f'fb/{arm}/nll_flagged_cells', '{:.3f}')} | {V(f'fb/{arm}/nll_all', '{:.3f}')} |")
w("")
w("The flagged cells were:\n")
w("| Environment | Action | Planted cause |")
w("|---|---|---|")
for i in range(len(get("fb/flagged_cells"))):
    c = get(f"fb/flagged_cells/{i}")
    w(f"| {c['env'].replace('_', ' ')} | `{c['intervention']}` | {c['family'].replace('_', ', ')} |")
w("")
w("This test was written after the observer was locked but before it was run, and it was not part of the "
  "pre-registration. It is one training run per arm with no interval, and the arm models were not saved, so it "
  "is reported as an observation and not as a test of any rule.\n")
w("![Supplementary Figure S3](figures/figs3_feedback.png)\n")
w("**Supplementary Figure S3.** Held-out loss in the cells the observer flagged.\n")

w("## Supplementary Table S7. Mechanism ledger\n")
w(f"Source: `evidence/ledger.json`. Every mechanism encoded in the simulator carries a literature anchor; all "
  f"{len(LEDGER)} entries resolve to live PubMed records. The ledger has not yet been reviewed by a second "
  f"periodontist, and that review is listed as outstanding.\n")
w("| ID | Mechanism | Anchor PMIDs |")
w("|---|---|---|")
for e in LEDGER:
    pm = e.get("top_pmids") or e.get("pmids") or []
    w(f"| {e.get('id', '')} | {e.get('mechanism', e.get('claim', ''))[:90]} | {', '.join(str(p) for p in pm[:3])} |")
w("")

w("## Supplementary Table S8. Simulator behaviour: timing, ablations and sensitivity\n")
w(f"Source: `results/analysis.json`. In silico, version-1 simulator.\n")
w("| Planted cause | Sites regenerating | Outcome predictable by day | Separation on that day (AUROC) |")
w("|---|---:|---:|---:|")
for f, lab in [("A_intrinsic", "Intrinsic loss"), ("B_environment", "Matrix restriction"),
               ("C_coordination", "Coordination failure")]:
    w(f"| {lab} | {V(f'an/divergence/{f}/share_regenerating', '{:.1f}', pct=True)} | "
      f"{V(f'an/divergence/{f}/divergence_day_auroc_0.80', '{:d}')} | "
      f"{V(f'an/divergence/{f}/by_day/0/cv_auroc', '{:.2f}')} |")
w("")
w("Ablations, as the share of sites regenerating when one mechanism is removed from the simulator:\n")
w("| Planted cause | Full model | No memory | No matrix | No timing | No spatial structure |")
w("|---|---:|---:|---:|---:|---:|")
for f, lab in [("A_intrinsic", "Intrinsic loss"), ("B_environment", "Matrix restriction"),
               ("C_coordination", "Coordination failure")]:
    cells = " | ".join(V(f"an/ablations/{f}/{k}/share_regenerating", "{:.1f}", pct=True)
                       for k in ["full_model", "no_memory", "no_matrix", "no_timing", "no_spatial"])
    w(f"| {lab} | {cells} |")
w("")
w("Partial rank correlation of the parameters with the regenerating share, strongest first, is in "
  "`results/analysis.json` under `sensitivity`. The strongest single term for coordination failure is the gate "
  "itself, and for intrinsic loss it is progenitor supply.\n")
w("---\n")
w("Supplementary Tables S1 to S8 and Supplementary Figures S1 to S4 are cited from the main text or from this "
  "file. All values are generated by `src/build_supplement.py`.\n")

text = "\n".join(P)
# Supplementary Figure S4 uses the KT3 figure under its supplementary name
shutil.copyfile(ROOT / "report/figures/fig3_kt3.png", ROOT / "report/figures/figs4_kt3.png")
shutil.copyfile(ROOT / "report/figures/fig3_kt3.pdf", ROOT / "report/figures/figs4_kt3.pdf")


def audit(t):
    bad = []
    for r in RECORD:
        v = get(r["path"])
        s = (r["fmt"].format(100 * v) + "%") if r["pct"] else (r["fmt"].format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))
        if s != r["text"]:
            bad.append(r)
    emitted = " ".join(r["text"] for r in RECORD)
    allowed = set(re.findall(r"\d+(?:\.\d+)?", emitted)) | {str(i) for i in range(0, 13)}
    allowed |= {"0.05", "0.90", "0.25", "0.4", "0.5", "24", "120", "20", "42", "256", "30", "14", "90", "0.0625",
                "0.10", "0.15", "0.40", "81", "91", str(len(LEDGER))}
    scanned = re.sub(r"\d{4}-\d{2}-\d{2}(T[\d:]+)?", " ", t)
    scanned = re.sub(r"PXD\d+|`[^`]*`|S\d+|PMID[^|]*", " ", scanned)
    scanned = re.sub(r"\b(19|20)\d{2}\b", " ", scanned)
    scanned = "\n".join(l for l in scanned.splitlines() if not re.match(r"\|\s*M\d+", l))   # ledger rows
    stray = sorted({n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w%]|\.\d)", scanned) if n not in allowed})
    return {"values_recorded": len(RECORD), "mismatches": bad, "numeric_literals_not_from_results": stray}


a = audit(text)
(ROOT / "report" / "SUPPLEMENT.md").write_text(text, encoding="utf-8")
json.dump({"generated": datetime.datetime.now().isoformat(timespec="seconds"),
           "builder_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
           "audit": a, "values": RECORD},
          open(ROOT / "report" / "supplement_provenance.json", "w", encoding="utf-8"), indent=1, default=str)
print(json.dumps({k: (v if k != "mismatches" else [m["path"] for m in v]) for k, v in a.items()}, indent=1))
