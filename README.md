# Colorado Springs Passenger Rail: A Visual History

Sources for a visual history of passenger rail service in Colorado Springs, Colorado City and Manitou Springs. It covers every mode, from the Denver & Rio Grande's arrival in 1871 to the last regularly scheduled passenger service:

- Intercity steam and diesel railroads: D&RG/D&RGW, Santa Fe, Rock Island, Colorado & Southern / Fort Worth & Denver
- Mountain railroads: Colorado Midland, Midland Terminal, and the Colorado Springs & Cripple Creek District "Short Line"
- Horsecars, streetcars and the Colorado Springs & Interurban Railway (1887–1932)
- The Manitou Incline, the Pikes Peak cog railway and other inclines
- Stations, shops and infrastructure
- People and urban context

## Key documents

- `FINDINGS.md`: what is established so far, conflicts between sources, and open questions
- `MODELING.md`: drawings and dimensions available for 3D work, and where the rest are held
- `LEGWORK.md, GAPS.md`: a checklist of in-person visits, requests and manual searches that only a person can do

## Phase 1: Source gathering (current)

This phase catalogs sources. It stores only URLs and metadata; no images or documents have been downloaded yet.

| Path | Contents |
|---|---|
| `research/NN-*.md` | Notes for each area: overview, dated timeline with confidence levels, entities, conflicts between sources, and notes for reconstruction work |
| `catalog/NN-*.jsonl` | Source records for each area (schema in `SCHEMA.md`) |
| `catalog/all-sources.jsonl` | Merged and deduplicated catalog, built by `scripts/merge_catalog.py` |
| `catalog/all-sources.csv` | The same catalog as CSV, for opening in a spreadsheet |
| `research/00-master-timeline.md` | All area timelines merged and sorted by date |
| `scripts/` | Merge, dedupe and link-check tools |
| `media/` | Reserved for downloaded material in a later phase. Record each file's rights before adding it |
| `AGENT_BRIEF.md` | The brief the research agents worked from |

## Media: what gets committed

| Path | In git? | What goes there |
|---|---|---|
| `media/public/<area>/` | **yes** | Files confirmed public domain (see the bases below): JPEG derivatives for images, original PDFs up to 15 MB (whole-volume reference PDFs stay in media/local/ with `keep_local`) |
| `media/local/<area>/` | no (ignored) | Local working copies of everything else: permission-required, reference-only, unknown, CC BY-NC |
| `media/local/pd-masters/` | no (ignored) | Full-resolution public-domain masters: every JP2/TIFF, plus any other image over 8 MB. A JPEG derivative (quality 85, long edge 6000 px; about 2.5 MB per Sanborn sheet) is committed in `media/public/` in its place. Run `scripts/make_derivatives.py`, which `fetch_assets.py` also calls automatically |
| `assets/manifest.jsonl` | **yes** | One record per downloaded file, committed or not: source page, download URL, holder, creator, dates, rights statement, PD basis and evidence, sha256, size, local path |
| `assets/candidates/` | **yes** | File URLs found by research, waiting to be merged into the manifest |

A file is committed only if its manifest record has a `pd_basis` from this list, plus `pd_evidence` quoting the page that supports it:

- `us-federal-gov-work`: HABS/HAER, USGS, NPS, NARA
- `published-before-1931`: published in the US before 1931, which makes it public domain as of 2026
- `cc0`
- `public-domain-mark`
- `loc-no-known-restrictions`: the Library of Congress rights statement "No known restrictions on publication"

Old but unpublished photographs, and items labeled "copyright not evaluated" (CNE) or "educational use only", stay local until a person reviews them. So do CC BY / BY-SA items: they could be committed with attribution, but they are not public domain.

A pre-commit hook (`.githooks/pre-commit`, running `scripts/check_public_media.py`) blocks commits of anything under `media/` that the manifest doesn't support, and any file over 95 MB. Enable it after cloning:

```sh
git config core.hooksPath .githooks
```

Because the manifest records every file's source URL and sha256, the ignored local copies can be rebuilt on another machine:

```sh
python3 scripts/fetch_assets.py            # downloads whatever is missing
python3 scripts/fetch_assets.py --dry-run
```

## Provenance and usage tiers

Every catalog record carries provenance fields (creator, creation and publication dates, holder, call number, rights statement and URL, credit line) and a `usage_tier`:

| Tier | Meaning | What we can do |
|---|---|---|
| `include` | Public domain, CC0, "No known restrictions", a reuse-permitting CC license, a US government work, or published in the US before 1931 | Reproduce it in the project, with credit |
| `include-with-permission` | Probably reusable, but the holder asks for permission or a fee, or the license is non-commercial | Request permission, or use under the license terms |
| `reference-only` | In copyright, or rights reserved | Cite, summarize, or briefly quote it, and link to it |
| `unknown` | Rights or date not established | Research further before using |

`scripts/merge_catalog.py` writes `catalog/rights-review.csv`, which lists records whose tier looks inconsistent with their dates or rights statement. Examples: a work published before 1931 marked reference-only, or an `include` record with no open license.

The tiers are a working heuristic, not legal advice. Unpublished photos and negatives follow different rules from published works (in the US, life of the author plus 70 years, or 120 years from creation if the author is unknown). For those, and for anything going into a commercial product, confirm with the holder first.

## Caveats

- AI research agents compiled this first pass. Treat each claim's `Confidence` as a starting point, and check high-stakes facts against the primary source before using them.
- Rights vary. Many PPLD and DPL items are marked for educational use only (`InC-EDU`). Library of Congress and Detroit Publishing items are mostly unrestricted. Check each item before republishing it.

## Rebuild the merged catalog

```sh
python3 scripts/merge_catalog.py
```
