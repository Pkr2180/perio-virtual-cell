"""Assemble the bioRxiv deposit package for the companion study.

Requirements read from biorxiv.org/submit-a-manuscript on 2026-12-21:
  - "The simplest way to deposit a manuscript on bioRxiv is to upload a single PDF including the text
     and any figures/tables. Supplemental data should be created in a separate file or files."
  - Categories: New Results, Confirmatory Results, or Contradictory Results.
  - Reuse licences: CC BY, CC BY-NC, CC BY-ND, CC BY-NC-ND, CC0, or no reuse.
  - "After an article is deposited in bioRxiv, it is citable and therefore cannot be removed."
  - No charge for registration or deposition. Authors must supply an affiliation. All authors must consent.
  - DOI form 10.1101/YYYY.MM.DD.NNNNNN.

This script prepares files only. It does not deposit anything.

Run: python -P src/build_preprint.py
"""
import json, pathlib, re, subprocess, hashlib, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "submission" / "biorxiv_preprint"
OUT.mkdir(parents=True, exist_ok=True)
SOFFICE = pathlib.Path(r"C:\Program Files\LibreOffice\program\soffice.exe")
MD = (ROOT / "report" / "MANUSCRIPT.md").read_text(encoding="utf-8")

TITLE = MD.splitlines()[0].lstrip("# ").strip()
abstract = MD.split("## Abstract\n", 1)[1].split("\n---", 1)[0].strip()
abstract_plain = re.sub(r"\s*\[\d+(?:[,\-]\d+)*\]", "", abstract)        # bioRxiv wants plain text
abstract_plain = re.sub(r"[*`]", "", abstract_plain).replace("\u2014", "-")
abstract_plain = re.sub(r" +([.,;:?])", r"\1", abstract_plain)
abstract_plain = re.sub(r" +", " ", abstract_plain).strip()
KEYWORDS = re.search(r"\*\*Keywords:\*\* (.+)", MD).group(1).strip()

# ------------------------------------------------------------------ refresh the PDFs from the Word files
def to_pdf():
    if not SOFFICE.exists():
        return "LibreOffice not found; PDFs not refreshed"
    r = subprocess.run([str(SOFFICE), "--headless", "--norestore", "--convert-to", "pdf",
                        "--outdir", str(OUT), str(ROOT / "report" / "MANUSCRIPT.docx"),
                        str(ROOT / "report" / "SUPPLEMENT.docx")],
                       capture_output=True, text=True, timeout=900)
    return "converted" if r.returncode == 0 else f"conversion failed: {r.stderr[:200]}"


status = to_pdf()
try:
    import pypdf
    info = {}
    for f in ["MANUSCRIPT", "SUPPLEMENT"]:
        rd = pypdf.PdfReader(OUT / f"{f}.pdf")
        info[f] = {"pages": len(rd.pages), "bytes": (OUT / f"{f}.pdf").stat().st_size,
                   "sha256": hashlib.sha256((OUT / f"{f}.pdf").read_bytes()).hexdigest()}
except Exception as e:                                                   # pragma: no cover
    info = {"error": str(e)}

(OUT / "ABSTRACT_PLAIN.txt").write_text(abstract_plain + "\n", encoding="utf-8")

