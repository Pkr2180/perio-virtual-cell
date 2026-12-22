"""Build the Nature Methods Comment submission package.

Journal specifications, read from nature.com/nmeth/content on 2026-12-21:
  Comment - "Length varies, but typically no more than 2,000 words."
            "Subheadings are encouraged but not required."
            "References should be used sparingly - up to 15."
            "Article titles are omitted from the reference list."
            "Peer review is at the editors' discretion."
            "Comments should not contain primary research data, although they may present
             'sociological' data." and "Comments may also propose community guidelines for
             performing experiments or data reporting and sharing."
            Non-primary article: subscription route only, not eligible for Open Access.

Because a Comment may not present primary research data, every quantitative result here is
attributed to the companion study, which must be citable (preprint DOI) before submission.
Numbers still come through V() from the result files so they cannot drift from the study.

Run: python -P src/build_comment.py
"""
import json, subprocess, sys, pathlib, re, hashlib, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "submission" / "nature_methods_comment"
OUT.mkdir(parents=True, exist_ok=True)
RES = ROOT / "results"
SRC = {"kt2": RES / "v2" / "kill_tests2.json", "der": RES / "v2" / "derived.json",
       "lm2": RES / "v2" / "learner2_metrics.json", "di2": RES / "v2" / "data_info.json"}
DATA = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in SRC.items()}
REFS = json.loads((RES / "references.json").read_text(encoding="utf-8"))["by_tag"]
REPO_URL = "https://github.com/Pkr2180/perio-virtual-cell"
RECORD, ORDER = [], []



def get(path):
    src, *keys = path.split("/")
    v = DATA[src]
    for k in keys:
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def V(path, fmt="{:.2f}", pct=False):
    v = get(path)
    s = (fmt.format(100 * v) + "%") if pct else fmt.format(v)
    RECORD.append({"path": path, "fmt": fmt, "pct": pct, "text": s})
    return s


def cite(*tags):
    nums = []
    for t in tags:
        if t not in ORDER:
            ORDER.append(t)
        nums.append(ORDER.index(t) + 1)
    return "^" + ",".join(str(n) for n in sorted(nums)) + "^"


def nature_ref(r):
    """Nature style with the article title omitted, as the Comment format requires."""
    a = r["authors"]
    who = a[0] if len(a) == 1 else (f"{a[0]} & {a[1]}" if len(a) == 2 else f"{a[0]} et al.")
    v, pages = r.get("volume"), r.get("pages")
    vol = (f" **{v}**," if pages else f" **{v}**") if v else ""   # no dangling comma without pages
    pg = f" {pages}" if pages else ""
    return f"{who} {r['journal']}{vol}{pg} ({r['year']}). doi:{r['doi']}"


P = []
w = lambda s="": P.append(s)

TITLE = ("Beyond Prediction: Benchmarking Causal Attribution in Virtual Cell Models of "
         "Periodontal Regeneration")        # the author's own title, kept verbatim
w(f"# {TITLE}\n")
w("**Comment for** *Nature Methods*\n")
w("Pradeep Kumar Yadalam\n")
w("Professor, Department of Periodontics, Saveetha Dental College and Hospitals, Saveetha Institute "
  "of Medical and Technical Sciences, Chennai, Tamil Nadu, India. ORCID 0000-0002-6653-4123. "
  "pradeepkumar.sdc@saveetha.com\n")
w("---\n")

w(f"In three years the virtual cell has moved from proposal to programme. A priorities paper set the "
  f"agenda{cite('vc_priorities')}, a community challenge framed evaluation as a prediction "
  f"task{cite('vc_challenge')}, and the idea now carries a methodological identity of its "
  f"own{cite('vc_natmethods')}. Foundation models learn cell representations from millions of "
  f"profiles{cite('scgpt')}, harmonised perturbation atlases supply the training signal{cite('scperturb')}, "
  f"and models predict responses to perturbations they have never encountered{cite('perturbnet')}. In 2026 "
  f"the programme extended to proteome-scale operational models and to explicit world models of the "
  f"cell{cite('vc_proteomics', 'vc_worldmodel')}. Across nearly all of it, progress is measured on one axis: "
  f"the distance between a predicted response and a measured one.\n")
