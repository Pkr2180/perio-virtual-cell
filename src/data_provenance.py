"""Summarise the downloaded PRIDE files from F:\\virtual-cell-data\\manifest.jsonl so the manuscript's
data paragraph is generated from the manifest rather than typed. Writes results/data_provenance.json."""
import json, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[1]
MAN = ROOT / "data" / "manifest.jsonl"
last = {}
for line in open(MAN, encoding="utf-8"):
    r = json.loads(line)
    last[(r["accession"], r["file"])] = r
acc = collections.defaultdict(list)
for (a, f), r in last.items():
    acc[a].append(r)
out = {"manifest": str(MAN), "not_retrievable": ["PXD031905", "PXD030430"], "parsed": ["PXD055817"], "accessions": {}}
for a, rows in sorted(acc.items()):
    out["accessions"][a] = {
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "gigabytes": round(sum(r["bytes"] for r in rows) / 1e9, 2),
        "all_size_verified": all(r["size_ok"] for r in rows),
        "extensions": sorted({pathlib.Path(r["file"]).suffix for r in rows}),
        "annotation_only": all(r["file"].endswith(".sdrf.tsv") for r in rows),
    }
out["total_files"] = sum(v["files"] for v in out["accessions"].values())
out["all_size_verified"] = all(v["all_size_verified"] for v in out["accessions"].values())
json.dump(out, open(ROOT / "results" / "data_provenance.json", "w", encoding="utf-8"), indent=1)
print(json.dumps(out, indent=1))
