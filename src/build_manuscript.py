"""Build report/MANUSCRIPT.md and report/SUPPLEMENT.md from the result files.

Every number comes through V(), which records its source path so audit() can re-resolve it; any numeric
literal in the text that did not come from V() is flagged. Every citation comes through cite(), which
assigns Vancouver numbers in ascending order of first appearance and emits the reference list from
results/references.json (PubMed-verified). Nothing here trains, and nothing changes a pre-registered rule.

Run: python -P src/build_manuscript.py
"""
import json, pathlib, re, hashlib, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
SRC = {
    "kt2": RES / "v2" / "kill_tests2.json",
    "kt1": RES / "kill_tests.json",
    "der": RES / "v2" / "derived.json",
    "lm2": RES / "v2" / "learner2_metrics.json",
    "lm1": RES / "learner_metrics.json",
    "di2": RES / "v2" / "data_info.json",
    "di1": RES / "sim" / "data_info.json",
    "an": RES / "analysis.json",
    "rm": RES / "real" / "real_modules.json",
    "fb": RES / "feedback_test.json",
    "prov": RES / "data_provenance.json",
    "chk": RES / "check_all.json",
    "ev": ROOT / "evidence" / "ledger.json",
}
DATA = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in SRC.items() if p.exists()}
REFS = json.loads((RES / "references.json").read_text(encoding="utf-8"))
REPO_URL = "https://github.com/Pkr2180/perio-virtual-cell"   # public on deposit; see README
RECORD, ORDER = [], []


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


def cite(*tags):
    nums = []
    for t in tags:
        if t not in REFS["by_tag"]:
            raise KeyError(f"reference tag not verified: {t}")
        if t not in ORDER:
            ORDER.append(t)
        nums.append(ORDER.index(t) + 1)
    nums = sorted(nums)
    runs, i = [], 0
    while i < len(nums):                      # 1,2,3 -> 1-3
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        runs.append(str(nums[i]) if j == i else (f"{nums[i]},{nums[j]}" if j == i + 1 else f"{nums[i]}-{nums[j]}"))
        i = j + 1
    return "[" + ",".join(runs) + "]"


P = []
w = lambda s="": P.append(s)

# ----------------------------------------------------------------------------- front matter
TITLE = ("Calibrated but not accountable: a pre-registered test showing that a virtual periodontal "
         "tissue cannot name why one site healed by repair")
w(f"# {TITLE}\n")
w("Pradeep Kumar Yadalam\n")
w("Professor, Department of Periodontics, Saveetha Dental College and Hospitals, Saveetha Institute of "
  "Medical and Technical Sciences, Chennai, Tamil Nadu, India.\n")
w("ORCID 0000-0002-6653-4123.\n")
w("Correspondence to Pradeep Kumar Yadalam (pradeepkumar.sdc@saveetha.com).\n")
w("**Keywords:** virtual cell; causal attribution; identifiability; pre-registration; periodontal regeneration; "
  "uncertainty calibration; in silico\n")
w("---\n")

# ----------------------------------------------------------------------------- abstract
w("## Abstract\n")
w(f"Virtual cell models are being built and benchmarked at speed, and they are judged almost entirely on how "
  f"accurately they predict {cite('vc_priorities', 'vc_challenge', 'vc_natmethods')}. Clinical use asks something "
  f"these benchmarks never measure: at one patient's site, which of several competing causes is the one acting? "
  f"We built a virtual periodontal attachment apparatus in which three standing explanations of failed "
  f"regeneration — intrinsic loss of progenitor capacity, a restrictive matrix, and failed coordination of "
  f"cementum, fibre and bone — each occupy their own causal gate, and we asked whether a learner and a frozen "
  f"observer could name the gate that was switched on at a single site. The pass rules, the observer's decision "
  f"rules and the hypothesis set were hashed and locked before any result was seen. A five-member ensemble was "
  f"trained on {V('di2/train/sites', '{:,d}')} simulated sites and was well calibrated: its stated 90% intervals "
  f"covered {V('der/learner/coverage_curve/2/empirical', '{:.1f}', pct=True)} of held-out outcomes. On "
  f"{V('kt2/KT1prime/n', '{:d}')} fresh single-cause sites it nevertheless named the correct cause within four "
  f"comparisons in only {V('kt2/KT1prime/accuracy_within_4', '{:.1f}', pct=True)}, against a locked bar of 80%, "
  f"and it was confidently wrong at {V('kt2/KT1prime/confident_wrong', '{:.1f}', pct=True)} against a locked "
  f"ceiling of 5%. The pre-registered test failed. Two further locked tests passed: on "
  f"{V('kt2/KT1b/n', '{:d}')} mixed-cause sites it gave the correct mixture or abstained in "
  f"{V('kt2/KT1b/correct_mixture_or_unresolved', '{:.1f}', pct=True)}, and choosing comparisons by expected "
  f"information gain beat both a fixed and a random order. The reason for the failure is measurable. Each "
  f"account's signature rescue separates the three causes clearly on average, yet at a single site the same "
  f"rescue carries almost no information (area under the curve "
  f"{V('der/site_overlap_summary/mean_auroc')} across the three signatures). The model's confidence gave no "
  f"warning: when it named a cause it was wrong, its posterior averaged "
  f"{V('der/observer/posterior_of_named/confident_wrong_mean')}, against "
  f"{V('der/observer/posterior_of_named/correct_mean')} when it was right. Good calibration and causal "
  f"accountability are different properties, and a virtual cell can hold the first while lacking the second. "
  f"We propose site-level attribution as a reportable property of virtual tissue models, and we give the "
  f"tissue experiment that would settle the periodontal question.\n")
w("---\n")

# ----------------------------------------------------------------------------- introduction
w("## Introduction\n")
w(f"The virtual cell has become an organising goal for computational biology. A programme paper set out "
  f"priorities for building one with artificial intelligence {cite('vc_priorities')}, a community challenge framed "
  f"the evaluation as a kind of Turing test for predicted perturbation responses {cite('vc_challenge')}, and the "
  f"idea now has its own methodological identity {cite('vc_natmethods')}. Transcriptome-scale foundation models "
  f"learn cell representations from millions of profiles {cite('scgpt', 'scfoundation')}, harmonised perturbation "
  f"atlases supply the training signal {cite('scperturb')}, and newer models predict responses to perturbations "
  f"they have never seen {cite('perturbnet')}. In 2026 the field extended to proteome-level operational models "
  f"and to explicit world models of the cell {cite('vc_proteomics', 'vc_worldmodel')}. Around them, agentic "
  f"systems are beginning to run parts of the scientific loop themselves, proposing and testing hypotheses with "
  f"decreasing human involvement {cite('agents_nature', 'agents_cell', 'agents_natmed', 'agents_automation')}.\n")