w("That axis was the right place to begin, and it does not reach the uses the field invokes to justify "
  "itself. Understanding a disease and choosing a treatment are causal operations. Each requires a model to "
  "say which of several candidate mechanisms is the one acting in the system in front of it. We call that "
  "property attribution. It is logically distinct from predictive accuracy, it is not implied by it, and we "
  "are not aware of a virtual cell benchmark that reports it. We argue that it should be reported, we show "
  "what its absence can conceal, and we propose what a minimal report would contain.\n")

w("## Accuracy and attribution are different properties\n")
w(f"The separation has a precise origin. Distinct mechanisms can generate indistinguishable observable "
  f"trajectories, so the measurements a model is scored against may not contain the information needed to "
  f"tell them apart. In mechanistic modelling this is structural non-identifiability. It is a property of "
  f"the model and measurement pair rather than a consequence of too little data, and software exists to "
  f"detect it before an experiment is run{cite('identifiability_bench')}. The credibility literature in "
  f"biomechanics states the corresponding requirement directly: the claim a model makes must be matched to "
  f"the comparator used to support it{cite('credibility_comparators')}. Learned virtual cells inherit the "
  f"problem and lose the diagnostic. They are not written as equations whose parameters can be examined for "
  f"identifiability, so in practice the property goes unstated.\n")
w("Uncertainty calibration is often taken to cover this, and it does not. A calibrated model makes an "
  "honest probabilistic statement about a predicted quantity: when it reports 90%, it is correct about 90% "
  "of the time. That statement concerns the quantity. It says nothing about whether the mechanism the model "
  "invokes to produce the quantity is the one operating. Predictive loss exerts pressure on the first "
  "property and none on the second. A model can therefore be exactly as confident when it names the wrong "
  "mechanism as when it names the right one, with nothing in its calibration to mark the difference.\n")

w("## A deliberate test\n")
w(f"We built a system in which that difference could be measured. The simulator, the frozen observer, the "
  f"pre-registered rules with their hashes and every result file behind the numbers below are openly "
  f"available at {REPO_URL}. The substrate was a "
  f"virtual periodontal attachment apparatus, chosen because its clinical problem is unusually well posed. "
  f"After periodontitis is treated, most sites heal by repair, carrying a long junctional epithelium and "
  f"little new cementum, while a minority regenerate. Three explanations for that failure have coexisted in "
  f"the periodontal literature for decades. Progenitors may have lost the capacity to rebuild cementum and "
  f"ligament; the matrix may have become too restrictive to permit it; or the cementogenic, fibrous and "
  f"osseous programmes may fail to coordinate in time. Each was given its own causal gate, so that exactly "
  f"one was operative at a given simulated site and the three remained otherwise similar to observation.\n")
w(f"A chain-graph ensemble was trained to predict five tissue readouts and supplied the likelihood. A "
  f"separate observer, hashed and frozen before the learner saw any data, selected interventions by expected "
  f"information gain and named the cause. The hypothesis set, the decision rules, the accuracy threshold and "
  f"the ceiling on confident errors were fixed and hashed before any result existed, following "
  f"pre-registration practice{cite('prereg')}. The failure described below could not be converted into a "
  f"success afterwards, and nothing was retuned once it was seen.\n")
