"""Independent check of all results (2026-12-17).
A. lock hashes vs current files.
B. v2 kill-tests rerun from scratch into a separate folder and compared field by field with the saved JSON
   (--skip-rerun compares an existing rerun folder instead of running again).
C. every number in report/MANUSCRIPT.md, SUPPLEMENT.md and REPORT.md matched against values in the results JSON files
   (reference-list entries excluded here; those are checked against PubMed in D).
D. manuscript references: PMID, title and DOI checked against PubMed.
Writes results/check_all.json."""
import json, hashlib, pathlib, re, sys, subprocess, os, itertools, difflib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
TMP = pathlib.Path(os.environ.get("CHECK_TMP", RES / "v2" / "_rerun"))
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
out = {}

# ---- A. locks ----
A = {}
for lock, f in [("results/v2/prereg.lock", "PREREG_v2.md"), ("results/v2/observer2.lock", "src/v2/observer2.py"),
                ("results/observer_rules.lock", "src/observer.py")]:
    L = json.load(open(ROOT / lock))
    A[f] = {"locked": L["sha256"][:16], "current": sha(ROOT / f)[:16], "match": L["sha256"] == sha(ROOT / f)}
di2 = json.load(open(RES / "v2" / "data_info.json"))
A["src/v2/sim2.py vs v2 training data"] = {"match": di2["sim2_sha256"] == sha(ROOT / "src/v2/sim2.py")}
A["v2 data used locked prereg"] = {"match": di2["prereg_sha256"] == json.load(open(RES / "v2" / "prereg.lock"))["sha256"]}
di1 = json.load(open(RES / "sim" / "data_info.json"))
A["src/sim.py vs v1 training data"] = {"match": di1["sim_sha256"] == sha(ROOT / "src/sim.py"),
                                       "note": "expected mismatch: post-T developmental-cue path edited after data generation (hysteresis test only; recorded in analysis.json)"}
an = json.load(open(RES / "analysis.json"))
A["src/sim.py vs analysis run"] = {"match": an.get("sim_sha256_analysis") == sha(ROOT / "src/sim.py")}
out["A_locks"] = A

# ---- B. reproduce v2 kill-tests ----
if "--skip-rerun" not in sys.argv:
    TMP.mkdir(parents=True, exist_ok=True)
    src = (ROOT / "src/v2/kill_tests2.py").read_text(encoding="utf-8")
    for a, b in [('open(RES / "observer2_log.jsonl", "w")', f'open(pathlib.Path(r"{TMP}") / "observer2_log.jsonl", "w")'),
                 ('open(RES / "kill_tests2.json", "w")', f'open(pathlib.Path(r"{TMP}") / "kill_tests2.json", "w")')]:
        assert a in src, a
        src = src.replace(a, b)
    tmp_script = ROOT / "src/v2/_kt2_rerun.py"
    tmp_script.write_text(src, encoding="utf-8")
    try:
        subprocess.run([sys.executable, "-P", str(tmp_script)], cwd=ROOT, check=True,
                       stdout=open(TMP / "stdout.txt", "w"), stderr=subprocess.STDOUT)
    finally:
        tmp_script.unlink()
if (TMP / "kill_tests2.json").exists():
    a, b = json.load(open(RES / "v2" / "kill_tests2.json")), json.load(open(TMP / "kill_tests2.json"))
    diffs = []
    def walk(x, y, path=""):
        if isinstance(x, dict):
            for k in x:
                if k != "seconds":
                    walk(x[k], y.get(k) if isinstance(y, dict) else None, path + "/" + k)
        elif isinstance(x, list):
            for i, (u, v) in enumerate(itertools.zip_longest(x, y or [])):
                walk(u, v, f"{path}/{i}")
        elif isinstance(x, float) and isinstance(y, float):
            if abs(x - y) > 1e-9:
                diffs.append((path, x, y))
        elif x != y:
            diffs.append((path, x, y))
    walk(a, b)
    out["B_rerun_v2_killtests"] = {"rerun_folder": str(TMP), "identical": not diffs, "n_differences": len(diffs), "first": diffs[:15]}

