# KES Site Map - instructions for Claude

Owner: Iain (Site Supervisor, King Edward VI School, Lichfield; product owner of the KES Safe Site Base44 app). UK English. Work in small versions and say what changed.

## What this is
`index.html` is a single-page interactive map (SVG + vanilla JS, no build step) with `plan.jpg` as the base. It is shown inside the KES Safe Site app (Base44, appId 6aacec935fdcaee940b0c0d8, https://kes-safe-site.base44.app) on the page `src/pages/SitePlan.jsx`, which feeds it data over postMessage. See `docs/app-bridge.md`.

## Rules
- The app database is the master. The map never keeps its own copy of real data (localStorage `kesBInfo`, `kesLinks`, `kesDetails` and the artifact db are prototype stores being retired).
- NEVER put asbestos data, staff personal data, keys or passwords in this repo or send asbestos to the map. Asbestos is for the site team only (Iain, Mick Packwood, Stephen Howes), enforced in the app.
- Room join key is SCC building code + SCC room code together. Codes repeat across buildings.
- Map group codes differ from app Building codes only for a few buildings: NC->SC, JH->[JH,SB], BA->[BA,HI]. Every other building (Rooms 40-41, 42-43, 51-52 included) is keyed by its own SCC building code already - don't add stale XW entries for those (v42 removed three that had crept in and were silently dropping live Room updates for exactly those buildings).
- Do not deploy the Base44 app, change entity permissions, or enable GitHub Pages without Iain's explicit yes.
- Commit small, message says what and why. One version bump per user-visible change; record it in CHANGELOG.md.

## Editing the map
- `index.html` is large (about 260 KB). Search with grep, edit with exact replacements, do not rewrite it whole.
- Definitions used early (`AKA`, `akaOf`, `applyBI`) must stay above first use, or the page renders blank (temporal dead zone).
- Headless test recipe: inject `*{transition:none!important}`, select with `KESMap.select(code)`, `cancelAnimationFrame(anim)`, `setVB(__eb())` for the elevation. Test the bridge by posting a fake `{type:'kes:appdata',data}` message.
- Build a single-file copy for the app media library: `python3 tools/inline.py`.

## Status and next steps
See `docs/roadmap.md`. Design rules and building facts: `docs/design-notes.md`. Integration decisions: `docs/integration-plan.md`.
