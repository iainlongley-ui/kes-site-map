#!/usr/bin/env python3
"""
Close the small wall-thickness gaps left between adjacent traced rooms, so
rooms tile the building footprint edge-to-edge instead of floating with a
sliver of background between them (as requested after seeing Q Block).

Method: for each building (and, for multi-floor buildings, each floor
separately, using only that floor's own rooms), rasterise the footprint and
the rooms, then assign every unlabelled-but-in-footprint pixel to its
nearest room - but ONLY up to a small distance cap (default 10 units, a few
times a typical wall thickness). This closes genuine wall-thickness gaps
without bleeding into real undrawn areas (an empty floor like H Block's
Mezzanine, or a genuinely-missing room) - those have no room within the cap
distance to grow from, so they are correctly left alone for the
void/not-yet-drawn overlay (tools/compute_noacc.py) to cover instead.

Usage: python3 tools/fill_gaps.py index.html
Writes /tmp/filled_roompolys.json: {building: {room_code: [[x,y],...]}}
for every building that had at least one room moved. Splicing the result
back into index.html's D.roompolys is a separate, explicit step (see the
splice recipe in the v31 commit / docs/design-notes.md).
"""
import json
import sys

import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Polygon
from shapely.ops import unary_union

CAP = 10.0  # max fill distance in map units; beyond this, leave ungrown


def load_blob(html, key):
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


def fill_one(footprint, rooms, codes):
    """rooms: {code: [[x,y],...]} subset to fill against footprint (a shapely polygon/multipolygon)."""
    if not codes:
        return {}
    minx, miny, maxx, maxy = footprint.bounds
    pad = 2
    ox, oy = minx - pad, miny - pad
    W = int(maxx - minx) + 2 * pad + 2
    H = int(maxy - miny) + 2 * pad + 2

    def to_px(pts):
        return np.array([[x - ox, y - oy] for x, y in pts], dtype=np.int32)

    foot_mask = np.zeros((H, W), dtype=np.uint8)
    geoms = footprint.geoms if hasattr(footprint, 'geoms') else [footprint]
    for pc in geoms:
        cv2.fillPoly(foot_mask, [to_px(list(pc.exterior.coords))], 1)

    labels = np.zeros((H, W), dtype=np.int32)
    for idx, c in enumerate(codes, start=1):
        cv2.fillPoly(labels, [to_px(rooms[c])], idx)

    have_label = labels > 0
    dist, inds = distance_transform_edt(~have_label, return_indices=True)
    nearest_label = labels[inds[0], inds[1]]
    need_fill = (labels == 0) & (foot_mask == 1) & (dist <= CAP)
    filled = labels.copy()
    filled[need_fill] = nearest_label[need_fill]
    filled[foot_mask == 0] = 0

    out = {}
    for idx, c in enumerate(codes, start=1):
        mask = (filled == idx).astype(np.uint8)
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            continue
        cnt = max(cnts, key=cv2.contourArea)
        approx = cv2.approxPolyDP(cnt, 0.8, True)
        pts = [[round(float(p[0][0] + ox), 1), round(float(p[0][1] + oy), 1)] for p in approx]
        if len(pts) >= 3:
            out[c] = pts
    return out


def main(html_path):
    html = open(html_path).read()
    polys = load_blob(html, 'polys')
    keys = load_blob(html, 'keys')
    groups = load_blob(html, 'groups')
    roompolys = load_blob(html, 'roompolys')

    result = {}
    for g, rooms in roompolys.items():
        if not rooms:
            continue
        footprint_keys = [k for k, gg in keys.items() if gg == g and k in polys]
        if not footprint_keys:
            print(f'{g}: no footprint polygon, skipped', file=sys.stderr)
            continue
        footprint = unary_union([clean(polys[k]) for k in footprint_keys])
        v = groups.get(g, {})
        floors = v.get('floors', [])
        fm = {r['c']: r['f'] for r in v.get('rooms', [])}

        g_out = {}
        if len(floors) > 1:
            for f in floors:
                codes = [c for c in rooms if fm.get(c) == f]
                g_out.update(fill_one(footprint, rooms, codes))
            # codes with no floor mapping at all: fill against the whole footprint on their own
            unmapped = [c for c in rooms if c not in fm]
            if unmapped:
                g_out.update(fill_one(footprint, rooms, unmapped))
        else:
            g_out = fill_one(footprint, rooms, list(rooms.keys()))

        moved = {c: p for c, p in g_out.items() if p != rooms.get(c)}
        if moved:
            result[g] = g_out
            print(f'{g}: {len(moved)}/{len(rooms)} rooms adjusted')

    json.dump(result, open('/tmp/filled_roompolys.json', 'w'))
    print('wrote /tmp/filled_roompolys.json for', len(result), 'buildings')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
