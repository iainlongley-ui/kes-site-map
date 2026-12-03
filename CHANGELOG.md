# Changelog

## v49.1-v49.8 (3 Dec 2026)
Follow-up fixes and polish on the v49 3D view below, from testing it live in the app. These had been shipped and deployed one at a time but not written up here until now - this entry covers all of them.
- **v49.1**: the app embeds the map via `srcDoc` (a string of HTML, not a URL), so the new `3d-engine.js` `<script>` and `3d/<code>.json` fetches - plain relative paths - resolved against the app's own origin instead of the map's, and 3D 404'd inside the app even though it worked testing the map directly. Fixed with one `<base href>` tag pinning every relative reference to the map's own GitHub Pages URL.
- **v49.2**: Bader Hall's 3D data pools two source records ("Bader Hall" and its New Extension), each with its own full floor set, so the floor picker showed every floor twice. Merged same-floor record pairs into one (confirmed both wings share one coordinate frame first).
- **v49.3**: "why am I seeing the original facade drawings" - the 3D overlay only appeared once its data had finished fetching, so the old flat elevation sat visible underneath for a moment on every click. It now shows instantly with a loading message. Also added a grass-and-trees backdrop and roof texture, since Iain wanted some of the old illustrations' charm back.
- **v49.4**: support for labelling a linking corridor (e.g. DT/Bader's New Extension) "Towards <building>" instead of its bare SCC code in the 3D view. The lookup table (`K3D_LINKS`) starts empty - which room is the actual physical link is a fact only Iain can confirm on site, not one to guess at.
- **v49.5**: tapping a room in 3D now shows its linked KES name, occupant count and open REACT count alongside its size, pulled from the same app data the flat view uses - so a glance in 3D answers "what is this and is anything open on it" without switching views. The actual reconciliation forms (approve/reject, create/unlink) stayed in the flat view, reachable via "Flat floor plan".
- **v49.6**: soft sky gradient behind the exterior, stone sill/lintel detail around window bands, confirmed brick coursing (already in the ported code, just zoom-gated) renders correctly.
- **v49.7**: three fixes from live testing - (1) closing 3D was revealing the old flat screen underneath (it was always rendered there, just hidden) instead of the site overview - "Close" now goes all the way home; (2) building info, KES/SCC rooms and reconciliation needed to stay reachable without leaving 3D - added an "Info" button that slides the existing live panel up over the 3D view; (3) a tapped room sometimes showed "Not yet linked to a KES room" when the flat panel's own list showed it linked (e.g. Q1/G0003) - hardened the SCC-code match to ignore case and stray whitespace.
- **v49.8**: "3D should be the only option" surfaced a real gap - Pick on plan (linking an unmatched room) needs to tap the actual flat room polygon, but the 3D view now sits on top of it at all times, so picking silently did nothing. Pick on plan now steps out of 3D into the flat room plan to do the tap, then returns to 3D automatically once the room's linked or the pick is cancelled. Also: the "Flat floor plan" button's floor toggle used to flip back to the old facade illustration if you asked for the same floor you were already on (e.g. because Pick on plan had just set it) - now it's a plain one-way "show this floor", never a toggle. And since 3D is the only normal way in now, retired the old automatic facade illustration entirely (it only ever showed itself when no floor was chosen) rather than leaving it to reappear through some other gap later.

## v49 (3 Dec 2026)
- Iain sent over a separate "KES 3D Room Maps" tool he'd had built elsewhere: a tappable, rotatable, tiltable 3D model of every building and floor, furnished rooms included, built from the same SCC source drawings. His direction: "site plan, click on a building to see the pivotable and tiltable facade with doors, windows and the roof. Click again to see the layered floors, then select a floor, then select a room. All tiltable, rotatable, pivotable and zoomable."
- Clicking a building now opens that 3D model first: a rotate/tilt/zoom-able exterior with real roof shape, brick and windows, for every building the 3D source covers (16 of 17 - everything except the unlabelled Bader staircases). A floor dropdown switches to that floor's furnished 3D plan; tapping a room zooms into it on its own, still fully tiltable.
- A "Flat floor plan" button hands off from the 3D view to the existing flat, colour-coded room view (and the room, if one was tapped in 3D) - that flat view is what's wired into the Safe Site app (room linking, REACTs, asbestos flag, occupants), so that wiring is untouched; the 3D view is a new way in, not a replacement for it.
- The 3D geometry and furniture data live in `3d/<building>.json` (one file per building, fetched only when that building's 3D view is opened, ~30KB-1.1MB each) and the renderer in `3d-engine.js` (self-contained, so it can't collide with the map's own code) - neither is loaded until a 3D view is actually opened, so normal map use is no heavier than before.
- Known gap: the standalone single-file copy for the Base44 media library (`tools/inline.py`'s output) doesn't carry the 3D data or engine, so its "3D view" button won't work there - only the live GitHub Pages copy has it, for now.
- Buildings the 3D source covers that aren't on the site plan yet at all (Swimming Pool, Johnson M Block as a separate footprint, New Build as its own shape) aren't placed by this change - that's a separate job (where do they actually sit against plan.jpg), not a data problem.

## v48 (3 Dec 2026)
- Every building's room view was rendered in a 3D oblique extrusion, every room the same flat navy tint, with labels appearing only on the room you'd clicked. Iain, after seeing a flat, colour-coded, always-labelled schematic made elsewhere in under a minute: "every building needs to render like what you built for me in the separate chat." He's right - this is a better default for every building, not a one-off style for 51-52.
- Room view is now flat site-wide (no wall extrusion), every room coloured by type (Teaching/Resources/Store/WC/Circulation/Office/Plant, inferred from the SCC description) with a legend bottom-left, and every room carries its own label (KES name if matched, SCC code + type otherwise) all the time, not just the selected room - matching the clarity of a simple architect's room-use plan instead of a 3D model.
- A leftover "colour the whole floor by a single floor colour" feature was fighting the new per-room colours (one wash fill overriding them); removed since it no longer serves a purpose once rooms carry their own colour.
- Labels size themselves to the room and are skipped (not crammed in) when a room is too small to hold one legibly - the room still shows its colour, just no overlapping text.
- Checked this generalises past 51-52: Q Block (40 rooms, several unmatched) and H Block (multi-floor, floor switching) both render correctly with the new style.

## v46 (3 Dec 2026)
- v44's rectangle grid still had rooms that didn't share edges: a thin uncovered gap between G0009 and G0010, and G0001 drawn wide enough to overlap G0009 and G0004 - Iain, after a flat/no-gap test render: "none of the rooms touch, apart from where they overlap." Re-read the floor plan photo properly this time (it has no corridor strip in the G0007/G0009/G0010 row at all - those three just sit side by side) and rebuilt G0009, G0010, G0006, G0001, G0002 and G0003 so every boundary matches its neighbour exactly: G0009 now runs straight through to meet G0010, G0001 is a plain small rectangle holding just the corridor, and G0002/G0003 (the two WCs) split the remaining strip next to it. The small entrance-porch notch in the building's own outline now belongs to G0010 (it sits in G0010's row, not G0001's), rather than being stretched across both.
- Verified with shapely: all 10 room polygons valid, zero pairwise overlap above rounding noise, and the union of all rooms covers the building footprint bar a couple of invisible slivers at the footprint's own slightly irregular corners.
- Standing method for redrawing any building's rooms written up in `docs/design-notes.md` ("standing method for redrawing any building's rooms"): trace real wall positions from the best available source, build the flat 2D footprint as simple rectangles sharing exact edges, verify computationally before moving on, add perspective/walls last - not just for 51/52.

## v45 (3 Dec 2026)
- Wall height used to scale down for small rooms (capped to 40% of the room's shortest side), so a tiny WC got a short wall next to a classroom's full-height one - Iain: "make all the walls the same height so there are no shadows." Every room now extrudes to the same fixed height (site-wide, not just one building).

## v44 (3 Dec 2026)
- v43 only fixed G0001 and left the other 7 interior rooms as the original jagged, spiky traces - Iain, fairly: "is that how you think buildings work? what are the islands of green slop? look at the original and just give me that." He was right, it wasn't just G0001 - every small room in Rooms 51-52 had the same corrupted zig-zag geometry under the surface, it just hadn't been this visible until the building was viewed as a whole.
- Redrawn the whole interior from scratch as plain rectangles, measured directly off Iain's floor plan photo (wall positions read pixel-by-pixel, not estimated) and placed on a proper grid within the building's own true shape: two equal classrooms (G0008/G0004) either end, WC/store/resources rooms in a clean 2x2-ish grid in the middle, corridor (G0001) and entrance porch filling what's left. Flat, simple, rectangular - matches Iain's steer: draw the 2D footprint flat and connected first, add perspective/walls on top of that, don't hand-sculpt each room's geometry.

## v43 (3 Dec 2026)
- G0001 (External/Circ, Rooms 51-52) was a 27-point star-shaped mess - Iain: "why does it look like someone spilled it? it's a splat, not a vestibule." Measured the actual wall positions straight off his floor plan photo rather than inferring anything: in the real plan, G0001 is a simple, compact corridor running down the east side of the building (under the WC/disabled-WC/store cluster), not a shape wrapping round the whole middle of the building. Replaced the old point-soup with a clean 8-point facsimile of that - same east-side column, including the little entrance porch - built from the photo's wall positions and the building's own existing (already-correct) room edges, not estimated.

## v42 (3 Dec 2026)
- Iain's sense-check on v41 - fair challenge: "it's an oblong building, do we really need to hand-fit this?" Checked the actual building outline (b5152) as geometry: ignoring one small entrance-porch notch, it's a clean, flat-sided rectangle (~99 x 32 units) just rotated on the page, not a wonky shape - and all 8 untouched rooms (G0001-G0003, G0005-G0010), once read in that rectangle's own frame, sit neatly inside it in a sensible front-to-back order. They only look jagged in raw map coordinates because the building sits at an angle, not because they're wrong.
- The one thing that WAS wrong was my own v41 patch: I'd drawn G0004 as a plain upright rectangle, not rotated to the building's real angle, so part of it actually poked outside the true footprint - exactly the kind of mismatch Iain was asking about. Redrawn G0004 properly in the building's own rotated frame: same corner-to-corner, full-width, flush-to-the-end shape as G0008 at the other end, sized from where the known room cluster ends rather than guessed. SCC's own data backs this up independently - G0004 and G0008 are the only two rooms both described as "Teaching".
- Fixed a related bug found while on this: the app<->map building crosswalk (XW) had stale entries for three buildings (R1, R4, and R5/5152) that don't actually exist as map groups - those three are keyed by their literal SCC building code already, same as most buildings. Left in place, this meant live Room updates from the app (Create KES room / Merge / Unlink) would have been silently dropped for Rooms 40-41, 42-43 and 51-52 specifically, without a full map rebuild. Removed the three stale entries; CLAUDE.md's crosswalk note needs the same correction.

## v41 (3 Dec 2026)
- Fixed Rooms 51-52 (SCC building 14410, MFL Mobile) - confirmed with Iain this is the current building, just badly traced. From his photo of the real floor plan: the shape that was wrongly keyed "G0004" was actually the WC cubicle G0003 (now renamed), and the real G0004 (the second classroom, matching G0008 at the other end) was missing from the map entirely - the building's own outline was traced short, stopping right after the WC/store/resources cluster, so the second classroom's footprint was never there to draw into. Added G0004 as a plain rectangle the same size as G0008, and extended the building outline south to hold it.
- This is a best-effort reconstruction from a photo, not a precision re-trace from the original CAD/PDF plan - worth a look next time Iain's on the map to confirm the extended outline and G0004's exact edges look right, especially against whatever sits just south of it on the site.

## v40 (3 Dec 2026)
- Added "Unlink" to any already-matched SCC room in the building panel, so a mismatch (Iain: "accidentally marked a toilet as an entry corridor") can be undone - clears that Room's SCC link without deleting the KES room itself, so it goes back to "Create KES room" / can be matched to the right one. Looks the Room up by building + SCC code rather than by name, since a merge can leave several Rooms sharing a name.
- New `unlink-room` bridge message (`docs/app-bridge.md`), same admin-only model as the others.

## v39 (3 Dec 2026)
- Added "Merge into KES room" for circulation spaces: in the SCC rooms list, any unmatched circulation code (SCC description containing "Circ") now gets a tick-box; tick several and a bar appears to merge them under one KES room name (Iain: on New Chemistry, the whole entry corridor is one SCC code but in reality covers several circulation areas - wanted to fold them all under one KES room, e.g. "Entry Corridor").
- Deliberately NOT one Room record holding several SCC codes: it creates one Room per ticked code, all sharing the chosen name, so asbestos status and asset/REACT matching - which work by matching one scc_room to one Room - need no changes. The KES rooms list shows these as several rows with the same name, each with its own SCC badge, rather than one row with several badges (checked with Iain - the simpler, safer option given this touches asbestos matching).
- New `merge-rooms` bridge message (`docs/app-bridge.md`), same admin-only model as `create-room`/`link-room`. A code already linked to any Room is left alone, never reassigned.
- Fixed a bug in the live KES-room-list merge added in v38: it matched a newly-seen app Room by name alone, so a second Room sharing a name (exactly what merging needs) would silently vanish from the list instead of showing as its own row. Now matches by name + SCC code together.

## v38 (3 Dec 2026)
- Added "Create KES room" to the SCC rooms list in the building panel: any SCC room with no matching KES room now shows a button to add one on the spot, instead of having to go via the app's Rooms admin page and type the SCC code in blind (Iain: "we need a way to add a KES room code on the app so we can match SCC codes to KES rooms... on the building detail page... an option to CREATE KES ROOM"). Prompts for the room name, then asks the app to create it (or, if a room of that name already exists in the building, link it to this SCC code instead of duplicating).
- New `create-room` message in the app bridge (`docs/app-bridge.md`) - admin only, same permission model as the existing `link-room`/`save-building` messages. Needs the matching change on the app side (`src/pages/SitePlan.jsx`) to actually create the `Room` record.
- A room created this way (or added directly in the app) now shows up in the map's KES room list immediately, without a map rebuild - `appLoad()` merges in any app room not already in the map's own baked-in KES room list for that building.

## v37 (3 Dec 2026)
- Removed doors entirely - both the v36 3D door-panel rendering and the v35 door data/extraction - after the 3D version still wasn't what Iain had in mind. Map is back to no door representation at all (pre-v35 state). Rooms, walls, stairs and corridors (v32-v34) are untouched. The extraction method (fitting circles to the flattened swing-arc line segments, reusing each building's existing PDF-to-map transform) is documented in the v35/v36 entries above if doors are revisited later with a clearer idea of what "right" looks like.

## v36 (3 Dec 2026)
- Reworked the v35 door symbols: instead of a flat plan-view hinge+leaf line, doors now render as a small 3D standing panel (wood-toned, matching the room/wall extrusion style from v34) plus a dark pivot post, so they read as an actual door object against the wall rather than a drafting symbol (Iain: "lets take the doors off, that isnt what i meant, i was hoping we could show a 3d door on the walls"). Same underlying door data from v35 (hinge + swing-midpoint), only the rendering changed.

## v35 (3 Dec 2026)
- First pass at real door symbols (Q Block Ground only, as a prototype): instead of copying the architect's quarter-circle swing-arc convention, each door now draws as a hinge dot and a short leaf line at the opening (Iain: "show the doors as actual doors and not the arcs shown on the architects drawings/plans"). New data, not previously on the map at all.
- Extracted from the raw Q Block PDF (not the room-outline cache used so far): the architect's door swing arcs turn out to be quarter-circles flattened into ~45-60 tiny straight line segments rather than true curve objects, mixed in among ~1500 other line segments on the page (walls, fixtures). Found them by fitting a circle to every run of consecutive line segments and keeping the ones with a tight circular fit, a plausible door-width radius, and a ~70-110° sweep (confirmed against the real data: a clean population of 58 candidates, radius 5.5-11 units, nothing else in that shape range) - 4 were outside the building footprint and dropped as false positives, leaving 54. Each door is drawn from its hinge to the midpoint of its swing arc, i.e. a half-open leaf - we know the hinge and width precisely but not which way the door actually opens, so this avoids asserting a swing direction we can't verify.
- Placed on the map by re-deriving the same PDF-to-map fit transform used originally to trace Q Block's rooms (matching the raw extraction's room centroids against the current `D.roompolys.QB`, same technique as the Sports Centre First floor reuse in v30), so doors land in the right spot without re-fitting anything.
- New `D.doors[g][floor]` data (hinge + leaf endpoint pairs) and a `doorsl` SVG layer/`drawDoors()`, independent of the room/wall data - rolling this back, or not extending it to other buildings, doesn't touch anything else. Other 15 buildings still need their own PDF pass - same method, repeated per building.

## v34 (3 Dec 2026)
- Rooms in detailed view now render with a cheap pseudo-3D "raised block" look - a shaded wall face under each room, lifted toward a flat roof - while corridors/circulation (`d:"Circ"` in the SCC schedule) stay flat, as asked ("show the rooms in a rendered 3d style and the circulation spaces and corridors as flat"). Stairs also stay flat (they already get their own tread-pattern fill from v33). Wall height is capped relative to each room's own size so small rooms (cupboards etc.) don't look top-heavy. This is a pure rendering change in `buildRooms()` - `D.roompolys` is untouched, and it is applied sitewide rather than just Q Block, since the Circ/Stairs split needed no new data. Easy to roll back to flat rooms if it doesn't read well in practice - it's isolated to `buildRooms()`/`applyFloor()` and a few new CSS rules.

## v33 (3 Dec 2026)
- Stairs now render with a tread-line pattern instead of a flat fill, in detailed room view. Identified from the existing SCC room schedule (`d:"Stairs"` in the room data we already have - no new extraction needed), found 5 scheduled stairs sitewide (HB x3, KH x1, SP x1); only those with a traced polygon currently draw (HB G0010 has no outline yet, tracked in the existing backlog). Also confirmed along the way: 103 SCC rooms are scheduled `d:"Circ"` (corridors/circulation) - this is the data the 3D-rooms-vs-flat-corridors work (next) will key off.

## v32 (3 Dec 2026)
- Detailed floor/room view now hides the coloured building material wash (`#allrooms`) so only the room shapes themselves show (Iain: "when the detailed view is selected i want the drawn footprint to diappear and for JUST THE ROOMS to be shown").
- Rooms are drawn with a small individual gap between them instead of edge-to-edge: each room polygon is scaled in toward its own centroid by a small amount (capped so tiny rooms don't over-shrink), not the whole floor shrunk as one group (Iain: "slightly separate and intentionally gapped... gap each room individually"). This is a display-only change in `buildRooms()` - the underlying `D.roompolys` data from v31 (closed wall-thickness gaps) is untouched.

## v31 (3 Dec 2026)
- Rooms now tile each building edge-to-edge instead of floating with a visible gap (wall thickness) between them, across every redrawn building (Iain: "is it possible to make all rooms fit edge to edge in the footprint and not have the gaps?", on seeing Q Block). Each room is grown to meet its neighbours, capped at a small distance (10 units) so it only closes genuine wall-thickness gaps - it does not bleed into real undrawn areas (an empty floor like H Block Mezzanine, or SP First's last couple of missing rooms), which still correctly show as the void/not-yet-drawn overlay from v29.
- Added `tools/fill_gaps.py` alongside `tools/compute_noacc.py` - run fill_gaps first (it changes room shapes), then compute_noacc (it depends on the current room shapes), after any future redraw.

## v30 (3 Dec 2026)
- Sports Centre (Leisure Centre) First floor: 28 rooms now traced from the real SCC vector drawing (was 0). This floor had been skipped in the v28 rollout because there was no pre-existing hand-trace to anchor a fit against; discovered that its PDF and the Ground floor PDF already share one coordinate system (confirmed by overlaying both raw extractions unfitted - walls lined up exactly), so the floor was placed by reusing Ground's existing fit transform directly (anchor residual ~0.02px, i.e. exact) rather than fitting a new one.

## v29 (3 Dec 2026)
- Fixed: on a multi-floor building where a floor has no (or only partial) traced geometry, clicking in the empty area used to fall through to the building silhouette underneath and bounce you back to the facade/site view (reported on H Block Mezzanine). The floor overlay now sits above the building shape and swallows clicks, so nothing bounces back.
- Split the single "not accessible from this floor" grey/red-hatch overlay into two distinct, separately-computed states: grey **void space** (this patch of the building genuinely belongs to a different floor — we have real drawn geometry for it there) and amber **not yet drawn** (no geometry exists for this patch on any floor — a genuine gap in the trace, not a different floor). Dropped the old hatch pattern and permanent on-plan text for plain flat fills; each area now shows its explanation as a hover tooltip instead. The KES rooms panel has matching, accurate banners for whichever applies on the selected floor.
- Added `tools/compute_noacc.py` to regenerate both overlays from the current `D.roompolys` — re-run it after any future redraw so "not yet drawn" areas shrink automatically as rooms get traced.
- Recomputing against the current (v28) room geometry also surfaced that SP (Sports Centre/Leisure Centre) First floor has zero traced rooms at all (previously masked by the stale hatch data) — now clearly flagged amber as backlog, not silently blank.

## v28 (3 Dec 2026)
- Redrawn from the real SCC vector drawings: HB, JH, YB, NC, PV, GZ, KH, GA, SP, BA, DT, 4243, 4041, 5152, BY (15 buildings, on top of QB from v27 — all 16 buildings that had both an existing hand-trace and a matching SCC sheet). Rooms are far more complete and accurate; biggest gains are Bader Hall (56 rooms -> 87) and Johnson Hall (40 -> 57).
- Confirmed with Iain: Rifle Range (SCC 01124), Swimming Pool (SCC 01134) and five unnamed Mobile sheets (SCC 01125-01129) no longer exist on site. These are never drawn and never counted as missing — see design-notes.md.

## v27 (3 Dec 2026)
- Q Block (QB): first building redrawn from the real SCC vector drawing. 38 rooms now traced accurately (was 27 rough hand-traced ones), fitted onto the existing site plan by matching 27 shared room centroids between the old and new shapes (mean fit error ~4.5px on a ~190px-tall building, i.e. well under 3%). Same technique will be used to redraw the rest of the buildings.
- Checked every extracted sheet against its titles: 76 of 583 SCC rooms across the site still have no traced outline (mostly Bader Hall upper floors, Johnson Hall, the Leisure Centre and a few mobiles) — tracked for the next pass, not yet actioned.

## v26 (3 Dec 2026)
- Mobile-building map tags now show the room numbers instead of the old internal R1/R4/R5 codes: Rooms 40-41 shows "4041", Rooms 42-43 shows "42/43", Rooms 51-52 shows "51/52".
- Q Block: added Q2 (SCC G0028) to the KES room list.

## v25 (3 Dec 2026)
- Rooms are labelled by their KES name on the map and on printed sheets (SCC code small underneath in print). No SCC code is shown on the map for a matched room.
- A room with no KES match yet shows its SCC code in amber with "awaiting KES match", on the map, in print and as a badge in the room panel.
- Room panel opens with the KES name, SCC building and room code, SCC description and floor, then key, note, room users and open REACTs.
- tools/extract_rooms.py: fixes for repeated room codes on one sheet, rotated (new-build) sheets, window openings in outside walls, and open-plan spaces (flagged as approximate).

## v24 (3 Dec 2026)
- Print dialog: whole site (choose layers), one building (all floors on one sheet with SCC and KES room names, optional room-list pages), or all buildings (walk-around pack).
- First view is focused on the buildings (zoom out for the fields). Oblique view and Isolate building are always on and removed from the key; the key is a small collapsed tab at the top left.
- Building name plate moved out of the drawing into a small card at the top right of the elevation view; panel header is compact unless editing, so the room list gets more space.
- Layers/meters key hidden once a building is selected (elevation, floor and room views); still shown on the whole-site view.
- Fix: the building header (including the Edit building info form) scrolls, so the bottom of the form is reachable.

## v23 (3 Dec 2026)
- App bridge: receives `kes:appdata` from the app; shows open REACT counts per building and room, room users with Approve/Reject/End (admins), add-a-user form; saves building info and Pick-on-plan links back through the app.
## v22
- Edit building info (AKA, year built, materials, contact, note).
## v21 / v23 bar
- Pick on plan opens the right SCC floor plan; building info gets priority in pick mode; slim bottom pick bar for phones.
## v20
- Elevation labels (floor chips, name plate) always on top of trees and shrubs; AKAs shown on each building.
## v19
- See project notes (elevation refinements).
## v4-v18 (24 Nov 2026)
- Site view, building flow (elevation -> floor plan -> room), illustrated elevations, services layer, trees, materials. Details in docs/design-notes.md.