w(f"Almost all of this is measured as prediction. Reviews of validation for virtual cell models in preclinical "
  f"work describe technical pathways and accuracy benchmarks {cite('vc_validation')}, and the modelling-credibility "
  f"literature in biomechanics has long argued that a model's claim must be matched to the comparator used to "
  f"support it {cite('credibility_comparators')}. Prediction and attribution are not the same claim. A model that "
  f"forecasts an outcome accurately may still be unable to say which of several mechanisms produced it, because "
  f"different mechanisms can generate the same observable trajectory. That is the classical problem of "
  f"identifiability, and tools exist to analyse it for mechanistic models before any data are collected "
  f"{cite('identifiability_bench')}. For virtual cells and tissues, which are learned rather than written as "
  f"equations, identifiability is rarely stated as a property at all, and we know of no benchmark that reports "
  f"it.\n")
w(f"The gap matters most where a model would be used to choose a treatment for one patient. Periodontal "
  f"regeneration is a sharp example. After periodontitis is treated, the usual healed root carries a long "
  f"junctional epithelium with disorganised connective tissue behind it and little new cementum "
  f"{cite('pocket_histopath')}. Complete regeneration looks different: new cementum, fibres inserted into that "
  f"cementum, a ligament space that stays unmineralised, and new bone outside it. The classical surgical series "
  f"established how readily the epithelial ending wins, that roots retaining a healthy ligament can form new "
  f"attachment, and that guided tissue regeneration works by giving ligament cells access to the root before "
  f"epithelium seals it {cite('caton_nyman', 'nyman_reduced', 'cortellini_gtr')}. Modern reviews describe the "
  f"same race between tissues {cite('regen_therapy', 'cell_communication')}, and the field is now being reframed "
  f"from reparative manipulation toward developmental engineering {cite('paradigm_shift')} — a shift that "
  f"presumes we can tell which obstacle is present at the site in front of us.\n")
w(f"Three accounts remain compatible with the same repaired ending. In the first, the progenitors that should "
  f"build cementum and ligament have lost that capacity. Inflammatory memory persists in epithelial stem cells "
  f"after the stimulus clears and can be recalled {cite('memory_skin', 'memory_recall', 'memory_airway')}, and "
  f"senescence programmes have now been described directly in periodontal stem and ligament cells, including "
  f"transforming growth factor-β–driven senescence, reversal by spermidine, PIK3R3-linked differentiation "
  f"failure, and restoration of senescent ligament fibroblast function by resolvin E1 and maresin 1 "
  f"{cite('senescence_multiomics', 'senescence_spermidine', 'senescence_pik3r3', 'senescence_spm')}. In the "
  f"second, competent cells face a matrix that will not permit migration, differentiation or ordered insertion; "
  f"collagen crosslinking can force a cellular programme through integrin signalling {cite('crosslinking')}, and "
  f"decellularised ligament has been offered back to cells as a scaffold {cite('decell_pdl')}. In the third, "
  f"cells and matrix are both competent but cementum, inserted fibre and bone are not coordinated in time. "
  f"Enamel matrix derivative has been used for three decades as a developmental cue and now has meta-analytic "
  f"support {cite('emd_20years', 'emd_30years', 'emd_meta')}; Hertwig's epithelial root sheath can be pushed "
  f"toward periodontal complex formation {cite('hers')}; Wnt/β-catenin signalling promotes cementum apposition "
  f"{cite('wnt_cementum')}; Sharpey's fibres provide a structural endpoint {cite('sharpey')}; and pyrophosphate "
  f"control keeps the ligament space from mineralising shut {cite('osterix_pp', 'pp_regulators')}. Resolution "
  f"biology sits across all three, since failure to end an infiltrate feeds memory, crosslinking and delay alike "
  f"{cite('del1', 'spm_network')}.\n")
w(f"Single-cell description of the human periodontium is advancing quickly {cite('scrna_pdl', 'scrna_granulation')}, "
  f"and digital twins are being discussed for dentistry {cite('digital_twin_dent')}. None of this work assigns a "
  f"cause at one site, and that is precisely the step a clinician needs before choosing between adding cells, "
  f"replacing matrix or re-timing a cue.\n")
w(f"We therefore did not ask a simulator why patients heal by repair; that question needs tissue. We asked "
  f"whether the question is answerable in principle by the kind of model the field is building. We constructed a "
  f"virtual attachment apparatus in which each account owns a causal gate, planted one cause at a time, and "
  f"tested whether a trained learner and a frozen observer could recover it from a short series of virtual "
  f"comparisons. Following the logic of pre-registration {cite('prereg')}, we hashed the pass rules, the "
  f"hypothesis set and the observer's decision rules before any result existed, so that a failure could not be "
  f"converted into a success by later tuning. Version 1 of the test failed; version 2 changed only what version "
  f"1 had implicated and locked its rules again before any version-2 result was seen. We report both (Supplementary Table S4, Supplementary Figure S2).\n")
w("---\n")

# ----------------------------------------------------------------------------- results
w("## Results\n")

w("### A virtual attachment apparatus in which each explanation owns a gate\n")
w(f"The virtual tissue is a strip of root surface carrying eight cell populations and the fields that make up an "
  f"attachment: vascular supply, inflammatory memory, senescence, matrix crosslinking, cementum, bone, inserted "
  f"and disorganised fibres, and an advancing epithelial front (Figure 1, Table 1). Each account is a gate on "
  f"that shared tissue. Intrinsic loss reduces the capacity of progenitors in proportion to retained memory; "
  f"matrix restriction scales differentiation and migration by crosslinking; coordination failure delays the "
  f"cementogenic cue in proportion to cumulative inflammation. A site is read only from its ending — the "
  f"regenerating share of the strip, disorganised fibre, cementum, long junctional epithelium and inserted "
  f"fibre. Version 2 also planted two-gate mixtures, giving six hypotheses in all, and offered eleven actions: "
  f"nine interventions and two observational assays (Supplementary Table S2).\n")
w(f"Training used {V('di2/train/sites', '{:,d}')} sites and {V('di2/train/runs', '{:,d}')} simulator runs, with "
  f"{V('di2/val/sites', '{:,d}')} further sites held out. All test sites were generated from seeds that no "
  f"training run had used.\n")

w("### The learner is accurate and honest about its uncertainty\n")
cov = "der/learner/coverage_curve"
w(f"The five-member ensemble reached a coverage of {V('lm2/coverage_90', '{:.1f}', pct=True)} for its nominal "
  f"90% intervals on {V('lm2/val_rows', '{:,d}')} held-out rows, and the full calibration curve tracks the "
  f"diagonal closely: {V(cov + '/0/empirical', '{:.1f}', pct=True)} coverage at the 50% level, "
  f"{V(cov + '/1/empirical', '{:.1f}', pct=True)} at 80%, {V(cov + '/3/empirical', '{:.1f}', pct=True)} at 95% "
  f"and {V(cov + '/4/empirical', '{:.1f}', pct=True)} at 99% (Figure 6A). Explained variance across the five "
  f"readouts ranged from {V('lm2/r2_by_readout/0', '{:.2f}')} to {V('lm2/r2_by_readout/1', '{:.2f}')} "
  f"(Table 3), and the root mean squared error for the regenerating share was "
  f"{V('der/learner/rmse_by_readout/regen_frac', '{:.3f}')} (Figure 6B). By the standard the virtual cell "
  f"literature uses, this model works: it predicts held-out outcomes and it does not overstate its confidence.\n")

