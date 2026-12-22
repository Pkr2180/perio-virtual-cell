# Calibrated but not accountable: a pre-registered test showing that a virtual periodontal tissue cannot name why one site healed by repair

Pradeep Kumar Yadalam

Professor, Department of Periodontics, Saveetha Dental College and Hospitals, Saveetha Institute of Medical and Technical Sciences, Chennai, Tamil Nadu, India.

ORCID 0000-0002-6653-4123.

Correspondence to Pradeep Kumar Yadalam (pradeepkumar.sdc@saveetha.com).

**Keywords:** virtual cell; causal attribution; identifiability; pre-registration; periodontal regeneration; uncertainty calibration; in silico

---

## Abstract

Virtual cell models are being built and benchmarked at speed, and they are judged almost entirely on how accurately they predict [1-3]. Clinical use asks something these benchmarks never measure: at one patient's site, which of several competing causes is the one acting? We built a virtual periodontal attachment apparatus in which three standing explanations of failed regeneration — intrinsic loss of progenitor capacity, a restrictive matrix, and failed coordination of cementum, fibre and bone — each occupy their own causal gate, and we asked whether a learner and a frozen observer could name the gate that was switched on at a single site. The pass rules, the observer's decision rules and the hypothesis set were hashed and locked before any result was seen. A five-member ensemble was trained on 6,000 simulated sites and was well calibrated: its stated 90% intervals covered 91.9% of held-out outcomes. On 90 fresh single-cause sites it nevertheless named the correct cause within four comparisons in only 31.1%, against a locked bar of 80%, and it was confidently wrong at 26.7% against a locked ceiling of 5%. The pre-registered test failed. Two further locked tests passed: on 60 mixed-cause sites it gave the correct mixture or abstained in 86.7%, and choosing comparisons by expected information gain beat both a fixed and a random order. The reason for the failure is measurable. Each account's signature rescue separates the three causes clearly on average, yet at a single site the same rescue carries almost no information (area under the curve 0.61 across the three signatures). The model's confidence gave no warning: when it named a cause it was wrong, its posterior averaged 0.95, against 0.96 when it was right. Good calibration and causal accountability are different properties, and a virtual cell can hold the first while lacking the second. We propose site-level attribution as a reportable property of virtual tissue models, and we give the tissue experiment that would settle the periodontal question.

---

## Introduction

The virtual cell has become an organising goal for computational biology. A programme paper set out priorities for building one with artificial intelligence [1], a community challenge framed the evaluation as a kind of Turing test for predicted perturbation responses [2], and the idea now has its own methodological identity [3]. Transcriptome-scale foundation models learn cell representations from millions of profiles [4,5], harmonised perturbation atlases supply the training signal [6], and newer models predict responses to perturbations they have never seen [7]. In 2026 the field extended to proteome-level operational models and to explicit world models of the cell [8,9]. Around them, agentic systems are beginning to run parts of the scientific loop themselves, proposing and testing hypotheses with decreasing human involvement [10-13].

Almost all of this is measured as prediction. Reviews of validation for virtual cell models in preclinical work describe technical pathways and accuracy benchmarks [14], and the modelling-credibility literature in biomechanics has long argued that a model's claim must be matched to the comparator used to support it [15]. Prediction and attribution are not the same claim. A model that forecasts an outcome accurately may still be unable to say which of several mechanisms produced it, because different mechanisms can generate the same observable trajectory. That is the classical problem of identifiability, and tools exist to analyse it for mechanistic models before any data are collected [16]. For virtual cells and tissues, which are learned rather than written as equations, identifiability is rarely stated as a property at all, and we know of no benchmark that reports it.

The gap matters most where a model would be used to choose a treatment for one patient. Periodontal regeneration is a sharp example. After periodontitis is treated, the usual healed root carries a long junctional epithelium with disorganised connective tissue behind it and little new cementum [17]. Complete regeneration looks different: new cementum, fibres inserted into that cementum, a ligament space that stays unmineralised, and new bone outside it. The classical surgical series established how readily the epithelial ending wins, that roots retaining a healthy ligament can form new attachment, and that guided tissue regeneration works by giving ligament cells access to the root before epithelium seals it [18-20]. Modern reviews describe the same race between tissues [21,22], and the field is now being reframed from reparative manipulation toward developmental engineering [23] — a shift that presumes we can tell which obstacle is present at the site in front of us.

Three accounts remain compatible with the same repaired ending. In the first, the progenitors that should build cementum and ligament have lost that capacity. Inflammatory memory persists in epithelial stem cells after the stimulus clears and can be recalled [24-26], and senescence programmes have now been described directly in periodontal stem and ligament cells, including transforming growth factor-β–driven senescence, reversal by spermidine, PIK3R3-linked differentiation failure, and restoration of senescent ligament fibroblast function by resolvin E1 and maresin 1 [27-30]. In the second, competent cells face a matrix that will not permit migration, differentiation or ordered insertion; collagen crosslinking can force a cellular programme through integrin signalling [31], and decellularised ligament has been offered back to cells as a scaffold [32]. In the third, cells and matrix are both competent but cementum, inserted fibre and bone are not coordinated in time. Enamel matrix derivative has been used for three decades as a developmental cue and now has meta-analytic support [33-35]; Hertwig's epithelial root sheath can be pushed toward periodontal complex formation [36]; Wnt/β-catenin signalling promotes cementum apposition [37]; Sharpey's fibres provide a structural endpoint [38]; and pyrophosphate control keeps the ligament space from mineralising shut [39,40]. Resolution biology sits across all three, since failure to end an infiltrate feeds memory, crosslinking and delay alike [41,42].