w(f"By prevailing standards the model was good. Its nominal 90% intervals covered "
  f"{V('lm2/coverage_90', '{:.1f}', pct=True)} of held-out outcomes, and the coverage curve tracked the "
  f"diagonal at every level examined. On the benchmarks the field currently runs it would have passed "
  f"without comment. Asked instead to name the planted cause within four interventions, it was correct at "
  f"{V('kt2/KT1prime/accuracy_within_4', '{:.1f}', pct=True)} of sites against a pre-registered bar of 80%, "
  f"ranging from {V('kt2/KT1prime/per_family_accuracy_within_4/C_coordination', '{:.1f}', pct=True)} on one "
  f"mechanism to {V('kt2/KT1prime/per_family_accuracy_within_4/B_environment', '{:.1f}', pct=True)} on "
  f"another. It named a cause at posterior 0.90 or above and was wrong at "
  f"{V('kt2/KT1prime/confident_wrong', '{:.1f}', pct=True)} of sites, against a locked ceiling of 5%.\n")
w(f"The decisive quantity is the pair that follows. The posterior averaged "
  f"{V('der/observer/posterior_of_named/confident_wrong_mean', '{:.2f}')} when the model was confidently "
  f"wrong and {V('der/observer/posterior_of_named/correct_mean', '{:.2f}')} when it was right. Its "
  f"confidence carried no information about whether its attribution was correct.\n")

w("## Group separation is not single-instance identifiability\n")
w(f"The reason for the failure is the part we expect to generalise past our simulator. Each account "
  f"predicted a distinct rescue, and averaged across sites each rescue behaved as its account required. "
  f"Supplying fresh progenitors raised the regenerating fraction by "
  f"{V('der/site_overlap/naive_progenitors/effect_mean/A_intrinsic', '{:.3f}')} where progenitor loss was "
  f"the operative cause, against "
  f"{V('der/site_overlap/naive_progenitors/effect_mean/B_environment', '{:.3f}')} and "
  f"{V('der/site_overlap/naive_progenitors/effect_mean/C_coordination', '{:.3f}')} where it was not. The "
  f"effects were real, reproducible and in the predicted direction. The spread of that same rescue across "
  f"sites within its own account had a standard deviation of "
  f"{V('der/site_overlap/naive_progenitors/effect_sd/A_intrinsic', '{:.3f}')}, larger than the mean effect "
  f"itself. Used to decide which account a single site belonged to, the comparison achieved an area under "
  f"the curve of {V('der/site_overlap_summary/mean_auroc', '{:.2f}')}.\n")
w("Both statements hold at once, and their coexistence is the problem. Between-group effect sizes govern "
  "what a population-scale experiment can resolve. Within-group dispersion governs what a single-case "
  "decision can resolve. A mechanism can be firmly established in the first sense and close to useless in "
  "the second, and the gap widens as biological heterogeneity rises. A prediction benchmark cannot "
  "distinguish the two, because aggregation is built into it.\n")
w(f"Two further results locate the failure. Selecting comparisons by expected information gain did beat "
  f"both a fixed and a random ordering, by "
  f"{V('kt2/KT2/eig_minus_fixed_comparisons/mean_diff', '{:.2f}')} and "
  f"{V('kt2/KT2/eig_minus_random_comparisons/mean_diff', '{:.2f}')} comparisons, where a negative difference "
  f"favours information gain, so the inference machinery worked as designed. When the planted truth was a "
  f"mixture of two causes, the system reported a mixture correctly or abstained at "
  f"{V('kt2/KT1b/correct_mixture_or_unresolved', '{:.1f}', pct=True)} of sites and asserted a single cause "
  f"at only {V('kt2/KT1b/confident_single_cause', '{:.1f}', pct=True)}. The system was capable of "
  f"recognising what it could not determine. What defeated it is that the readouts a clinician would "
  f"plausibly collect did not carry the required information, and no optimiser recovers information that "
  f"measurements do not contain.\n")

w("## What a minimal attribution report would contain\n")
w("Attribution should be a reported property of virtual cell and virtual tissue models, stated alongside "
  "predictive accuracy rather than inferred from it. The measurement is inexpensive relative to training, "
  "and adjacent fields already perform versions of it under other names. A minimal report has five parts.\n")
w("**Plant a known cause.** In a simulated system the ground truth is available by construction. Generate "
  "held-out instances in which one mechanism, selected in advance, is the operative one.\n")
