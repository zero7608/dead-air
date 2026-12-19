# PLAN: Sprite-based Point & Click Murder Mystery

Working title: TBD (depends on scenario pick)
Engine: HTML5 canvas, vanilla JS (no build step, no deps at runtime)
Container: single self-contained Docker image (nginx serving static files)

## Reference feel
- Full Throttle / Monkey Island: irreverent humor, chunky pixel art, verb-cursor UI
- Thimbleweed Park: modern p&c QoL (save anywhere, no death-punishing, walkthrough hints)
- Grim Fandango: memorable noir tone, distinct characters per scene

## Core design pillars
1. 3 playable characters, switched out per chapter/mission (not free-roam swap —
   story-gated, like Full Throttle/Thimbleweed). Inventory + dialogue differ per character.
2. Murder mystery: body found, N suspects, clue graph, false confessions,
   one true solution. Player can accuse at the end; correct/incorrect endings.
3. Classic SCUMM-style verb cursor (Look / Talk / Use / Pick up / Open / Combine).
4. Complete world: multiple interlocking scenes, ambient animation, NPC schedules,
   background music (generated chiptune), sound FX (generated).
5. Irreverent humor in ALL text. Parody, not homage.

## Asset strategy
- All assets GENERATED in-repo (Python/PIL scripts, deterministic, palette-limited
  pixel art). No runtime downloads. Zero third-party licensing burden.
- Palette: shared 32-color EGA-ish palette across all scenes (cohesive look).
- Attribution: only needed if we use external CC assets; we won't unless asked.
  LICENSE + ATTRIBUTION.md still shipped, noting generated-original status.

## Architecture
- docker/            Dockerfile (nginx:alpine + static), no volumes needed
- src/               static site: index.html, game.js, data/, assets/
- src/data/*.json    scenes, dialogue trees, clue graph, character defs
- tools/gen_assets/  Python scripts that emit PNG sprites/scenes into src/assets/
- tools/gen_audio/   Python scripts that emit WAV/OGG music + sfx
- Tests: headless smoke test (puppeteer-less: node syntax check + curl endpoints)

## Game systems (JS)
- Scene renderer: layered PNGs, parallax optional, hotspots with polygon regions
- Dialogue engine: JSON trees with conditions/effects (give item, set flag,
  unlock scene, change character)
- Inventory bar + verb bar (SCUMM style)
- Save system: localStorage slots (Thimbleweed-style "anywhere save")
- Clue book / journal: auto-logged clues, suspect dossiers
- Audio: single <audio> pool, chiptune loop, ambient sfx per scene
- Ending logic: accusation screen -> grade -> epilogue slide

## Build phases (each = one context-budgeted step)
P0. Plan + scenario selection (this step)
P1. Scenario script: full story bible, characters, clue graph, scene list
P2. Engine skeleton: HTML/JS renderer, verb cursor, hotspot system, dev scene
P3. Asset pipeline: palette + generator scripts for scenes/sprites/items/UI
P4. Generate all art: backgrounds (8-12 scenes), character sprites (3 PCs +
    suspects, 4 directions, walk/anim frames), item icons, cursor set, font
P5. Audio pipeline: generated chiptune tracks + sfx bank
P6. Data: dialogue trees, inventory items, clue graph, chapter scripts for ALL
    3 playable characters and mission switches
P7. Gameplay integration: missions, switching logic, accusation + endings
P8. Polish: ambient anims, humor pass on all text, save/load, settings, credits
P9. Docker packaging + README + deploy instructions (subdomain-ready,
    single container, healthcheck)
P10. Verification: container run, headless smoke test, playthrough of one path

## Step discipline (low context window)
- Each phase writes files incrementally; never regenerate the whole tree.
- Progress tracked in PROGRESS.md (updated each phase).
- Big generated artifacts (PNG/WAV) produced by scripts, not by hand, so they
  are reproducible without burning context.