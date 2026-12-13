# Reading street presence on period maps

You are checking whether a modern street existed on old maps. Each image in /home/claude/b3/sheets/ is one item:
- The title line names the item, the street, and either its subdivision plat year or "undated".
- Top row: crops of period maps over the same area, labelled (1893 topo, 1895 Davis & Hennigar if present, 1909 topo, 1942 topo, 1951 topo).
- Bottom row: the same crops with today's street drawn in magenta, so you know where to look.

For each panel, decide whether that map draws a road or street where the magenta line is (along most of its length):
- `yes`: the map draws a road/street along the magenta line (double line, single line or dashed track).
- `no`: the map draws neighbouring streets or roads nearby, or clearly shows open ground there, but nothing along the magenta line.
- `unclear`: the area is a solid built-up tint with no streets drawn (the 1942 map does this for the city), lettering covers it, it is off the map, or you honestly cannot tell. Do NOT guess.

Rules: look at each image yourself. Judge only what is drawn. A railroad (line with cross ties) is not a street. Be conservative: if in doubt, `unclear`.

Output: write a CSV file with header `item,edition,drawn,note` and one row per panel (edition exactly as labelled: 1893, 1895, 1909, 1942, 1951). Keep notes short (a few words, e.g. "built-up tint", "neighbouring grid drawn, this block not"). Also report in your final message the path of the CSV and the number of rows.