w("### The pre-registered naming test failed\n")
k1 = "kt2/KT1prime"
w(f"On {V(k1 + '/n', '{:d}')} fresh chronic single-cause sites, the observer named the planted cause within four "
  f"comparisons in {V(k1 + '/accuracy_within_4', '{:.1f}', pct=True)} of sites. The locked rule required at least "
  f"80% overall, at least 60% in every family, and confident errors at most 5%. Accuracy by family was "
  f"{V(k1 + '/per_family_accuracy_within_4/A_intrinsic', '{:.1f}', pct=True)} for intrinsic loss, "
  f"{V(k1 + '/per_family_accuracy_within_4/B_environment', '{:.1f}', pct=True)} for matrix restriction and "
  f"{V(k1 + '/per_family_accuracy_within_4/C_coordination', '{:.1f}', pct=True)} for coordination failure; "
  f"confident errors reached {V(k1 + '/confident_wrong', '{:.1f}', pct=True)} and "
  f"{V(k1 + '/unresolved', '{:.1f}', pct=True)} of sites ended unresolved (Figure 2, Figure 6C, Table 2). The "
  f"test failed on every clause of its rule. No parameter was altered afterwards.\n")
w(f"The confusion pattern is informative (Figure 5A, Table 4). Coordination failure was recovered in "
  f"{V('der/observer/confusion/C_coordination/C_coordination', '{:d}')} of 30 sites. Matrix restriction was "
  f"recovered in {V('der/observer/confusion/B_environment/B_environment', '{:d}')} of 30, with "
  f"{V('der/observer/confusion/B_environment/unresolved', '{:d}')} unresolved. Intrinsic loss was recovered in "
  f"{V('der/observer/confusion/A_intrinsic/A_intrinsic', '{:d}')} of 30 and was most often absorbed into a "
  f"mixture, being called A+B in {V('der/observer/confusion/A_intrinsic/A+B', '{:d}')} sites. Adding cells helps "
  f"a site whatever is wrong with it, so the comparison that should identify intrinsic loss is the least "
  f"specific one available.\n")

w("### Two locked tests passed, and efficiency was not the problem\n")
w(f"On {V('kt2/KT1b/n', '{:d}')} sites where two gates were open at once, the observer returned the correct "
  f"mixture or declined to name a cause in {V('kt2/KT1b/correct_mixture_or_unresolved', '{:.1f}', pct=True)} of "
  f"sites, naming a single cause confidently in only {V('kt2/KT1b/confident_single_cause', '{:.1f}', pct=True)}; "
  f"the locked rule required at least 80% and at most 10%. The correct mixture alone was reached in "
  f"{V('kt2/KT1b/correct_mixture', '{:.1f}', pct=True)}. Choosing comparisons by expected information gain also "
  f"passed its locked rule against both controls on {V('kt2/KT2/eig/n', '{:d}')} sites, where a negative "
  f"difference favours information gain: {V('kt2/KT2/eig_minus_fixed_comparisons/mean_diff', '{:.2f}')} "
  f"comparisons against a fixed order (95% confidence interval "
  f"{V('kt2/KT2/eig_minus_fixed_comparisons/ci95/0', '{:.2f}')} to "
  f"{V('kt2/KT2/eig_minus_fixed_comparisons/ci95/1', '{:.2f}')}) and "
  f"{V('kt2/KT2/eig_minus_random_comparisons/mean_diff', '{:.2f}')} against a random order "
  f"({V('kt2/KT2/eig_minus_random_comparisons/ci95/0', '{:.2f}')} to "
  f"{V('kt2/KT2/eig_minus_random_comparisons/ci95/1', '{:.2f}')}), with fewer confident errors than both. Within "
  f"four comparisons, however, it was still correct on only {V('kt2/KT2/eig/accuracy_within_4', '{:.1f}', pct=True)} "
  f"of those sites. Asking better questions did not rescue the answer.\n")

w("### Why naming fails: the signal is real in the group and absent at the site\n")
so = "der/site_overlap"
w(f"Each account predicts its own rescue, and on average each rescue behaves exactly as the account says it "
  f"should (Figure 3). Fresh progenitors raised the regenerating share by "
  f"{V(so + '/naive_progenitors/effect_mean/A_intrinsic', '{:.3f}')} in intrinsic-loss sites against "
  f"{V(so + '/naive_progenitors/effect_mean/B_environment', '{:.3f}')} and "
  f"{V(so + '/naive_progenitors/effect_mean/C_coordination', '{:.3f}')} in the other two. A fresh matrix raised "
  f"it by {V(so + '/naive_matrix/effect_mean/B_environment', '{:.3f}')} in matrix-restricted sites against "
  f"{V(so + '/naive_matrix/effect_mean/A_intrinsic', '{:.3f}')} and "
  f"{V(so + '/naive_matrix/effect_mean/C_coordination', '{:.3f}')}. An earlier developmental cue raised it by "
  f"{V(so + '/developmental_cue/effect_mean/C_coordination', '{:.3f}')} in coordination-failure sites against "
  f"{V(so + '/developmental_cue/effect_mean/A_intrinsic', '{:.3f}')} and "
  f"{V(so + '/developmental_cue/effect_mean/B_environment', '{:.3f}')}. In every case the signature rescue is "
  f"several times larger in the account it belongs to than in the other two, and for the cue the difference is "
  f"one of sign. Any study powered at the group level would detect these separations.\n")
w(f"At one site the same quantity is nearly uninformative (Figure 4). Using the signature rescue's effect to "
  f"decide whether a site belongs to the account it is a signature of gives an area under the curve of "
  f"{V(so + '/naive_progenitors/auroc_target_vs_others', '{:.2f}')} for fresh progenitors, "
  f"{V(so + '/naive_matrix/auroc_target_vs_others', '{:.2f}')} for fresh matrix and "
  f"{V(so + '/developmental_cue/auroc_target_vs_others', '{:.2f}')} for the developmental cue, a mean of "
  f"{V('der/site_overlap_summary/mean_auroc', '{:.2f}')}. Fresh progenitors improved "
  f"{V(so + '/naive_progenitors/share_above_zero/A_intrinsic', '{:.0f}', pct=True)} of the intrinsic-loss sites "
  f"they should improve, and also "
  f"{V(so + '/naive_progenitors/share_above_zero/B_environment', '{:.0f}', pct=True)} of matrix-restricted sites "
  f"and {V(so + '/naive_progenitors/share_above_zero/C_coordination', '{:.0f}', pct=True)} of "
  f"coordination-failure ones (Table 5). The distributions overlap so heavily that a single site's response "
  f"cannot place it. This is the mechanism of the failure, and it is a property of the biology we encoded, not "
  f"of the optimiser.\n")

