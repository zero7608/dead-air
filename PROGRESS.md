# PROGRESS — DEAD AIR

- [x] P0  Plan + scenario selection (user picked "Dead Air", scenario 1)
- [x] P1  Story bible: STORY_BIBLE.md (solution, clue graph, cast, 12 scenes, chapter map)
- [x] P2  Engine skeleton: canvas renderer, verb cursor, hotspots, dialogue engine, save/load
- [x] P3  Asset pipeline: deterministic PIL generator (seed 1953, 34-color EGA-ish palette)
- [x] P4  Generate all art: 12 backgrounds (640x400), 6 chars x 2 dir walk sheets, 12 item icons, UI, font
- [x] P5  Audio pipeline: Web Audio API chiptune + SFX (runtime-generated, no pre-recorded files)
- [x] P6  Full data: dialogue trees, clue graph, chapter scripts (all in data.js)
- [x] P7  Gameplay integration: missions, char switching, accusation/endings (game.js)
- [x] P8  Polish: save/load (localStorage), credits in index.html, ATTRIBUTION.md
- [x] P9  Docker packaging + README + deploy instructions
- [x] P10 Verification: container build + smoke test (docker run, curl endpoints, 200 OK)
- [x] P11 Full playthrough test: CH1->CH2->CH3->CH4->accusation, all 5 key clues, "full" ending, 0 page errors