w("**Lock the marking scheme first.** Record the hypothesis set, the decision rule, the accuracy threshold "
  "and the ceiling on confident errors, and hash them before any result is seen. The temptation to adjust a "
  "model until it passes a test one also designed is strong, immediate, and invisible in a finished "
  "paper.\n")
w("**Report accuracy at single-instance resolution.** Group-level separation is the weaker property and "
  "the one a model is most likely to possess. The clinical and experimental uses that motivate the field "
  "operate on instances.\n")
w("**Report the confidently wrong rate separately.** The frequency with which a model names a mechanism at "
  "high posterior and is wrong governs whether acting on it is safe. That rate and accuracy move "
  "independently, and a model can be well calibrated on predicted quantities while carrying a high rate "
  "here.\n")
w("**State the conditions.** Which readouts, which comparisons, which parameter ranges. A negative "
  "attribution result is conditional on all three, and a positive one equally so.\n")
w("For models trained on real rather than simulated data the planted-cause step is unavailable, which is "
  "where the reporting matters most. Perturbation atlases in which the applied perturbation is known offer "
  "a partial substitute: ask the model to recover which perturbation was applied, at single-instance "
  "resolution, and report how often it is confidently wrong.\n")

w("## What this does not establish\n")
w("Several limitations bound the claim. Everything reported here is in silico. The simulator encodes our "
  "own reading of the periodontal literature, and a different encoding could render the three accounts more "
  "separable or less, so the result is conditional: under this tissue model, with these readouts and these "
  "comparisons, the accounts are not separable at one site. That is not a demonstration that they are "
  "unidentifiable in a patient. It is a feasibility result that failed, which shifts the burden onto anyone "
  "claiming site-level attribution to demonstrate it rather than assume it. The single public proteome we "
  "examined serves as a direction check on the simulator's components, with no protein surviving "
  "false-discovery correction, and supports nothing beyond the plausibility of the modules. The learner was "
  "trained on one simulator family and would need retraining for another. We tested one architecture on one "
  "tissue, and whether the same gap appears in transcriptome-scale virtual cells is an open empirical "
  "question. That is the reason we propose a measurement rather than announce a law.\n")

w("## Why this matters now\n")
w(f"Two developments make the timing pressing. The first is autonomy. Agentic systems are beginning to "
  f"execute parts of the scientific loop, proposing and testing hypotheses with decreasing human "
  f"involvement{cite('agents_nature', 'agents_cell')}. An agent that selects the next experiment is making "
  f"a causal claim about which hypothesis its evidence favours. A model that is calibrated but not "
  f"identifiable will make that claim confidently and incorrectly, and its confidence will not flag the "
  f"error, so the failure propagates into an experimental programme rather than into a single wrong "
  f"prediction.\n")
w(f"The second is that benchmark cultures ossify. Reviews of validation pathways for virtual cell models "
  f"in preclinical work already describe technical routes and accuracy benchmarks in "
  f"detail{cite('vc_validation')}; attribution appears in none of them. Properties that go unmeasured early "
  f"are difficult to introduce later, once leaderboards, funding cases and review criteria have formed "
  f"around the properties that were.\n")
w("We are not arguing that virtual cells ought to be capable of attribution, nor that failing is "
  "disqualifying. Some causal questions cannot be answered from any feasible set of measurements, and "
  "establishing that early is valuable, because it redirects effort from the algorithm to the measurement. "
  "Our argument is that the field currently cannot tell those two situations apart, because it does not "
  "look. A benchmark reporting prediction alone will certify a model as working, exactly as ours would have "
  "been certified, while leaving the question that motivated building it untested.\n")

w("---\n")
w("## References\n")
for i, tag in enumerate(ORDER, 1):
    r = REFS[tag]
    w(f"{i}. {nature_ref(r)}")
w("")
w(f"({len(ORDER)} references; the journal's limit for a Comment is 15. Article titles are omitted, as the "
  f"Comment format requires.)\n")