Single-cell description of the human periodontium is advancing quickly [43,44], and digital twins are being discussed for dentistry [45]. None of this work assigns a cause at one site, and that is precisely the step a clinician needs before choosing between adding cells, replacing matrix or re-timing a cue.

We therefore did not ask a simulator why patients heal by repair; that question needs tissue. We asked whether the question is answerable in principle by the kind of model the field is building. We constructed a virtual attachment apparatus in which each account owns a causal gate, planted one cause at a time, and tested whether a trained learner and a frozen observer could recover it from a short series of virtual comparisons. Following the logic of pre-registration [46], we hashed the pass rules, the hypothesis set and the observer's decision rules before any result existed, so that a failure could not be converted into a success by later tuning. Version 1 of the test failed; version 2 changed only what version 1 had implicated and locked its rules again before any version-2 result was seen. We report both (Supplementary Table S4, Supplementary Figure S2).

---

## Results

### A virtual attachment apparatus in which each explanation owns a gate

The virtual tissue is a strip of root surface carrying eight cell populations and the fields that make up an attachment: vascular supply, inflammatory memory, senescence, matrix crosslinking, cementum, bone, inserted and disorganised fibres, and an advancing epithelial front (Figure 1, Table 1). Each account is a gate on that shared tissue. Intrinsic loss reduces the capacity of progenitors in proportion to retained memory; matrix restriction scales differentiation and migration by crosslinking; coordination failure delays the cementogenic cue in proportion to cumulative inflammation. A site is read only from its ending — the regenerating share of the strip, disorganised fibre, cementum, long junctional epithelium and inserted fibre. Version 2 also planted two-gate mixtures, giving six hypotheses in all, and offered eleven actions: nine interventions and two observational assays (Supplementary Table S2).

Training used 6,000 sites and 324,000 simulator runs, with 1,200 further sites held out. All test sites were generated from seeds that no training run had used.

### The learner is accurate and honest about its uncertainty

The five-member ensemble reached a coverage of 91.9% for its nominal 90% intervals on 13,200 held-out rows, and the full calibration curve tracks the diagonal closely: 44.4% coverage at the 50% level, 81.8% at 80%, 96.2% at 95% and 99.1% at 99% (Figure 6A). Explained variance across the five readouts ranged from 0.23 to 0.59 (Table 3), and the root mean squared error for the regenerating share was 0.279 (Figure 6B). By the standard the virtual cell literature uses, this model works: it predicts held-out outcomes and it does not overstate its confidence.

### The pre-registered naming test failed

On 90 fresh chronic single-cause sites, the observer named the planted cause within four comparisons in 31.1% of sites. The locked rule required at least 80% overall, at least 60% in every family, and confident errors at most 5%. Accuracy by family was 20.0% for intrinsic loss, 6.7% for matrix restriction and 66.7% for coordination failure; confident errors reached 26.7% and 42.2% of sites ended unresolved (Figure 2, Figure 6C, Table 2). The test failed on every clause of its rule. No parameter was altered afterwards.

The confusion pattern is informative (Figure 5A, Table 4). Coordination failure was recovered in 20 of 30 sites. Matrix restriction was recovered in 2 of 30, with 20 unresolved. Intrinsic loss was recovered in 6 of 30 and was most often absorbed into a mixture, being called A+B in 8 sites. Adding cells helps a site whatever is wrong with it, so the comparison that should identify intrinsic loss is the least specific one available.

### Two locked tests passed, and efficiency was not the problem

On 60 sites where two gates were open at once, the observer returned the correct mixture or declined to name a cause in 86.7% of sites, naming a single cause confidently in only 3.3%; the locked rule required at least 80% and at most 10%. The correct mixture alone was reached in 61.7%. Choosing comparisons by expected information gain also passed its locked rule against both controls on 300 sites, where a negative difference favours information gain: -2.16 comparisons against a fixed order (95% confidence interval -2.55 to -1.77) and -1.18 against a random order (-1.48 to -0.88), with fewer confident errors than both. Within four comparisons, however, it was still correct on only 30.3% of those sites. Asking better questions did not rescue the answer.

### Why naming fails: the signal is real in the group and absent at the site

Each account predicts its own rescue, and on average each rescue behaves exactly as the account says it should (Figure 3). Fresh progenitors raised the regenerating share by 0.143 in intrinsic-loss sites against 0.052 and 0.048 in the other two. A fresh matrix raised it by 0.149 in matrix-restricted sites against 0.012 and 0.010. An earlier developmental cue raised it by 0.087 in coordination-failure sites against -0.001 and 0.002. In every case the signature rescue is several times larger in the account it belongs to than in the other two, and for the cue the difference is one of sign. Any study powered at the group level would detect these separations.

At one site the same quantity is nearly uninformative (Figure 4). Using the signature rescue's effect to decide whether a site belongs to the account it is a signature of gives an area under the curve of 0.61 for fresh progenitors, 0.62 for fresh matrix and 0.60 for the developmental cue, a mean of 0.61. Fresh progenitors improved 69% of the intrinsic-loss sites they should improve, and also 39% of matrix-restricted sites and 44% of coordination-failure ones (Table 5). The distributions overlap so heavily that a single site's response cannot place it. This is the mechanism of the failure, and it is a property of the biology we encoded, not of the optimiser.

### Confidence does not warn

When the observer named a cause and was right, its posterior at that moment averaged 0.96. When it named a cause and was wrong, the posterior averaged 0.95 (Figure 5D). It reached its wrong answers as quickly as its right ones, using 2.88 comparisons when wrong and 2.86 when right, while unresolved sites consumed the full budget of 4.0 (Figure 5C). A clinician reading only the model's confidence would have no way to tell the 28 right answers from the 24 wrong ones. This is the practical danger of a well-calibrated model that is not identifiable: calibration is a statement about predicted quantities, not about causes.

