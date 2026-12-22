"""Fetch and verify every reference from PubMed, then store the records for the manuscript builder.

Each entry is keyed by a short tag used in the text (e.g. "virtualcell_cell2024"). The builder numbers
the references in order of first appearance, so Vancouver numbering is generated, never typed.
Writes results/references.json. Run: python -P src/references.py
"""
import json, pathlib, re, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

# tag -> PMID. Grouped only for the reader of this file; order here does not set citation numbers.
PMIDS = {
    # --- virtual cell and cell-level AI models ---
    "vc_priorities": 39672099,        # Bunne et al, Cell 2024, how to build the virtual cell
    "vc_natmethods": 41360943,        # Nat Methods 2025, the virtual cell
    "vc_challenge": 40578317,         # Cell 2025, Virtual Cell Challenge
    "vc_proteomics": 42717098,        # Nature 2026, perturbation proteomics virtual cell
    "vc_worldmodel": 42753692,        # Cell 2026, a world model of the virtual cell
    "vc_validation": 41381900,        # npj Digit Med 2025, validation mechanisms
    "scgpt": 38409223,
    "scfoundation": 38844628,
    "scperturb": 38279009,
    "perturbnet": 40640612,
    # --- agentic / autonomous science ---
    "agents_nature": 42156546,
    "agents_cell": 42753735,
    "agents_natmed": 42056496,
    "agents_automation": 41882133,
    # --- credibility, identifiability, pre-registration ---
    "identifiability_bench": 36721336,
    "credibility_comparators": 36088433,
    "prereg": 29531091,
    "digital_twin_dent": 40567255,
    # --- periodontal attachment: the classical series ---
    "caton_nyman": 6964676,
    "nyman_reduced": 3855871,
    "cortellini_gtr": 7622636,
    "regen_therapy": 24570985,
    "cell_communication": 25639287,
    "pocket_histopath": 29194796,
    # --- cementum, fibres, mineralisation boundary ---
    "hers": 35912965,
    "sharpey": 31788804,
    "osterix_pp": 31059863,
    "pp_regulators": 33356859,
    "wnt_cementum": 39586793,
    # --- matrix ---
    "crosslinking": 19931152,
    "decell_pdl": 31415652,
    # --- developmental cue / EMD ---
    "emd_30years": 40457946,
    "emd_meta": 41511157,
    "emd_20years": 26987551,
    "paradigm_shift": 40165829,
    # --- inflammatory memory ---
    "memory_skin": 29045388,
    "memory_recall": 34320411,
    "memory_airway": 30135581,
    # --- senescence in the periodontium ---
    "senescence_multiomics": 39743213,
    "senescence_spermidine": 39657843,
    "senescence_pik3r3": 39862908,
    "senescence_spm": 40627765,
    # --- resolution ---
    "del1": 30455459,
    "spm_network": 32885825,
    # --- single-cell description of the human periodontium ---
    "scrna_pdl": 37982164,
    "scrna_granulation": 41055332,
}


def expand_pages(p):
    """Vancouver: write the end page in full (475-80 -> 475-480)."""
    m = re.fullmatch(r"(\d+)-(\d+)", p or "")
    if not m:
        return p
    a, b = m.groups()
    return f"{a}-{a[:len(a) - len(b)] + b}" if len(b) < len(a) else f"{a}-{b}"


def fetch(pmids):
    out = {}
    for i in range(0, len(pmids), 40):
        chunk = [str(p) for p in pmids[i:i + 40]]
        r = json.loads(urllib.request.urlopen(E + "esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(chunk), timeout=90).read())["result"]
        for p in chunk:
            d = r.get(p, {})
            if not d or "error" in d:
                out[p] = {"pmid": p, "error": "not found in PubMed"}
                continue
            doi = next((a["value"] for a in d.get("articleids", []) if a["idtype"] == "doi"), None)
            out[p] = {
                "pmid": p,
                "authors": [a["name"] for a in d.get("authors", []) if a.get("authtype") == "Author"],
                "title": d.get("title", "").rstrip("."),
                "journal": d.get("source", ""),
                "year": (d.get("pubdate", "") or "")[:4],
                "volume": d.get("volume", ""),
                "issue": d.get("issue", ""),
                "pages": expand_pages(d.get("pages", "")),
                "doi": doi,
                "epub_ahead": not d.get("volume"),
            }
        time.sleep(0.4)
    return out


def vancouver(r):
    a = r["authors"]
    names = ", ".join(a[:6]) + (", et al" if len(a) > 6 else "")
    bits = [f"{names}. {r['title']}. {r['journal']}."]
    tail = r["year"]
    if r["volume"]:
        tail += f";{r['volume']}"
        if r["issue"]:
            tail += f"({r['issue']})"
        if r["pages"]:
            tail += f":{r['pages']}"
    bits.append(tail + ".")
    if r["doi"]:
        bits.append(f"doi:{r['doi']}.")
    bits.append(f"PMID: {r['pmid']}.")
    return " ".join(bits)


if __name__ == "__main__":
    recs = fetch(list(PMIDS.values()))
    out = {"retrieved": time.strftime("%Y-%m-%d"), "source": "PubMed esummary", "by_tag": {}}
    missing = []
    for tag, pmid in PMIDS.items():
        r = recs[str(pmid)]
        if "error" in r:
            missing.append((tag, pmid))
            continue
        r["tag"] = tag
        r["vancouver"] = vancouver(r)
        out["by_tag"][tag] = r
    out["n"] = len(out["by_tag"])
    out["missing"] = missing
    json.dump(out, open(ROOT / "results" / "references.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{out['n']} references verified; missing: {missing}")
    for tag in list(out["by_tag"])[:3]:
        print(" ", out["by_tag"][tag]["vancouver"])