- [x] P12 Art v2 (Claude, 2026-12-18): new generator tools/gen_art/ — 12 lit/dithered backgrounds built to the hotspot rects, 10 characters at 48x96 with 4-frame walks (velma/earl/cadence/zoom no longer borrow sprites), 12 icons; player character now drawn and walks to clicks; OGA-BY office furniture + CC0 bottle credited in ATTRIBUTION.md; container on :8386
- [x] P13 v2 expansion (Claude, 2026-12-18): Claude fully took over from Hermes.  New design in DESIGN_V2.md: consistent timeline, 16 evidence clues + 5 red herrings, 6 new scenes (Studio B, records room, Elm Street, coroner, Dead Yagi bar, Bill's apartment), 3 new NPCs (Mabel, Dr. Graves, Philo), ~25 item puzzles, chapter goals notebook, per-character fail lines, Chapter 4 staging with SWITCH, six-question evidence confrontation with strikes.  Engine/dialogue/UI rewritten (real verbs, item use, combine, hover sentence line, save on every scene change).  tools/test/playthrough.js passes the whole game end to end.
- [x] P14 v3 expansion (Claude, 2026-12-18): Sheriff's office, control booth, hotel ballroom; Dobbs, Gus, Pemberton; 5 new evidence clues; 9-question finale.  Playthrough test: 257 lines, 6,184 words, 135 clicks; estimate 29 min skimming, 42 min reading everything (knowing the solution).

## Decisions log
- 2026-12-17: Scenario = Dead Air (radio noir). Culprit = Milestone Eddie.
- 2026-12-17: Logical resolution 640x400, CSS pixel-scaled; side-view sprites (SCUMM).
- 2026-12-17: All assets generated in-repo (no external CC deps) => attribution file only documents that fact.
- 2026-12-17: Generator bug fixes — int() cast for font width sum, flat polygon coords, restored 3 item polygons.
- 2026-12-17: Background filename mismatch resolved: generator now emits scene-id filenames (studio_a.png, eddie_office.png, etc.) to match ASSET_MANIFEST; removed old bg_*.png duplicates.
- 2026-12-17: Verified headlessly — 35/35 assets loaded in browser, zero page errors, zero failed requests.
- 2026-12-17: Fixed chapter gating deadlock — ch2 gate changed from requiring c_phone (unreachable in ch1) to c_staged (reachable); ch3 gate simplified to dial_done === 4 only.
- 2026-12-17: Fixed soft-lock in look_accuse_sign handler — removed call to non-existent UI.accuse(), changed to inline dialogue directing player to talk to Eddie.
- 2026-12-17: Added to_station hotspot in main_street to allow ch2 announcer to reach studio_a -> backstage -> catwalk.
- 2026-12-17: Docker image builds and runs successfully; smoke test passes (HTTP 200 on index and JS assets).
- 2026-12-17: README.md and ATTRIBUTION.md written; all phases P0-P10 complete.
- 2026-12-17: Full playthrough harness (tools/test/playthrough.mjs) verified end-to-end: all 5 key clues, "full" ending, 0 page errors. Harness copied from /tmp/deadair-test into repo.
- 2026-12-18: Art v2. v1 PIL art kept in tools/gen_assets/ for reference only; build.py in tools/gen_art/ is the source of truth for src/assets.
- 2026-12-18: Rejected CyberNoir (wrong era, not pixel art), MYline noir tileset (custom license), 1-bit mystery icons (CC-BY-SA).
- 2026-12-18: README story section corrected (it described a reporter and a victim named Sal Vitiello, neither of whom exist).
- 2026-12-18: v2 rewrite.  Old v1 data.js/game.js kept only in git history / backups; STORY_BIBLE.md is the v1 story and is superseded by DESIGN_V2.md where they disagree (timeline, 3:42 death, soundcheck disc).
- 2026-12-18: Shared case inventory across characters (the three are working one case); spent items are removed so the bar stays one row.
- 2026-12-18: Red herrings are not labeled in the evidence menu; giving one as evidence costs a strike.
- 2026-12-18: Hotspot audit: zero overlaps in all 18 scenes. NPC hotspots follow their sprites (actor:), nested hotspots split (archive shelves, catwalk rail), Main Street sign bands use unless: so the dial spots don't overlap the doors.

## P15 Sign lettering pass (2026-12-18)
- `Canvas.text` takes `maxw` and shrinks to fit; sizes under 7 px use the public-domain X11 4x6 / 5x7 bitmap fonts (`tools/gen_art/fonts/`), with anchors placed by hand since Pillow ignores them for bitmap fonts.
- `Canvas.plaque` draws a sign sized to its own text.  Door plates size to their label; posters scale their lines to fit vertically.
- Fixed ~30 overflowing or illegible signs (door plates, posters, Main Street window signs, switchboard nameplate, danger sign, evidence cabinet, clock-start log, etc.).  Removed the "WDFL TOWER" label that was hidden behind a building.
- Playthrough 0 errors, hotspot audit 21/21 clean.  Deployed to deadair.thinkleet.net.

## P16 Illustrated wall art (2026-12-18)
- New `tools/gen_art/posters.py`: the text-only posters became illustrated pieces at the same rectangles (hotspots unchanged): ear chart with labeled parts, Snellen eye chart, gilt diploma with seal, Captain Zoom rocket poster, two Soggy Wheeties ads (box mascot + bowl), banana-peel SAFETY FIRST, sheriff's bulletin board (stapler mugshot, Biscuit, Dobbs campaign face), SILENCE IS GOLDEN ingot + FIRED stamp, NO GOSSIP operators, Guiding Light lighthouse one-sheet, ballroom seating plan.
- Art text matches look text (eye chart "BUY TONIC", diploma "Doctor of Medicine", sign signed E.M.); ear look line mentions the labels.
- `Canvas.ellipse` no longer writes NaN when given a None fill.

## P17 Main Street window scale (2026-12-18)
- Velma's and Earl's upstairs windows were hand-drawn boxes several grid windows wide, with name plaques under them.  Each is now one regular 20x22 grid window (Velma: pink, curtains, beehive silhouette, red building top floor; Earl: organ silhouette, green building top floor).  Plaques removed; hover names identify them.
- Hotspots: to_velma 114,66,36,38; to_earl 570,56,36,38; to_earl_left removed; dial_earl moved beside Earl's window (536,56,34,38) with its blink at 550,71.  Playthrough 0 errors, audit clean.

## P18 Deputy Moose (2026-12-18)
- `posters.moose_head`: shoulder-mount moose on a shield (palmate antlers with tines, long face and bulbous nose, side ears, bell with the tin star from the look text, centered DEPUTY plate).  Same 424,48,60,60 hotspot.

## P19 Background detail pass (2026-12-18)
- New functions in `tools/gen_art/posters.py`, each drawn inside the old rectangle so no hotspot moved:
  - Portraits with real faces matching the sprites: Eddie's "OUR LEADER" oil (bald dome, gray fringe, smirk, unearned cleft chin, hand in jacket), Bill's signed glossy at the Dead Yagi (slick hair, grin, tux, mic), Bill's "WDFL 10 YEARS" photo (Bill with his arm round a ribbon mic with a bow), Earl's 1947 Employee of the Month in sepia (more hair, round glasses, an actual smile).
  - Mr. Bones: skull with sockets, nose hole and teeth, ribcage, spine, pelvis, dangling arms, a tonic bottle in hand, on a three-wheeled stand.
  - MOOD-O-MATIC: marquee sign, graduated organ pipes, SAD-to-$$ mood meter (needle on SAD), mood stop tabs, proper keyboard, glowing tubes behind a deco grille, jingle tape curling out of a slot, pedals, and the "replaces 1 (one) Earl" price tag.
  - Earl's pinned drafts are sheet music: staves and notes, #47 X'd out, #48 coffee-ringed and struck, "why me" with two notes sliding downhill and a tear.
  - Ratings chart on graph paper with axes; the red line runs off the paper and down the wall to an arrowhead.
  - Eddie's coat rack drawn by hand (fedora, pinstripe overcoat) instead of the dark OGA silhouette; `coathanger-noise.png` and `coat.png` no longer used.
  - Bill's kitchenette: glass-door hutch with one plate, one cup and stacks of Kitty Supper, over a rounded FROSTEE icebox with a cat magnet.
  - Rotary tables: draped cloths with folds and scalloped hems, place settings, the ham with a face, a flower centerpiece, gold fringe and the E.M. place card with three empty glasses at the head table.
- Playthrough 0 errors, hotspot audit 21/21 clean.

## P20 Mabel behind the bar (2026-12-18)
- Mabel walked at y=302, in front of the counter, so she looked like she was floating in front of the bar.
- Engine: scenes can list `fronts` (background cut-outs with a `base` line) that depth-sort with the actors, so an NPC can stand behind scenery and the player still walks in front of it.  Actor hotspots accept `clipY` so the click box stops at the counter top.
- `build.py` cuts `assets/ov/fg_dead_yagi.png` (the counter) out of the finished Dead Yagi background.  Mabel now patrols at y=276 behind it (waist up visible); her hotspot is clipped at y=248.
- Playthrough 0 errors.  The audit now reports Mabel's head overlapping the bottle shelf behind her; she is listed later, so clicks on her win, which is the intended result.

## P21 Small-sign lettering and the floating turntable (2026-12-18)
- DejaVu Sans Bold at 7-8 px rasterizes Y as T and breaks X ("LOBBT", "NO ENTRT", "SFI", "EXCHANGE", "an-thing"); 86 labels used those sizes.  `px.fit_font` now gives 7-8 px requests DejaVu 9 px (same cap height, clean glyphs), then the X11 6x10 bitmap (added to `fonts/`), then 5x7 and 4x6.  Non-Latin-1 strings (the BASEMENT arrow) stay TrueType.
- Text pixels plus a 1 px halo are now quantized without dither (`Canvas.crisp`), so letter edges stay clean.
- STATION MGR on Eddie's door got maxw 56 so it stays on the glass.
- Studio A: the clock-start turntable floated on the wall above the console; it now sits on a pedestal down to the console deck.
- Playthrough 0 errors; audit unchanged (Mabel over the bottle shelf, intended).

## P22 Characters 30% bigger (2026-12-18)
- Characters were 96 px tall next to ~180 px doors (doorknob height).  `chars.py` now draws on the same 48x96 logical grid but rasterizes at K=1.3 through a scaling ImageDraw stand-in, so frames are 62x125 with crisp, native pixels (no resampling).  `Spr.px/rect` and the stubble pass map logical pixels to real ones.
- Engine: NPC click box `ACTOR_BOX` is now 44x120 (was 34x92).  The renderer already read frame size from the image.
- Mabel's bar line moved to y=288 so the counter still cuts her at the waist.
- Playthrough 0 errors; audit unchanged (Mabel over the bottle shelf, intended).

## P23 Phones and tablets (2026-12-18)
- `fit()` scales below 1, measures the HUD in up to three passes, and drops margins on small screens; re-runs on resize, orientation and fullscreen changes.
- Touch: first tap on a hotspot arms it (gold corner brackets, sentence line shows the action) and walks toward it; second tap acts.  `body.touch` swaps "click" for "tap" in hints.
- FULL button (fullscreen plus landscape lock where the browser allows), a rotate prompt for portrait phones with a "Play anyway" escape, compact HUD under 700 px.
- Tested in emulation at 844x390, 390x844 and 1024x768 (tablet): no page errors.

## P24 Walk first, talk animation, background life (2026-12-18)
- Clicking a hotspot walks the player to it (`approachX`) and acts on arrival (`Game.pending`, `tickPending`); doors walk to the door.
- Talk sheets (`*_talk_1/2.png`): standing pose, mouth flaps at 9 Hz while the line is typing, a hand gesture.  NPCs stop patrolling and face the player during dialogue.
- `ambient:` effects per scene (rain, sign flicker, ON AIR pulse, tower beacon, dust motes, switchboard lamps, the Mood-O-Matic needle, tube glow, Static's tail).
- Playthrough uses `Game.walkMul = 12` so it still runs in about 30 s.

## P25 Footsteps and room sound (2026-12-18)
- All WebAudio, no files: a shared 2 s noise buffer, `Audio.step(floor)` on every other walk frame (wood, tile, street, grass, metal), and `Audio.room(kinds)` per scene from `room:` in data.js: rain, wind, mains hum, light buzz, clock tick, bar murmur with glasses, typewriter with bell, switchboard rings, police radio, cat purr, diner order bell.
- MUTE button and the M key; the choice is remembered in localStorage.

## P26 Epilogues (2026-12-18)
- `Script.run(steps)`: a small cutscene runner (spawn, walk, wait until still, face, sfx, toast, flags, fade).  Clicks on the room are ignored while one plays.
- Each ending now plays out in Studio A before the narration cards: LIVE CONFESSION (Dobbs arrests Eddie, the Announcer puts WDFL back on the air), SOLID CASE (Dobbs takes Eddie, Sally names herself manager), FLIMSY CASE (Eddie walks out whistling).  Then a fade to the title with the score.
- Playthrough follows the epilogue to the title screen; the other two endings checked with `endings.js` (no errors, both reach the title).

## P27 The Sunny Side Diner (2026-12-18)
- New room behind the DINER door on Main Street; the telephone exchange is now up the diner's stairs (exchange door relabeled DINER).
- Dot the waitress (new sprite, behind the counter via `fg_diner`).  Her ticket spindle gives c_tab, Eddie's tab for Gus's lunch plus her sighting of Eddie running hatless toward the hotel at 3:50; it answers both "Where was the engineer?" and "Where was Eddie before four?".  Bill's booth gives a red herring, c_napkin ("Last one, Dot.  Sorry.").
- Optional: the main path does not need the diner.  Playthrough 0 errors; audit clean apart from the intended Mabel overlap.

## P28 Fire TV / Android TV app (2026-12-18)
- `android/`: a small WebView app (no Gradle, no libraries).  The game ships inside the APK (assets/www, served from https://appassets.androidplatform.net/), saves in localStorage, keeps the screen on, and appears in the Fire TV / Android TV launcher (LEANBACK_LAUNCHER, 320x180 banner).
- `src/js/tv.js`: an on-screen pointer that sends ordinary mouse events, so the game is unchanged.  Remote: D-pad moves (speeds up while held), Select acts, Back goes back (notebook, then title, then exit), rewind/fast-forward jump between hotspots, play/pause changes verb, menu opens the notebook.  Controller: left stick or D-pad moves, A acts, B back, X verb, Y or Start notebook, L1/R1 jump, Select mute.  Up/down step between buttons on the title and in dialogue choices.  Try it in a browser with `?tv=1`.
- Build: `android/build.sh` -> `android/out/dead-air-firetv.apk` (about 1.8 MB, minSdk 22 = Fire OS 5 and up).  Signing key `android/release.keystore`, password in `android/keystore.properties`: keep both, updates must use the same key.
- Tested in the Android emulator (API 36 phone image) with simulated remote and controller key presses: start, dialogue, hotspot jumps, verb, notebook, back to title, exit.  Not yet tested on a real Fire TV or with a real controller's analog stick.

## P29 Text overlap pass (2026-12-19)
- The dialogue box reserves a strip under the text for the continue hint (click / tap / press A).  Before, the hint sat on top of any last line that ran to the right edge: 5 lines on desktop, 34 at phone size.
- Signs moved onto their own plates or clear of the art: MIND THE STEP (was across the bottom stair), CATWALK (railing posts ran through it), SUNNY SIDE (straddled the window sill), FILES, DOWN, 6PM.  The transmitter fence now runs behind the cabinet instead of through "50,000 WATTS".  Ratings chart months respaced so the falling line clears JUL; the moose's DEPUTY plate dropped below the tin star.
- Checked: full playthrough with a text-overlap checker at 1000x760, 844x390 (touch) and 1920x1080 (TV), 0 issues; all 804 long strings in data.js/game.js rendered in the dialogue box at four sizes, 0 issues; hotspot audit clean; playthrough 0 errors.  Deployed.
