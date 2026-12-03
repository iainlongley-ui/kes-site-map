# App bridge (map <-> Safe Site app)

The app page `SitePlan.jsx` loads the map in an iframe and handles all data.

## App -> map
`{type:'kes:appdata', data:{buildings, rooms, occupants, remedials, isAdmin...}}` after the map posts `ready` and after every write. Only picked fields are sent. No asbestos.

Any app `Room` not already in the map's own (static, baked-in at build time) KES room list for that building is added to it live in `appLoad()` - so a room created via `create-room`/`merge-rooms`, or added directly in the app's Rooms admin page, shows up on the map immediately without a map rebuild. It won't survive a page reload without a fresh `kes:appdata` push (expected - the app is the source of truth), and it isn't placed on a floor plan until it's also linked to a drawn SCC room. A room is matched by name AND scc_room together, not name alone - deliberately, so several Room records that share a name (a merged room) each keep their own row instead of collapsing into one.

## Map -> app (all carry `source:'kes-map'`)
- `ready`
- `save-building` {code fields: aka, year_built, materials, contact, info_note} - admin only, Building.update
- `link-room` - admin only, writes Room.scc_building + Room.scc_room
- `create-room` {building_code, name, scc_building, scc_room} - admin only, from "Create KES room" on an unmatched SCC room in the building panel; Room.create (or, if a room of that name already exists in the building, Room.update with the SCC link instead of a duplicate)
- `merge-rooms` {building_code, name, scc_building, scc_rooms:[...]} - admin only, from ticking several unmatched circulation SCC rows in the building panel and choosing "Merge into KES room". Room.create, one per code, all sharing `name` - deliberately NOT one Room with several codes in scc_room, so asbestos/asset matching (which keys off a single scc_room per Room) needs no changes. A code already claimed by any existing Room is left alone rather than reassigned. Several Room rows sharing a name show as separate rows with that name in the KES rooms list - see the app -> map note above.
- `unlink-room` {building_code, scc_room} - admin only, from "Unlink" on an already-matched SCC row (undoing a wrong match, e.g. a room linked to the wrong KES name). Finds the Room by building_code + scc_room (not by name, since several Rooms can share a name after a merge) and clears its scc_building/scc_room - the Room record itself isn't deleted, it's just left with no SCC code until it's linked again. The map also patches its own in-memory copy immediately, so the row flips back to "Create KES room" without waiting for the app's next data push.
- `add-occupant` - any signed-in user, creates RoomOccupant with status Pending
- `set-occupant` - admin only, status Approved/Rejected/Ended with approved_by/at
The parent checks `e.source === frame.contentWindow` and performs writes with the user's own permissions.

## URL / navigation messages into the map
`#b=QB`, `#b=QB&r=G0017`; `{type:'kes:select',building}`, `{type:'kes:room',building,room}`, `{type:'kes:home'}`.

## App data model (live)
Building (+ aka, year_built, materials, contact, info_note); RoomOccupant (building_code, room_name, room_id, scc_building, scc_room, person_name, person_email, role, department, subject, form_group, year_group, when_used, detail, extension, is_main_user, status, approved_by, approved_at, valid_from, valid_to, note). RLS: create any signed-in user; read approved, own or admin; update/delete admin.

## Code crosswalk (map group -> app Building codes)
R1->4041, R4->4243, R5->5152, NC->SC, JH->JH+SB, BA->BA+HI; HB, YB, QB, PV, GZ, KH, SP, BY, DT, GA identical.
