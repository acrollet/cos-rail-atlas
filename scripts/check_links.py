#!/usr/bin/env python3
"""Check every URL in catalog/all-sources.jsonl with a HEAD request (falling back to GET)
and write the results to catalog/link-check.csv. Run it on a machine with open internet.
Some sites refuse automated requests; a 403 there doesn't mean the link is dead."""
import concurrent.futures as cf
import csv
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (cos-passenger-rail-history link check)"}


def check(url: str):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return url, r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == "GET":
                return url, e.code, ""
        except Exception as e:  # noqa: BLE001
            if method == "GET":
                return url, f"error: {type(e).__name__}", ""
    return url, "unknown", ""


def main() -> None:
    urls = sorted({json.loads(l)["url"] for l in (ROOT / "catalog/all-sources.jsonl").open() if l.strip() and json.loads(l).get("url")})
    with cf.ThreadPoolExecutor(8) as ex, (ROOT / "catalog/link-check.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["url", "status", "final_url"])
        for row in ex.map(check, urls):
            w.writerow(row)
            print(*row, sep="\t")


if __name__ == "__main__":
    main()
