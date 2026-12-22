"""Download selected PRIDE files to F:\\virtual-cell-data\\raw\\<PXD>\\ and record SHA-256.

Usage: python -I src/fetch_pride.py PXD055817 "Multiconsensus_from_Reports_control_vs_perio.xlsx" ...
       python -I src/fetch_pride.py PXD000420 --pattern .msf
Appends to data/manifest.jsonl (one row per file). Skips files already present with matching size.
"""
import hashlib, json, sys, time, urllib.request, pathlib, datetime

ROOT = pathlib.Path("F:/virtual-cell-data")
RAW = ROOT / "raw"
MANIFEST = ROOT / "manifest.jsonl"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    pxd = sys.argv[1]
    args = sys.argv[2:]
    listing = json.load(open(RAW / f"{pxd}_files.json"))
    if args and args[0] == "--pattern":
        want = [f for f in listing if f["fileName"].endswith(args[1])]
    else:
        want = [f for f in listing if f["fileName"] in args]
    out = RAW / pxd
    out.mkdir(parents=True, exist_ok=True)
    for f in want:
        name, size = f["fileName"], f["fileSizeBytes"]
        url = next(l["value"] for l in f["publicFileLocations"] if "FTP" in l["name"])
        url = url.replace("ftp://ftp.pride.ebi.ac.uk", "https://ftp.pride.ebi.ac.uk")
        dest = out / name
        if dest.exists() and dest.stat().st_size == size:
            print("skip", name, flush=True)
            continue
        for attempt in range(4):
            try:
                t0 = time.time()
                urllib.request.urlretrieve(url, dest)
                break
            except Exception as e:
                print("retry", name, e, flush=True)
                time.sleep(10)
        got = dest.stat().st_size
        rec = dict(accession=pxd, file=name, url=url, bytes=got, expected_bytes=size,
                   size_ok=(got == size), sha256=sha256(dest),
                   retrieved=datetime.datetime.now().isoformat(timespec="seconds"))
        with open(MANIFEST, "a", encoding="utf-8") as m:
            m.write(json.dumps(rec) + "\n")
        print(f"ok {name} {got/1e6:.1f} MB in {time.time()-t0:.0f}s size_ok={rec['size_ok']}", flush=True)


if __name__ == "__main__":
    main()
