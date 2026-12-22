"""S1: evidence ledger. One row per mechanism used in sim.py, with a PubMed query.
PMIDs and titles are retrieved live from NCBI E-utilities (esearch + esummary) - never typed by hand.
Status 'retrieved' means the record exists and matches the query; it is NOT a curator judgement that the
paper supports the exact direction/strength used in the simulator. A periodontist must review each row.
"""
import json, time, urllib.request, urllib.parse, pathlib, csv

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence"; OUT.mkdir(exist_ok=True)
E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

ROWS = [
    # (id, mechanism in sim, cause -> effect, used in family, query)
    ("M01", "epithelial downgrowth forms long junctional epithelium unless excluded", "epithelium -> LJE", "shared",
     '"guided tissue regeneration" AND "junctional epithelium" AND (periodontal OR periodontium)'),
    ("M02", "PDL-derived cells are required for new attachment (cell exclusion principle)", "PDL progenitors -> new attachment", "shared",
     '"periodontal ligament" AND "new attachment" AND (Nyman OR Karring OR Melcher)'),
    ("M03", "inflammatory memory persists in tissue stem cells after resolution", "inflammation -> stem-cell memory", "A",
     '"inflammatory memory" AND "stem cells"'),
    ("M04", "inflammation impairs PDL stem cell osteogenic/cementogenic differentiation", "inflammation -> PDLSC capacity loss", "A",
     '"periodontal ligament stem cells" AND inflammation AND (osteogenic OR differentiation) AND impair*'),
    ("M05", "PDL stem cells from periodontitis show senescence / reduced function", "periodontitis -> PDLSC senescence", "A",
     '"periodontal ligament stem cells" AND senescence AND periodontitis'),
    ("M06", "matrix stiffness directs stem-cell fate via YAP/TAZ", "stiff ECM -> YAP/TAZ -> fibrotic fate", "B",
     '"YAP" AND "TAZ" AND "matrix stiffness" AND "mesenchymal stem cells"'),
    ("M07", "LOX-mediated collagen crosslinking sustains fibrosis", "LOX crosslinks -> persistent fibrosis", "B",
     '"lysyl oxidase" AND crosslinking AND fibrosis'),
    ("M08", "decellularized ECM scaffolds support periodontal regeneration", "naive matrix -> regeneration", "B",
     '"decellularized" AND "periodontal ligament" AND regeneration'),
    ("M09", "enamel matrix derivative promotes cementogenesis / new attachment", "developmental cue -> cementum", "C",
     '"enamel matrix derivative" AND cementum AND regeneration'),
    ("M10", "Hertwig epithelial root sheath and timing of cementoblast differentiation", "HERS -> cementogenesis", "C/development",
     '"Hertwig\'s epithelial root sheath" AND cementoblast'),
    ("M11", "cementum formation precedes functional fibre insertion (Sharpey fibres)", "cementum -> fibre insertion", "shared",
     '"Sharpey" AND fibers AND cementum AND insertion'),
    ("M12", "ENPP1/ANKH/PPi keep the PDL unmineralised; loss causes ankylosis or excess cementum", "PPi -> ligament space", "shared",
     '(ENPP1 OR ANKH) AND (cementum OR "periodontal ligament") AND pyrophosphate'),
    ("M13", "RANKL from inflamed tissue drives osteoclastic bone resorption in periodontitis", "inflammation -> osteoclasts", "shared",
     'RANKL AND osteoclast AND periodontitis AND "bone resorption"'),
    ("M14", "failure of inflammation resolution (resolvins, efferocytosis) in periodontitis", "resolution -> healing", "shared",
     '(resolvin OR efferocytosis) AND periodontitis AND resolution'),
    ("M15", "periostin / scleraxis / tenomodulin mark PDL fibroblast identity", "ligament identity markers", "shared",
     '(periostin OR scleraxis OR tenomodulin) AND "periodontal ligament" AND differentiation'),
    ("M16", "fetal wounds heal scarlessly; adult wounds heal by fibrosis", "developmental context -> scarless healing", "cross-organ",
     '"scarless" AND "fetal wound healing"'),
    ("M17", "tendon-bone interface rarely regenerates its graded attachment", "attachment interface -> repair", "cross-organ",
     '"tendon-bone" AND enthesis AND regeneration AND "fibrocartilage"'),
    ("M18", "zebrafish heart regenerates after injury", "regenerative competence", "cross-organ",
     'zebrafish AND heart AND regeneration AND cardiomyocyte proliferation'),
    ("M19", "hypoxia/HIF-1alpha and angiogenesis in periodontal healing", "vascular supply -> progenitor proliferation", "shared",
     '"HIF-1" AND (periodontal OR "periodontal ligament") AND (angiogenesis OR hypoxia)'),
    ("M20", "senolytics restore regenerative capacity in aged tissue", "senescent cells -> impaired repair", "A",
     'senolytic AND regeneration AND (stem cells OR "tissue repair")'),
]


def get(url):
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception:
            time.sleep(2)
    return None


def main():
    out = []
    for rid, mech, link, fam, q in ROWS:
        es = get(E + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": q, "retmode": "json", "retmax": 3, "sort": "relevance"}))
        time.sleep(0.4)
        ids = es["esearchresult"]["idlist"] if es else []
        count = int(es["esearchresult"]["count"]) if es else 0
        titles = {}
        if ids:
            sm = get(E + "esummary.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids), "retmode": "json"}))
            time.sleep(0.4)
            for i in ids:
                d = sm["result"].get(i, {}) if sm else {}
                titles[i] = {"title": d.get("title"), "journal": d.get("source"), "year": (d.get("pubdate") or "")[:4]}
        out.append({"id": rid, "mechanism": mech, "link": link, "family": fam, "query": q, "pubmed_hits": count,
                    "top_pmids": ids, "records": titles,
                    "status": "retrieved" if ids else "NO RECORD - mechanism unsupported by this query",
                    "curator_check": "pending (periodontist)"})
        print(rid, count, ids, flush=True)
    json.dump(out, open(OUT / "ledger.json", "w"), indent=1)
    with open(OUT / "ledger.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "family", "mechanism", "link", "pubmed_hits", "pmid", "year", "journal", "title", "status", "curator_check"])
        for r in out:
            for i in r["top_pmids"] or [""]:
                rec = r["records"].get(i, {})
                w.writerow([r["id"], r["family"], r["mechanism"], r["link"], r["pubmed_hits"], i, rec.get("year"),
                            rec.get("journal"), rec.get("title"), r["status"], r["curator_check"]])


if __name__ == "__main__":
    main()
