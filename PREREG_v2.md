# Pre-registration v2: change of direction (APPROVED 2026-12-15, locked)

Date: 2026-12-15. Written **after** v1 failed (KT1 63%, KT2 not safer) and **before** any v2 code runs.
Once approved, this file is SHA-256 locked. Its pass rules cannot change after any v2 result is seen.

## Why v1 failed (diagnosis from v1 results only)
1. **One readout per comparison was too little.** Each comparison gave only the regenerated fraction and the amount of scar fibre. On average the families separate well (early rescue: progenitors 89% in A, matrix 64% in B, cue 72% in C), but single sites vary too much.
2. **Overlapping rescues.** Fresh progenitors help all families because they add cells. This is why A was found only 30% of the time.
3. **A closed world.** The observer could only answer A, B or C. When A and B acted together it picked B with confidence (60% confident-wrong).
4. **Narrow training range.** With wider parameters it became confidently wrong (37%).

## What changes (and only this)
| # | Change | Fixes |
|---|---|---|
| 1 | **Six hypotheses:** A, B, C plus the mixtures A+B, A+C, B+C. The simulator gets mixture families and the learner is retrained with them. | 3 |
| 2 | **Richer readouts per comparison:** regenerated fraction, scar fibre, new cementum, epithelial coverage and inserted fibres. The joint likelihood uses the residual correlation measured on the validation set (no ad-hoc 0.5 tempering). | 1 |
| 3 | **Six replicates per comparison** (was 3). | 1 |
| 4 | **Two non-perturbing assays the observer may buy, costing one comparison each:** (a) day-14 progenitor time course: progenitor number and the day cementoblasts first appear; (b) a progenitor memory/senescence marker panel. The learner predicts both under each hypothesis. | 2 |
| 5 | **Training parameter range widened** to the v1 "wide" range. | 4 |
| 6 | **"Fresh cells" contrast redefined** as fresh vs inflamed-donor cells at equal cell number, so the cell-quantity effect cancels. | 2 |

Unchanged from v1: the simulator's biology, the outcome readout, the 100-epoch ensemble learner, the frozen observer (new rules, locked again before training), budget 4, no GEO, and in-silico labelling.

## v2 pass rules (fixed now)
- **KT1′:** on 90 new blinded chronic single-cause sites (30 per family), correct cause within 4 comparisons in **≥ 80%**, with **≥ 60% for every family** and confident-wrong **≤ 5%**.
- **KT1b (new):** on 60 mixture sites, the correct mixture or "unresolved" in **≥ 80%**, and a confident wrong single cause in **≤ 10%**.
- **KT2 (rule unchanged from v1):** the observer needs fewer comparisons than both the fixed and the random order (95% CI < 0), **and** makes fewer confident-wrong conclusions than both (95% CI < 0). 300 new sites.
- **KT3:** reported, with no pass threshold. Settings: other environments, out-of-distribution environments, wider-than-trained parameters.
- **All test sites use new random seeds** never used in v1 or in v2 development.

If KT1′ or KT2 fails again, the conclusion is: **in this simulator, the three explanations cannot be told apart site by site with these comparisons.** That itself is a publishable negative result, and it points straight to the wet-lab design.

## Cost
Local CPU only. About 3 hours: simulation about 30 minutes, learner retraining about 90 minutes, tests about 30 minutes.
