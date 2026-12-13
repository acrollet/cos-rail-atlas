#!/usr/bin/env python3
"""Seeded-fault test for gis/geometry_lint.py (docs/GOAL-3.md A1): each kind of fault must be caught,
and a clean pair must pass. Run: python3 gis/test_geometry_lint.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from geometry_lint import lint

def seg(coords, mode='streetcar', a='1900', b='1910', notes='', multi=False):
    g = {'type': 'MultiLineString', 'coordinates': coords} if multi else {'type': 'LineString', 'coordinates': coords}
    return {'geometry': g, 'mode': mode, 'notes': notes, 'line_name': '',
            'valid_from': {'from': a + '-01-01', 'to': a + '-12-31', 'precision': 'year'},
            'valid_to': {'from': b + '-01-01', 'to': b + '-12-31', 'precision': 'year'}}
x0, y0, d = -104.82, 38.83, 0.003
SEG = {
    'seg:back': seg([[x0, y0], [x0 + d, y0], [x0 + d / 3, y0 + 0.00001]]),                          # doubles back
    'seg:gap': seg([[[x0, y0 + 0.01], [x0 + d, y0 + 0.01]], [[x0 + 2 * d, y0 + 0.01], [x0 + 3 * d, y0 + 0.01]]], multi=True),
    'seg:ring': seg([[x0, y0 + 0.02], [x0 + d, y0 + 0.02], [x0 + d, y0 + 0.023], [x0, y0 + 0.02]]),
    'seg:o1': seg([[x0, y0 + 0.03], [x0 + d, y0 + 0.03]]),
    'seg:o2': seg([[x0 + 0.0005, y0 + 0.03], [x0 + d, y0 + 0.03]], a='1905', b='1920'),          # overlaps o1 1905-10
    'seg:succ': seg([[x0, y0 + 0.04], [x0 + d, y0 + 0.04]], a='1910', b='1930'),
    'seg:pred': seg([[x0, y0 + 0.04], [x0 + d, y0 + 0.04]], a='1890', b='1910'),               # successor: no fault
    'seg:steam': seg([[x0, y0 + 0.05], [x0 + d, y0 + 0.05]], mode='steam'),                    # loose at both ends
}
F = lint(SEG)
want = {('seg:back', 'doubles-back'), ('seg:gap', 'disjoint'), ('seg:ring', 'loop'), ('seg:o1 / seg:o2', 'overlap'), ('seg:steam', 'loose-end')}
got = {(f.split(': ')[0], f.split(': ')[1]) for f in F}
missing = want - got
extra = [f for f in F if 'succ' in f or 'pred' in f]
print('\n'.join(F))
assert not missing, f'lint missed: {missing}'
assert not extra, f'lint flagged successors: {extra}'
assert not lint(SEG, exceptions={('back', 'doubles-back'), ('gap', 'disjoint'), ('ring', 'loop'), ('ring', 'doubles-back'), ('o1', 'overlap'), ('steam', 'loose-end')}), 'exceptions not honoured'
# an overlap exception with `other` set (gis/geometry-exceptions.csv, drg-manitou / manitou-1) excuses only that pair:
# a different overlap on drg-manitou must still be caught
P = {'seg:drg-manitou': seg([[x0, y0 + 0.06], [x0 + d, y0 + 0.06]], mode='steam', a='1890', b='1930'),
     'seg:manitou-1': seg([[x0 + 0.0005, y0 + 0.06], [x0 + d, y0 + 0.06]], a='1902', b='1924'),
     'seg:newline': seg([[x0 + 0.001, y0 + 0.06], [x0 + d, y0 + 0.06]], a='1905', b='1910')}
F3 = [f for f in lint(P, exceptions={('drg-manitou', 'overlap', 'manitou-1')}) if 'overlap' in f]
assert not [f for f in F3 if 'seg:drg-manitou / seg:manitou-1:' in f], 'pair exception not honoured'
assert [f for f in F3 if 'seg:drg-manitou / seg:newline:' in f], 'pair exception hid another overlap on drg-manitou'
print('geometry lint: seeded faults caught, successors and exceptions pass')
