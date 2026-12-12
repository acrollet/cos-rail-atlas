#!/usr/bin/env python3
"""Download the files listed in assets/manifest.jsonl.

Each asset goes to one of two places:
  media/public/<area>/<asset_id>.<ext>   committed to git: confirmed public domain (see COMMIT_BASES)
  media/local/<area>/<asset_id>.<ext>    git-ignored local working copy: everything else

Public-domain files larger than PUBLIC_MAX_BYTES go to media/local/pd-masters/. If Pillow is
installed, a JPEG derivative (at most 6000 px on the long edge) is committed in their place.

The script fills in sha256, bytes, content_type, local_path, committed and fetched_at in the
manifest, and skips assets already downloaded. Standard library only; Pillow is optional.

Usage:
  python3 scripts/fetch_assets.py              # fetch everything that is missing
  python3 scripts/fetch_assets.py --dry-run    # show what would be fetched, and where
  python3 scripts/fetch_assets.py --area streetcars --limit 20
"""
import argparse
import hashlib
import json
import mimetypes
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "assets" / "manifest.jsonl"
COMMIT_BASES = {  # pd_basis values that make a file eligible to commit (needs pd_evidence too)
    "us-federal-gov-work",        # HABS/HAER/HALS, USGS, NPS, NARA federal records
    "published-before-1931",      # published in the US before 1931 (PD as of 2026)
    "cc0",
    "public-domain-mark",         # holder applied a PD mark or label
    "loc-no-known-restrictions",  # Library of Congress "No known restrictions on publication"
}
PUBLIC_MAX_BYTES = 50 * 1024 * 1024   # GitHub warns above 50 MB and blocks above 100 MB
HARD_MAX_BYTES = 1024 * 1024 * 1024
HOST_DELAY_S = 2.0                    # be polite to archives
UA = "cos-passenger-rail-history/0.1 (personal research; contact via GitHub)"
ALLOWED_TYPES = ("image/", "application/pdf", "video/", "audio/", "application/octet-stream")


def load():
    return [json.loads(l) for l in MANIFEST.read_text(encoding="utf-8").splitlines() if l.strip()]


def save(recs):
    tmp = MANIFEST.with_suffix(".jsonl.tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    tmp.replace(MANIFEST)


def commit_eligible(r):
    return r.get("pd_basis") in COMMIT_BASES and bool(r.get("pd_evidence"))


def ext_for(r, content_type):
    path_ext = Path(urllib.parse.urlparse(r["download_url"]).path).suffix.lower()
    if path_ext and len(path_ext) <= 5:
        return path_ext
    return mimetypes.guess_extension((content_type or "").split(";")[0].strip()) or ".bin"


_last = {}


def polite(host):
    wait = HOST_DELAY_S - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()


def download(url, dest_tmp):
    host = urllib.parse.urlparse(url).netloc
    polite(host)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    h = hashlib.sha256()
    n = 0
    with urllib.request.urlopen(req, timeout=120) as resp:
        ctype = resp.headers.get("Content-Type", "")
        if not ctype.startswith(ALLOWED_TYPES):
            raise ValueError(f"unexpected content type {ctype!r} (probably an HTML page, not a file)")
        with open(dest_tmp, "wb") as f:
            while chunk := resp.read(1 << 20):
                n += len(chunk)
                if n > HARD_MAX_BYTES:
                    raise ValueError("file larger than 1 GB; download it by hand")
                h.update(chunk)
                f.write(chunk)
    return ctype, n, h.hexdigest()


def make_derivative(src, dest):
    try:
        from PIL import Image
    except ImportError:
        return False
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(src) as im:
        im.thumbnail((6000, 6000))
        im.convert("RGB").save(dest, "JPEG", quality=90)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--area")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--retry-errors", action="store_true")
    a = ap.parse_args()
    recs = load()
    todo = [r for r in recs if r.get("download_url") and not r.get("sha256")
            and (a.retry_errors or not r.get("fetch_error"))
            and (not a.area or r.get("area") == a.area)]
    if a.limit:
        todo = todo[: a.limit]
    print(f"{len(todo)} assets to fetch ({sum(map(commit_eligible, todo))} public-domain)")
    for i, r in enumerate(todo, 1):
        public = commit_eligible(r)
        area = r.get("area") or "misc"
        where = f"media/{'public' if public else 'local'}/{area}"
        print(f"[{i}/{len(todo)}] {r['asset_id']} -> {where}  {r['download_url']}")
        if a.dry_run:
            continue
        d = ROOT / where
        d.mkdir(parents=True, exist_ok=True)
        tmp = d / f"{r['asset_id']}.part"
        try:
            ctype, n, sha = download(r["download_url"], tmp)
        except Exception as e:  # noqa: BLE001
            r["fetch_error"] = f"{type(e).__name__}: {e}"[:300]
            print("   error:", r["fetch_error"])
            tmp.unlink(missing_ok=True)
            save(recs)
            continue
        final = d / f"{r['asset_id']}{ext_for(r, ctype)}"
        if public and n > PUBLIC_MAX_BYTES:
            master_dir = ROOT / "media/local/pd-masters" / area
            master_dir.mkdir(parents=True, exist_ok=True)
            master = master_dir / final.name
            os.replace(tmp, master)
            r["master_path"] = str(master.relative_to(ROOT))
            deriv = d / f"{r['asset_id']}.jpg"
            if ctype.startswith("image/") and make_derivative(master, deriv):
                final = deriv
                r["derivative"] = "JPEG, long edge at most 6000 px, from master_path"
            else:
                final = master
                public = False
        else:
            os.replace(tmp, final)
        r.update(local_path=str(final.relative_to(ROOT)), committed=public, sha256=sha, bytes=n,
                 content_type=ctype, fetch_error=None,
                 fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        save(recs)
    print("done")


if __name__ == "__main__":
    sys.exit(main())
