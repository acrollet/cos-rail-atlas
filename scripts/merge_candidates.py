#!/usr/bin/env python3
"""Merge assets/candidates/*.jsonl into assets/manifest.jsonl.

- Dedupes by download_url, keeping existing manifest records and their download state.
- Validates pd_basis: unknown values become null. A pd_basis without pd_evidence is kept, but
  the file is not commit-eligible (fetch_assets.py requires both).
- Prints a summary: how many assets are commit-eligible and how many will be local only.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_assets import COMMIT_BASES, MANIFEST, commit_eligible  # noqa: E402


IA_NODE = re.compile(r"^https?://(?:ia\d+\.us|dn\d+\.\w+)\.archive\.org/(?:\d+/)?items/([^/]+)/(.+)$")


def stable_ia(u):
    """Internet Archive storage-node URLs (ia803406.us.archive.org/...) change over time; use archive.org/download/<id>/<file>."""
    m = IA_NODE.match(u or "")
    return f"https://archive.org/download/{m.group(1)}/{m.group(2)}" if m else u


def key(u):
    return re.sub(r"^https?://", "", (u or "").strip()).rstrip("/").lower()


def main():
    manifest = [json.loads(l) for l in MANIFEST.read_text().splitlines() if l.strip()] if MANIFEST.exists() else []
    for r in manifest:  # fix existing records too; retry ones that failed on a node URL
        if r.get("download_url") and stable_ia(r["download_url"]) != r["download_url"] and not r.get("sha256"):
            r["download_url"] = stable_ia(r["download_url"])
            r.pop("fetch_error", None)
    seen = {key(r.get("download_url") or r.get("source_page_url")) for r in manifest}
    ids = {r["asset_id"] for r in manifest}
    added, bad = 0, 0
    for path in sorted((ROOT / "assets/candidates").glob("*.jsonl")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                print(f"skip {path.name}:{n}: bad JSON", file=sys.stderr)
                continue
            if r.get("download_url"):
                r["download_url"] = stable_ia(r["download_url"])
            u = r.get("download_url")
            if not u and r.get("resolve") == "loc" and "loc.gov/" in (r.get("source_page_url") or ""):
                u = r["source_page_url"]  # resolved to a file at fetch time; dedupe on the page URL
            elif not u or not u.startswith(("http://", "https://")):
                bad += 1
                continue
            if key(u) in seen:
                continue
            if r.get("pd_basis") not in COMMIT_BASES:
                r["pd_basis"] = None
            aid = r.get("asset_id") or f"{path.stem}-{n:04d}"
            while aid in ids:
                aid += "x"
            r["asset_id"] = re.sub(r"[^A-Za-z0-9._-]", "-", aid)
            r.setdefault("area", path.stem.split("-", 1)[-1])
            r["candidate_file"] = path.name
            manifest.append(r)
            seen.add(key(u))
            ids.add(r["asset_id"])
            added += 1
    MANIFEST.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in manifest), encoding="utf-8")
    elig = sum(map(commit_eligible, manifest))
    print(f"manifest: {len(manifest)} assets (+{added} new, {bad} skipped); "
          f"{elig} public-domain (will be committed), {len(manifest) - elig} local-only")
    print("by basis:", dict(Counter(r.get("pd_basis") for r in manifest)))
    print("by host:", dict(Counter(re.sub(r'^https?://([^/]+).*', r'\1', r.get('download_url') or r['source_page_url'])
                                   for r in manifest).most_common(10)))


if __name__ == "__main__":
    main()