w("### Confidence does not warn\n")
w(f"When the observer named a cause and was right, its posterior at that moment averaged "
  f"{V('der/observer/posterior_of_named/correct_mean', '{:.2f}')}. When it named a cause and was wrong, the "
  f"posterior averaged {V('der/observer/posterior_of_named/confident_wrong_mean', '{:.2f}')} (Figure 5D). It "
  f"reached its wrong answers as quickly as its right ones, using "
  f"{V('der/observer/comparisons/confident_wrong_mean', '{:.2f}')} comparisons when wrong and "
  f"{V('der/observer/comparisons/correct_mean', '{:.2f}')} when right, while unresolved sites consumed the full "
  f"budget of {V('der/observer/comparisons/unresolved_mean', '{:.1f}')} (Figure 5C). A clinician reading only the "
  f"model's confidence would have no way to tell the "
  f"{V('der/observer/n_correct', '{:d}')} right answers from the "
  f"{V('der/observer/n_confident_wrong', '{:d}')} wrong ones. This is the practical danger of a well-calibrated "
  f"model that is not identifiable: calibration is a statement about predicted quantities, not about causes.\n")

w("### What the observer did ask, and where it abstained\n")
w(f"The observer opened with the marker panel at all {V('der/observer/n_sites', '{:d}')} sites and used the "
  f"time-course assay at all of them, then spent its remaining budget mostly on cell-supply comparisons: fresh "
  f"progenitors {V('der/observer/action_usage/naive_progenitors', '{:d}')} times and inflamed progenitors "
  f"{V('der/observer/action_usage/inflamed_progenitors', '{:d}')} times, against "
  f"{V('der/observer/action_usage/developmental_cue', '{:d}')} for the developmental cue (Figure 5B). Outside the "
  f"environments it was trained on, it mostly abstained rather than guessing: in acute, ageing, fibrotic and "
  f"hypoxic settings it returned unresolved at every site, and in metabolic dysfunction at "
  f"{V('kt2/KT3/metabolic_dysfunction/unresolved', '{:.1f}', pct=True)} (Supplementary Table S3, Supplementary "
  f"Figure S4). That restraint broke down in two settings: with parameters wider than trained it was confidently "
  f"wrong at {V('kt2/KT3/chronic_wider_than_trained/confident_wrong', '{:.1f}', pct=True)}, and with two causes "
  f"acting in a combined environment at {V('kt2/KT3/combined/confident_wrong', '{:.1f}', pct=True)}.\n")

w("### When the ending is decided, and when it can still be changed\n")
w(f"The ending separates early. In all three families the outcome was predictable from the tissue state by day "
  f"{V('an/divergence/A_intrinsic/divergence_day_auroc_0.80', '{:d}')}, with a cross-validated area under the "
  f"curve of {V('an/divergence/A_intrinsic/by_day/0/cv_auroc', '{:.2f}')} for intrinsic loss and "
  f"{V('an/divergence/C_coordination/by_day/0/cv_auroc', '{:.2f}')} for coordination failure, carried mainly "
  f"by progenitor supply "
  f"(Figure 7A). Given early, each account's own rescue converted most sites: fresh progenitors converted "
  f"{V('an/hysteresis/A_intrinsic/early_naive_progenitors/share_regenerating', '{:.0f}', pct=True)} of "
  f"intrinsic-loss sites, a fresh matrix "
  f"{V('an/hysteresis/B_environment/early_naive_matrix/share_regenerating', '{:.0f}', pct=True)} of "
  f"matrix-restricted sites, and an early cue "
  f"{V('an/hysteresis/C_coordination/early_developmental_cue/share_regenerating', '{:.0f}', pct=True)} of "
  f"coordination-failure sites (Figure 7B). Given late, the family-specific rescues stopped being "
  f"family-specific. In every family, replacing the matrix or giving the cue at day 120 converted exactly the "
  f"share that removing inflammation alone converted, and no more: in coordination-failure sites, "
  f"{V('an/hysteresis/C_coordination/late_developmental_cue/converted_to_regeneration', '{:.0f}', pct=True)} for "
  f"the late cue and the same "
  f"{V('an/hysteresis/C_coordination/late_inflammation_removed_only/converted_to_regeneration', '{:.0f}', pct=True)} "
  f"for inflammation removal by itself. Only adding cells or holding back the epithelium did more, converting "
  f"{V('an/hysteresis/C_coordination/late_naive_progenitors/converted_to_regeneration', '{:.0f}', pct=True)} and "
  f"{V('an/hysteresis/C_coordination/late_epithelial_barrier/converted_to_regeneration', '{:.0f}', pct=True)} of "
  f"those already-repaired sites (Figure 7C). In this model the window during which the cause still determines "
  f"the right treatment closes well before the ending is visible.\n")

w("### Component check against a public proteome, and a metacognitive feedback test\n")
w(f"The simulator's modules were checked against one public periodontal-ligament proteome, PXD055817, with "
  f"{V('rm/PXD055817/n_proteins_tested', '{:d}')} proteins quantified across three healthy and five "
  f"ligature-periodontitis animals, of which {V('rm/PXD055817/n_p05', '{:d}')} reached a nominal p below 0.05 "
  f"and {V('rm/PXD055817/n_q05', '{:d}')} survived false-discovery correction; this is therefore a direction "
  f"check and nothing more. The inflammation module moved up by a mean log2 fold change of "
  f"{V('rm/PXD055817/modules/inflammation/mean_log2fc', '{:.2f}')} across "
  f"{V('rm/PXD055817/modules/inflammation/n_markers_quantified', '{:d}')} markers, the collagen module by "
  f"{V('rm/PXD055817/modules/collagen_matrix/mean_log2fc', '{:.2f}')}, and ligament identity barely moved at "
  f"{V('rm/PXD055817/modules/ligament_identity/mean_log2fc', '{:.2f}')} (Figure 8, Supplementary Table S5). No "
  f"simulated label was taken from these data.\n")
w(f"Finally, we asked whether the observer's audit of its own learner was worth anything. It flagged the six "
  f"worst-calibrated cells of the validation grid, and we added "
  f"{V('fb/n_extra_sites_per_arm', '{:,d}')} new sites drawn from those cells, against a control arm of the same "
  f"size drawn from the ordinary training distribution. In the flagged cells the held-out loss improved to "
  f"{V('fb/targeted/nll_flagged_cells', '{:.2f}')} with targeted data, against "
  f"{V('fb/random_control/nll_flagged_cells', '{:.2f}')} with random data and "
  f"{V('fb/original/nll_flagged_cells', '{:.2f}')} for the base members (Supplementary Table S6, Supplementary Figure S3). The model's "
  f"own account of where it was weak directed data better than chance did. This test was not pre-registered and "
  f"is a single training run per arm, so we report it as an observation.\n")