### What the observer did ask, and where it abstained

The observer opened with the marker panel at all 90 sites and used the time-course assay at all of them, then spent its remaining budget mostly on cell-supply comparisons: fresh progenitors 35 times and inflamed progenitors 33 times, against 23 for the developmental cue (Figure 5B). Outside the environments it was trained on, it mostly abstained rather than guessing: in acute, ageing, fibrotic and hypoxic settings it returned unresolved at every site, and in metabolic dysfunction at 96.7% (Supplementary Table S3, Supplementary Figure S4). That restraint broke down in two settings: with parameters wider than trained it was confidently wrong at 50.0%, and with two causes acting in a combined environment at 63.3%.

### When the ending is decided, and when it can still be changed

The ending separates early. In all three families the outcome was predictable from the tissue state by day 3, with a cross-validated area under the curve of 0.96 for intrinsic loss and 0.90 for coordination failure, carried mainly by progenitor supply (Figure 7A). Given early, each account's own rescue converted most sites: fresh progenitors converted 89% of intrinsic-loss sites, a fresh matrix 64% of matrix-restricted sites, and an early cue 72% of coordination-failure sites (Figure 7B). Given late, the family-specific rescues stopped being family-specific. In every family, replacing the matrix or giving the cue at day 120 converted exactly the share that removing inflammation alone converted, and no more: in coordination-failure sites, 39% for the late cue and the same 39% for inflammation removal by itself. Only adding cells or holding back the epithelium did more, converting 62% and 58% of those already-repaired sites (Figure 7C). In this model the window during which the cause still determines the right treatment closes well before the ending is visible.

### Component check against a public proteome, and a metacognitive feedback test

The simulator's modules were checked against one public periodontal-ligament proteome, PXD055817, with 606 proteins quantified across three healthy and five ligature-periodontitis animals, of which 75 reached a nominal p below 0.05 and 0 survived false-discovery correction; this is therefore a direction check and nothing more. The inflammation module moved up by a mean log2 fold change of 0.86 across 6 markers, the collagen module by 0.30, and ligament identity barely moved at 0.06 (Figure 8, Supplementary Table S5). No simulated label was taken from these data.

Finally, we asked whether the observer's audit of its own learner was worth anything. It flagged the six worst-calibrated cells of the validation grid, and we added 1,200 new sites drawn from those cells, against a control arm of the same size drawn from the ordinary training distribution. In the flagged cells the held-out loss improved to -1.81 with targeted data, against -1.34 with random data and -1.60 for the base members (Supplementary Table S6, Supplementary Figure S3). The model's own account of where it was weak directed data better than chance did. This test was not pre-registered and is a single training run per arm, so we report it as an observation.

---

## Discussion

The question we asked felt pedantic when we started. The field is busy building virtual cells that predict, and we wanted to know whether a virtual tissue could also explain: whether it could stand at one healing root surface and say which of three familiar stories was the true one there. So we built the tissue, planted the answer ourselves, hashed the marking scheme before we looked, and asked the machine to recover something we already knew. It could not.

The model was not broken, and that is what makes the failure worth reporting. It predicted the endings of sites it had never seen, and its stated uncertainty was honest to within a percentage point or two at every level we checked. On any dashboard the field currently uses it would have passed. Then we asked it the question a clinician actually asks, why is this happening here, and it answered correctly on about a third of sites while reporting a confidence near 0.95 whether it was right or wrong. Calibration is a property of predicted quantities. It carries no information about whether the mechanism a model names is the one operating. We had assumed, as we suspect many readers would, that a model good enough at the first would be at least partly reliable at the second, and nothing in the training objective ever asked it to be.

We can see where the failure comes from, which is why we read it as a property of the problem rather than an accident of our own modelling. The three accounts are genuinely different in aggregate: give fresh progenitors to a hundred sites whose progenitors have failed, and they do markedly better than a hundred sites whose matrix is the obstacle. That difference would carry any group-level trial. The distributions behind those means, though, lie almost on top of one another, so a site from the right family and a site from the wrong one are told apart barely better than a coin toss. Biologically this is believable, and that is what gives us pause about the wider programme. Fresh cells help almost any failing site, because almost any failing site is short of cells, which makes the comparison that should be most diagnostic the least specific one available. Intrinsic loss was accordingly the family the observer recovered least often and most often buried inside a mixture.

For periodontics this reframes the obstacle rather than closing the question. Decades of work have asked whether a given biologic or membrane improves attachment on average, and the literature on enamel matrix derivative, on guided tissue regeneration and on the newer developmental framings has answered that reasonably well [23,35]. What nobody has built is a way to decide, at the chair, which site is short of cells, which is walled off by its own matrix, and which simply ran out of time. Our model says that decision cannot be recovered from the endpoints we conventionally read, however sophisticated the analysis placed on top of them, because those endpoints do not contain the information. The next useful experiment is therefore a measurement rather than an algorithm, and our timing results say where it has to sit. The ending was predictable within days, and the family-specific rescues had lost their specificity by the time a site had visibly repaired. A marker read while treatment is still contingent is worth more than any refinement of what we measure at the end.

The virtual cell programme has built good machinery for asking whether predictions are right [2,14] and is beginning to hand parts of the research loop to autonomous agents [10,11]. An agent that proposes the next experiment is making a causal claim about which hypothesis its evidence favours. If the underlying model is calibrated but not identifiable, it will propose confidently and wrongly, and its confidence will not flag the difference, as ours did not on a quarter of sites. We propose that site-level causal attribution be reported as a named property of virtual tissue models, measured the way we measured it here: plant a known cause, lock the marking scheme, and report how often the model recovers it and how often it is confidently wrong. This costs little beside training the model, and it is the only way to know whether a virtual cell is ready to advise about one patient.