# ---- C. manuscript numbers vs results ----
pool = set()
def add(v):
    if isinstance(v, bool) or v is None:
        return
    if isinstance(v, (int, float)):
        for x in (v, abs(v)):
            pool.update({f"{x:.0f}", f"{x:.1f}", f"{x:.2f}", f"{x:.3f}", f"{x:.4f}",
                         f"{100*x:.0f}", f"{100*x:.1f}", f"{100*x:.2f}", f"{x:.6f}"[:8], f"{x:.6f}"[:9]})
            if float(x).is_integer():
                pool.add(str(int(x)))
    elif isinstance(v, dict):
        [add(u) for u in v.values()]
    elif isinstance(v, (list, tuple)):
        [add(u) for u in v]
    elif isinstance(v, str):
        pool.update(re.findall(r"\d+(?:\.\d+)?", v))
for p in list(RES.rglob("*.json")) + [ROOT / "evidence" / "ledger.json"]:
    if "_rerun" in str(p) or p.name == "check_all.json":
        continue
    try:
        add(json.load(open(p, encoding="utf-8")))
    except Exception:
        pass
for p in RES.rglob("*.jsonl"):
    if "_rerun" not in str(p):
        for line in open(p, encoding="utf-8"):
            add(json.loads(line))
DESIGN = {"1000", "1024", "4000", "1101", "1202", "160", "2026"}   # pre-registered design constants / years
norm = lambda n: n.replace("−", "").replace("-", "").rstrip(".,").replace(",", "")
C = {}
for doc in ["report/MANUSCRIPT.md", "report/SUPPLEMENT.md", "report/REPORT.md"]:
    if not (ROOT / doc).exists():      # the manuscript is not distributed with the code
        continue
    t = (ROOT / doc).read_text(encoding="utf-8")
    t2 = re.sub(r"`[^`]*`", " ", t)
    t2 = re.sub(r"PXD\d+|GSE\d+|PMID:?\s*\d+|\d{4}-\d{2}-\d{2}(T[\d:]+)?|10\.\d{4,}/\S+", " ", t2)
    t2 = "\n".join(l for l in t2.splitlines() if not re.match(r"\s*\d+\.\s+\S.*(doi|PMID)", l))
    nums = re.findall(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?![\w])", t2)
    unmatched = sorted({n for n in nums if norm(n) not in pool and norm(n) not in DESIGN
                        and not re.fullmatch(r"\d{1,2}", norm(n))})
    C[doc] = {"numbers_found": len(nums), "unmatched_count": len(unmatched), "unmatched": unmatched}
out["C_numbers"] = C

# ---- D. references vs PubMed ----
def check_refs():
    t = (ROOT / "report/MANUSCRIPT.md").read_text(encoding="utf-8")
    refs = [l for l in t.splitlines() if re.match(r"\s*\d+\.\s", l) and "PMID" in l]
    pm = [re.search(r"PMID:?\s*(\d+)", l).group(1) for l in refs]
    r = json.loads(urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id="
                                          + ",".join(pm), timeout=60).read())["result"]
    rows = []
    for l, p in zip(refs, pm):
        d = r.get(p, {})
        title = (d.get("title") or "").rstrip(".").lower()
        doi = [a["value"] for a in d.get("articleids", []) if a["idtype"] == "doi"]
        sim = max(difflib.SequenceMatcher(None, title, seg.strip().lower()).ratio() for seg in l.split(". "))
        doi_ok = bool(doi) and doi[0].lower() in l.lower()
        rows.append({"pmid": p, "title_match": round(sim, 2), "doi_match": doi_ok, "ok": sim >= 0.85 and doi_ok})
    return {"n": len(rows), "all_ok": all(x["ok"] for x in rows), "failed": [x for x in rows if not x["ok"]]}
try:
    if (ROOT / "report/MANUSCRIPT.md").exists():
        out["D_references"] = check_refs()
except Exception as e:
    out["D_references"] = {"error": repr(e)}

json.dump(out, open(RES / "check_all.json", "w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
print(json.dumps(out, indent=1, default=str, ensure_ascii=False))
