# Roadmap / open items (3 Dec 2026)

## Room geometry from the SCC vector drawings (started 3 Dec 2026)
The SCC floor plans (PDF, vector) are the intended source for the floor/building/room layers. `tools/extract_rooms.py` reads wall lines and room-code labels (including labels outside rooms with leader lines and arrowheads), grows each room from its label, closing doorway gaps, and groups rooms into drawings by title and floor letter. First results: clean on small buildings (SEN ground, D&T ground, Bader mobiles, garages, toilet block); 75-95 percent on larger sheets; Johnson/Annexe/Bader multi-drawing sheets still mis-group some rooms. Still to do: tighten grouping, report every missing code against the SCC list, register each drawing onto the map (fit to already-placed rooms/outlines), write into index.html data, then retire the old traced polygons. Drawings themselves are not stored in this repository.

## Next
1. Decide hosting: public repo + GitHub Pages (map loaded by URL) or private repo + upload to app media library. Point `MAP_URL` in SitePlan.jsx at the result; verify in preview; checkpoint; deploy only on Iain's yes.
2. Asbestos: restricted view for Iain, Mick Packwood, Stephen Howes only. Jane (admin) can currently read AsbestosItem, so a per-user "asbestos access" flag is needed. Server-enforced, never in the map file.
3. Save Room key/note (Room details) to the app; add a key field.
4. Site-team approval screen for pending room users.
5. Confirm regular staff have app logins for self-registration.

## Iain's tasks
- SCC/KES room matching with Pick on plan (about 140 rooms unlinked), after the merge.
- Scan and upload the clearer grit plan; re-trace grit routes and gates.
- Confirm T6 stoptap; walk the History Block extension.

## Design backlog
- Rework other elevations from reference photos (H Block, Sports Centre, History Block, Bailey curve, Bader wing heights); 6th Form is cladding in the elevation but should be brick.
- Optional South/East elevation switch; artifact thumbnail; routes layer for grit plan; gates in print.
- Update docs/design-notes.md for v19-v24.