Two parts of the design earned their place. Pre-registration was the first. We failed version 1, the temptation to adjust the simulator until it passed was immediate, and because the rules were hashed the only legitimate move was to redesign the test, lock it again, and report both outcomes. Anyone evaluating a model they also built should work this way. The second was the observer's audit of its own learner: the cells it named as its weak points improved more from targeted simulation than from the same volume of random data. A model that can say where it does not know is useful even when it cannot say why something happened, and that capacity deserves development separately from predictive accuracy.

The limits are substantial. Everything reported here is in silico. The simulator encodes our own reading of the periodontal literature, and a different encoding could make the three accounts more separable or less, so the result is conditional: under this tissue model, these readouts and these comparisons, the accounts are not separable at one site. That is no proof that they are unidentifiable in a patient. It is a feasibility result that fails, which shifts the burden onto anyone claiming site-level attribution to demonstrate it rather than assume it. The single public proteome we examined is a direction check on components, with no protein surviving false-discovery correction, and it supports nothing beyond the plausibility of the modules. The learner was trained on one simulator family and would need retraining for another. The feedback test, which we find the most promising thread here, was not pre-registered and rests on one training run per arm.

The experiment we would run next is concrete. Take ligament cells and matrix from inflamed and non-inflamed donors and cross them on the same inflamed bed: donor cells on fresh matrix, fresh cells on donor matrix, both fresh, both inflamed, with the cementogenic cue given early in half of each arm. Read cementum, inserted fibre, ligament space and bone, and read them early rather than only at the end. That design forces each of the three accounts to make a different prediction, which is what the endpoints we currently collect do not.

---

## Conclusion

A virtual periodontal tissue can be trained to predict how a site will heal, and to be honest about how unsure it is, and still be unable to say why that site healed as it did. Predictive accuracy and causal accountability are separate properties of a model, they are not acquired together, and only the first is currently measured. The reason is biological, and we find it encouraging: the interventions that distinguish our three accounts distinguish them clearly across populations of sites, and lose that power at the level of the individual site, which is precisely the level at which treatment is chosen. Periodontal regeneration will not be personalised by better modelling of the endpoints we already collect. It will be personalised by measuring the right thing early, while the site is still deciding what to become. We offer the pre-registered identifiability test used here as a template that any group can apply to its own virtual tissue before claiming that it explains anything, and we offer the failed result in the spirit in which it was obtained: we locked the answer key, we lost the bet, and the loss told us more about where to look next than a pass would have.

---

## Methods

### Study type and reporting

This is a simulation study with a pre-registered analysis plan. No human or animal subjects were involved. The pre-registration (PREREG_v2.md), the observer's decision rules and the simulator were hashed with SHA-256 before the tests were run, and the hashes are verified by a separate checking script that also reruns the kill tests and compares the output field by field with the stored results. That rerun reproduced the stored results exactly, with 0 differences. All computation was local CPU.

### Virtual tissue

The tissue is a one-dimensional strip of root surface divided into 24 segments, of which the apical 12 form the defect, simulated over 120 days. It carries eight populations (progenitor, fibroblast, cementoblast, osteoblast, osteoclast, inflammatory and resolving immune cells, and an epithelial front) and nine fields (vascular supply, inflammatory memory, senescence, crosslinking, cementum, bone, inserted fibre, disorganised fibre, ankylosis). Parameters are drawn per site from the ranges in Supplementary Table S1. The ending of each site is classified blind to the planted cause as persistent disease, long junctional epithelium, fibrous repair, partial regeneration, complete regeneration or ankylosis (Table 1). Mechanism-by-mechanism ablations and a parameter sensitivity analysis are in Supplementary Table S8.

### The three accounts as gates

Intrinsic loss multiplies progenitor capacity by (1 − θ_A·memory) and adds a senescence gain proportional to θ_A. Matrix restriction multiplies differentiation and migration by (1 − θ_B·crosslinking) and adds a fibroblast push proportional to θ_B·crosslinking. Coordination failure delays the cementogenic cue by 5 + 60·θ_C·min(cumulative inflammation/30, 1) days. Mixtures open two gates at once. Gate strengths are drawn independently per active gate, so a mixture is not a scaled single cause.

### Actions and readouts

Eleven actions are available: no treatment, early resolution, fresh progenitors, inflamed-donor progenitors, fresh matrix, epithelial barrier, developmental cue, senolytic, hypoxia relief, and two observational assays (a day-14 time course and a marker panel). Each action is run in 88 to 89 validation sites per family and reported as five readouts: regenerating share, disorganised fibre, cementum, long junctional epithelium share and inserted fibre (Supplementary Table S2).

### Learner

A chain-graph neural network with heteroscedastic Gaussian heads predicts the five readouts from the day-0 state, conditioned on environment, action and hypothesis. Five members were trained for 100 epochs each, taking 5,310 seconds in total; the relative change in validation loss between the last two blocks of ten epochs was -0.0005 (Supplementary Figure S1). The day-0 state is independent of the planted cause, because gate strengths are zero at day 0. Residual correlations between readouts were estimated on validation data per action group and used as the likelihood's covariance (Supplementary Table S1).

### Frozen observer

The observer was hashed and locked before the learner was trained. It holds a uniform prior over six hypotheses, scores each candidate action by expected information gain, performs the highest-scoring action, updates by a multivariate normal likelihood, eliminates any hypothesis below posterior 0.05, and stops when a hypothesis exceeds 0.90 or the budget is spent. It keeps a ledger of eliminated explanations and reports unresolved when no hypothesis passes threshold. It was not modified after any result.

### Pre-registered tests

