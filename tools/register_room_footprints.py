"""
Register a building's 3D-source room footprints (3d/<code>.json) onto the flat
site-map's own coordinate space, to replace/fill its D.roompolys[<group>] entry
in index.html.

Why: the 3D data (`3d/*.json`) came from the same SCC vector drawings as the
flat map, but several buildings' flat traces are rough hand-traces or have
floors never drawn at all (see docs/roadmap.md, docs/design-notes.md). The 3D
source's room polygons are more accurate and, for some floors, are the ONLY
geometry that exists. This script fits those local-coordinate room polygons
onto the site map by a similarity transform (uniform scale + rotation +
translation) computed from the SCC-coded rooms both datasets already share,
then applies that transform to every room the 3D source has - including the
ones the flat map is missing entirely.

Method, same bar as docs/design-notes.md's standing redraw method:
  1. Match rooms by SCC code between the existing flat trace and the 3D
     source's per-floor room list.
  2. Fit a similarity transform from the shared rooms' centroids (Umeyama/
     Procrustes - least-squares, not hand-nudged).
  3. Apply it to every 3D room (shared and new), verify computationally
     (valid polygons, no material overlaps, stays within the building
     outline) before anything is written back.
  4. A room with an unresolved 3D polygon, or with a 3D polygon that
     materially overlaps a different labelled room in the SOURCE data itself
     (seen once already - QB's G0032 "Plant" and G0037 "Circ" share one
     near-identical box in the 3D source, a source data problem not a fit
     problem) keeps its old flat shape rather than take broken geometry -
     flagged for Iain to confirm on site.

Usage (adjust FLOOR_FIELD per floor for a multi-floor building - D.roompolys
is one flat {code: points} dict across all floors of a building, so run this
once per floor and merge):

    python3 -I tools/register_room_footprints.py QB q "Floor 0"

Writes tools/scratch/<group>_<floor>_roompolys.json and
tools/scratch/<group>_<floor>_compare.png for review - it does NOT touch
index.html itself. Patch that in by hand (or a short follow-up script) once
the comparison and numbers look right, the same two-step process used for
Q Block (v49.9).
"""
import json, re, math, sys, os

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_D():
    html = open(f"{ROOT}/index.html", encoding="utf-8").read()
    m = re.search(r"const D=", html)
    start = m.end()
    depth = 0
    i = start
    in_str = False
    esc = False
    while i < len(html):
        c = html[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    i += 1
                    break
        i += 1
    return json.loads(html[start:i])


def centroid(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def umeyama(src, dst):
    n, m = src.shape
    mu_src = src.mean(axis=0)
    mu_dst = dst.mean(axis=0)
    src_c = src - mu_src
    dst_c = dst - mu_dst
    var_src = (src_c ** 2).sum() / n
    cov = (dst_c.T @ src_c) / n
    U, S, Vt = np.linalg.svd(cov)
    Dm = np.eye(m)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        Dm[-1, -1] = -1
    R = U @ Dm @ Vt
    scale = np.trace(np.diag(S) @ Dm) / var_src
    t = mu_dst - scale * R @ mu_src
    return scale, R, t


def register(group, map_poly_key, floor_fl, known_bad=()):
    D = load_D()
    flat = D["roompolys"].get(group, {})
    bld_outline = D["polys"][map_poly_key]

    with open(f"{ROOT}/3d/{group}.json") as f:
        d3 = json.load(f)
    rec = next(r for r in d3 if r.get("fl") == floor_fl)
    labels, rooms = rec["l"], rec["r"]

    d3_by_code = {}
    d3_furn_by_code = {}
    no_poly = []
    for lab, room in zip(labels, rooms):
        code = lab[0]
        if room is None or not room.get("p"):
            no_poly.append(code)
            continue
        d3_by_code[code] = room["p"]
        if room.get("o"):
            d3_furn_by_code[code] = room["o"]
    print("labels with no 3D polygon:", no_poly)

    flat_codes = set(flat.keys())
    d3_codes = set(d3_by_code.keys())
    shared = sorted(flat_codes & d3_codes)
    print("shared:", len(shared), "flat-only:", sorted(flat_codes - d3_codes), "3D-only:", sorted(d3_codes - flat_codes))
    if len(shared) < 3:
        raise SystemExit(f"Only {len(shared)} shared rooms to fit from - need at least 3. Pass more context or fit against building-outline corners instead.")

    src_pts = np.array([centroid(d3_by_code[c]) for c in shared])
    dst_pts = np.array([centroid(flat[c]) for c in shared])
    scale, R, t = umeyama(src_pts, dst_pts)
    print("scale:", scale, "rot deg:", math.degrees(math.atan2(R[1, 0], R[0, 0])), "t:", t)

    def transform(pts):
        pts = np.array(pts)
        return ((scale * (R @ pts.T).T) + t).tolist()

    fitted = np.array(transform(src_pts.tolist()))
    resid = np.hypot(fitted[:, 0] - dst_pts[:, 0], fitted[:, 1] - dst_pts[:, 1])
    print("fit residuals (px): mean", resid.mean(), "max", resid.max())

    new_rooms = {}
    for code, pts in d3_by_code.items():
        if code in known_bad:
            continue
        new_rooms[code] = [[round(x, 1), round(y, 1)] for x, y in transform(pts)]
    kept_old = [c for c in flat_codes if c not in new_rooms]
    for code in kept_old:
        new_rooms[code] = flat[code]
    print("new room count:", len(new_rooms), "(", len(new_rooms) - len(kept_old), "from 3D,", len(kept_old), "kept from old flat trace:", kept_old, ")")

    polys = {}
    for code, pts in new_rooms.items():
        p = Polygon(pts)
        if not p.is_valid:
            p = p.buffer(0)
        if p.is_empty or p.area < 1:
            print("DEGENERATE:", code)
            continue
        polys[code] = p

    codes = list(polys.keys())
    overlaps = []
    for a in range(len(codes)):
        for b in range(a + 1, len(codes)):
            pa, pb = polys[codes[a]], polys[codes[b]]
            if pa.intersects(pb):
                inter = pa.intersection(pb).area
                if inter > 3:
                    overlaps.append((codes[a], codes[b], round(inter, 1)))
    print("significant overlaps (>3 sq units):", overlaps)

    union = unary_union(list(polys.values()))
    bldg_poly = Polygon(bld_outline)
    print("coverage ratio:", union.area / bldg_poly.area, "(old was",
          unary_union([Polygon(p).buffer(0) for p in flat.values()]).area / bldg_poly.area if flat else "n/a", ")")
    outside = union.difference(bldg_poly.buffer(5)).area
    print("room area outside building (+5 buffer):", outside)

    # Furniture (the 3D source's per-room "o" list: [type, x, y, dir_x, dir_y]) rides the
    # same similarity transform as its room: position through the full transform, direction
    # through rotation only (no scale, no translation - it's a unit facing vector).
    new_furn = {}
    for code, items in d3_furn_by_code.items():
        if code in known_bad or code not in new_rooms:
            continue
        out = []
        for tt, ox, oy, fx, fy in items:
            (nx, ny), = transform([[ox, oy]])
            d = R @ np.array([fx, fy])
            norm = np.hypot(d[0], d[1]) or 1
            out.append([tt, round(nx, 1), round(ny, 1), round(d[0] / norm, 3), round(d[1] / norm, 3)])
        new_furn[code] = out
    furn_count = sum(len(v) for v in new_furn.values())
    print("furniture items carried over:", furn_count, "across", len(new_furn), "rooms")

    out_dir = f"{ROOT}/tools/scratch"
    os.makedirs(out_dir, exist_ok=True)
    tag = f"{group}_{floor_fl.replace(' ', '_')}"
    json.dump(new_rooms, open(f"{out_dir}/{tag}_roompolys.json", "w"))
    print(f"wrote {out_dir}/{tag}_roompolys.json")
    json.dump(new_furn, open(f"{out_dir}/{tag}_roomfurn.json", "w"))
    print(f"wrote {out_dir}/{tag}_roomfurn.json")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        bx = [p[0] for p in bld_outline]
        by = [p[1] for p in bld_outline]
        fig, axes = plt.subplots(1, 2, figsize=(14, 8))
        for ax, (title, pset) in zip(axes, [("OLD flat trace", flat), ("NEW (3D-derived)", new_rooms)]):
            ax.set_title(f"{group} {floor_fl} - {title}")
            ax.plot(bx + [bx[0]], by + [by[0]], "k-", linewidth=2)
            for code, pts in pset.items():
                xs = [p[0] for p in pts] + [pts[0][0]]
                ys = [p[1] for p in pts] + [pts[0][1]]
                ax.plot(xs, ys, "-")
                cx, cy = centroid(pts)
                ax.text(cx, cy, code, fontsize=6, ha="center")
            ax.set_aspect("equal")
            ax.invert_yaxis()
        plt.tight_layout()
        plt.savefig(f"{out_dir}/{tag}_compare.png", dpi=150)
        print(f"wrote {out_dir}/{tag}_compare.png")
    except ImportError:
        pass

    return new_rooms, new_furn


if __name__ == "__main__":
    group, map_poly_key, floor_fl = sys.argv[1], sys.argv[2], sys.argv[3]
    known_bad = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else set()
    register(group, map_poly_key, floor_fl, known_bad)