meta = f"""# bioRxiv deposit: form fields

Prepared {datetime.date.today().isoformat()}. Nothing has been deposited. Each field below maps to one
field of the bioRxiv submission form. Fields marked **YOU** cannot be filled from the repository.

## The manuscript

**Title.** {TITLE}

**Abstract.** In `ABSTRACT_PLAIN.txt`, {len(abstract_plain.split()):,} words, citation markers stripped
and dashes replaced, because the form takes plain text.

**Keywords.** {KEYWORDS}

**Article category.** New Results. The bioRxiv definition is "articles that describe an advance in a
field". This is a first report, not a replication of or contradiction with a specific published study.

**Subject area.** Systems Biology is the closest fit, since the work is a mechanistic tissue simulation
with an identifiability analysis. Bioinformatics is the reasonable alternative if you would rather the
machine-learning component led. **YOU** choose one.

## Files to upload

| File | Role | Pages | Size |
|---|---|---:|---:|
| `MANUSCRIPT.pdf` | the single PDF: text, figures and tables together | {info.get('MANUSCRIPT', {}).get('pages', '?')} | {info.get('MANUSCRIPT', {}).get('bytes', 0):,} B |
| `SUPPLEMENT.pdf` | Supplemental Material, uploaded separately as bioRxiv requires | {info.get('SUPPLEMENT', {}).get('pages', '?')} | {info.get('SUPPLEMENT', {}).get('bytes', 0):,} B |

Both are generated from the Word files, which are generated from the markdown, which is generated from
the result files. Do not edit the PDFs; rebuild them with `python -P src/build_preprint.py`.

SHA-256:
- MANUSCRIPT.pdf `{info.get('MANUSCRIPT', {}).get('sha256', 'n/a')}`
- SUPPLEMENT.pdf `{info.get('SUPPLEMENT', {}).get('sha256', 'n/a')}`

## Author

**Name.** Pradeep Kumar Yadalam. Surname Yadalam, so citations read "Yadalam PK".
**Position.** Professor.
**Affiliation.** Department of Periodontics, Saveetha Dental College and Hospitals, Saveetha Institute
of Medical and Technical Sciences, Chennai, Tamil Nadu, India.
**Corresponding author.** Pradeep Kumar Yadalam.
**Email.** pradeepkumar.sdc@saveetha.com
**ORCID.** 0000-0002-6653-4123
**Author consent.** Single author, so consent is yours alone to give. bioRxiv requires that all authors
have consented to deposition.

## Statements the form asks for

**Competing interests.** The author declares no competing interests.

**Funding.** No funding was received for this work.

**Ethics.** Not applicable. No human or animal subjects. The study is entirely in silico. The one
external dataset, PRIDE accession PXD055817, was generated by others, is public, and is cited by
accession.

**Data availability.** All result files, the pre-registration, the lock files and the scripts that
generate every figure, table and reported number are in the project repository. The proteomic datasets
are public in PRIDE under the accessions given in the manuscript. **YOU** decide whether the repository
goes public at deposit; if it does, put its URL in this field, and consider a Zenodo archive for a
citable DOI.

**Code availability.** As above.

**Declaration of AI use.** The simulation, analysis and drafting pipeline was implemented with the
assistance of a large language model under the author's direction. All pre-registered rules were hashed
before any result was seen, every reported number is generated from result files by script, and the
author takes responsibility for the content.

**Previously submitted elsewhere?** No.

## Licence

**YOU** choose, and the choice is not reversible in practice. The options are CC BY, CC BY-NC, CC BY-ND,
CC BY-NC-ND, CC0 and no reuse.

CC BY 4.0 is the usual choice for work intended to be cited and built on, and it is what most funders
and journals expect. It permits commercial reuse, which some authors dislike. CC BY-NC-ND is the most
restrictive of the Creative Commons options and can complicate later journal submission. If you have no
specific reason to restrict reuse, CC BY 4.0 is the one I would pick.

## Before you click deposit

**A deposited preprint cannot be removed.** bioRxiv states this plainly: once posted it is citable and
therefore permanent. Revisions get a new version under the same DOI, but the first version stays
visible. Read the PDF through before depositing.

Check the journal policy for wherever this study eventually goes. Most journals permit prior preprint
deposition, and Nature Portfolio does, which is what makes this route workable for the companion
Comment.

## After deposit

The DOI takes the form `10.1101/YYYY.MM.DD.NNNNNN`. Give it to me, or edit `COMPANION["doi"]` near the
top of `src/build_comment.py` and run `python -P src/build_comment.py`. That regenerates the Nature
Methods Comment with the live citation and flips `preprint_doi_resolved` to true. The Comment cannot be
submitted until this is done.
"""
(OUT / "DEPOSIT_METADATA.md").write_text(meta, encoding="utf-8")