KT1′ used 90 chronic single-cause sites with a budget of four comparisons, requiring at least 80% correct overall, at least 60% within each family, and at most 5% confident errors. KT1b used 60 mixture sites, requiring at least 80% correct-mixture-or-unresolved and at most 10% confident single-cause calls. KT2 used 300 sites and required expected information gain to use fewer comparisons and make fewer confident errors than both a fixed and a random order, with each 95% confidence interval entirely below zero; intervals are paired bootstraps over sites. KT3 reported generalisation across eight settings with no pass bar. All test seeds were disjoint from training.

### Real data

Public proteomes were retrieved from PRIDE; GEO was excluded by protocol. The archive holds 49 files with verified sizes and SHA-256 checksums. Only PXD055817 was parsed: intensities were log2 transformed with zeros treated as missing, median normalised, compared by Welch's t test and corrected by the Benjamini-Hochberg procedure. PXD031905 and PXD030430 could not be retrieved. PXD000420 (43 files, 4.23 gigabytes) and PXD013379 were downloaded but not parsed; PXD020908 and PXD074161 hold only community annotation tables.

### Mechanism ledger

Every mechanism encoded in the simulator was entered in a ledger with a literature anchor; all 20 have live PubMed records (Supplementary Table S7). The ledger states that it has not yet been reviewed by a second periodontist.

### Code and reproducibility

The simulator, learner, observer, kill tests, figures and this manuscript are generated by scripts in the repository. Every number in this manuscript is emitted by a recorder that stores its source path, and an audit re-resolves all of them and flags any numeral in the text that did not come from a result file.

---

## Declarations

**Ethics approval.** Not applicable. This study involved no human participants, no human tissue and no animals. It is entirely computational. The one external proteomic dataset was generated by others, is publicly archived, and is cited by accession.

**Funding.** This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

**Declaration of competing interests.** The author declares that he has no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

**Code availability.** All code required to reproduce this study is openly available at https://github.com/Pkr2180/perio-virtual-cell under the MIT licence. This includes the simulator, the learner, the frozen observer, the pre-registered kill tests, the analysis, and the scripts that generate every figure, table and reported number in this manuscript and its supplement. The pre-registration and the SHA-256 lock files that fix it are in the same repository, so the claim that the rules preceded the results can be checked independently.

**Data availability.** All data underlying this study are openly available at https://github.com/Pkr2180/perio-virtual-cell. The simulated datasets are generated deterministically from seeds recorded in the repository, so they can be regenerated exactly rather than downloaded. The derived result files from which every number in this manuscript is taken are included directly. The external proteomic dataset is public in the PRIDE archive under accession PXD055817 and was not generated by the author.

**Author contributions.** Pradeep Kumar Yadalam: Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Validation, Visualization, Writing - original draft, Writing - review and editing, Project administration. The author is the sole contributor to this work.

**Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.** During the preparation of this work the author used a large language model (Claude, Anthropic) to implement the simulation, analysis and reporting pipeline and to assist with drafting. Every pre-registered rule was fixed and hashed before any result was seen, and every number reported in this manuscript is emitted directly from a result file by script and checked against its source by an automated audit, so no reported quantity was written by the model or by hand. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

---

## Tables

**Table 1. The three accounts, what each predicts, and what would refute it.** In silico design, fixed before any result.

| Account | Gate in the virtual tissue | Signature rescue | Predicted if true | Refuted if |
|---|---|---|---|---|
| A, intrinsic loss | progenitor capacity falls with retained inflammatory memory; senescence rises | fresh progenitors | adding competent cells restores cementum and inserted fibre | fresh cells do not help, or help matrix- and timing-driven sites equally |
| B, matrix restriction | differentiation and migration scale with crosslinking | fresh matrix | replacing the matrix restores insertion without adding cells | matrix replacement leaves the ending unchanged |
| C, coordination failure | the cementogenic cue is delayed in proportion to cumulative inflammation | earlier developmental cue | re-timing alone restores the sequence | an early cue does not change the ending |

**Table 2. Pre-registered rules and what happened.** Rules and thresholds were hashed before any version-2 result was seen.

| Test | What was scored | n | Result | Locked rule | Outcome |
|---|---|---:|---|---|---|
| KT1′ | correct single cause within four comparisons | 90 | 31.1% overall (A 20.0%, B 6.7%, C 66.7%); confident error 26.7% | ≥80% overall, ≥60% per family, confident error ≤5% | **Fail** |
| KT1b | correct mixture or unresolved | 60 | 86.7%; confident single cause 3.3% | ≥80%, confident single cause ≤10% | **Pass** |
| KT2 | information gain versus fixed and random order | 300 | -2.16 comparisons versus fixed, -1.18 versus random; confident error -0.09 and -0.04 | fewer comparisons and fewer confident errors than both, each 95% CI below 0 | **Pass** |

**Table 3. Learner performance on held-out sites.** In silico.

| Readout | Explained variance | Root mean squared error |
|---|---:|---:|
| regenerating share | 0.231 | 0.279 |
| disorganised fibre | 0.586 | 0.141 |
| cementum | 0.485 | 0.212 |
| long junctional epithelium | 0.414 | 0.227 |
| inserted fibre | 0.272 | 0.217 |

Coverage of the nominal 90% interval was 0.919 overall, 0.919 for intervention rows, 0.912 for the time-course assay and 0.930 for the marker panel.

**Table 4. What the observer concluded, by planted cause.** KT1′, 30 sites per cause. In silico.

| Planted cause | A | B | C | A+B | A+C | B+C | Unresolved |
|---|---:|---:|---:|---:|---:|---:|---:|
| A, intrinsic loss | 6 | 0 | 0 | 8 | 3 | 0 | 13 |
| B, matrix restriction | 0 | 2 | 3 | 0 | 0 | 5 | 20 |
| C, coordination failure | 0 | 0 | 20 | 0 | 0 | 5 | 5 |