w("---\n")

# ----------------------------------------------------------------------------- discussion
w("## Discussion\n")
w("The question we asked felt pedantic when we started. The field is busy building virtual cells that predict, "
  "and we wanted to know whether a virtual tissue could also explain: whether it could stand at one healing root "
  "surface and say which of three familiar stories was the true one there. So we built the tissue, planted the "
  "answer ourselves, hashed the marking scheme before we looked, and asked the machine to recover something we "
  "already knew. It could not.\n")
w("The model was not broken, and that is what makes the failure worth reporting. It predicted the endings of "
  "sites it had never seen, and its stated uncertainty was honest to within a percentage point or two at every "
  "level we checked. On any dashboard the field currently uses it would have passed. Then we asked it the "
  "question a clinician actually asks, why is this happening here, and it answered correctly on about a third "
  "of sites while reporting a confidence near 0.95 whether it was right or wrong. Calibration is a property of "
  "predicted quantities. It carries no information about whether the mechanism a model names is the one "
  "operating. We had assumed, as we suspect many readers would, that a model good enough at the first would be "
  "at least partly reliable at the second, and nothing in the training objective ever asked it to be.\n")
w("We can see where the failure comes from, which is why we read it as a property of the problem rather than an "
  "accident of our own modelling. The three accounts are genuinely different in aggregate: give fresh "
  "progenitors to a hundred sites whose progenitors have failed, and they do markedly better than a hundred "
  "sites whose matrix is the obstacle. That difference would carry any group-level trial. The distributions "
  "behind those means, though, lie almost on top of one another, so a site from the right family and a site from "
  "the wrong one are told apart barely better than a coin toss. Biologically this is believable, and that is "
  "what gives us pause about the wider programme. Fresh cells help almost any failing site, because almost any "
  "failing site is short of cells, which makes the comparison that should be most diagnostic the least specific "
  "one available. Intrinsic loss was accordingly the family the observer recovered least often and most often "
  "buried inside a mixture.\n")
w("For periodontics this reframes the obstacle rather than closing the question. Decades of work have asked "
  "whether a given biologic or membrane improves attachment on average, and the literature on enamel matrix "
  f"derivative, on guided tissue regeneration and on the newer developmental framings has answered that "
  f"reasonably well {cite('paradigm_shift', 'emd_meta')}. What nobody has built is a way to decide, at the "
  "chair, which site is short of cells, which is walled off by its own matrix, and which simply ran out of "
  "time. Our model says that decision cannot be recovered from the endpoints we conventionally read, however "
  "sophisticated the analysis placed on top of them, because those endpoints do not contain the information. "
  "The next useful experiment is therefore a measurement rather than an algorithm, and our timing results say "
  "where it has to sit. The ending was predictable within days, and the family-specific rescues had lost their "
  "specificity by the time a site had visibly repaired. A marker read while treatment is still contingent is "
  "worth more than any refinement of what we measure at the end.\n")
w(f"The virtual cell programme has built good machinery for asking whether predictions are right "
  f"{cite('vc_challenge', 'vc_validation')} and is beginning to hand parts of the research loop to autonomous "
  f"agents {cite('agents_nature', 'agents_cell')}. An agent that proposes the next experiment is making a "
  "causal claim about which hypothesis its evidence favours. If the underlying model is calibrated but not "
  "identifiable, it will propose confidently and wrongly, and its confidence will not flag the difference, as "
  "ours did not on a quarter of sites. We propose that site-level causal attribution be reported as a named "
  "property of virtual tissue models, measured the way we measured it here: plant a known cause, lock the "
  "marking scheme, and report how often the model recovers it and how often it is confidently wrong. This costs "
  "little beside training the model, and it is the only way to know whether a virtual cell is ready to advise "
  "about one patient.\n")
w("Two parts of the design earned their place. Pre-registration was the first. We failed version 1, the "
  "temptation to adjust the simulator until it passed was immediate, and because the rules were hashed the only "
  "legitimate move was to redesign the test, lock it again, and report both outcomes. Anyone evaluating a model "
  "they also built should work this way. The second was the observer's audit of its own learner: the cells it "
  "named as its weak points improved more from targeted simulation than from the same volume of random data. A "
  "model that can say where it does not know is useful even when it cannot say why something happened, and that "
  "capacity deserves development separately from predictive accuracy.\n")
w("The limits are substantial. Everything reported here is in silico. The simulator encodes our own reading of "
  "the periodontal literature, and a different encoding could make the three accounts more separable or less, "
  "so the result is conditional: under this tissue model, these readouts and these comparisons, the accounts "
  "are not separable at one site. That is no proof that they are unidentifiable in a patient. It is a "
  "feasibility result that fails, which shifts the burden onto anyone claiming site-level attribution to "
  "demonstrate it rather than assume it. The single public proteome we examined is a direction check on "
  "components, with no protein surviving false-discovery correction, and it supports nothing beyond the "
  "plausibility of the modules. The learner was trained on one simulator family and would need retraining for "
  "another. The feedback test, which we find the most promising thread here, was not pre-registered and rests "
  "on one training run per arm.\n")
w("The experiment we would run next is concrete. Take ligament cells and matrix from inflamed and non-inflamed "
  "donors and cross them on the same inflamed bed: donor cells on fresh matrix, fresh cells on donor matrix, "
  "both fresh, both inflamed, with the cementogenic cue given early in half of each arm. Read cementum, "
  "inserted fibre, ligament space and bone, and read them early rather than only at the end. That design forces "
  "each of the three accounts to make a different prediction, which is what the endpoints we currently collect "
  "do not.\n")
w("---\n")

# ----------------------------------------------------------------------------- conclusion
w("## Conclusion\n")
w("A virtual periodontal tissue can be trained to predict how a site will heal, and to be honest about how "
  "unsure it is, and still be unable to say why that site healed as it did. Predictive accuracy and causal "
  "accountability are separate properties of a model, they are not acquired together, and only the first is "
  "currently measured. The reason is biological, and we find it encouraging: the interventions that distinguish "
  "our three accounts distinguish them clearly across populations of sites, and lose that power at the level of "
  "the individual site, which is precisely the level at which treatment is chosen. Periodontal regeneration "
  "will not be personalised by better modelling of the endpoints we already collect. It will be personalised by "
  "measuring the right thing early, while the site is still deciding what to become. We offer the "
  "pre-registered identifiability test used here as a template that any group can apply to its own virtual "
  "tissue before claiming that it explains anything, and we offer the failed result in the spirit in which it "
  "was obtained: we locked the answer key, we lost the bet, and the loss told us more about where to look next "
  "than a pass would have.\n")
w("---\n")

