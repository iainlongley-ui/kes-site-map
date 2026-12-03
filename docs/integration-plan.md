# KES map + Safe Site app integration plan (3 Dec 2026)

Goal (Iain): the map and the KES Safe Site app share ONE data set, readable and editable both ways. Planned layers: REACT per room, asbestos per building (restricted), room users self-registering (form room / teaching room), telephone extensions and other room info. Used on phones on site.

## Decisions (Iain, 3 Dec)
- REACT = a Remedial Action in the app: an issue raised or reported in a room or building (entity Remedial, ref REACT-nnn).
- Asbestos visible to the site team only: Iain, Mick Packwood, Stephen Howes. Enforce by role on the AsbestosItem entity, not by hiding it in the page.
- Room self-registration (user, role, extension) is approved by the site team before it goes live.
- SCC to KES room matching is a big job Iain will do later, AFTER the info is merged. So the merge must work with unmatched rooms (see below).
- A clearer version of the grit plan is coming (Iain will scan and upload).

## What the app already holds (read via the connector, 3 Dec)
- Building: code, name, scc_building_code, asset_count, rota_week, display_order, app_live. No AKA, build year, materials or contact fields yet.
- Room: building_code, name, extension, occupant_initials, notes, scc_building, scc_room (last two empty for most rooms), is_outdoor, active.
- SccRoom: scc_building, room_code, floor, description, space_types, item_count, highest_score, no_access.
- AsbestosItem: scc_building_code, scc_room_code, room, material, scores, risk_band, status, reinspection dates, photo, survey_file, log.
- Remedial: ref, building_code, room (free text, often null), asset_id, status, priority, category, fault_detail, raised_at, linked_record.
- Assessment (risk assessments with actions), Asset, Closure, etc. GritPlanLayout needs the connector re-authorised.

## Decision: one source of truth
- The Safe Site app database is the master. The map must not keep its own copy (today roomdetails, buildinginfo, mapfeatures live in the artifact db and browser storage: prototype stores to migrate).
- Production map = a page/component inside the app (same login, same entity calls). The artifact stays the design prototype. An iframe of the artifact is only a stop-gap: no app login, so no safe per-user edits or restricted data.

## Merge first, matching later (works with unmatched rooms)
- Building level works now: Remedial and AsbestosItem already carry a building code (SCC building code for asbestos), so REACT counts and the asbestos flag can show per building on day one.
- Room level needs the SCC link. Until a Room is linked, it still appears in the app and the map's room list as "not on plan yet", with its own extension, occupants and REACTs; it just can't be clicked on the plan. Asbestos and REACT for it show at building level.
- Iain's matching then happens gradually with Pick on plan, which writes Room.scc_building + scc_room. Each link lights that room up on the plan. No big-bang cut-over.

## Data model changes
- Building: add aka, year_built, materials, contact, note.
- Room: fill scc_building + scc_room over time via Pick on plan (write to the app, not browser storage).
- New RoomOccupant: room, user, role (form room / teaching room / department base / other), extension, added_by, status (pending / approved by site team), date. Replaces single occupant_initials.
- New map geometry store (outlines, room polygons, services, gates), keyed by SCC building + room code, versioned.

## Security
- Asbestos: site-team role only (Iain, Mick Packwood, Stephen Howes); entity-level rules; log each view; never copy asbestos data into the artifact or its db. Map shows a present marker only to that role.
- Roles: all staff (view map, add self to a room, pending approval), site team (approve, edit all, asbestos), admin.

## Phases
1. Write AKAs and building info to Building; add the new fields/entities (Base44 schema).
2. Move map data and building/room edits to read and write the app entities.
3. Embed the map as an app page; layers: REACT (building level first, room level as links are made), occupants and extensions, asbestos (site team).
4. Iain does the SCC/KES matching with Pick on plan.
5. Print plans and the new grit plan from the same data.