# ------------------------------------------------------------------ step-by-step submission guide
# Grounded in biorxiv.org/submit-a-manuscript, read 2026-12-21. The submission form itself sits behind
# a login, so this is organised by the fields the form asks for rather than by literal screen order.
walkthrough = f"""# bioRxiv deposit: a walk through the form

Everything you need, in the order the submission system asks for it. Nothing here has been submitted.
Rules quoted below are from biorxiv.org/submit-a-manuscript as read on 2026-12-21.

## Before you start

**Register first.** bioRxiv requires an account and an affiliation before you can deposit, because they
want an institution they can contact if a concern is ever raised. Registration and deposit are free.

**Have these two files ready.** They are in this folder:
- `MANUSCRIPT.pdf` ({info.get('MANUSCRIPT', {}).get('pages', '?')} pages) - the article
- `SUPPLEMENT.pdf` ({info.get('SUPPLEMENT', {}).get('pages', '?')} pages) - the supplemental file

**Know that this is one-way.** "After an article is deposited in bioRxiv, it is citable and therefore
cannot be removed." A revision gets a new version under the same DOI, and version 1 stays visible.

---

## Step 1. Start a new submission

Choose a new submission rather than a revision.

## Step 2. Article type

**New Results.** bioRxiv defines it as "most appropriate for articles that describe an advance in a
field". The alternatives are Confirmatory Results (replicates published work) and Contradictory Results
(replicates the approach, contradicts the result). Neither fits: this is a first report of its own test,
not a replication of a specific published study. The fact that the pre-registered test *failed* does not
make it Confirmatory or Contradictory, which are about your relationship to prior work, not about
whether your hypothesis held.

## Step 3. Subject area

**Systems Biology.** The work is a mechanistic multicellular tissue simulation plus an identifiability
analysis, which is squarely systems biology.

The reasonable alternative is **Bioinformatics**, if you would rather lead with the machine-learning
component. Choose Systems Biology unless you specifically want the ML audience. You pick one.

## Step 4. Title

Paste exactly:

> {TITLE}

## Step 5. Abstract

The form takes plain text, so paste from `ABSTRACT_PLAIN.txt` in this folder, not from the Word file.
Citation markers and dashes have already been stripped for you. It runs {len(abstract_plain.split()):,} words.

Do not retype it. Open the file and copy the whole thing.

## Step 6. Authors

One author, who is also the corresponding author.

| Field | Value |
|---|---|
| First name | Pradeep Kumar |
| Last name | Yadalam |
| Email | pradeepkumar.sdc@saveetha.com |
| Institution | Saveetha Dental College and Hospitals, Saveetha Institute of Medical and Technical Sciences |
| Department | Periodontics |
| City, country | Chennai, Tamil Nadu, India |
| ORCID | 0000-0002-6653-4123 |
| Corresponding author | Yes |

**Author consent.** bioRxiv requires that "all its authors have consented to its deposition". You are
the only author, so your own submission is the consent.

## Step 7. Upload files

Upload `MANUSCRIPT.pdf` as the **manuscript**, and `SUPPLEMENT.pdf` as **Supplemental Material**.

bioRxiv's own words: "The simplest way to deposit a manuscript on bioRxiv is to upload a single PDF
including the text and any figures/tables. Supplemental data should be created in a separate file or
files." The manuscript PDF already has all 8 figures and all 5 tables inside it, so do not upload
figures separately.

Note that a supplemental file must accompany *each* version. If you post a revision later, upload the
supplement again.

## Step 8. Licence

You pick one, and in practice the choice is permanent. The options are CC BY, CC BY-NC, CC BY-ND,
CC BY-NC-ND, CC0, and no reuse.

**CC BY 4.0** is what I would choose. It is the standard for work intended to be cited and built on,
and it is what most journals and funders expect. It permits commercial reuse, which is the only reason
some authors decline it. The most restrictive Creative Commons option, CC BY-NC-ND, can complicate a
later journal submission, so avoid it unless you have a specific reason.

Separately, bioRxiv notes that by posting you "explicitly consent to text mining" of the work. That
applies whichever licence you choose.

## Step 9. Declarations

| Question | Answer |
|---|---|
| Competing interests | None |
| Funding | None received |
| Ethics / IRB | Not applicable. No human or animal subjects; the study is entirely in silico. |
| Clinical trial number | Not applicable |
| Data availability | Project repository holds all results, pre-registration, lock files and scripts. The one external dataset is public in PRIDE under accession PXD055817. |
| Previously submitted to a journal | No |

If a free-text AI disclosure is offered, use the statement already in the manuscript's Declarations:
the pipeline was implemented with the assistance of a large language model under the author's
direction, every pre-registered rule was hashed before any result was seen, every reported number is
generated from result files by script, and the author takes responsibility for the content.

## Step 10. Read it, then submit

Open `MANUSCRIPT.pdf` and read it through. This is the last reversible moment.

After you submit, bioRxiv screens for offensive or non-scientific content and biosecurity risk. It is
not peer review. Posting usually follows within a few days.

---

## After it posts

You get a DOI shaped `10.1101/YYYY.MM.DD.NNNNNN`. Send it to me, or edit `COMPANION["doi"]` near the
top of `src/build_comment.py` and run `python -P src/build_comment.py`. The Nature Methods Comment then
rebuilds with a live citation at reference 11 and `preprint_doi_resolved` flips to true. The Comment
cannot go anywhere until that happens.

## One useful thing for later

bioRxiv runs a direct-transfer service (B2J) that sends your files and metadata straight to a
participating journal, so you do not re-enter everything. **PLOS Computational Biology**, **Molecular
Systems Biology**, **PLOS One** and **GigaScience** are all on the partner list, which matters if you
later submit the periodontal study itself rather than only the Comment.
"""
(OUT / "WALKTHROUGH.md").write_text(walkthrough, encoding="utf-8")


prov = {"generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "builder_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
        "pdf_conversion": status, "files": info, "title": TITLE,
        "abstract_words": len(abstract_plain.split())}
json.dump(prov, open(OUT / "preprint_provenance.json", "w", encoding="utf-8"), indent=1)
print(json.dumps(prov, indent=1))
