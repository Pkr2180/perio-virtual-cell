# Supplementary material

**Calibrated but not accountable: a pre-registered test showing that a virtual periodontal tissue cannot name why one site healed by repair**

Every simulated result here is in silico and no row is a patient measurement. The only external biological table is Supplementary Table S5, which was not used as a training label or as a test outcome. Every number is generated from the result file named in its legend; an audit re-resolves all of them.

---

## Supplementary Table S1. Virtual tissue, learner and lock parameters

| Item | Value | Source |
|---|---|---|
| Strip segments / defect segments | 24 / 12 | `src/v2/sim2.py` |
| Simulated days / step | 120 / 0.5 | `src/v2/sim2.py` |
| Cell populations / fields | 8 / 9 | `src/v2/sim2.py` |
| Hypotheses | 6 (three single causes, three pairs) | `PREREG_v2.md` |
| Actions | 11 (9 interventions, 2 assays) | `src/v2/sim2.py` |
| Replicates averaged per comparison | 6 | `src/v2/gen_data2.py` |
| Assay measurement noise | 10% relative | `src/v2/gen_data2.py` |
| Training sites / runs | 6,000 / 324,000 | `results/v2/data_info.json` |
| Validation sites / runs | 1,200 / 64,800 | `results/v2/data_info.json` |
| Data generation time (train / validation) | 4,817 s / 992 s | `results/v2/data_info.json` |
| Ensemble members / epochs | 5 / 100 | `results/v2/learner2_metrics.json` |
| Learner training time | 5,310 s, local CPU | `results/v2/learner2_metrics.json` |
| Validation rows scored | 13,200 | `results/v2/learner2_metrics.json` |
| Convergence, epochs 91-100 vs 81-90 | -0.0005 | `results/v2/learner2_metrics.json` |
| Observer stop posterior / elimination threshold | 0.90 / 0.05 | `src/v2/observer2.py` |
| Posterior draws for expected information gain | 256 | `src/v2/observer2.py` |
| Pre-registration SHA-256 | `22a026b84bc3f5766b74ef2abbe1ffa4…` | `results/v2/prereg.lock` |
| Observer SHA-256 (version 2) | `b08eec4e3b56143c7c13194ad1150ecb…` | `results/v2/observer2.lock` |
| Observer SHA-256 (version 1) | `3954600066722987e67c1a7dda747536…` | `results/observer_rules.lock` |
| Simulator SHA-256 hashed with training data | `783bbaf17843b64b2c3302a9f2358b55…` | `results/v2/data_info.json` |

An independent script re-ran the kill tests from the stored models into a separate folder and compared every field with the stored results: 0 differences.

## Supplementary Table S2. Actions, assays and readouts

Each action costs one comparison from the budget. Readouts are the ending of the site unless stated.

| Action | What it does in the virtual tissue |
|---|---|
| `none` | no treatment; the site is left to heal |
| `early_resolution` | the inflammatory infiltrate is resolved early |
| `naive_progenitors` | fresh progenitors with no inflammatory memory are added |
| `inflamed_progenitors` | progenitors from an inflamed donor are added at the same cell number |
| `naive_matrix` | crosslinking is reset and reduced within a scaffold |
| `epithelial_barrier` | the epithelial front is held back until day 42 |
| `developmental_cue` | the cementogenic cue is given without delay |
| `senolytic` | senescent cells are cleared |
| `hypoxia_relief` | vascular supply to the defect is restored |
| `assay_timecourse` | observation only: progenitors at days 7 and 14, cementoblasts at day 14, cementum at day 30, epithelial coverage at day 14 |
| `assay_markers` | observation only: day-0 senescence and memory on the intact side, day-0 crosslinking, intact-side progenitors, defect inflammation |

The five scored readouts are the regenerating share of the strip, disorganised fibre, cementum, long junctional epithelium share and inserted fibre. A defect segment counts as regenerated only when cementum exceeds 0.5, inserted fibre exceeds 0.4 and bone exceeds 0.5, the segment is not ankylosed, and the epithelial front has not covered it.

Version-2 training environments and weights: chronic 0.40, post-inflammatory 0.15, acute 0.10, healthy adult 0.10, then ageing, fibrotic, hypoxia and mechanical stress at 0.0625 each. Development, metabolic dysfunction, developmental-like, spatial disorganisation and the combined insult were available to the simulator and excluded from training.

## Supplementary Table S3. Generalisation across settings (KT3)

Source: `results/v2/kill_tests2.json`. Thirty single-cause sites per setting, budget four, no pre-registered pass bar. In silico.