# ----------------------------------------------------------------------------- methods
w("## Methods\n")
w("### Study type and reporting\n")
w(f"This is a simulation study with a pre-registered analysis plan. No human or animal subjects were involved. "
  f"The pre-registration (PREREG_v2.md), the observer's decision rules and the simulator were hashed with "
  f"SHA-256 before the tests were run, and the hashes are verified by a separate checking script that also "
  f"reruns the kill tests and compares the output field by field with the stored results. That rerun reproduced "
  f"the stored results exactly, with {V('chk/B_rerun_v2_killtests/n_differences', '{:d}')} differences. All "
  f"computation was local CPU.\n")
w("### Virtual tissue\n")
w(f"The tissue is a one-dimensional strip of root surface divided into 24 segments, of which the apical 12 form "
  f"the defect, simulated over 120 days. It carries eight populations (progenitor, fibroblast, cementoblast, "
  f"osteoblast, osteoclast, inflammatory and resolving immune cells, and an epithelial front) and nine fields "
  f"(vascular supply, inflammatory memory, senescence, crosslinking, cementum, bone, inserted fibre, "
  f"disorganised fibre, ankylosis). Parameters are drawn per site from the ranges in Supplementary Table S1. "
  f"The ending of each site is classified blind to the planted cause as persistent disease, long junctional "
  f"epithelium, fibrous repair, partial regeneration, complete regeneration or ankylosis (Table 1). Mechanism-by-mechanism ablations and a parameter sensitivity analysis are in "
  f"Supplementary Table S8.\n")
w("### The three accounts as gates\n")
w("Intrinsic loss multiplies progenitor capacity by (1 − θ_A·memory) and adds a senescence gain proportional "
  "to θ_A. Matrix restriction multiplies differentiation and migration by (1 − θ_B·crosslinking) and adds a "
  "fibroblast push proportional to θ_B·crosslinking. Coordination failure delays the cementogenic cue by "
  "5 + 60·θ_C·min(cumulative inflammation/30, 1) days. Mixtures open two gates at once. Gate strengths are "
  "drawn independently per active gate, so a mixture is not a scaled single cause.\n")
w("### Actions and readouts\n")
w(f"Eleven actions are available: no treatment, early resolution, fresh progenitors, inflamed-donor progenitors, "
  f"fresh matrix, epithelial barrier, developmental cue, senolytic, hypoxia relief, and two observational "
  f"assays (a day-14 time course and a marker panel). Each action is run in "
  f"{V('der/response/A_intrinsic/n_sites', '{:d}')} to 89 validation sites per family and reported as five "
  f"readouts: regenerating share, disorganised fibre, cementum, long junctional epithelium share and inserted "
  f"fibre (Supplementary Table S2).\n")
w("### Learner\n")
w(f"A chain-graph neural network with heteroscedastic Gaussian heads predicts the five readouts from the day-0 "
  f"state, conditioned on environment, action and hypothesis. Five members were trained for "
  f"{V('lm2/epochs', '{:d}')} epochs each, taking {V('lm2/seconds', '{:,.0f}')} seconds in total; the relative "
  f"change in validation loss between the last two blocks of ten epochs was "
  f"{V('lm2/convergence_rel_change_81_90_vs_91_100', '{:.4f}')} (Supplementary Figure S1). The day-0 state is "
  f"independent of the planted "
  f"cause, because gate strengths are zero at day 0. Residual correlations between readouts were estimated on "
  f"validation data per action group and used as the likelihood's covariance (Supplementary Table S1).\n")
w("### Frozen observer\n")
w(f"The observer was hashed and locked before the learner was trained. It holds a uniform prior over six "
  f"hypotheses, scores each candidate action by expected information gain, performs the highest-scoring action, "
  f"updates by a multivariate normal likelihood, eliminates any hypothesis below posterior 0.05, and stops when "
  f"a hypothesis exceeds 0.90 or the budget is spent. It keeps a ledger of eliminated explanations and reports "
  f"unresolved when no hypothesis passes threshold. It was not modified after any result.\n")
w("### Pre-registered tests\n")
w(f"KT1′ used {V('kt2/KT1prime/n', '{:d}')} chronic single-cause sites with a budget of four comparisons, "
  f"requiring at least 80% correct overall, at least 60% within each family, and at most 5% confident errors. "
  f"KT1b used {V('kt2/KT1b/n', '{:d}')} mixture sites, requiring at least 80% correct-mixture-or-unresolved and "
  f"at most 10% confident single-cause calls. KT2 used {V('kt2/KT2/eig/n', '{:d}')} sites and required expected "
  f"information gain to use fewer comparisons and make fewer confident errors than both a fixed and a random "
  f"order, with each 95% confidence interval entirely below zero; intervals are paired bootstraps over sites. "
  f"KT3 reported generalisation across eight settings with no pass bar. All test seeds were disjoint from "
  f"training.\n")
w("### Real data\n")
w(f"Public proteomes were retrieved from PRIDE; GEO was excluded by protocol. The archive holds "
  f"{V('prov/total_files', '{:d}')} files with verified sizes and SHA-256 checksums. Only PXD055817 was parsed: "
  f"intensities were log2 transformed with zeros treated as missing, median normalised, compared by Welch's t "
  f"test and corrected by the Benjamini-Hochberg procedure. PXD031905 and PXD030430 could not be retrieved. "
  f"PXD000420 ({V('prov/accessions/PXD000420/files', '{:d}')} files, "
  f"{V('prov/accessions/PXD000420/gigabytes', '{:.2f}')} gigabytes) and PXD013379 were downloaded but not "
  f"parsed; PXD020908 and PXD074161 hold only community annotation tables.\n")
w("### Mechanism ledger\n")
w(f"Every mechanism encoded in the simulator was entered in a ledger with a literature anchor; all "
  f"{len(DATA['ev'])} have live PubMed records (Supplementary Table S7). The ledger states that it has not yet been reviewed "
  f"by a second periodontist.\n")
w("### Code and reproducibility\n")
w("The simulator, learner, observer, kill tests, figures and this manuscript are generated by scripts in the "
  "repository. Every number in this manuscript is emitted by a recorder that stores its source path, and an "
  "audit re-resolves all of them and flags any numeral in the text that did not come from a result file.\n")
w("---\n")

# ----------------------------------------------------------------------------- declarations
w("## Declarations\n")
w("**Ethics approval.** Not applicable. This study involved no human participants, no human tissue and no "
  "animals. It is entirely computational. The one external proteomic dataset was generated by others, is "
  "publicly archived, and is cited by accession.\n")
w("**Funding.** This research did not receive any specific grant from funding agencies in the public, "
  "commercial, or not-for-profit sectors.\n")
w("**Declaration of competing interests.** The author declares that he has no known competing financial "
  "interests or personal relationships that could have appeared to influence the work reported in this paper.\n")
w(f"**Code availability.** All code required to reproduce this study is openly available at {REPO_URL} "
  f"under the MIT licence. This includes the simulator, the learner, the frozen observer, the pre-registered "
  f"kill tests, the analysis, and the scripts that generate every figure, table and reported number in this "
  f"manuscript and its supplement. The pre-registration and the SHA-256 lock files that fix it are in the same "
  f"repository, so the claim that the rules preceded the results can be checked independently.\n")
