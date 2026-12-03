# KES Safe Site map: design notes (updated 24 Nov 2026; later changes are in the commit history and README)

## One source, three outputs
- Single vector data set: building outlines + room polygons (kes_map_data.json), keyed by SCC building number + SCC room code.
- Interactive page (embeddable, single HTML file, base image inlined): pan / pinch / wheel zoom, tap building or room, room highlight + swoop.
- Print: Site map A3 landscape (whole site, key, north arrow, source note) and Building sheet A4 portrait (map + room list). Same data, nothing redrawn by hand.
- Planned: grit plan = same base + a routes layer (routes/metres/gates to be re-traced on the new base).

## Embedding in the KES Safe Site app
- Host index.html in an iframe, or paste as an asset. Add `#embed=1` to hide the intro boxes.
- Open a building or room by URL: `#b=QB` or `#b=QB&r=G0017` (b = plan code, r = SCC room code).
- postMessage in: `{type:'kes:select', building:'QB'}`, `{type:'kes:room', building:'QB', room:'G0017'}`, `{type:'kes:home'}`.
- postMessage out (source 'kes-map'): `ready`, `building {building, scc}`, `room {building, scc, room}`, `home`.
- `window.KESMap.select/room/home/buildings()` available when same-origin.

## Geography rules
- Title-deed outline sets where each building sits. Where an SCC floor plan has been traced, the SCC drawing replaces the title-deed shape, rigidly (no stretching).
- A building's outline = union of ALL its floors, with voids / stairwells / gaps filled so it is one complete footprint (never separate blocks per level).
- Only current buildings are drawn. Decommissioned rooms (e.g. garage store G0004, demolished 2022) are hidden completely.
- Some of the 19 SCC drawing sheets are for buildings that no longer exist on site at all — confirmed by Iain (3 Dec 2026): Rifle Range (SCC 01124), Swimming Pool (SCC 01134), and five unnamed "Mobile" sheets (SCC 01125-01129). None of these are drawn, matched, or added as new buildings, and their rooms are excluded from any "still missing" count — they're demolished, not unmatched. The only mobiles that exist are Rooms 40-41/42-43/51-52 on the Bader site.

## Building facts (confirmed by Iain)
- Bailey = Music Block (SCC 14408), the curved crescent; the only music rooms on site.
- H Block = old science area, still science, includes the LRC library at the SW tip (LRC is merged into H Block).
- New Chem Block (SCC 16150, "Science Building" in the SCC set) sits between H Block and 6th Form; 2020 build, H11-H14, prep rooms, toilets; not connected to H Block.
- 6th Form Block = SCC VI Form Mobile 14409 (KES: Young Block).
- Rooms 51-52 = MFL Mobile 14410; Rooms 40-41 = 15057; Rooms 42-43 = 01136.
- Bader Hall (01133) includes the History Block (new extension) and staircases S0-S3 (S = staircase, not science).
- Johnson (01123) is ONE complete building; S Block is part of it, not separate.
- Garages: three, beside Bailey (SCC 01137). D&T (01135) at NE end of Bader. Greenhouse not drawn separately.
- Materials (Iain, 24 Nov): all buildings are red brick EXCEPT Bailey (Music Block), New Chem (Science) and the History Block extension, which are rendered and magnolia. Bailey has a living roof (heather and other scrub).

