#!/usr/bin/env python3
"""Pre-commit guard: refuse to commit media that is not confirmed public domain.

Checks every staged file under media/:
  - files under media/local/ must never be staged (they are git-ignored; this catches `git add -f`)
  - files under media/public/ must be listed in assets/manifest.jsonl with a commit-eligible
    pd_basis and pd_evidence
  - no staged file may exceed 95 MB (GitHub's hard limit is 100 MB)
Install:  git config core.hooksPath .githooks
Usage: python3 scripts/check_public_media.py [--all]   (--all: every tracked file, as CI runs it)
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_assets import COMMIT_BASES  # noqa: E402

# --all (CI, GOAL-5 A2): check every tracked file instead of the staged ones
ALL = "--all" in sys.argv[1:]
cmd = ["git", "ls-files"] if ALL else ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"]
staged = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, check=True).stdout.splitlines()
manifest = {}
mpath = ROOT / "assets/manifest.jsonl"
if mpath.exists():
    for line in mpath.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("local_path"):
                manifest[r["local_path"]] = r

problems = []
for f in staged:
    p = ROOT / f
    if p.exists() and p.stat().st_size > 95 * 1024 * 1024:
        problems.append(f"{f}: larger than 95 MB")
    if f.startswith("media/local/"):
        problems.append(f"{f}: media/local/ is for non-public-domain working copies and must not be committed")
    elif f.startswith("media/public/") and not f.endswith(".gitkeep"):
        r = manifest.get(f)
        if not r:
            problems.append(f"{f}: not in assets/manifest.jsonl")
        elif r.get("pd_basis") not in COMMIT_BASES or not r.get("pd_evidence"):
            problems.append(f"{f}: pd_basis {r.get('pd_basis')!r} with evidence {bool(r.get('pd_evidence'))} is not commit-eligible")

if problems:
    print("Refusing to commit media that is not confirmed public domain:\n  " + "\n  ".join(problems))
    sys.exit(1)
if ALL:
    print(f"public media check: {len(staged)} tracked files, "
          f"{sum(f.startswith('media/public/') for f in staged)} under media/public, 0 problems")