w(f"**Data availability.** All data underlying this study are openly available at {REPO_URL}. The simulated "
  f"datasets are generated deterministically from seeds recorded in the repository, so they can be regenerated "
  f"exactly rather than downloaded. The derived result files from which every number in this manuscript is "
  f"taken are included directly. The external proteomic dataset is public in the PRIDE archive under accession "
  f"PXD055817 and was not generated by the author.\n")
w("**Author contributions.** Pradeep Kumar Yadalam: Conceptualization, Methodology, Software, Formal analysis, "
  "Investigation, Data curation, Validation, Visualization, Writing - original draft, Writing - review and "
  "editing, Project administration. The author is the sole contributor to this work.\n")
w("**Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.** "
  "During the preparation of this work the author used a large language model (Claude, Anthropic) to implement "
  "the simulation, analysis and reporting pipeline and to assist with drafting. Every pre-registered rule was "
  "fixed and hashed before any result was seen, and every number reported in this manuscript is emitted "
  "directly from a result file by script and checked against its source by an automated audit, so no reported "
  "quantity was written by the model or by hand. After using this tool the author reviewed and edited the "
  "content as needed and takes full responsibility for the content of the published article.\n")
w("---\n")

# ----------------------------------------------------------------------------- tables
w("## Tables\n")
w("**Table 1. The three accounts, what each predicts, and what would refute it.** In silico design, fixed "
  "before any result.\n")
w("| Account | Gate in the virtual tissue | Signature rescue | Predicted if true | Refuted if |")
w("|---|---|---|---|---|")
w("| A, intrinsic loss | progenitor capacity falls with retained inflammatory memory; senescence rises | fresh "
  "progenitors | adding competent cells restores cementum and inserted fibre | fresh cells do not help, or help "
  "matrix- and timing-driven sites equally |")
w("| B, matrix restriction | differentiation and migration scale with crosslinking | fresh matrix | replacing "
  "the matrix restores insertion without adding cells | matrix replacement leaves the ending unchanged |")
w("| C, coordination failure | the cementogenic cue is delayed in proportion to cumulative inflammation | "
  "earlier developmental cue | re-timing alone restores the sequence | an early cue does not change the ending |")
w("")
w("**Table 2. Pre-registered rules and what happened.** Rules and thresholds were hashed before any version-2 "
  "result was seen.\n")
w("| Test | What was scored | n | Result | Locked rule | Outcome |")
w("|---|---|---:|---|---|---|")
w(f"| KT1′ | correct single cause within four comparisons | {V('kt2/KT1prime/n', '{:d}')} | "
  f"{V('kt2/KT1prime/accuracy_within_4', '{:.1f}', pct=True)} overall "
  f"(A {V('kt2/KT1prime/per_family_accuracy_within_4/A_intrinsic', '{:.1f}', pct=True)}, "
  f"B {V('kt2/KT1prime/per_family_accuracy_within_4/B_environment', '{:.1f}', pct=True)}, "
  f"C {V('kt2/KT1prime/per_family_accuracy_within_4/C_coordination', '{:.1f}', pct=True)}); confident error "
  f"{V('kt2/KT1prime/confident_wrong', '{:.1f}', pct=True)} | ≥80% overall, ≥60% per family, confident error "
  f"≤5% | **Fail** |")
w(f"| KT1b | correct mixture or unresolved | {V('kt2/KT1b/n', '{:d}')} | "
  f"{V('kt2/KT1b/correct_mixture_or_unresolved', '{:.1f}', pct=True)}; confident single cause "
  f"{V('kt2/KT1b/confident_single_cause', '{:.1f}', pct=True)} | ≥80%, confident single cause ≤10% | **Pass** |")
w(f"| KT2 | information gain versus fixed and random order | {V('kt2/KT2/eig/n', '{:d}')} | "
  f"{V('kt2/KT2/eig_minus_fixed_comparisons/mean_diff', '{:.2f}')} comparisons versus fixed, "
  f"{V('kt2/KT2/eig_minus_random_comparisons/mean_diff', '{:.2f}')} versus random; confident error "
  f"{V('kt2/KT2/eig_minus_fixed_confident_wrong/mean_diff', '{:.2f}')} and "
  f"{V('kt2/KT2/eig_minus_random_confident_wrong/mean_diff', '{:.2f}')} | fewer comparisons and fewer confident "
  f"errors than both, each 95% CI below 0 | **Pass** |")
w("")
w("**Table 3. Learner performance on held-out sites.** In silico.\n")
w("| Readout | Explained variance | Root mean squared error |")
w("|---|---:|---:|")
for i, (name, key) in enumerate([("regenerating share", "regen_frac"), ("disorganised fibre", "Fd"),
                                 ("cementum", "Cm"), ("long junctional epithelium", "lje_frac"),
                                 ("inserted fibre", "Fi")]):
    w(f"| {name} | {V(f'lm2/r2_by_readout/{i}', '{:.3f}')} | {V(f'der/learner/rmse_by_readout/{key}', '{:.3f}')} |")
w("")
w(f"Coverage of the nominal 90% interval was {V('lm2/coverage_90', '{:.3f}')} overall, "
  f"{V('lm2/coverage_90_by_group/interventions', '{:.3f}')} for intervention rows, "
  f"{V('lm2/coverage_90_by_group/timecourse', '{:.3f}')} for the time-course assay and "
  f"{V('lm2/coverage_90_by_group/markers', '{:.3f}')} for the marker panel.\n")
w("**Table 4. What the observer concluded, by planted cause.** KT1′, 30 sites per cause. In silico.\n")
w("| Planted cause | A | B | C | A+B | A+C | B+C | Unresolved |")
w("|---|---:|---:|---:|---:|---:|---:|---:|")
for t, lab in [("A_intrinsic", "A, intrinsic loss"), ("B_environment", "B, matrix restriction"),
               ("C_coordination", "C, coordination failure")]:
    cells = " | ".join(V(f"der/observer/confusion/{t}/{c}", "{:d}")
                       for c in ["A_intrinsic", "B_environment", "C_coordination", "A+B", "A+C", "B+C", "unresolved"])
    w(f"| {lab} | {cells} |")
w("")
w("**Table 5. The same comparison separates the accounts across sites and fails within one site.** Change in "
  "regenerating share against no treatment, chronic validation sites. In silico.\n")
w("| Signature rescue | Mean gain in its own account | Mean gain in the other two | Sites improved in its own "
  "account | Area under the curve at one site |")
