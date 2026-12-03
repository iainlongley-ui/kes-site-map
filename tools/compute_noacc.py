#!/usr/bin/env python3
"""
Recompute the per-floor overlay data for multi-floor buildings:

  - D.noacc[g][floor]    "void" areas - genuinely part of ANOTHER floor
                          (we have real drawn geometry for that other floor here)
  - D.notdrawn[g][floor] "not yet drawn" areas - no geometry at all, on any floor,
                          for this patch of the building footprint

Run this after any redraw that changes D.roompolys, so the overlays stay in
step with whatever has actually been traced. Writes /tmp/noacc_split.json;
splicing that into index.html's D object is a separate manual step (see
docs/design-notes.md "Floor overlays" section for the patch recipe).

Usage: python3 tools/compute_noacc.py /path/to/index.html
"""
import json
import sys
from shapely.geometry import Polygon
from shapely.ops import unary_union


def load_D_blob(html, key):
    i = html.find('"' + key + '":{')
    start = i + len('"' + key + '":')
    depth = 0
    for k, ch in enumerate(html[start:], start):
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return json.loads(html[start:k + 1])
    raise ValueError(f'could not find blob {key}')


def clean(p):
    poly = Polygon(p)
    if not poly.is_valid:
        poly = poly.buffer(0)
    return poly


def to_pieces(geom, min_area=40):
    if geom.is_empty:
        return []
    geoms = geom.geoms if hasattr(geom, 'geoms') else [geom]
    out = []
    for pc in geoms:
        if pc.area < min_area:
            continue
        coords = [[round(x, 1), round(y, 1)] for x, y in list(pc.exterior.coords)[:-1]]
        c = pc.representative_point()
        out.append({'p': coords, 'l': [round(c.x, 1), round(c.y, 1)]})
    return out


def main(html_path):
    html = open(html_path).read()
    polys = load_D_blob(html, 'polys')
    keys = load_D_blob(html, 'keys')
    groups = load_D_blob(html, 'groups')
    roompolys = load_D_blob(html, 'roompolys')

    noacc = {}
    notdrawn = {}
    for g, v in groups.items():
        floors = v.get('floors', [])
        if len(floors) < 2:
            continue
        footprint_keys = [k for k, gg in keys.items() if gg == g and k in polys]
        missing = [k for k, gg in keys.items() if gg == g and k not in polys]
        if missing:
            print(f'{g}: outline keys with no polygon (skipped): {missing}', file=sys.stderr)
        footprint = unary_union([clean(polys[k]) for k in footprint_keys])
        rp = roompolys.get(g, {})
        fm = {r['c']: r['f'] for r in v.get('rooms', [])}

        drawn_by_floor = {}
        for f in floors:
            codes = [c for c, p in rp.items() if fm.get(c) == f]
            geoms = [clean(rp[c]).buffer(0.01) for c in codes]
            drawn_by_floor[f] = unary_union(geoms) if geoms else Polygon()

        g_noacc, g_notdrawn = {}, {}
        for f in floors:
            drawn_here = drawn_by_floor[f]
            other = unary_union([drawn_by_floor[f2] for f2 in floors if f2 != f])
            gap = footprint.difference(drawn_here.buffer(0.5, quad_segs=2))
            not_accessible = gap.intersection(other.buffer(0.5, quad_segs=2))
            not_accessible = not_accessible.buffer(-0.3, quad_segs=2).buffer(0.3, quad_segs=2)
            not_drawn = gap.difference(other.buffer(2.0, quad_segs=2))
            # buffering with round joins explodes vertex counts; simplify before export
            not_accessible = not_accessible.simplify(1.0, preserve_topology=True)
            not_drawn = not_drawn.simplify(1.0, preserve_topology=True)
            na, nd = to_pieces(not_accessible), to_pieces(not_drawn)
            if na:
                g_noacc[f] = na
            if nd:
                g_notdrawn[f] = nd
        if g_noacc:
            noacc[g] = g_noacc
        if g_notdrawn:
            notdrawn[g] = g_notdrawn

    json.dump({'noacc': noacc, 'notdrawn': notdrawn}, open('/tmp/noacc_split.json', 'w'))
    print('wrote /tmp/noacc_split.json')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
