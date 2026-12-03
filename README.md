# KES Site Map

Interactive site plan for King Edward VI School, Lichfield, part of the KES Safe Site app.

## Files
- `index.html` - the map page (v23, includes the app bridge). Loads `plan.jpg` for the base plan.
- `plan.jpg` - the grit plan base image.
- `tools/inline.py` - builds `kes-site-plan-map-standalone.html` (image embedded) for uploading to the app's media library, where a single file is needed.
- `docs/integration-plan.md` - how the map and the Safe Site app share one data set.
- `docs/design-notes.md` - design rules, building facts and status.

## How it talks to the app
The map holds no keys and no private data. The signed-in app page loads buildings, rooms, room users and open REACTs and posts them to the map as `{type:'kes:appdata', data}`. The map posts requests back (`ready`, `save-building`, `link-room`, `add-occupant`, `set-occupant`, source `kes-map`) and the app performs the writes with the user's own permissions. Asbestos data is deliberately never sent to the map.

## Changes
Edit, commit and push to `main`. Do not put credentials, asbestos data or staff personal data in this repository.