| Setting | Named correctly (%) | Confidently wrong (%) | Unresolved (%) | Mean comparisons |
|---|---:|---:|---:|---:|
| Post-inflammatory | 33.3% | 23.3% | 43.3% | 8.7 |
| Acute | 0.0% | 0.0% | 100.0% | 12.0 |
| Ageing | 0.0% | 0.0% | 100.0% | 12.0 |
| Fibrotic | 0.0% | 0.0% | 100.0% | 12.0 |
| Hypoxia | 0.0% | 0.0% | 100.0% | 12.0 |
| Combined insult | 6.7% | 63.3% | 30.0% | 11.3 |
| Metabolic dysfunction | 3.3% | 0.0% | 96.7% | 11.7 |
| Chronic, parameters wider than trained | 33.3% | 50.0% | 16.7% | 8.8 |

The observer abstained rather than guessing in the four settings it had seen least, and became confidently wrong where parameters were wider than trained and where two causes acted at once.

![Supplementary Figure S4](figures/figs4_kt3.png)

**Supplementary Figure S4.** Generalisation across settings, drawn from the table above.

## Supplementary Table S4. Version 1, and what version 2 changed

Source: `results/kill_tests.json` and `results/learner_metrics.json`. Version 1 failed both of its pre-registered tests, which is why the design was locked again. In silico.

| Test | Group | n | Named correctly (%) | Confidently wrong (%) | Unresolved (%) |
|---|---|---:|---:|---:|---:|
| KT1 | all sites | 60 | 63.3% | 1.7% | 35.0% |
| KT1 | intrinsic loss | 20 | 30.0% | — | — |
| KT1 | matrix restriction | 20 | 70.0% | — | — |
| KT1 | coordination failure | 20 | 90.0% | — | — |
| KT2 | information gain | 300 | 50.3% | 6.3% | 36.0% |
| KT2 | fixed order | 300 | 33.3% | 5.0% | 38.0% |
| KT2 | random order | 300 | 19.3% | 7.3% | 38.3% |

Version-1 learner: 9,600 validation rows, outcome-class accuracy 69.5%, explained variance for the regenerating share 0.454, and 90% interval coverage 0.928.

Version 2 changed four things and nothing else: six hypotheses instead of three, so that mixtures could be concluded rather than forced into a single cause; five readouts per comparison with their residual correlation, instead of one; six replicates instead of three; and two observational assays plus an inflamed-donor contrast at equal cell number, so that adding cells was no longer confounded with adding competent cells. Pass rules were locked again before any version-2 result existed.

![Supplementary Figure S2](figures/figs2_v1_comparison.png)

**Supplementary Figure S2.** Version 1 compared with version 2.

![Supplementary Figure S1](figures/figs1_learner_loss.png)

**Supplementary Figure S1.** Version-2 validation loss across training for the five ensemble members.

## Supplementary Table S5. Component check on PXD055817

Source: `results/real/real_modules.json`. Rat periodontal ligament, 3 healthy vs 5 ligature-periodontitis animals (SDRF). 606 proteins were quantified; 75 reached nominal p below 0.05 and 0 survived false-discovery correction. This is a direction check on the simulator's components. It did not label the learner and did not enter any test.

| Module | Markers quantified | Mean log2 fold change, periodontitis vs health | Direction |
|---|---:|---:|---|
| Inflammation | 6 | +0.860 | up |
| Ligament identity | 8 | +0.061 | up |
| Collagen matrix | 7 | +0.296 | up |
| Fibrosis myofibroblast | 4 | -0.073 | down |
| Mineral bone cementum | 2 | +0.125 | up |
| Remodelling proteases | 1 | -0.123 | down |

A mean absolute log2 fold change below 0.25 was pre-stated as no clear change.

Data provenance: 49 files are tracked with verified sizes and SHA-256 checksums. PXD000420 holds 43 files (4.23 GB) and was not parsed; PXD020908 and PXD074161 hold community annotation tables only; PXD031905 and PXD030430 could not be retrieved from PRIDE.

## Supplementary Table S6. Metacognitive feedback test (not pre-registered)

Source: `results/feedback_test.json`. The observer ranked the validation grid by the learner's own loss and flagged its six worst cells. Each arm added 1,200 sites and three members were retrained per arm; 330 held-out rows fell in the flagged cells. Lower loss is better. The whole test took 5,033 seconds.

| Arm | Loss in the flagged cells | Loss over all rows |
|---|---:|---:|
| base members, no extra data | -1.599 | -1.821 |
| observer-chosen extra data | -1.807 | -1.831 |
| random extra data | -1.342 | -1.806 |

The flagged cells were:

| Environment | Action | Planted cause |
|---|---|---|
| mechanical stress | `early_resolution` | A, intrinsic |
| ageing | `developmental_cue` | B, environment |
| ageing | `none` | B, environment |
| ageing | `hypoxia_relief` | B, environment |
| fibrotic | `epithelial_barrier` | B, environment |
| chronic | `epithelial_barrier` | C, coordination |

This test was written after the observer was locked but before it was run, and it was not part of the pre-registration. It is one training run per arm with no interval, and the arm models were not saved, so it is reported as an observation and not as a test of any rule.

![Supplementary Figure S3](figures/figs3_feedback.png)

**Supplementary Figure S3.** Held-out loss in the cells the observer flagged.

## Supplementary Table S7. Mechanism ledger

Source: `evidence/ledger.json`. Every mechanism encoded in the simulator carries a literature anchor; all 20 entries resolve to live PubMed records. The ledger has not yet been reviewed by a second periodontist, and that review is listed as outstanding.

| ID | Mechanism | Anchor PMIDs |
|---|---|---|
| M01 | epithelial downgrowth forms long junctional epithelium unless excluded | 24570985, 25639287, 9582624 |
| M02 | PDL-derived cells are required for new attachment (cell exclusion principle) | 6964676, 3855871, 7622636 |
| M03 | inflammatory memory persists in tissue stem cells after resolution | 29045388, 34320411, 30135581 |
| M04 | inflammation impairs PDL stem cell osteogenic/cementogenic differentiation | 39788942, 39557134, 40532327 |
| M05 | PDL stem cells from periodontitis show senescence / reduced function | 39657843, 39743213, 39862908 |
| M06 | matrix stiffness directs stem-cell fate via YAP/TAZ | 37028404, 31714734, 31663422 |
| M07 | LOX-mediated collagen crosslinking sustains fibrosis | 32176358, 19931152, 29732010 |
| M08 | decellularized ECM scaffolds support periodontal regeneration | 31415652, 36418702, 27924607 |
| M09 | enamel matrix derivative promotes cementogenesis / new attachment | 26987551, 40457946, 38344157 |
| M10 | Hertwig epithelial root sheath and timing of cementoblast differentiation | 35912965, 30606270, 32749551 |
| M11 | cementum formation precedes functional fibre insertion (Sharpey fibres) | 31788804, 41310288, 25963390 |
| M12 | ENPP1/ANKH/PPi keep the PDL unmineralised; loss causes ankylosis or excess cementum | 31059863, 33356859, 34142719 |
| M13 | RANKL from inflamed tissue drives osteoclastic bone resorption in periodontitis | 29655409, 36862360, 32708317 |
| M14 | failure of inflammation resolution (resolvins, efferocytosis) in periodontitis | 36593966, 32885825, 30455459 |
| M15 | periostin / scleraxis / tenomodulin mark PDL fibroblast identity | 30937869, 36546925, 34563662 |
| M16 | fetal wounds heal scarlessly; adult wounds heal by fibrosis | 36351130, 29316315, 25608787 |
| M17 | tendon-bone interface rarely regenerates its graded attachment | 36297586, 39370691, 40754072 |
| M18 | zebrafish heart regenerates after injury | 20336145, 35395187, 12481136 |
| M19 | hypoxia/HIF-1alpha and angiogenesis in periodontal healing | 28511093, 31496921, 22087807 |
| M20 | senolytics restore regenerative capacity in aged tissue | 39121846, 35912854, 34801671 |

## Supplementary Table S8. Simulator behaviour: timing, ablations and sensitivity

Source: `results/analysis.json`. In silico, version-1 simulator.

| Planted cause | Sites regenerating | Outcome predictable by day | Separation on that day (AUROC) |
|---|---:|---:|---:|
| Intrinsic loss | 26.8% | 3 | 0.96 |
| Matrix restriction | 34.7% | 3 | 0.96 |
| Coordination failure | 39.8% | 3 | 0.90 |

Ablations, as the share of sites regenerating when one mechanism is removed from the simulator:

| Planted cause | Full model | No memory | No matrix | No timing | No spatial structure |
|---|---:|---:|---:|---:|---:|
| Intrinsic loss | 28.3% | 23.0% | 29.0% | 28.3% | 0.3% |
| Matrix restriction | 36.3% | 36.3% | 68.3% | 36.3% | 1.0% |
| Coordination failure | 40.0% | 40.0% | 41.7% | 68.0% | 7.3% |

Partial rank correlation of the parameters with the regenerating share, strongest first, is in `results/analysis.json` under `sensitivity`. The strongest single term for coordination failure is the gate itself, and for intrinsic loss it is progenitor supply.

---

Supplementary Tables S1 to S8 and Supplementary Figures S1 to S4 are cited from the main text or from this file. All values are generated by `src/build_supplement.py`.