**Table 5. The same comparison separates the accounts across sites and fails within one site.** Change in regenerating share against no treatment, chronic validation sites. In silico.

| Signature rescue | Mean gain in its own account | Mean gain in the other two | Sites improved in its own account | Area under the curve at one site |
|---|---:|---:|---:|---:|
| fresh progenitors | 0.143 | 0.052 and 0.048 | 69% | 0.61 |
| fresh matrix | 0.149 | 0.012 and 0.010 | 55% | 0.62 |
| developmental cue | 0.087 | -0.001 and 0.002 | 50% | 0.60 |

---

## Figure legends

<!--pagebreak-->
![Figure 1](figures/fig1_design.png)

**Figure 1. The virtual attachment apparatus and the locked test. In silico.** A strip of root surface carries eight populations and the fields that build an attachment. Each account owns one causal gate; version 2 also plants two-gate mixtures. A five-member learner trained only on simulated labels supplies the likelihood, and a frozen observer chooses comparisons by expected information gain and stops at a posterior of 0.90. Pass rules were hashed before any version-2 result was seen.

<!--pagebreak-->
![Figure 2](figures/fig2_killtests.png)

**Figure 2. Results of the three pre-registered tests. In silico.** (A) Percentage of sites. KT1′ bars show the correct single cause named within four comparisons; the KT1b bar shows correct mixture or unresolved; KT2 bars show within-four accuracy, which was not the KT2 pass rule. Dashed line, 80%; dotted line, 60%. (B) Confident error, meaning a hypothesis named at posterior 0.90 or above that is wrong for the scored rule. Pale bars are the pre-registered ceilings, not observed rates.

<!--pagebreak-->
![Figure 3](figures/fig3_separation.png)

**Figure 3. Across sites, each account behaves as its story predicts. In silico.** (A) Regenerating share of the strip after each action, by planted cause, on chronic validation sites. (B) Mean gain over no treatment for the three signature rescues. The diagonal is strongly positive: each rescue works best in the account it belongs to.

<!--pagebreak-->
![Figure 4](figures/fig4_site_overlap.png)

**Figure 4. Within one site, the same comparisons carry almost no information. In silico.** (A–C) Change in regenerating share for each signature rescue, one point per site, with the interquartile range and median marked. The distributions overlap heavily across accounts. (D) Area under the curve for using that rescue's effect to decide whether a site belongs to the account it is a signature of. Dotted line, chance; dashed line, the 0.80 that would be needed for confident site-level use.

<!--pagebreak-->
![Figure 5](figures/fig5_observer.png)

**Figure 5. What the observer did, and why its confidence cannot be trusted. In silico.** (A) Conclusions by planted cause across 90 KT1′ sites. (B) How often each comparison was chosen. (C) Number of comparisons used before stopping; dashed line marks the budget. (D) Posterior at the moment a cause was named, for correct and for incorrect calls; dotted line marks the 0.90 stopping threshold.

<!--pagebreak-->
![Figure 6](figures/fig6_calibration.png)

**Figure 6. A well-calibrated model that cannot attribute. In silico.** (A) Observed coverage against stated interval on held-out rows; the dotted line is perfect calibration. (B) Root mean squared error by readout. (C) Correct naming by planted cause against the pre-registered bars of 80% (solid) and 60% (dashed).

<!--pagebreak-->
![Figure 7](figures/fig7_window.png)

**Figure 7. The ending is set early and the window for cause-specific treatment closes first. In silico.** (A) Cross-validated separation of endings from the tissue state, by day. (B) Share of sites regenerating when each intervention is given early. (C) Share of already-repaired sites converted when the same interventions are given at day 120.

<!--pagebreak-->
![Figure 8](figures/fig8_realdata.png)

**Figure 8. Component check against one public periodontal-ligament proteome (PXD055817).** (A) Volcano plot of periodontitis against healthy; no protein survives false-discovery correction, so this is a direction check only. (B) Mean log2 fold change for the marker modules the simulator uses, with the number of markers quantified. Dotted lines mark the pre-stated 0.25 interpretation threshold.

---

## References

1. Bunne C, Roohani Y, Rosen Y, Gupta A, Zhang X, Roed M, et al. How to build the virtual cell with artificial intelligence: Priorities and opportunities. Cell. 2024;187(25):7045-7063. doi:10.1016/j.cell.2024.11.015. PMID: 39672099.

2. Roohani YH, Hua TJ, Tung PY, Bounds LR, Yu FB, Dobin A, et al. Virtual Cell Challenge: Toward a Turing test for the virtual cell. Cell. 2025;188(13):3370-3374. doi:10.1016/j.cell.2025.06.008. PMID: 40578317.

3. Tang L. The virtual cell. Nat Methods. 2025;22(12):2493. doi:10.1038/s41592-025-02951-5. PMID: 41360943.

4. Cui H, Wang C, Maan H, Pang K, Luo F, Duan N, et al. scGPT: toward building a foundation model for single-cell multi-omics using generative AI. Nat Methods. 2024;21(8):1470-1480. doi:10.1038/s41592-024-02201-0. PMID: 38409223.

5. Hao M, Gong J, Zeng X, Liu C, Guo Y, Cheng X, et al. Large-scale foundation model on single-cell transcriptomics. Nat Methods. 2024;21(8):1481-1491. doi:10.1038/s41592-024-02305-7. PMID: 38844628.

6. Peidli S, Green TD, Shen C, Gross T, Min J, Garda S, et al. scPerturb: harmonized single-cell perturbation data. Nat Methods. 2024;21(3):531-540. doi:10.1038/s41592-023-02144-y. PMID: 38279009.

