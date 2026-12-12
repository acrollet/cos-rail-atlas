#!/usr/bin/env python3
"""Replace large or non-JPEG public-domain images in media/public/ with web-friendly JPEG derivatives.

For each committed image whose format is JP2/TIFF/PNG/BMP, or which is larger than DERIVE_ABOVE_BYTES:
  - the original (master) moves to media/local/pd-masters/<area>/ (git-ignored, kept for full-res work)
  - a JPEG (long edge <= LONG_EDGE px, quality QUALITY) is written to media/public/<area>/<asset_id>.jpg
  - the manifest records master_path, master sha256 (kept in `sha256`), derivative_sha256 and the new local_path
PDFs and other non-image files are left alone. Requires Pillow (with JPEG 2000 support for .jp2).
Usage: python3 scripts/make_derivatives.py [--dry-run]
"""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_assets import MANIFEST, load, save  # noqa: E402

LONG_EDGE = 6000
QUALITY = 85
DERIVE_EXT = {".jp2", ".j2k", ".tif", ".tiff"}  # always; other images only when large
DERIVE_ABOVE_BYTES = 8 * 1024 * 1024


def needs_derivative(r):
    p = r.get("local_path") or ""
    if not r.get("committed") or not p.startswith("media/public/") or r.get("master_path"):
        return False
    ext = Path(p).suffix.lower()
    if not (r.get("content_type") or "").startswith("image/") and ext not in DERIVE_EXT:
        return False
    return ext in DERIVE_EXT or (r.get("bytes") or 0) > DERIVE_ABOVE_BYTES


def make(src, dest):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail((LONG_EDGE, LONG_EDGE), Image.LANCZOS)
        im.save(dest, "JPEG", quality=QUALITY, progressive=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()


def main():
    dry = "--dry-run" in sys.argv
    recs = load()
    todo = [r for r in recs if needs_derivative(r)]
    if "--limit" in sys.argv:
        todo = todo[: int(sys.argv[sys.argv.index("--limit") + 1])]
    print(f"{len(todo)} images to convert")
    for i, r in enumerate(todo, 1):
        src = ROOT / r["local_path"]
        master = ROOT / "media/local/pd-masters" / (r.get("area") or "misc") / src.name
        dest = src.with_name(f"{r['asset_id']}.jpg")
        print(f"[{i}/{len(todo)}] {r['local_path']} -> {dest.relative_to(ROOT)}")
        if dry or not src.exists():
            continue
        master.parent.mkdir(parents=True, exist_ok=True)
        make(src, dest.with_suffix(".jpg.part"))
        os.replace(dest.with_suffix(".jpg.part"), dest)
        os.replace(src, master)
        r.update(master_path=str(master.relative_to(ROOT)), local_path=str(dest.relative_to(ROOT)),
                 derivative=f"JPEG q{QUALITY}, long edge <= {LONG_EDGE} px, from master_path",
                 derivative_sha256=sha(dest), derivative_bytes=dest.stat().st_size)
        save(recs)
    print("done")


if __name__ == "__main__":
    main()
