#!/usr/bin/env python3
"""Merge catalog/NN-*.jsonl files into catalog/all-sources.{jsonl,csv}, and merge the
per-area research timelines into research/00-master-timeline.md.

Records are deduplicated by normalized URL; the `area` values of duplicates are combined.
Bad lines are reported and skipped. Standard library only.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "catalog"
RES = ROOT / "research"
FIELDS = ["id", "title", "url", "holder", "type", "subjects", "date_start", "date_end",
          "usage_tier", "usage_basis", "rights_statement", "rights_url", "credit_line", "rights",
          "creator", "creator_death_year", "date_created", "published", "first_publication_year",
          "original_holder", "call_number",
          "access", "item_count_est", "reconstruction_value", "notes", "area"]
PD_CUTOFF = 1931  # US: works published before this year are public domain as of 2026
OPEN_MARKS = re.compile(r"public domain|no known restrictions|cc0|cc by(?!-nc)|creative commons attribution(?! non)", re.I)


def year(v):
    m = re.search(r"\d{4}", str(v or ""))
    return int(m.group()) if m else None


def rights_flags(r: dict) -> list[str]:
    """Return reasons a human should double-check this record's usage_tier."""
    flags = []
    tier = (r.get("usage_tier") or "unknown").lower()
    stmt = f"{r.get('rights_statement') or ''} {r.get('rights') or ''}"
    pub = str(r.get("published")).lower() == "true"
    py = year(r.get("first_publication_year")) or (year(r.get("date_created")) if pub else None)
    if tier == "unknown":
        flags.append("no tier")
    if tier == "include" and not OPEN_MARKS.search(stmt) and not (pub and py and py < PD_CUTOFF):
        flags.append("include without an open-license statement or pre-1931 publication")
    if tier == "reference-only" and pub and py and py < PD_CUTOFF:
        flags.append(f"published {py}, so likely public domain: could be include")
    if tier in ("include", "include-with-permission") and not r.get("credit_line"):
        flags.append("no credit line recorded")
    return flags


def write_rights_review(recs: list[dict]) -> None:
    from collections import Counter
    tiers = Counter((r.get("usage_tier") or "unknown") for r in recs)
    with (CAT / "rights-review.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "title", "url", "holder", "usage_tier", "rights_statement", "flags"])
        n = 0
        for r in recs:
            fl = rights_flags(r)
            if fl:
                n += 1
                w.writerow([r.get("id"), r.get("title"), r.get("url"), r.get("holder"),
                            r.get("usage_tier"), r.get("rights_statement"), "; ".join(fl)])
    print("usage tiers: " + ", ".join(f"{k}={v}" for k, v in tiers.most_common()))
    print(f"rights-review.csv: {n} records flagged for a human check")


def norm_url(u: str) -> str:
    u = (u or "").strip()
    u = re.sub(r"^https?://(www\.)?", "", u, flags=re.I)
    return u.rstrip("/").lower()


def merge_catalog() -> None:
    merged: dict[str, dict] = {}
    bad = 0
    for path in sorted(CAT.glob("[0-9][0-9]-*.jsonl")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                bad += 1
                print(f"skip {path.name}:{n}: {e}", file=sys.stderr)
                continue
            key = norm_url(rec.get("url", "")) or f"nourl:{rec.get('id')}"
            areas = set(filter(None, str(rec.get("area") or path.stem.split("-", 1)[1]).split(";")))
            if key in merged:
                old = merged[key]
                old_areas = set(str(old.get("area") or "").split(";")) - {""}
                old["area"] = ";".join(sorted(old_areas | areas))
                old["subjects"] = sorted(set(old.get("subjects") or []) | set(rec.get("subjects") or []))
                for k, v in rec.items():
                    if old.get(k) in (None, "", "unknown") and v not in (None, ""):
                        old[k] = v
            else:
                rec["area"] = ";".join(sorted(areas))
                merged[key] = rec
    recs = sorted(merged.values(), key=lambda r: (str(r.get("area")), str(r.get("date_start") or ""), str(r.get("title"))))
    with (CAT / "all-sources.jsonl").open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (CAT / "all-sources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in recs:
            row = dict(r)
            row["subjects"] = "; ".join(r.get("subjects") or [])
            w.writerow(row)
    print(f"catalog: {len(recs)} unique records, {bad} bad lines skipped")
    write_rights_review(recs)


ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")


def sort_key(date: str) -> str:
    m = re.search(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", date)
    return "".join((m.group(1), m.group(2) or "00", m.group(3) or "00")) if m else "9999"


def merge_timelines() -> None:
    rows = []
    for path in sorted(RES.glob("[0-9][0-9]-*.md")):
        if path.name.startswith("00-"):
            continue
        area = path.stem.split("-", 1)[1]
        in_tl = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                in_tl = line.lower().startswith("## timeline")
                continue
            m = ROW.match(line) if in_tl else None
            if not m or m.group(1).lower() == "date" or set(m.group(1)) <= set("-: "):
                continue
            rows.append((sort_key(m.group(1)), m.group(1), m.group(2), area, m.group(3), m.group(4)))
    rows.sort(key=lambda r: (r[0], r[3]))
    out = ["# Master timeline", "",
           "Generated by `scripts/merge_catalog.py` from the per-area research notes. Do not edit by hand.", "",
           "| Date | Event | Area | Source | Confidence |", "|---|---|---|---|---|"]
    out += [f"| {d} | {e} | {a} | {s} | {c} |" for _, d, e, a, s, c in rows]
    (RES / "00-master-timeline.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"timeline: {len(rows)} events")


DATA_FIELDS = ["series", "place", "year", "value", "unit", "source_url", "source_page_or_table", "notes"]


def merge_data() -> None:
    """Combine research/data/NN-*.csv into research/data/all-series.csv, sorted by series, place and year."""
    ddir = RES / "data"
    if not ddir.exists():
        return
    rows = []
    for path in sorted(ddir.glob("[0-9][0-9]-*.csv")):
        with path.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("value") in (None, ""):
                    continue
                r = {k: (r.get(k) or "").strip() for k in DATA_FIELDS}
                r["file"] = path.name
                rows.append(r)
    rows.sort(key=lambda r: (r["series"], r["place"], r["year"]))
    with (ddir / "all-series.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=DATA_FIELDS + ["file"])
        w.writeheader()
        w.writerows(rows)
    print(f"data: {len(rows)} values in {len({r['series'] for r in rows})} series")


if __name__ == "__main__":
    merge_catalog()
    merge_timelines()
    merge_data()