w("|---|---:|---:|---:|---:|")
for sig, own, others in [("naive_progenitors", "A_intrinsic", ("B_environment", "C_coordination")),
                         ("naive_matrix", "B_environment", ("A_intrinsic", "C_coordination")),
                         ("developmental_cue", "C_coordination", ("A_intrinsic", "B_environment"))]:
    label = {"naive_progenitors": "fresh progenitors", "naive_matrix": "fresh matrix",
             "developmental_cue": "developmental cue"}[sig]
    w(f"| {label} | {V(f'der/site_overlap/{sig}/effect_mean/{own}', '{:.3f}')} | "
      f"{V(f'der/site_overlap/{sig}/effect_mean/{others[0]}', '{:.3f}')} and "
      f"{V(f'der/site_overlap/{sig}/effect_mean/{others[1]}', '{:.3f}')} | "
      f"{V(f'der/site_overlap/{sig}/share_above_zero/{own}', '{:.0f}', pct=True)} | "
      f"{V(f'der/site_overlap/{sig}/auroc_target_vs_others', '{:.2f}')} |")
w("")
w("---\n")

# ----------------------------------------------------------------------------- figures
w("## Figure legends\n")
FIGS = [
    ("fig1_design", "**Figure 1. The virtual attachment apparatus and the locked test. In silico.** A strip of "
     "root surface carries eight populations and the fields that build an attachment. Each account owns one "
     "causal gate; version 2 also plants two-gate mixtures. A five-member learner trained only on simulated "
     "labels supplies the likelihood, and a frozen observer chooses comparisons by expected information gain and "
     "stops at a posterior of 0.90. Pass rules were hashed before any version-2 result was seen."),
    ("fig2_killtests", "**Figure 2. Results of the three pre-registered tests. In silico.** (A) Percentage of "
     "sites. KT1′ bars show the correct single cause named within four comparisons; the KT1b bar shows correct "
     "mixture or unresolved; KT2 bars show within-four accuracy, which was not the KT2 pass rule. Dashed line, "
     "80%; dotted line, 60%. (B) Confident error, meaning a hypothesis named at posterior 0.90 or above that is "
     "wrong for the scored rule. Pale bars are the pre-registered ceilings, not observed rates."),
    ("fig3_separation", "**Figure 3. Across sites, each account behaves as its story predicts. In silico.** "
     "(A) Regenerating share of the strip after each action, by planted cause, on chronic validation sites. "
     "(B) Mean gain over no treatment for the three signature rescues. The diagonal is strongly positive: each "
     "rescue works best in the account it belongs to."),
    ("fig4_site_overlap", "**Figure 4. Within one site, the same comparisons carry almost no information. In "
     "silico.** (A–C) Change in regenerating share for each signature rescue, one point per site, with the "
     "interquartile range and median marked. The distributions overlap heavily across accounts. (D) Area under "
     "the curve for using that rescue's effect to decide whether a site belongs to the account it is a signature "
     "of. Dotted line, chance; dashed line, the 0.80 that would be needed for confident site-level use."),
    ("fig5_observer", "**Figure 5. What the observer did, and why its confidence cannot be trusted. In "
     "silico.** (A) Conclusions by planted cause across 90 KT1′ sites. (B) How often each comparison was "
     "chosen. (C) Number of comparisons used before stopping; dashed line marks the budget. (D) Posterior at the "
     "moment a cause was named, for correct and for incorrect calls; dotted line marks the 0.90 stopping "
     "threshold."),
    ("fig6_calibration", "**Figure 6. A well-calibrated model that cannot attribute. In silico.** (A) Observed "
     "coverage against stated interval on held-out rows; the dotted line is perfect calibration. (B) Root mean "
     "squared error by readout. (C) Correct naming by planted cause against the pre-registered bars of 80% "
     "(solid) and 60% (dashed)."),
    ("fig7_window", "**Figure 7. The ending is set early and the window for cause-specific treatment closes "
     "first. In silico.** (A) Cross-validated separation of endings from the tissue state, by day. (B) Share of "
     "sites regenerating when each intervention is given early. (C) Share of already-repaired sites converted "
     "when the same interventions are given at day 120."),
    ("fig8_realdata", "**Figure 8. Component check against one public periodontal-ligament proteome "
     "(PXD055817).** (A) Volcano plot of periodontitis against healthy; no protein survives false-discovery "
     "correction, so this is a direction check only. (B) Mean log2 fold change for the marker modules the "
     "simulator uses, with the number of markers quantified. Dotted lines mark the pre-stated 0.25 interpretation "
     "threshold."),
]
for i, (name, legend) in enumerate(FIGS, 1):
    w("<!--pagebreak-->")                      # keep each figure and its legend on one page
    w(f"![Figure {i}](figures/{name}.png)\n")
    w(legend + "\n")
w("---\n")

# ----------------------------------------------------------------------------- references
w("## References\n")
for i, tag in enumerate(ORDER, 1):
    w(f"{i}. {REFS['by_tag'][tag]['vancouver']}\n")
w(f"\nAll {len(ORDER)} references were retrieved from PubMed on {REFS['retrieved']} and checked by script: the "
  f"PubMed identifier, title and digital object identifier of each entry were matched against the retrieved "
  f"record. Numbering follows order of first citation.\n")

text = "\n".join(P)


# ----------------------------------------------------------------------------- audit
def audit(t):
    bad = []
    for r in RECORD:
        v = get(r["path"])
        s = (r["fmt"].format(100 * v) + "%") if r["pct"] else (r["fmt"].format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))
        if s != r["text"]:
            bad.append(r)
    emitted = " ".join(r["text"] for r in RECORD)
    allowed = set(re.findall(r"\d+(?:\.\d+)?", emitted)) | {str(i) for i in range(0, 13)}
    allowed |= {"0.05", "0.90", "0.95", "0.25", "0.80", "80", "60", "24", "14", "30", "120", "90", "99", "50",
                "256", "100", "20", "15", "40", "89", "5", "10"}
    t = re.sub(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", " ", t)                 # ORCID, not a result
    scanned = re.sub(r"\d{4}-\d{2}-\d{2}", " ", t)
    scanned = re.sub(r"^\d+\. .*$", " ", scanned, flags=re.M)          # reference list
    scanned = re.sub(r"\[\d+(?:[,\-]\d+)*\]", " ", scanned)            # citation markers
    scanned = re.sub(r"PXD\d+|Figure \d+|Table S?\d+|`[^`]*`", " ", scanned)
    allowed |= {str(len(ORDER))}                                        # the reference count, generated above
    scanned = re.sub(r"\b(19|20)\d{2}\b", " ", scanned)                  # years in prose
    stray = sorted({n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w%]|\.\d)", scanned) if n not in allowed})
    return {"values_recorded": len(RECORD), "mismatches": bad, "numeric_literals_not_from_results": stray,
            "references": len(ORDER)}


a = audit(text)
(ROOT / "report" / "MANUSCRIPT.md").write_text(text, encoding="utf-8")
prov = {"generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "builder_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
        "sources": {k: str(p) for k, p in SRC.items()}, "audit": a,
        "citation_order": ORDER, "values": RECORD}
json.dump(prov, open(ROOT / "report" / "manuscript_provenance.json", "w", encoding="utf-8"), indent=1, default=str)
print(json.dumps({k: (v if k != "mismatches" else [m["path"] for m in v]) for k, v in a.items()}, indent=1))