## Construction years, floors, sizes (from the SCC asbestos-register building schedule, 3 Dec 2026 — this page has no asbestos material/condition data, only building stock facts, so it's fine for this repo)
Each SCC building ID can have several rows (phases/extensions). Block numbers below are the register's own, not SCC building codes.
- Johnson Hall (01123): 1902 main hall (3 floors, 1086 sqm) + five small additions 1932-1990 (the largest an extra 108 sqm in 1932).
- Johnson Hall Annexe / H Block (00259): 1932 (2 floors, 1206 sqm) + 1957 (2 floors, 239 sqm) + 1960 (541 sqm) — matches "old science area" being added to in stages.
- Building Q / QB (01131): 1996 (678 sqm) + a 2004 extension (254 sqm).
- Bader Hall (01133): 1958 main hall (4 floors, 4377 sqm) + a tiny 2004 bit (5.9 sqm) + the 2020 History Block extension (3 floors, 468 sqm) — confirms the extension's exact size/floors.
- Bader Hall Technical Block / DT (01135): 1970 (2 floors, 499 sqm) + 1977 (155 sqm).
- Garage / GA (01137): 1984 (56 sqm) + a 2013 addition (48 sqm) — matches "three garages" if one of the three is counted with the Bader mobile or elsewhere.
- Leisure Centre / SP (01138): 1996, 2 floors, 1932 sqm.
- Music Block / Bailey (14408): 2006, 526 sqm.
- VI Form Mobile / YB (14409): 2007, 439 sqm. Languages Mobile / 5152 (14410): 2009, 166 sqm. Mobile 40-41 / 4041 (15057): 2013, 135 sqm.
- SEN Building (09491), Kingshill House (10181), Toilet Block (14620): construction year recorded as 0 (not known/not recorded) in the register.
- Rifle Range (01124, 1959), Swimming Pool (01134, 1970) and five 1970-built unnamed Mobiles (01125-01129, ~108 sqm each): all confirmed demolished — see above, listed here only because they're in the same schedule.
- Two more rows in the schedule don't match anything on the current map and aren't on the confirmed-demolished list above: **"Sectional Concrete Building" (01130, 1960, 18.7 sqm)** and **"Building 11" (01132, 1950, 91.7 sqm)**. PENDING, not confirmed either way (3 Dec 2026): Iain suspects both are gone but is going to check. Until he confirms, leave them out of the map (not drawn) but don't add them to the permanently-excluded list — follow up with him.
- New Chem Block (16150) doesn't appear in this particular schedule at all, despite being on the current map — register gap, not a map problem.

## Room code rule
- SCC room codes (G0001 etc.) repeat across buildings. A room belongs to a building only via SCC building code + room code together. The build drops any traced room whose code is not in its own building's SCC list; links written back to the app must use building code + room code.
- 6th Form (14409) has G0001-G0006 repeated inside the same building: check those rooms.

## Status of traces
- Traced: Q, Pavilion, Sports Centre (weak), D&T, Gazebo, Kingshill, 42-43, 40-41 (rough), Johnson (all floors), 6th Form, 51-52, New Chem (manual fit), Garages (loose), Bailey, Bader basement/ground/first/third.
- Not yet placed: Bader second floor and the 2020 extension (History) sheets, S Block rooms have no SCC codes, Sports Centre first floor.

## Linking to the app and asset register
- KES room to SCC room links are missing for most rooms (none for Bailey). Use "Pick on plan"; picks are stored locally and need writing back to the app's room records.
- When writing back: move app building HI (History) under Bader (BA) and SB (S Block) under Johnson (JH); app building SC (Science Block, 16150) maps to New Chem.
- Asset register: key assets by SCC building + SCC room code, then they can be located on the map.
- Grit routes and gates still need re-tracing by Iain on the new base. Meter and stoptap positions are now placed (approximate) - see 24 Nov section.

## Added 20 Nov 2026 (session 2)
- Room details card: click a room to add note, key, SCC code and KES code. Saved in the browser and in the artifact db (collection roomdetails, keyed group_code + room code).
- Pitches: Bader rugby pitch drawn over the field, scaled from the running track and posts (track fit centre (1727,362), 5.8 deg; posts (1753,220) and (1559,372) = try lines, 100 m apart, about 0.41 m per plan px). 4G astro pitch dark green with tarmac edge. Tennis courts fitted inside their tarmac.
- Gates, crossings and barrier are an editable vector layer (button on the zoom controls): turning-circle crossing and two pedestrian gates, Q Block Road crossing and vehicle gate, Sports Centre car park barrier (locked at night), 6th Form car park gate. Positions are estimates from screenshots; Iain adjusts with the editor. Stored in db doc mapfeatures/gates. NOT yet in the print plan.
- Library (LRC) = H Block, SCC 00259, room G0012. Merged in the app (Room Library, Building H Block).
- App write-backs done 20 Nov: SCC building codes for Pavilion 14620, Young Block 14409, Rooms 42-43 01136, Rooms 51-52 14410, History Block 01133, S Block 01123. 19 unambiguous KES-to-SCC room matches written (boilers, kitchens, canteens, cleaners, some toilets, New Chem prep). About 140 KES rooms still unlinked (ambiguous names such as Corridor, H1-H10); for the walk-around.
- Floors: selecting a floor greys and red cross-hatches any part of the footprint with no rooms on that floor, labelled NOT ACCESSIBLE FROM THIS FLOOR. Computed at build from drawn rooms (floor union closed by 12 units), so it updates automatically as rooms are drawn. Only reliable where a floor's rooms are fully drawn (Bader Ground is 8 of 25, so over-hatches).
- Undrawn rooms: Bader 110, H Block 26, Johnson 34. Causes: History Block extension sheets never placed; tracer loses rooms whose walls are open (door gaps) or whose label is outside the room. Planned fix: gap-tolerant tracing seeded from label positions, checked per floor.
- History Block extension (SCC Bader 01133 New Extension 2020 sheets, Ground/First/Second, 1:200): rooms re-read from the sheets as rectangles (automatic trace gave wall slivers), aligned across floors by the lift. Placed by hand with the History Block tool (button on zoom controls, db doc mapfeatures/ext). Iain's Google Earth outline of the roof is about 13 x 21 m, 203 m2, a notched L; the title-plan outline for it (nh) is about twice that, so do not fit to nh. Iain is walking the building to confirm; then bake the saved transform into the Bader room polygons.
- Print plan v57 predates most of these changes.