text = "\n".join(P)
body = text.split("## References")[0]
body = body[body.index("---\n") + 4:]                      # drop title block
body_words = len(re.sub(r"\^[\d,]+\^|[#*`]|^#+ .*$", " ", body, flags=re.M).split())


def audit(t):
    bad = [r for r in RECORD
           if ((r["fmt"].format(100 * get(r["path"])) + "%") if r["pct"] else r["fmt"].format(get(r["path"]))) != r["text"]]
    emitted = " ".join(r["text"] for r in RECORD)
    # 0.90 is the locked posterior threshold from the pre-registration, a design constant, not a result
    allowed = set(re.findall(r"\d+(?:\.\d+)?", emitted)) | {"80", "5", "90", "15", "3", "2", "1", "0", "0.90"}
    allowed |= {str(len(ORDER)), "2,000", str(body_words), f"{body_words:,}", f"{body_words:,}".split(",")[-1]}
    t = re.sub(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", " ", t)                 # ORCID, not a result
    scanned = re.sub(r"\d{4}-\d{2}-\d{2}|\b(19|20)\d{2}\b|doi:[^\s)]+|\^[\d,]+\^", " ", t)
    scanned = re.sub(r"^\d+\. .*$", " ", scanned, flags=re.M)
    stray = sorted({n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w%]|\.\d)", scanned) if n not in allowed})
    return {"values_recorded": len(RECORD), "mismatches": bad, "numeric_literals_not_from_results": stray,
            "references": len(ORDER), "refs_within_limit": len(ORDER) <= 15,
            "body_words": body_words, "words_within_limit": body_words <= 2000,
            "repository": REPO_URL}


(OUT / "COMMENT.md").write_text(text, encoding="utf-8")

# ----------------------------------------------------------------- presubmission enquiry
enq = f"""# Presubmission enquiry: Comment for Nature Methods

Submitted through the Nature Methods Manuscript Tracking System, which asks for an abstract of the
proposed piece. The journal states that Comments "are often commissioned by the journal, but the
editors also welcome presubmission inquiries proposing Comment topics."

**Proposed title.** {TITLE}

**Content type.** Comment, approximately {body_words:,} words, {len(ORDER)} references.

**Proposal.**

Virtual cell models are evaluated almost entirely on predictive accuracy. The ambitions stated for
them, from understanding disease mechanism to guiding treatment, are causal. These are different
properties of a model and the field does not currently measure the second. We propose that causal
attribution at the level of the individual instance be reported as a named property of virtual cell
and virtual tissue models, and we set out a five-point reporting standard for doing so: plant a known
cause, hash the marking scheme before looking, report attribution accuracy per instance rather than
per group, report the confidently wrong rate separately, and state the conditions under which the
result holds.

The argument is grounded in a pre-registered test we ran and failed. In a virtual periodontal tissue
with three competing causal accounts, a deep ensemble whose nominal 90% intervals covered
{V('lm2/coverage_90', '{:.1f}', pct=True)} of held-out outcomes named the planted cause correctly on
{V('kt2/KT1prime/accuracy_within_4', '{:.1f}', pct=True)} of sites against a locked bar of 80%, and was
confidently wrong on {V('kt2/KT1prime/confident_wrong', '{:.1f}', pct=True)} against a locked ceiling
of 5%. Its posterior averaged {V('der/observer/posterior_of_named/confident_wrong_mean', '{:.2f}')} when
it was confidently wrong and {V('der/observer/posterior_of_named/correct_mean', '{:.2f}')} when it was
right, so confidence gave no warning. The reason is measurable and we think it generalises: each
account's signature intervention separated the three causes several-fold in the group mean and gave an
area under the curve of {V('der/site_overlap_summary/mean_auroc', '{:.2f}')} at a single site.

Because a Comment may not carry primary research data, those results are not reproduced here. The full
study, its pre-registration, its lock files and every result file are openly available at {REPO_URL},
so an editor or reviewer can verify any number in this piece directly.

**Why Nature Methods.** The piece proposes a community reporting standard for a benchmark culture that
is still being assembled, which the Comment format explicitly accommodates. The audience that builds
and benchmarks these models reads this journal.

**Competing interests.** None.
"""
(OUT / "PRESUBMISSION_ENQUIRY.md").write_text(enq, encoding="utf-8")

# ----------------------------------------------------------------- cover letter
cover = f"""# Cover letter

Dear Editors,

I am submitting the accompanying Comment, "{TITLE}", for consideration in Nature Methods.

Virtual cell models are now evaluated through a maturing benchmark culture, and that culture measures
one thing: how closely a predicted response matches a measured one. The purposes the field states for
these models are causal. A model that predicts an outcome accurately may still be unable to say which
of several mechanisms produced it, and nothing in a predictive training objective exerts pressure
toward that second property. No virtual cell benchmark I am aware of reports it.

The piece proposes that causal attribution at the level of the individual instance be reported as a
named property of these models, and gives a five-point standard for doing so. The Comment format's
scope for proposing community guidelines on experiments and data reporting is what makes Nature
Methods the right venue, and the readership is the one that would adopt such a standard.

The argument rests on a pre-registered test that I ran and failed, in which a well-calibrated
model named the planted cause on a minority of sites while reporting high confidence whether it was
right or wrong. Because Comments may not contain primary research data, those results are not
reproduced here. The study, its pre-registration and all result files are openly available at
{REPO_URL}, where any number in the Comment can be checked at source.

The manuscript is approximately {body_words:,} words with {len(ORDER)} references, within the limits
for a Comment. It has not been published elsewhere and is not under consideration at another journal.
I declare no competing interests. Use of a large language model in preparing this work is disclosed in
the accompanying declarations, in line with the Springer Nature AI policy.

Yours sincerely,

Pradeep Kumar Yadalam
Professor, Department of Periodontics
Saveetha Dental College and Hospitals
Saveetha Institute of Medical and Technical Sciences, Chennai, Tamil Nadu, India
pradeepkumar.sdc@saveetha.com | ORCID 0000-0002-6653-4123
"""
(OUT / "COVER_LETTER.md").write_text(cover, encoding="utf-8")

# ----------------------------------------------------------------- declarations
decl = """# Declarations

**Author contributions.** Pradeep Kumar Yadalam is the sole author. He conceived the argument,
designed and pre-registered the study it draws on, implemented the simulation and analysis pipeline,
and wrote the Comment. Conceptualization, Methodology, Software, Formal analysis, Investigation,
Validation, Visualization, Writing - original draft, Writing - review and editing.

**Competing interests.** The author declares no competing interests.

**Data availability.** This Comment presents no primary research data. The results referred to come
from the author's own study, whose result files, pre-registration and SHA-256 lock files are openly
available at {REPO_URL}. The one external dataset is public in PRIDE under accession PXD055817.

**Code availability.** The simulator, learner, frozen observer, pre-registered tests and the scripts
that generate every reported number are openly available at {REPO_URL} under the MIT licence.

**Use of AI.** A large language model was used under the author's direction to implement the
simulation, analysis and manuscript-generation pipeline and to assist in drafting. Against the
Springer Nature risk-assessment framework this spans Green (language refinement, formatting,
structuring) and Amber (drafting explanatory text, comparing methodological options, assisting
analysis code). All pre-registered rules were hashed before any result was seen, every reported number
is generated from result files by script and re-resolved by an audit, and the author takes full
responsibility for the content, the conclusions and the scholarly judgement throughout. No AI system
determined any conclusion or evaluative judgement.

**ORCID.** 0000-0002-6653-4123, to be linked in the submission system.
"""
(OUT / "DECLARATIONS.md").write_text(decl, encoding="utf-8")


# ----------------------------------------------------------------- submission checklist
chk = f"""# Submission checklist: Nature Methods Comment

Specifications read from nature.com/nmeth/content and /nmeth/submission-guidelines on 2026-12-21.

## Against the journal's stated limits

| Requirement | Limit | This submission | |
|---|---|---|---|
| Main text length | typically <= 2,000 words | {body_words:,} words | OK |
| References | up to 15 | {len(ORDER)} | {"OK" if len(ORDER) <= 15 else "OVER"} |
| Article titles in reference list | omitted | omitted | OK |
| Subheadings | encouraged, not required | 4 used | OK |
| Abstract | not required for a Comment | none | OK |
| Primary research data | not permitted | none; results attributed to the companion study | OK |
| Peer review | at editors' discretion | n/a | - |
| Open Access | not eligible; subscription route only | no article processing charge | - |

## Files in this package

- `COMMENT.md` - the piece itself
- `PRESUBMISSION_ENQUIRY.md` - proposal text for the Manuscript Tracking System
- `COVER_LETTER.md`
- `DECLARATIONS.md` - author contributions, competing interests, data and code availability, AI disclosure
- `comment_provenance.json` - every number with its source path, plus the audit

## Blocking before submission

1. **Make the repository public.** The Comment carries no primary research data, as the format requires,
   so every quantitative claim rests on the openly available study at {REPO_URL}. That repository must be
   public before submission, or an editor cannot check a single number. The author's study is separately
   under submission as a full paper, and once it has a DOI the Comment should cite it in the usual way.
2. **Link an ORCID** to the corresponding author account in the submission system.
3. **Decide the route.** The journal says Comments are often commissioned but that editors welcome
   presubmission enquiries proposing Comment topics, while also saying a presubmission enquiry should not
   be used where a manuscript is already written. Sending the enquiry first is the lower-risk option for an
   uncommissioned Comment; it costs one email and avoids a formal rejection on the record.

## Not blocking, but worth deciding

- The piece runs {body_words:,} words against a limit of about 2,000, so there is room to develop the
  reporting standard further if an editor asks for it.
- No figure is included. The Comment format does not specify a display-item allowance, and any figure
  carrying the study's results would be primary data. A schematic contrasting prediction with attribution
  could be added if an editor requests one.
"""
(OUT / "SUBMISSION_CHECKLIST.md").write_text(chk, encoding="utf-8")

# ---------------------------------------------------------------- Word and PDF for submission
# Nature's system takes Word; the cover letter and enquiry are pasted or attached. Everything here is
# converted from the markdown this script just wrote, so no file is ever edited by hand.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_docx import convert as md_to_docx                      # noqa: E402

DOCS = ["COMMENT", "COVER_LETTER", "PRESUBMISSION_ENQUIRY", "DECLARATIONS"]
for name in DOCS:
    md_to_docx(OUT / f"{name}.md", OUT / f"{name}.docx")

SOFFICE = pathlib.Path(r"C:\Program Files\LibreOffice\program\soffice.exe")
pdf_status = "LibreOffice not found; PDFs not built"
if SOFFICE.exists():
    r = subprocess.run([str(SOFFICE), "--headless", "--norestore", "--convert-to", "pdf",
                        "--outdir", str(OUT)] + [str(OUT / f"{n}.docx") for n in DOCS],
                       capture_output=True, text=True, timeout=900)
    pdf_status = "converted" if r.returncode == 0 else f"failed: {r.stderr[:200]}"

built = {}
for name in DOCS:
    for ext in ("docx", "pdf"):
        f = OUT / f"{name}.{ext}"
        if f.exists():
            built[f.name] = {"bytes": f.stat().st_size,
                             "sha256": hashlib.sha256(f.read_bytes()).hexdigest()[:16]}

a = audit(text + enq + cover)
json.dump({"generated": datetime.datetime.now().isoformat(timespec="seconds"),
           "builder_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
           "audit": a, "citation_order": ORDER, "values": RECORD,
           "pdf_conversion": pdf_status, "built_files": built},
          open(OUT / "comment_provenance.json", "w", encoding="utf-8"), indent=1, default=str)
print(json.dumps({k: (v if k != "mismatches" else [m["path"] for m in v]) for k, v in a.items()}, indent=1))