7. Yu H, Qian W, Song Y, Welch JD. PerturbNet predicts single-cell responses to unseen chemical and genetic perturbations. Mol Syst Biol. 2025;21(8):960-982. doi:10.1038/s44320-025-00131-3. PMID: 40640612.

8. Sun R, Qian L, Li Y, Liu T, Cheng H, Zhang X, et al. An operational perturbation proteomics-based virtual cell model. Nature. 2026;658(8137):1066-1076. doi:10.1038/s41586-026-11001-9. PMID: 42717098.

9. Xing EP, Song L. A world model of the virtual cell. Cell. 2026;189(19):5831-5844. doi:10.1016/j.cell.2026.08.042. PMID: 42753692.

10. Ghareeb AE, Chang B, Mitchener L, Yiu A, Szostkiewicz CJ, Shved D, et al. A multi-agent system for automating scientific discovery. Nature. 2026;655(8122):497-505. doi:10.1038/s41586-026-10652-y. PMID: 42156546.

11. Guo LY, Ting DSJ, Su X, Aliper A, Zhavoronkov A, Ting DSW. Toward autonomous science with agentic artificial intelligence. Cell. 2026;189(21):6574-6588. doi:10.1016/j.cell.2026.08.052. PMID: 42753735.

12. Trost F, Zhang B, Aring I, Bauer M, Glamann L, Wessolly M, et al. An agentic framework for autonomous scientific discovery in cancer pathology. Nat Med. 2026;32(6):2254-2266. doi:10.1038/s41591-026-04357-y. PMID: 42056496.

13. Lu C, Lu C, Lange RT, Yamada Y, Hu S, Foerster J, et al. Towards end-to-end automation of AI research. Nature. 2026;651(8107):914-919. doi:10.1038/s41586-026-10265-5. PMID: 41882133.

14. Ma C, Zhang H, Rao Y, Jiang X, Liu B, Sun Z, et al. AI-driven virtual cell models in preclinical research: technical pathways, validation mechanisms, and clinical translation potential. NPJ Digit Med. 2025;9(1):25. doi:10.1038/s41746-025-02198-6. PMID: 41381900.

15. Stott B, Afshari P, Bischoff J, Clin J, Francois-Saint-Cyr A, Goodin M, et al. A Critical Comparison of Comparators Used to Demonstrate Credibility of Physics-Based Numerical Spine Models. Ann Biomed Eng. 2023;51(1):150-162. doi:10.1007/s10439-022-03069-x. PMID: 36088433.

16. Rey Barreiro X, Villaverde AF. Benchmarking tools for a priori identifiability analysis. Bioinformatics. 2023;39(2). doi:10.1093/bioinformatics/btad065. PMID: 36721336.

17. Bosshardt DD. The periodontal pocket: pathogenesis, histopathology and consequences. Periodontol 2000. 2018;76(1):43-50. doi:10.1111/prd.12153. PMID: 29194796.

18. Nyman S, Lindhe J, Karring T, Rylander H. New attachment following surgical treatment of human periodontal disease. J Clin Periodontol. 1982;9(4):290-296. doi:10.1111/j.1600-051x.1982.tb02095.x. PMID: 6964676.

19. Karring T, Isidor F, Nyman S, Lindhe J. New attachment formation on teeth with a reduced but healthy periodontal ligament. J Clin Periodontol. 1985;12(1):51-60. doi:10.1111/j.1600-051x.1985.tb01353.x. PMID: 3855871.

20. Sander L, Karring T. New attachment and bone formation in periodontal defects following treatment of submerged roots with guided tissue regeneration. J Clin Periodontol. 1995;22(4):295-299. doi:10.1111/j.1600-051x.1995.tb00151.x. PMID: 7622636.

21. Hägi TT, Laugisch O, Ivanovic A, Sculean A. Regenerative periodontal therapy. Quintessence Int. 2014;45(3):185-192. doi:10.3290/j.qi.a31203. PMID: 24570985.

22. Bosshardt DD, Stadlinger B, Terheyden H. Cell-to-cell communication--periodontal regeneration. Clin Oral Implants Res. 2015;26(3):229-239. doi:10.1111/clr.12543. PMID: 25639287.

23. Liu G, Xue J, Zhou X, Gui M, Xia R, Zhang Y, et al. The paradigm shifts of periodontal regeneration strategy: From reparative manipulation to developmental engineering. Bioact Mater. 2025;49:418-436. doi:10.1016/j.bioactmat.2025.03.009. PMID: 40165829.

24. Naik S, Larsen SB, Gomez NC, Alaverdyan K, Sendoel A, Yuan S, et al. Inflammatory memory sensitizes skin epithelial stem cells to tissue damage. Nature. 2017;550(7677):475-480. doi:10.1038/nature24271. PMID: 29045388.

25. Larsen SB, Cowley CJ, Sajjath SM, Barrows D, Yang Y, Carroll TS, et al. Establishment, maintenance, and recall of inflammatory memory. Cell Stem Cell. 2021;28(10):1758-1774.e8. doi:10.1016/j.stem.2021.07.001. PMID: 34320411.

26. Ordovas-Montanes J, Dwyer DF, Nyquist SK, Buchheit KM, Vukovic M, Deb C, et al. Allergic inflammatory memory in human respiratory epithelial progenitor cells. Nature. 2018;560(7720):649-654. doi:10.1038/s41586-018-0449-8. PMID: 30135581.

27. Li B, Li W, Liao Y, Weng Z, Chen Y, Ouchi T, et al. Multi-omics approach reveals TGF-β signaling-driven senescence in periodontium stem cells. J Adv Res. 2025;76:387-403. doi:10.1016/j.jare.2024.12.037. PMID: 39743213.