## Added 24 Nov 2026 (session 3): services, trees
- Source scans (Iain, 24 Nov): old A3 brochure-style grit plan (oblique illustration by Location Maps Ltd; yellow = gas meters, blue = water meters) and an old A4 "Cold water service main stoptaps" plan (hand-annotated). Positions on the new base are APPROXIMATE, placed by building and road geometry; confirm on the site walk. The A3 illustration is used only as a style/shape guide for the elevations (not copied).
- Services layer: LAYERS panel bottom-left with tick boxes per type; "Edit positions" drags markers; stored in db doc mapfeatures/services + browser. Gas = yellow square G1-G5; water meters = blue circle W1-W4; stoptaps = white diamond T1-T6. Included in the A3 print with a key and an "approximate" note; markers scaled up in print.
  - G1 + W1 Johnson Hall visitors' gate (A51); T1 Johnson main drive; G2 front of LRC/H Block by S Block tower; T2 H Block F+E tank / domestic boiler house (right corner); G3 + W2 Sports Pavilion; T3 Q Block footpath at King's Hill Road; G4 Gazebo House; W3 King's Hill Rd between Gazebo House and Leisure Centre; W4 King's Hill Rd outside west end of Bader; T4 Bader Hall, domestic F+E heating above stage; T5 Bader CDT (D&T) kitchen pool on grass verge; G5 King's Hill Rd / A51 corner in the hedge at the foot of Johnson Field; T6 Music Block / Bailey House at Borrowcop Lane junction.
  - Open question: the A4 labels T6 "Music Block, Bailey Hse" at the A51 / Borrowcop Lane junction, but Bailey (Music Block) is now the crescent NE of Bader. The old plan may predate the move; Iain to confirm.
- Trees: hedge/bramble/tree masses in the base raster re-drawn as stippled canopies with shaded undersides and soft SE shadows (detected from the existing hedge mask, so no new vegetation invented). Red title boundary restored on top.

