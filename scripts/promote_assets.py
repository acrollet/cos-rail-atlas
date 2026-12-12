#!/usr/bin/env python3
"""Promote selected keep_local public-domain assets to media/public as JPEG derivatives.

Reads asset ids (one per line, '#' comments allowed) from assets/promotions.txt or argv.
For each id whose record is commit-eligible apart from keep_local:
  - clears keep_local (in the manifest and in its candidate file)
  - moves the master to media/local/pd-masters/<area>/ (git-ignored)
  - writes a JPEG derivative (same settings as make_derivatives.py) to media/public/<area>/<asset_id>.jpg
Usage: python3 scripts/promote_assets.py [--limit N] [ids...]
"""
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_assets import load, save, COMMIT_BASES  # noqa: E402
from make_derivatives import make, sha, QUALITY, LONG_EDGE  # noqa: E402

def wanted():
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
    if args:
        return args
    out = []
    for line in (ROOT / "assets/promotions.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            out.append(line)
    return out

def fix_candidates(ids):
    for f in (ROOT / "assets/candidates").glob("*.jsonl"):
        lines, changed = f.read_text().splitlines(), False
        for i, l in enumerate(lines):
            if not l.strip():
                continue
            r = json.loads(l)
            if r.get("asset_id") in ids and r.get("keep_local"):
                r["keep_local"] = False
                lines[i] = json.dumps(r, ensure_ascii=False)
                changed = True
        if changed:
            f.write_text("\n".join(lines) + "\n")

def main():
    ids = wanted()
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    recs = load()
    by = {r["asset_id"]: r for r in recs}
    missing = [i for i in ids if i not in by]
    if missing:
        print("unknown ids:", missing)
    done = 0
    for aid in ids:
        r = by.get(aid)
        if not r:
            continue
        if r.get("pd_basis") not in COMMIT_BASES or not r.get("pd_evidence"):
            print("not eligible:", aid); continue
        if r.get("committed") and str(r.get("local_path", "")).startswith("media/public/"):
            continue
        src = ROOT / r["local_path"]
        if not src.exists():
            print("missing file:", aid, src); continue
        area = r.get("area") or "misc"
        master = ROOT / "media/local/pd-masters" / area / src.name
        dest = ROOT / "media/public" / area / f"{aid}.jpg"
        dest.parent.mkdir(parents=True, exist_ok=True); master.parent.mkdir(parents=True, exist_ok=True)
        make(src, dest.with_suffix(".jpg.part")); os.replace(dest.with_suffix(".jpg.part"), dest)
        os.replace(src, master)
        r.update(keep_local=False, committed=True, master_path=str(master.relative_to(ROOT)),
                 local_path=str(dest.relative_to(ROOT)),
                 derivative=f"JPEG q{QUALITY}, long edge <= {LONG_EDGE} px, from master_path",
                 derivative_sha256=sha(dest), derivative_bytes=dest.stat().st_size,
                 promoted="rail-site sheet / small edition (see research/11)")
        save(recs); done += 1
        print("promoted", aid, dest.stat().st_size // 1024, "KB", flush=True)
        if limit and done >= limit:
            break
    fix_candidates(set(ids))
    left = [i for i in ids if i in by and not str(by[i].get("local_path", "")).startswith("media/public/")]
    print(f"done {done}; remaining {len(left)}")

if __name__ == "__main__":
    main()