28. Zhou Y, Wang D, Xiao Q, Ma L, Gou H, Ru Y, et al. Spermidine alleviates diabetic periodontitis by reversing human periodontal ligament stem cell senescence via mitophagy. Free Radic Biol Med. 2025;227:379-394. doi:10.1016/j.freeradbiomed.2024.12.016. PMID: 39657843.

29. Liu X, Wei D, Wang F, Yan F, Zhang X, Zhou Y, et al. PIK3R3 regulates differentiation and senescence of periodontal ligament stem cells and mitigates age-related alveolar bone loss by modulating FOXO1 expression. J Adv Res. 2025;77:357-370. doi:10.1016/j.jare.2025.01.031. PMID: 39862908.

30. Unlu O, Guney Z, Kantarci A. Resolvin E1 and maresin 1 restore senescence-induced disruption of human periodontal ligament fibroblast function. J Periodontol. 2025;96(10):1168-1178. doi:10.1002/JPER.24-0565. PMID: 40627765.

31. Levental KR, Yu H, Kass L, Lakins JN, Egeblad M, Erler JT, et al. Matrix crosslinking forces tumor progression by enhancing integrin signaling. Cell. 2009;139(5):891-906. doi:10.1016/j.cell.2009.10.027. PMID: 19931152.

32. Son H, Jeon M, Choi HJ, Lee HS, Kim IH, Kang CM, et al. Decellularized human periodontal ligament for periodontium regeneration. PLoS One. 2019;14(8):e0221236. doi:10.1371/journal.pone.0221236. PMID: 31415652.

33. Miron RJ, Sculean A, Cochran DL, Froum S, Zucchelli G, Nemcovsky C, et al. Twenty years of enamel matrix derivative: the past, the present and the future. J Clin Periodontol. 2016;43(8):668-683. doi:10.1111/jcpe.12546. PMID: 26987551.

34. Miron RJ, Shirakata Y, Ahmad P, Romandini M, Estrin NE, Farshidfar N, et al. 30 years of enamel matrix derivative: Mimicking tooth development as a clinical concept. Periodontol 2000. 2025. doi:10.1111/prd.12635. PMID: 40457946.

35. Miron RJ, Farshidfar N, Tu YK, Su CH, Ahmad P, Estrin NE, et al. 30 Years of Enamel Matrix Derivative (EMD): Biological Foundations and Systematic Review With Meta-Analyses Across Multiple Clinical Indications. J Periodontal Res. 2026. doi:10.1111/jre.70069. PMID: 41511157.

36. Bi F, Tang H, Zhang Z, Lyu Y, Huo F, Chen G, et al. Hertwig's epithelial root sheath cells show potential for periodontal complex regeneration. J Periodontol. 2023;94(2):263-276. doi:10.1002/JPER.22-0072. PMID: 35912965.

37. Ono Y, Kaku M, Thant L, Iwama H, Arai M, Mizukoshi M, et al. Wnt/β-catenin Promotes Cementum Apposition in Periodontal Regeneration. J Dent Res. 2025;104(2):183-192. doi:10.1177/00220345241286490. PMID: 39586793.

38. Liang Y, Hu Z, Chang B, Liu X. Quantitative characterizations of the Sharpey's fibers of rat molars. J Periodontal Res. 2020;55(2):307-314. doi:10.1111/jre.12716. PMID: 31788804.

39. Choi H, Liu Y, Jeong JK, Kim TH, Cho ES. Antagonistic interactions between osterix and pyrophosphate during cementum formation. Bone. 2019;125:8-15. doi:10.1016/j.bone.2019.05.001. PMID: 31059863.

40. Nagasaki A, Nagasaki K, Chu EY, Kear BD, Tadesse WD, Ferebee SE, et al. Ablation of Pyrophosphate Regulators Promotes Periodontal Regeneration. J Dent Res. 2021;100(6):639-647. doi:10.1177/0022034520981854. PMID: 33356859.

41. Kourtzelis I, Li X, Mitroulis I, Grosser D, Kajikawa T, Wang B, et al. DEL-1 promotes macrophage efferocytosis and clearance of inflammation. Nat Immunol. 2019;20(1):40-49. doi:10.1038/s41590-018-0249-1. PMID: 30455459.

42. Chiang N, Serhan CN. Specialized pro-resolving mediator network: an update on production and actions. Essays Biochem. 2020;64(3):443-462. doi:10.1042/EBC20200018. PMID: 32885825.

43. Yang Y, Alves T, Miao MZ, Wu YC, Li G, Lou J, et al. Single-Cell Transcriptomic Analysis of Dental Pulp and Periodontal Ligament Stem Cells. J Dent Res. 2024;103(1):71-80. doi:10.1177/00220345231205283. PMID: 37982164.

44. Zhu W, Fung K, Dhami P, Sharpe P, Krivanek J, Nibali L, et al. Characterising the Periodontal Granulation Tissue Using scRNAseq. J Clin Periodontol. 2026;53(2):308-320. doi:10.1111/jcpe.70048. PMID: 41055332.

45. Roy S, Richert R, Tavares JMRS, Lahoud P. Editorial: Applications of digital twin technology in dentistry. Front Bioeng Biotechnol. 2025;13:1624734. doi:10.3389/fbioe.2025.1624734. PMID: 40567255.

46. Nosek BA, Ebersole CR, DeHaven AC, Mellor DT. The preregistration revolution. Proc Natl Acad Sci U S A. 2018;115(11):2600-2606. doi:10.1073/pnas.1708274114. PMID: 29531091.


All 46 references were retrieved from PubMed on 2026-12-21 and checked by script: the PubMed identifier, title and digital object identifier of each entry were matched against the retrieved record. Numbering follows order of first citation.
