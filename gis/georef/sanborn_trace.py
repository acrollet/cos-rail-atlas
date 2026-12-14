#!/usr/bin/env python3
"""GOAL-5 C3/C4: trace the railroad track drawn on the shipped 1907 Sanborn sheets (61, 63, 99) and write
gis/rails/sanborn-1907-<sheet>-track.geojson (one Feature per drawn track, with its pixel trace for the C6 check).

What the sheets draw (each looked at on full-size crops, 2026-12-14; media/local/work/g5/sanborn/c3/):
  * No 1907 sheet draws streetcar track in the streets (C1 index), so no streetcar rails can be traced from them.
  * Sanborn draws each railroad track as its two rails, two thin lines one gauge apart (about 22 px on these scans).
    A guide (the pair's midpoint read off ink profiles every 100-400 px, listed below) is snapped every 20 px to the
    midpoint of the drawn pair (gis/georef/rail_tracker.py snap_guide) and converted with the sheet's shipped
    similarity fit (gis/georef/sanborn_geo.py; the same fit as the overlay).
Sheet 61 (left panel): the "D.&R.G.&C.R.I.&P. R.R." right of way along the west edge. Only its east part is drawn: the
  tracks leave the drawn area westward (the sheet stops at the right-of-way's 100 ft line). Five tracks: two yard
  tracks ending at bumpers about 80 m north of the Short Line bridge, two through tracks passing under the
  "C.S.&C.C.R.R. (Short Line)" iron bridge at the south edge, and the coal-yard spur ending at a bumper by the coal shed.
  No track is drawn to the Inter Urban power house or into the rail and tie yard.
Sheet 63: two tracks in E Moreno Ave ("C.&S. & Col. Mid. R.R."), across the whole sheet; and a spur that comes in
  from the west across S Cascade Ave, curves east along the south wall of the "Old Power Ho. (vacant)" and ends at a
  bumper at its south-east corner. No track is drawn into the car sheds or the shops (no car-house lead).
Sheet 99 (Colorado City): the "D.&R.G. R.R." in Washington Ave: one track from S 4th St; from about 60 m north of the
  depot a second track leaves it on the west side, and the two run past the freight and passenger depot to S 2nd St.
C5, earlier editions (GIS-only fits, gis/georef/sanborn-1890-012.json etc.; north is to the left on these sheets):
  1890 and 1892 sheet 12 draw one track out of the west end of the Colorado Springs Rapid Transit car house (Tejon and
  Moreno), west along the north side of Moreno Ave past the power house, curving south across the Cascade Ave
  crossing into Moreno Ave, where it joins the west one of the two railroad tracks in Moreno (Denver Texas & Fort
  Worth; Colorado Midland). 1895 sheet 19 draws the same lead from its top edge (the car house is on sheet 20) past
  the power house into Moreno. It links the street railway's car house to the steam railroad (for car delivery or
  coal: the sheets do not say); no streetcar route runs over it, so no streetcar segment takes this geometry."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rail_tracker import snap_guide
from sanborn_geo import fit, ROOT
os.chdir(ROOT)
SRC = 'Sanborn Map Co., Colorado Springs {ed}, sheet {n} (Library of Congress, {item}; public domain)'
EDITION = {'1890': ('Aug 1890', 'sanborn00976_004'), '1892': ('Oct 1892', 'sanborn00976_005'), '1895': ('Nov 1895', 'sanborn00976_006'), '1907': ('1907', 'sanborn00976_008')}
# guide: pixel (x, y) on the full-size scan, the midpoint of the rail pair read off ink profiles
TRACKS = {
 'sanborn-1907-061': [
  {'id': 's61-yard-east', 'kind': 'yard track', 'label': 'D.&R.G.&C.R.I.&P. R.R. right of way: easternmost track, from the north edge to a bumper',
   'guide': [(132,100),(157,500),(176,800),(189,1000),(204,1200),(218,1400),(233,1600),(261,2000),(290,2400),(320,2800),(349,3200),(374,3600),(400,4000),(413,4200),(419,4320)]},
  {'id': 's61-yard-2', 'kind': 'yard track', 'label': 'second track from the east: from the west limit of the drawing to a bumper',
   'guide': [(138,1100),(145,1200),(159,1400),(173,1600),(199,2000),(227,2400),(254,2800),(284,3200),(315,3600),(346,4000),(366,4320)]},
  {'id': 's61-through-east', 'kind': 'through track', 'label': 'east through track: from the west limit of the drawing, under the Short Line bridge, to the south edge',
   'guide': [(136,1900),(143,2000),(172,2400),(200,2800),(231,3200),(263,3600),(293,4000),(323,4400),(353,4800),(397,5200),(439,5400),(480,5550),(520,5680),(557,5800),(595,5900)]},
  {'id': 's61-through-west', 'kind': 'through track', 'label': 'west through track: from the west limit of the drawing, under the Short Line bridge, to the south edge',
   'guide': [(147,4400),(184,4600),(221,4800),(258,5000),(305,5200),(362,5400),(420,5600),(486,5800),(520,5900)]},
  {'id': 's61-coal-spur', 'kind': 'spur', 'label': 'coal-yard spur: leaves the easternmost track and ends at a bumper beside the coal shed',
   'guide': [(243,1300),(264,1400),(282,1500),(298,1600),(310,1700),(325,1800),(341,1900),(346,1945)]},
 ],
 'sanborn-1907-063': [
  {'id': 's63-moreno-north', 'kind': 'track in street', 'label': 'E Moreno Ave, north track ("C.&S. & Col. Mid. R.R.")',
   'guide': [(150,2287),(300,2285),(1000,2279),(1500,2273),(2000,2265),(2600,2256),(3000,2249),(3600,2240),(4200,2231),(4800,2221),(5000,2218)]},
  {'id': 's63-moreno-south', 'kind': 'track in street', 'label': 'E Moreno Ave, south track ("C.&S. & Col. Mid. R.R.")',
   'guide': [(150,2350),(300,2348),(1000,2343),(1500,2338),(2000,2331),(2600,2323),(3000,2317),(3600,2309),(4200,2302),(4800,2292),(5000,2290)]},
  {'id': 's63-power-house-spur', 'kind': 'spur', 'label': 'spur to the old power house: from the west across S Cascade Ave along its south wall to a bumper',
   'guide': [(140,2134),(200,2124),(300,2112),(400,2105),(460,2103),(600,2101),(800,2099),(1000,2096),(1140,2094)]},
 ],
 'sanborn-1890-012': [
  {'id': 's1890-12-car-house-lead', 'kind': 'car-house lead', 'label': 'track out of the west end of the Rapid Transit car house, past the power house, curving south into Moreno Ave to the railroad track there',
   'guide': [(2236,2100),(2236.5,2150),(2247,2300),(2263,2450),(2269,2600),(2267,2750),(2264,2900),(2265,3200),(2296.5,3350),(2360.5,3500),(2433,3650),(2480,3770)]},
 ],
 'sanborn-1892-012': [
  {'id': 's1892-12-car-house-lead', 'kind': 'car-house lead', 'label': 'track out of the west end of the Rapid Transit (Electric) car house, past the power house, curving south into Moreno Ave to the railroad track there',
   'guide': [(2203,2100),(2207.5,2150),(2219,2300),(2238.5,2450),(2247.5,2600),(2249,2750),(2249,2900),(2257.5,3200),(2285,3350),(2344,3500),(2414,3650),(2470,3780)]},
 ],
 'sanborn-1895-019': [
  {'id': 's1895-19-car-house-lead', 'kind': 'car-house lead', 'label': 'track from the top edge (car house on sheet 20) past the Rapid Transit Railway power house, curving south into Moreno Ave to the railroad track there',
   'guide': [(2209.5,50),(2219,150),(2230,250),(2240.5,350),(2248,450),(2251,550),(2252.5,650),(2253,750),(2254,850),(2255,950),(2265,1150),(2284.5,1250),(2298,1300),(2366,1450),(2433.5,1600),(2475,1700)]},
 ],
 'sanborn-1907-099': [
  {'id': 's99-drg-main', 'kind': 'main track', 'label': 'D.&R.G. R.R. in Washington Ave: the track from S 4th St, east of the two past the depot, to S 2nd St',
   'guide': [(3048,100),(3053,400),(3057,1000),(3065,1750),(3065,2050),(3058,2200),(3048,2350),(3030,2500),(3016,2650),(3005,2800),(3000,2950),(2991,3100),(2972,3250),(2951,3400),(2925,3550),(2878,3850),(2839,4150),(2820,4300),(2801,4450),(2782,4600),(2763,4750),(2743,4900),(2724,5050),(2705,5200),(2666,5500),(2646,5650),(2627,5800),(2615,5900)]},
  {'id': 's99-drg-siding', 'kind': 'second track', 'label': 'second track on the west side, from about 60 m north of the depot past it to S 2nd St (main or siding not marked)',
   'guide': [(2858,3990),(2838,4100),(2820,4150),(2782,4300),(2737,4450),(2717,4600),(2698,4750),(2679,4900),(2659,5050),(2639,5200),(2600,5500),(2581,5650),(2563,5800),(2550,5900)]},
 ],
}
SEGMENT = {'s99-drg-main': 'seg:drg-manitou'}
def run(only=()):
    from pyproj import Transformer
    from shapely.geometry import LineString
    from shapely.ops import transform
    fwd = Transformer.from_crs(4326, 32613, always_xy=True).transform
    for sheet, tracks in TRACKS.items():
        if only and sheet not in only: continue
        J, p2l, l2p, mpp = fit(sheet); n = int(sheet[-3:]); ed, item = EDITION[sheet.split('-')[1]]; src = SRC.format(ed=ed, n=n, item=item); feats = []
        for t in tracks:
            pts, miss = snap_guide(J['image'], t['guide'])
            px = LineString(pts).simplify(1.0)
            ll = [p2l(x, y) for x, y in px.coords]
            L = transform(fwd, LineString(ll)).length
            feats.append({'type': 'Feature', 'properties': {
                'id': t['id'], 'sheet': sheet, 'kind': t['kind'], 'label': t['label'], 'segment': SEGMENT.get(t['id']),
                'sources': src, 'basis': f"rail pair midpoints snapped every 20 px (misses {miss}); sheet fit {J['c2_fit']['rms_m']} m RMS, {J['c2_fit']['max_m']} m max",
                'length_m': round(L), 'pixel': [[round(x, 1), round(y, 1)] for x, y in px.coords]},
                'geometry': {'type': 'LineString', 'coordinates': [[round(x, 6), round(y, 6)] for x, y in ll]}})
            print(sheet, t['id'], len(pts), 'snapped,', miss, 'misses,', round(L), 'm')
        json.dump({'type': 'FeatureCollection', 'properties': {'sheet': sheet, 'sources': src, 'edition': ed,
                   'note': ('Railroad track as drawn on the sheet (C3/C4); no streetcar track is drawn on any 1907 sheet' if ed == '1907' else
                            'Car-house lead as drawn (C5); sheet fitted GIS-only (not shown in the app)')}, 'features': feats},
                  open(f'gis/rails/{sheet}-track.geojson', 'w'), indent=0)
if __name__ == '__main__':
    run(sys.argv[1:])
