# Changelog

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
