# App bridge (map <-> Safe Site app)

The app page `SitePlan.jsx` loads the map in an iframe and handles all data.

## App -> map
`{type:'kes:appdata', data:{buildings, rooms, occupants, remedials, isAdmin...}}` after the map posts `ready` and after every write. Only picked fields are sent. No asbestos.

## Map -> app (all carry `source:'kes-map'`)
- `ready`
- `save-building` {code fields: aka, year_built, materials, contact, info_note} - admin only, Building.update
- `link-room` - admin only, writes Room.scc_building + Room.scc_room
- `add-occupant` - any signed-in user, creates RoomOccupant with status Pending
- `set-occupant` - admin only, status Approved/Rejected/Ended with approved_by/at
The parent checks `e.source === frame.contentWindow` and performs writes with the user's own permissions.

## URL / navigation messages into the map
`#b=QB`, `#b=QB&r=G0017`; `{type:'kes:select',building}`, `{type:'kes:room',building,room}`, `{type:'kes:home'}`.

## App data model (live)
Building (+ aka, year_built, materials, contact, info_note); RoomOccupant (building_code, room_name, room_id, scc_building, scc_room, person_name, person_email, role, department, subject, form_group, year_group, when_used, detail, extension, is_main_user, status, approved_by, approved_at, valid_from, valid_to, note). RLS: create any signed-in user; read approved, own or admin; update/delete admin.

## Code crosswalk (map group -> app Building codes)
R1->4041, R4->4243, R5->5152, NC->SC, JH->JH+SB, BA->BA+HI; HB, YB, QB, PV, GZ, KH, SP, BY, DT, GA identical.