## Added 24 Nov 2026 (session 3, later): site view, building flow, elevations
- Neighbouring properties REMOVED: everything outside the school's own land is masked to plain pale ground (#e6ecf3); home view centred on the school (MB = [290,260,3130,2420]).
- Site view camera: gentle oblique, 30 deg, north up, "Oblique view" tick box in Layers (off = flat bird's-eye). Implemented as a 2D vertical squash (scaleY(cos tilt)) of the SVG stage, NOT CSS rotateX/perspective: the 3D version made the browser rasterise the map as a bitmap and it looked blurry.
- Site view materials: brick on every building except Bailey (BY), New Chem (NC), History extension (key nh), which are magnolia render. Bailey living roof (scrub pattern) in the site view. Floors not shown in the site view.
- BUILDING FLOW: click a building -> isolated and shown as a flat FRONT ELEVATION (south side) with floors stacked and clickable. Click a floor -> flat bird's-eye plan of that floor (NOT ACCESSIBLE hatch). "Back to building" returns to the elevation. Clicking a room / locate = flat plan (room view).
- ILLUSTRATED ELEVATIONS: drawn procedurally in SVG per building from the footprint parts, with a style table ELS keyed by group code (material, roof, window style, chimneys, tower, arches/quoins). Floor labels as black chips with colour swatch; Basement purple, Ground green, Mezzanine teal, First blue, Second amber, Third red.
- BASEMENTS: if the first floor is Basement and the building has more than one floor, a ground line cuts across with the basement drawn below as a hatched section.
- Elevation limits / next steps: every part is full height; windows are an even rhythm, not counted from photos; Bailey's crescent is a straight wall; History extension not shown as magnolia in Bader's elevation.
- Testing quirks (headless Chrome): needs a large --virtual-time-budget; inject `*{transition:none!important}`, select via KESMap.select('BA'), then cancelAnimationFrame(anim) and setVB(__eb()) for the elevation or setVB(fitBox(bbox(curG),2.6)) for the plan.
- Still open: T6 location, grit routes + gates in print after Iain's re-trace; floor plan view only verified on Bader.

## Added 3 Dec 2026 (session 4): floor overlay split (void vs not-yet-drawn), click-through bug fix
- Reported bug: on H Block Mezzanine, clicking inside the zoomed floor view bounced back to the facade. Root cause: the floor's "not accessible" overlay (`#noacc` group) was painted *before* the whole-building clickable silhouette (`#polys` .bld) in the SVG, not after, so it never actually caught clicks — anywhere without a drawn room polygon on screen fell straight through to `.bld`, which re-selects the building and resets `curFloor`, bouncing back to the elevation (or, if the click missed `.bld` too, all the way to the site view via the background click handler). Fixed by moving `#noacc` after `#polys` in the SVG markup so its content now paints on top of the building shape; its polygons have an explicit click listener that just calls `stopPropagation()`, so clicking anywhere in either overlay is now a no-op instead of a bounce-back.
- Iain also asked to distinguish two situations that the old single grey/red-hatch "NOT ACCESSIBLE FROM THIS FLOOR" overlay conflated: space that genuinely belongs to a *different* floor (e.g. a stairwell/void visible when looking at a floor it doesn't reach) vs space that's real for *this* floor but simply hasn't been traced yet. These are now two separate, separately-computed overlays:
  - `D.noacc[building][floor]` — **void space**: parts of the footprint with no room drawn on this floor but *with* real drawn geometry on another floor. Rendered flat grey (`.void`), hover tooltip only ("Does not exist on this floor – void space"), no permanent on-plan text.
  - `D.notdrawn[building][floor]` — **not yet drawn**: parts of the footprint with no room drawn on *any* floor at this location — a genuine tracing gap, not a different floor. Rendered flat amber (`.notdrawn`), hover tooltip ("Not yet plotted on the map – to be drawn"). This is meant to self-resolve: as more rooms get traced for a floor, the amber patch for that floor shrinks on its own next time the overlay is regenerated.
  - Both replace the old `nahatch`/`nahatch2` cross-hatch pattern and permanent "NOT ACCESSIBLE FROM THIS FLOOR" label — Iain found the hatching too visually blunt. The KES rooms side panel shows a matching one-line banner for whichever applies on the selected floor (or both).
- Computed offline with `tools/compute_noacc.py` (shapely): per building, per floor, `void = (footprint − this floor's rooms) ∩ (other floors' rooms)`, `notdrawn = (footprint − this floor's rooms) − (all other floors' rooms, lightly buffered)`. Buffer resolution kept low (`quad_segs=2`) and results simplified before export — the first attempt without this produced polygons with thousands of vertices and a ~1.3 MB JSON blob. Only the 7 multi-floor buildings (HB, JH, GZ, KH, SP, BA, DT) have any of this data; single-floor buildings never show floor tabs so it never applies.
- Re-running this against the current (v28) room geometry surfaced a real, previously-hidden gap: **SP (Sports Centre) First floor has zero traced rooms at all** — the old stale hatch data didn't cover it properly, so it showed almost blank. Now it's clearly amber across the whole First-floor footprint, correctly flagged as backlog rather than looking finished.
- Two SCC outline pieces listed in `keys` have no matching polygon in `polys` at all, so they're silently skipped when computing footprints (this slightly understates the true footprint for these two buildings, but doesn't produce wrong overlays — it just means a sliver at the true edge isn't covered by either overlay): JH's `jh` key, and BA's `bh`/`sc3`/`sc2`/`sc1`/`sc0` keys. Worth drawing those outline pieces properly at some point.
- **Re-run `tools/compute_noacc.py index.html` after any future redraw** that changes `D.roompolys` for a multi-floor building, and splice the two resulting blobs (`noacc`, `notdrawn`) back into `D` — see the splice recipe in the v29 commit if needed.

## Added 3 Dec 2026 (session 4, later): rooms tile edge-to-edge
- Iain, on seeing Q Block: "is it possible to make all rooms fit edge to edge in the footprint and not have the gaps?" The room-extraction pipeline traces each room's interior face, so a visible sliver (the wall thickness) was left between every pair of adjacent rooms.
- `tools/fill_gaps.py`: per building (and per floor, for multi-floor buildings, using only that floor's own rooms against the shared footprint), rasterises the footprint and rooms and grows each room into any unlabelled pixel within a small capped distance (10 units) of it, nearest-room-wins. The cap matters: left uncapped this would also swallow genuinely undrawn areas (fill an entire empty floor with an arbitrary extrapolation from its neighbours), which is exactly what the void/not-yet-drawn overlay (v29) exists to flag honestly instead. Checked explicitly that H Block's Mezzanine (zero rooms) stays completely empty after this change, and that SP First's last two undrawn rooms aren't absorbed into their neighbours.
- Run order for a future redraw: `tools/fill_gaps.py` first (it changes room shapes), then `tools/compute_noacc.py` (its void/not-yet-drawn split is computed from whatever the current room shapes are).

## Added 3 Dec 2026 (session 4, later still): standing method for redrawing any building's rooms
Settled after the Rooms 51-52 (5152) redraw went through several false starts (an axis-aligned patch that didn't match the building's true rotation, a full-interior rebuild full of self-intersecting slivers, then a boolean-subtraction derivation that fragmented into stray pieces) — Iain's repeated steer each time was the same: stop deriving/computing, just copy what's in front of you. This is now the default method for drawing or correcting room geometry anywhere on the map, not just 5152:
1. **Trace, don't invent.** Use the best available source — an SCC drawing, a floor-plan photo, or (failing that) the confirmed building footprint plus its known room list — and read real wall positions off it directly. For a photo, scan for lines that are dark across most of their length (true walls), not just locally dense (text labels).
2. **Flat first, 2D, simple.** Build the footprint as plain rectangles/quads sharing exact edges with their neighbours — zero gaps, zero overlaps — before anything else. If the building is rotated, set up an affine local frame (`P(s,t) = O + s*U + t*V` from the footprint's own corners) and place rooms in that frame rather than eyeballing rotated coordinates by hand.
3. **Verify computationally before moving on**: every room polygon valid (shapely `is_valid`), no pairwise overlap above a trivial area threshold, shared boundaries actually coincident — not just "looks right" in a screenshot.
4. **Perspective and walls are a later, separate step** applied on top of the clean flat footprint by the existing render code (`wallHeight`/extrusion) — never hand-built per room, and never let one room's shape be "whatever's left over" from subtracting its neighbours (that's what produced the fragmented pieces this method replaced).
5. **Reasonable accuracy is the bar, not survey precision** — proportional and square where the real room is square is enough; it doesn't need to be millimetre-accurate.

## Added 3 Dec 2026 (session 4, later still, v49.9): registering 3D-source room footprints onto the flat map
Iain, after the 3D view shipped: realised the 3D data (`3d/<group>.json`) has its own clean per-floor room footprints - from the same SCC vector drawings as the flat map's own traces - including whole floors the flat map has never had drawn at all (Sports Centre First floor, Bader Second floor, etc - see roadmap.md). His steer: delete the old footprints, graft the new ones on, building by building.
This is a coordinate-registration problem, not a copy-paste - the 3D source's room polygons are in each building's own local units (its own scale and rotation), not the site map's. Method (same spirit as the standing redraw method above - trace, don't invent, verify computationally):
1. Match rooms by SCC code between the existing flat trace and the 3D source's per-floor room list (a building's `D.roompolys[g]` holds every floor's rooms in one flat `{code: points}` dict, so this runs once per floor and the results merge in).
2. Fit a similarity transform (uniform scale + rotation + translation) from the shared rooms' centroids, by least-squares (Umeyama/Procrustes) - not hand-nudged.
3. Apply that transform to every room the 3D source has for that floor, including ones the flat map never had.
4. Verify before writing anything back: every polygon valid, no material pairwise overlap, the whole set sits within the building's own footprint outline (+small tolerance) - and compare the fit residual and area-coverage ratio against the old trace as a sanity check, not just "looks right" in a screenshot.
5. A room skips the 3D replacement (keeps its old flat shape) if the 3D source has no resolved polygon for it, or - found once already - if its 3D polygon materially overlaps a *different* labelled room in the source data itself: Q Block's G0032 ("Plant") and G0037 ("Circ") turned out to share one near-identical bounding box in the 3D source (confirmed: ~99% mutual overlap) - a data problem in the 3D source, not a fit error. Flagged for Iain to confirm on site which (if either) is right; both kept at their old positions meanwhile.
Reusable as `tools/register_room_footprints.py <group> <map-poly-key> "<Floor name>" [known,bad,codes]` - writes a comparison PNG and the candidate room dict to `tools/scratch/` (gitignored) for a visual check before patching `index.html`'s `D.roompolys` by hand; it does not touch the live file itself.
First building done: Q Block (QB), all of Ground floor - 33 of 38 rooms replaced with 3D-derived geometry (the other 5 kept their old shape, see point 5 and missing-geometry cases above). Fit residual ~4.7px mean / 16.5px max on a ~220x240 unit building (comparable to the v27 SCC-vector redraw's own ~4.5px/190px-tall precedent); room coverage 87% of the footprint (was 94% with the old trace - slightly less complete by area, but materially straighter/more accurate edges, matching the SCC-vector source rather than the old hand-trace).
Still to do: the other 15 buildings the 3D source covers, one at a time, same method (see roadmap.md); worth Iain's eyes on the Q Block result first given it changed real room shapes feeding the Safe Site app.

## Added 3 Dec 2026 (session 4, later still again): embedded 3D building/floor view
Iain's own words, after sending over a separately-built "KES 3D Room Maps" tool: "site plan, click on a building to see the pivotable and tiltable facade with doors, windows and the roof. Click again to see the layered floors, then select a floor, then select a room. All tiltable, rotatable, pivotable and zoomable." This is now how clicking a building works for every building the 3D source covers.
- The 3D tool's renderer (a hand-built canvas projection, not WebGL/three.js) was ported wholesale into `3d-engine.js`, wrapped in an IIFE so none of its internals (`D`, `K`, `$`, etc - all names the main map's own script also uses) leak into or collide with the main page's globals.
- Its data — wall segments with door/window flags, per-floor room polygons with colour and furniture, roof shape, storey count, brick/cream material — was split one file per KES building group (`3d/<group>.json`, matching the map's own group codes, e.g. `3d/QB.json`) so a building's 3D data is only fetched the first time its 3D view is opened, not on page load.
- Join key: the 3D source names buildings by SCC building code, same as `D.groups[g].scc` here, which made the per-building join mechanical. Two buildings in that source share one SCC code with a sibling (Bader Hall + its New Extension both filed under 01133; Johnson Hall Annexe + Johnson M Block both under 00259) — those were pooled together into one group's data file. One 3D-source building, Bader Hall Technical Block, turned out to carry Design & Technology's own SCC code (01135) - it's DT's 3D data, not part of BA.
- Per-room floor assignment (Ground/First/Mezzanine/etc) isn't taken from the 3D source's own "Floor 0/1/2" labelling (which sometimes pools a mezzanine's rooms into the same "Floor 1" bucket as the proper first floor) - it's read off the room code's own letter prefix instead (G→Ground, F→First, M→Mezzanine, B→Basement, S→Second, T→Third), the same convention `tools/extract_rooms.py` already uses.
- The 3D view is an added way in, not a replacement for the flat per-room view: tapping a room in 3D, or picking a floor and choosing "Flat floor plan", hands off into the existing flat view (still the one wired into the Safe Site app for room linking, REACTs, asbestos and occupants) at that exact floor/room.
- Buildings this 3D source doesn't cover at all for our site (Swimming Pool, plus Johnson M Block and New Build as their own separate footprints) aren't placed on the plan by this change - they'd need their own footprint placement first, same as any new building would.
- Known gap, not yet solved: `tools/inline.py`'s standalone single-file copy (for the Base44 media library) doesn't carry `3d-engine.js` or the `3d/*.json` files, so its "3D view" button is a dead end there - only the live GitHub Pages copy has the 3D view working, for now.
