# Roadmap / open items (3 Dec 2026)

## Room geometry from the SCC vector drawings (started 3 Dec 2026, redraw done 3 Dec 2026)
The SCC floor plans (PDF, vector) are the source for the floor/building/room layers. `tools/extract_rooms.py` reads wall lines and room-code labels (including labels outside rooms with leader lines and arrowheads), grows each room from its label, closing doorway gaps, and groups rooms into drawings by title and floor letter: 507 of 583 labelled rooms recovered across the 17 current-building sheets.

All 16 buildings that had both an existing hand-traced room set and a matching extracted drawing have now been redrawn: QB (sample, done first), HB, JH, YB, NC, PV, GZ, KH, GA, SP, BA, DT, 4243, 4041, 5152, BY. Method: for each building, fit a similarity transform (scale + rotation + translation, no shear/stretch, reflection corrected) between the centroids of rooms common to the old hand-trace and the new extraction, using least squares (Kabsch/Procrustes) with one robustness pass that drops and refits around any anchor room whose error is a clear outlier (kept the transform honest against a few badly-placed old guesses, e.g. QB's old G0020, HB's old G0026). Typical fit error 2-8px on buildings 150-800px across; applied, then visually checked (screenshot of every floor of every touched building, zero console errors) before committing. SC (Bader Staircases) has no SCC code so was left untouched, same as before.

Two sheets in the drawing set (Rifle Range 01124, Swimming Pool 01134) and five unnamed "Mobile" sheets (01125-01129) are buildings confirmed by Iain (3 Dec 2026) to no longer exist on site at all — never drawn, never added, excluded from the missing-room count (see design-notes.md).

Still to do: 64 rooms across real, current buildings have no traced outline yet (mostly Bader Hall's upper floors, Johnson Hall, the Leisure Centre, Johnson Hall Annexe/H Block, and the Garage) — these are gaps in the source drawings, not registration failures, so filling them means re-reading those sheets more carefully or flagging them as genuinely undrawn (plant rooms, voids) rather than forcing a fit. After that: retire any now-dead code path that still refers to the old hand-traced shapes, and get Iain's eyes on a few of the bigger redraws (Bader especially) next time he's walking those buildings.

## Room geometry, second pass: grafting in the 3D tool's own room footprints (started 3 Dec 2026, v49.9)
Separately from the `extract_rooms.py`/SCC-PDF redraw above, the "KES 3D Room Maps" tool Iain sent over (source of `3d/<group>.json`, see design-notes.md's 3D-view entry) carries its own per-floor room footprints - built from the same SCC drawings but a different extraction, and in several places more complete (whole floors the flat map has never had drawn: Sports Centre First floor, Bader Second floor, Johnson Hall Annexe/H Block upper floors) or simply cleaner than the current flat trace. Iain's steer: delete the old footprints, graft these on, building by building - see design-notes.md for the registration method and `tools/register_room_footprints.py`.
- **Done**: Q Block (QB), Ground floor - 33/38 rooms replaced. 5 kept their old shape: 3 have no resolved polygon in the 3D source (G0001, G0004, G0030), and 2 (G0032 "Plant", G0037 "Circ") are flagged - the 3D source has them as near-duplicate overlapping boxes, needs Iain's eyes on site to say which (if either) is right.
- **Still to do**, same method, one building/floor at a time: HB, JH, YB, NC, PV, GZ, KH, 4243, JH, 5152, 4041, GA, BY, DT, and Bader Hall's own floors (BA has five: Basement, Ground, First, Second, Third - Second is a genuine gap in the flat map today). Worth doing the two known gap-fillers (SP First floor, BA Second floor) early since those add real coverage rather than just tidying existing rooms.
- Each building's result is worth a quick visual sanity check (the comparison PNG the script writes) before patching it into `index.html` - room shapes feed the Safe Site app's room linking, so getting one wrong is worse than leaving a gap.
- **Furniture (v49.10), ON HOLD (3 Dec 2026, same day it shipped):** Iain isn't sure the flat plan needs it at all, and may have it removed from Q Block. **Do not** call the furniture step as the rest of the buildings above get their footprints done - geometry only, same as before v49.10 - until Iain says otherwise. `register_room_footprints.py`'s furniture extraction and `index.html`'s `#rfurn` layer stay in place either way (cheap to re-enable per building, or to drop from Q Block, whichever he decides).

## Next
1. Decide hosting: public repo + GitHub Pages (map loaded by URL) or private repo + upload to app media library. Point `MAP_URL` in SitePlan.jsx at the result; verify in preview; checkpoint; deploy only on Iain's yes.
2. Asbestos: restricted view for Iain, Mick Packwood, Stephen Howes only. Jane (admin) can currently read AsbestosItem, so a per-user "asbestos access" flag is needed. Server-enforced, never in the map file.
3. Save Room key/note (Room details) to the app; add a key field.
4. Site-team approval screen for pending room users.
5. Confirm regular staff have app logins for self-registration.

## Iain's tasks
- SCC/KES room matching with Pick on plan (about 140 rooms unlinked), after the merge.
- Scan and upload the clearer grit plan; re-trace grit routes and gates.
- Check whether "Sectional Concrete Building" (SCC 01130) and "Building 11" (SCC 01132) still exist on site — suspects both are gone, not yet confirmed (3 Dec 2026, see design-notes.md).
- Confirm T6 stoptap; walk the History Block extension.

## Design backlog
- Rework other elevations from reference photos (H Block, Sports Centre, History Block, Bailey curve, Bader wing heights); 6th Form is cladding in the elevation but should be brick.
- Optional South/East elevation switch; artifact thumbnail; routes layer for grit plan; gates in print.
- Update docs/design-notes.md for v19-v24.
