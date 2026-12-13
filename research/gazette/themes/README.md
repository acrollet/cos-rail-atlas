# Gazette theme mining (2026-12-12)

The OCR text of all 3,995 Gazette issues that matched the 25 search terms (1873–1915) was downloaded to `media/local/work/gazette-text/` (local; about 900 MB). Each issue was scored on four themes, and the passages from the 60–80 highest-scoring issues per theme were sent to sub-agents, which extracted dated facts:

| File | Theme | Records |
|---|---|---|
| `1-lines.csv` | line openings, extensions, franchises, loops, abandonments | 67 |
| `2-service.csv` | schedules, fares, transfers, employees, wages, accidents | 41 |
| `3-depots.csv` | steam-railroad depots, trains, cog and incline | 92 |
| `4-finance.csv` | ridership, earnings, finance | 16 |

**Checks.**
- `quote_in_ocr`: an automatic check of whether the agent's quoted phrase appears in that issue's OCR. Values: yes (166), approx (30), no (19).
- "no" usually means the same advertisement ran on several dates and was assigned the wrong one, or the agent tidied up the OCR wording. Treat those records as low confidence.
- `page_check`: the result of checking the record against the page scan.

The 1-lines records are also in `research/track-events/123-gazette-theme-lines.csv`, merged into all-track-events.

**Pass 2 (same day).** `1-lines-pass2.csv` (61 records) covers all 185 remaining issues with streetcar and construction matches. `3-depots-pass2.csv` (160 records) covers the next 124 depot and train issues, with ads repeated across days removed. Line records are in `research/track-events/124-gazette-theme-lines-pass2.csv`.

**Coverage.** Pass 1 read only the top-scoring issues; pass 2 used up the lines material. The finance theme mostly turned up stock tables and wire news, and the service theme mostly insurance ads. A second pass with stricter filters would find more, but returns are falling.

**One correction:** the 1910 gross receipts in the company's 1911 "Where the Money Goes" ad are **$445,826**; the OCR read 415,826.
