# ATTRIBUTION

DEAD AIR uses two small openly licensed asset packs.  Everything else is original to this project.

## Third-party art

### Vintage office interiors, by Croomfolk

- Source: https://opengameart.org/content/vintage-office-interiors
- License: OGA-BY 3.0 (https://static.opengameart.org/OGA-BY-3.0.txt).  Attribution required.
- Files used (originals in `tools/gen_art/third_party/vintage_office/`):
  - `safe-noise.png`, `thindrawers-noise.png`, `paperstack.png`,
    `tableaddon1.png` (phone), `tableaddon3.png` (lamp): Eddie's office (`src/assets/bg/eddie_office.png`)
  - `bench2-noise.png` (green sofa): the hotel suite (`src/assets/bg/hotel_suite.png`)
- Changes: scaled 2x (nearest neighbor), composited into the backgrounds, then relit and
  color-reduced to the game palette along with the rest of the scene.

### 16x16 Detective Items, by ARoachIFoundOnMyPillow

- Source: https://opengameart.org/content/16x16-detective-items
- License: CC0 (public domain dedication).  Attribution is not required, but given anyway.
- Files used (originals in `tools/gen_art/third_party/detective_items/`):
  - `bottle.png`: the Reverb-tonic inventory icon (`src/assets/items/tonic.png`)
- Changes: scaled 2x (nearest neighbor).
- The other eleven inventory icons are original, drawn at 16x16 to match this pack's style.

## Original work

- **Backgrounds** (12): `tools/gen_art/scenes.py` and `props.py`.
- **Character sprites** (10 characters, 4-frame walk, both directions): `tools/gen_art/chars.py`.
- **Inventory icons** (11 of 12): `tools/gen_art/items.py`.
- **Music and sound effects**: generated at runtime with the Web Audio API (`src/js/audio.js`).  No audio files.
- **Code**: vanilla JavaScript, no libraries (`src/js/`).
- **Story and writing**: `STORY_BIBLE.md`, `src/js/data.js`, `src/js/game.js`.

Sign lettering inside the backgrounds is rendered at build time from DejaVu Sans / DejaVu Serif
(Bitstream Vera license, free to embed).  Small lettering that would not fit at 9 px uses the X11
misc-fixed 4x6, 5x7 and 6x10 bitmap fonts (public domain, from xfonts-base), converted for Pillow and kept in
`tools/gen_art/fonts/`.  The game page itself loads no fonts.

## Considered and not used

- "CyberNoir - Streets" (greenly, CC0): wrong era (neon cyberpunk) and painted rather than pixel art.
- "Noir Detective Tileset" (MYline media): custom license rather than CC or public domain, and 16x22 characters.
- "1-bit mystery icons": CC-BY-SA, which would have required share-alike on the whole game.

Every external file was checked against its listing page on 2026-12-18.
