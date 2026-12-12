# Colorado Springs Gazette on the Internet Archive

**Find (2026-12-12).** The Internet Archive holds the *Colorado Springs Gazette* as one item per issue: collection `newspaperarchive-colorado-springs-gazette`, ids `colorado-springs-gazette-YYYY-MM-DD`. Coverage is roughly 1873–1896, 1900–1915 (thin in 1885, 1897 and 1904), then 1962–1969 and a few 1970s issues. Issues before 1931 are public domain. Full-text search works through the IA FTS API with `collection:newspaperarchive-colorado-springs-gazette`; see `research/harvest/ia-fts/`.

**`gazette-hits.csv`** has 7,591 hits for 25 search terms (street railway, Rapid Transit, Interurban, car barn, Stratton Park, Roswell, Knob Hill, double track, horse cars, incline, cog road, depots, Midland Terminal, Short Line, time card, and others). Each row has the date, term, issue link, and the matched snippet with the hit marked «like this». Snippets are given only for pre-1931 issues; post-1930 rows carry the link alone.

Searches returned at most 400–600 hits per term, so broad terms such as "street car", "Union depot" and "Short Line" are capped; narrow them by year to get the rest.

**Not yet done:** reading the hits into dated events for the track maps and chronology. The richest terms for that are "double track", "horse cars", "car barn", "power house", "Knob Hill", "Roswell" and "Stratton Park".
