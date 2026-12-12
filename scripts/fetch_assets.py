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
import shutil
import subprocess
import sys
import time
import urllib.parse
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
PUBLIC_MAX_BYTES = 50 * 1024 * 1024
PDF_PUBLIC_MAX = 15 * 1024 * 1024    # bulk reference PDFs (whole volumes) stay local; extract what we need   # GitHub warns above 50 MB and blocks above 100 MB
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
    return r.get("pd_basis") in COMMIT_BASES and bool(r.get("pd_evidence")) and not r.get("keep_local")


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
    """Download with curl (follows redirects, uses the system's certificates, retries)."""
    host = urllib.parse.urlparse(url).netloc
    polite(host)
    cmd = ["curl", "-sS", "-L", "--fail", "--http1.1", "--retry", "4", "--retry-delay", "10",
           "--max-filesize", str(HARD_MAX_BYTES), "--connect-timeout", "15",
           "-A", UA, "-o", str(dest_tmp), "-w", "%{content_type}", url]
    if os.environ.get("FETCH_MAX_TIME"):  # per-file wall-clock limit, for time-boxed sandboxes
        cmd[1:1] = ["--max-time", os.environ["FETCH_MAX_TIME"]]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"curl exit {p.returncode}: {p.stderr.strip()[:200]}")
    ctype = p.stdout.strip()
    if not ctype.startswith(ALLOWED_TYPES):
        with open(dest_tmp, "rb") as f:
            head = f.read(512).lstrip().lower()
        if head.startswith((b"<!doctype html", b"<html")) or "text/html" in ctype:
            raise ValueError(f"got an HTML page ({ctype!r}), not a file")
    h = hashlib.sha256()
    with open(dest_tmp, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return ctype, Path(dest_tmp).stat().st_size, h.hexdigest()


def resolve_loc(page_url):
    """Find the largest image file for a loc.gov item page through its documented JSON view (?fo=json)."""
    base = page_url.split("?")[0].rstrip("/") + "/"
    polite("www.loc.gov")
    p = subprocess.run(["curl", "-sS", "-L", "--fail", "-A", UA, base + "?fo=json"], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"LOC JSON fetch failed: {p.stderr.strip()[:200]}")
    data = json.loads(p.stdout)
    best = (0, None)
    for res in data.get("resources") or []:
        for group in res.get("files") or []:
            for f in group if isinstance(group, list) else [group]:
                mt, url = f.get("mimetype", ""), f.get("url")
                if url and mt in ("image/tiff", "image/jpeg", "image/jp2"):
                    size = (f.get("width") or 0) * (f.get("height") or 0) or f.get("size") or 0
                    if mt == "image/tiff":
                        size += 1  # prefer the TIFF master when sizes tie
                    if size > best[0]:
                        best = (size, url)
    if not best[1]:
        urls = [u for u in (data.get("item", {}).get("image_url") or []) if u]
        if urls:
            best = (1, urls[-1].split("#")[0])
    if not best[1]:
        raise ValueError("no image file listed in the LOC JSON")
    return best[1]


def make_derivative(src, dest):
    """JPEG with long edge at most 6000 px. Tries Pillow, then macOS sips (which reads JP2/TIFF)."""
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(src) as im:
            im.thumbnail((6000, 6000))
            im.convert("RGB").save(dest, "JPEG", quality=90)
        return True
    except Exception:  # noqa: BLE001  (no Pillow, or no JP2 support)
        pass
    if shutil.which("sips"):
        p = subprocess.run(["sips", "-Z", "6000", "-s", "format", "jpeg", "-s", "formatOptions", "90",
                            str(src), "--out", str(dest)], capture_output=True)
        return p.returncode == 0 and Path(dest).exists()
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--area")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--retry-errors", action="store_true")
    ap.add_argument("--no-derivatives", action="store_true", help="skip making JPEG derivatives")
    a = ap.parse_args()
    recs = load()
    todo = [r for r in recs if (r.get("download_url") or r.get("resolve") == "loc") and not r.get("sha256") and not r.get("fetch_skip")
            and (a.retry_errors or not r.get("fetch_error"))
            and (not a.area or r.get("area") == a.area)]
    if a.limit:
        todo = todo[: a.limit]
    print(f"{len(todo)} assets to fetch ({sum(map(commit_eligible, todo))} public-domain)")
    for i, r in enumerate(todo, 1):
        public = commit_eligible(r)
        area = r.get("area") or "misc"
        where = f"media/{'public' if public else 'local'}/{area}"
        print(f"[{i}/{len(todo)}] {r['asset_id']} -> {where}  {r.get('download_url') or 'resolve via ' + r['source_page_url']}")
        if a.dry_run:
            continue
        if not r.get("download_url"):
            try:
                r["download_url"] = resolve_loc(r["source_page_url"])
                r["resolved_from"] = "loc ?fo=json"
            except Exception as e:  # noqa: BLE001
                r["fetch_error"] = f"resolve: {type(e).__name__}: {e}"[:300]
                print("   error:", r["fetch_error"])
                save(recs)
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
        if public and ext_for(r, ctype) == ".pdf" and n > PDF_PUBLIC_MAX:
            public = False
            r["keep_local"] = True
            d = ROOT / "media/local" / area
            d.mkdir(parents=True, exist_ok=True)
            final = d / final.name
            os.replace(tmp, final)
        elif public and n > PUBLIC_MAX_BYTES:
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
    if not a.dry_run and not a.no_derivatives:
        import make_derivatives  # JP2/TIFF and very large images: commit a JPEG, keep the master local
        make_derivatives.main()
    print("done")


if __name__ == "__main__":
    sys.exit(main())
