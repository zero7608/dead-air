# DEAD AIR — A Murder Mystery, Live on Air

A sprite-based, SCUMM-style point & click murder-mystery adventure. Three playable characters, one dead radio host, and a transmitter shed full of secrets.

## What This Is

- **Engine**: HTML5 canvas, vanilla JS (no build step, no runtime dependencies)
- **Art**: generated in-repo by Python scripts (`tools/gen_art/`) plus two small openly licensed packs; see ATTRIBUTION.md
- **Audio**: Web Audio API (runtime-generated chiptune + SFX, no pre-recorded files)
- **Container**: Single self-contained Docker image (nginx serving static files)

## Playing Locally

### Option 1: Docker (recommended)

```bash
docker build -t dead-air -f docker/Dockerfile .
docker run -d --name dead-air -p 8386:80 --restart unless-stopped dead-air
# Open http://localhost:8386
```

### Option 2: Static server

```bash
cd src
python3 -m http.server 8080
# Open http://localhost:8080
```

### Option 3: Just open it

Open `src/index.html` in a browser. (Some features may be limited by CORS when using `file://`.)

## Deployment

The Docker image is self-contained. Copy it to any webserver and bind a subdomain:

```bash
# On your webserver:
docker load < dead-air.tar
docker run -d -p 80:80 dead-air
# Point your DNS/subdomain at this server
```

Or export the image:

```bash
docker save dead-air | gzip > dead-air.tar.gz
```

## The Game

### Story

Static Falls, 1953.  At six o'clock Whistling Bill Braddock, the town's favorite radio star, starts a joke on the air ("So Bill walks into a bar, and... and...") and stops.  Dead air.  The station manager says he fell down the backstage stairs.  It wasn't the stairs, and it wasn't six o'clock.

Three characters, four chapters, twenty-one scenes, twenty-one pieces of real evidence and five red herrings.  A run that knows the solution takes about 29 minutes skimming and 42 reading every line; a first-time player will take longer.  The full walkthrough and the true timeline are in DESIGN_V2.md (spoilers, obviously).

1. **Jack Marlow, P.I.** (Chapter 1): hired to sign an insurance form that says "accident."  Studio A, backstage, Eddie's office, Elm Street, the county coroner, the sheriff, and the Dead Yagi bar.
2. **The Announcer** (Chapter 2): Bill's sidekick, never blinks, only speaks in announcer voice.  Tune into four radios on Main Street, unchain the catwalk ladder, get a kids' show host to talk, interview an engineer who can only hear you through a microphone, and play a disc nobody was supposed to hear.
3. **Roxie Write** (Chapter 3): soap star who treats real life like episode 401.  Talk past the night janitor, crack Eddie's safe, feed a dead man's cat, help the Rotary secretary with her minutes, break an alibi, and rig the transmitter with a bait jingle.
4. **The Midnight Broadcast** (Chapter 4): switch between all three to set the trap, then name the killer and answer each of his nine excuses with the right evidence.

### Controls

- **Verbs**: LOOK, TALK, USE, PICK UP, OPEN (keys 1-5).  Pick a verb, then click something.  The line at the bottom of the screen says what will happen.
- **Inventory**: with LOOK, clicking an item describes it.  Otherwise clicking an item selects it: click a hotspot to use it there, or another item to combine them.  Esc deselects.  The mouse wheel scrolls the inventory.
- **NOTES** (or N): the case notebook, with this chapter's goals and every clue so far.
- **SWITCH**: change characters (Chapter 4 only).
- Space or click advances dialogue.  The game saves itself on every scene change; Continue on the title screen resumes.

### Endings

The confrontation is nine questions.  Each wrong piece of evidence is a strike.

- **Live Confession** (0-1 strikes): Eddie confesses, on the air, to the whole town.
- **Solid Case** (2-4 strikes): Eddie lawyers up and gets twenty years anyway.
- **Flimsy Case** (5+ strikes): Eddie walks out whistling, and the game tells you to try again.
- **Wrong suspect**: Eddie laughs at you and you get to pick again.

## Development

### Project Structure

```
sprite/
├── src/
│   ├── index.html          # Main entry point
│   ├── styles.css          # UI styling
│   ├── js/
│   │   ├── engine.js       # Core game loop, scene rendering, input
│   │   ├── data.js         # All game data (scenes, dialogue, items, clues)
│   │   ├── game.js         # Game logic, handlers, chapter progression
│   │   ├── ui.js           # Inventory, verb bar, HUD
│   │   ├── dialogue.js     # Dialogue engine
│   │   └── audio.js        # Web Audio API music/SFX
│   └── assets/
│       ├── bg/             # 22 backgrounds (21 scenes + the night studio with the sign off)
│       ├── sprites/        # 16 characters x 2 directions, 4-frame 48x96 walk sheets
│       ├── ov/             # 8 state overlays
│       └── items/          # 25 inventory icons (PNG)
├── docker/
│   └── Dockerfile          # nginx:alpine serving static files
├── tools/
│   ├── gen_art/            # Current art generator (scenes, characters, items)
│   │   └── third_party/    # CC0 / OGA-BY source assets (see ATTRIBUTION.md)
│   ├── gen_assets/         # Original v1 generator (kept for reference)
│   └── test/               # Headless playthrough harness
├── DESIGN_V2.md            # v2 design: timeline, clue list, full walkthrough (spoilers)
├── PLAN.md                 # v1 development plan
├── PROGRESS.md             # Progress tracking
├── STORY_BIBLE.md          # Story reference
└── README.md               # This file
```

### Regenerating Assets

```bash
python3 tools/gen_art/build.py      # needs Pillow + numpy
```

This regenerates all backgrounds, character sheets, overlays and item icons into `src/assets/`.  `scenes.py` holds the v1 scene layouts, `scenes_more.py` the v2 scenes, and `scenes_v3.py` the sheriff, control booth, ballroom and the reworked hotel suite.  Later files win on a name clash.  Objects in each background are placed inside that scene's hotspot rectangles in `src/js/data.js`, so if you move a hotspot, move the art with it (`tools/gen_art/preview.py <outdir>` renders every scene with the hotspots outlined).

### Testing

Syntax check:

```bash
for f in src/js/*.js; do node --check "$f"; done
```

Full playthrough (plays every chapter with real clicks and exits, ends on the best ending, fails on any page error, 404 or soft-lock, and prints a playtime estimate):

```bash
cd /path/with/puppeteer-core   # npm i puppeteer-core; uses /usr/bin/chromium
node tools/test/playthrough.js http://localhost:8386/ /tmp/shots
```

Hotspot audit (fails nothing, prints every pair of hotspots that can be on screen together and overlap, counting each NPC's whole walk range, and writes a labeled render of every scene):

```bash
node tools/test/hotspot_audit.js /tmp/hs http://localhost:8386/
```

NPC hotspots use `actor: 'id'` and follow the sprite.  A hotspot with `unless: 'otherId'` only exists while that other hotspot is hidden.

Docker build:

```bash
docker build -t dead-air -f docker/Dockerfile .
docker run -d --name dead-air -p 8386:80 --restart unless-stopped dead-air
# Open http://localhost:8386
```

## Credits

- **Engine, writing, most art**: original, generated in-repo
- **Office furniture**: "Vintage office interiors" by Croomfolk (OGA-BY 3.0)
- **Tonic bottle icon**: "16x16 Detective Items" by ARoachIFoundOnMyPillow (CC0)
- **Audio**: Web Audio API (runtime-generated chiptune)

## License

Original code and art are the project's own.  Third-party art keeps its own license; credits and links are in ATTRIBUTION.md.

## Known Issues

- Audio requires user interaction to start (browser autoplay policy)
- Some hotspots may be tight on high-DPI displays (canvas is 640x400)
- Save system uses localStorage (cleared if you clear browser data)

## Play It

- Online: https://deadair.thinkleet.net
- Phones and tablets work in the browser (landscape).  Tap once to point, tap again to act.

## Fire TV / Android TV

`android/` holds a small WebView wrapper with D-pad and Bluetooth controller support.  It builds
with the plain Android SDK command-line tools, no Gradle:

```bash
android/build.sh          # -> android/out/dead-air-firetv.apk
```

The first run creates a signing key (`android/release.keystore`) and puts its password in
`android/keystore.properties`.  Both are git-ignored; keep them somewhere safe.

## Tests

```bash
tools/test/run_playthrough.sh            # full playthrough, needs puppeteer-core + Chromium
node tools/test/hotspot_audit.js out/    # hotspot overlap audit
```

## Future Work

- Hand playtesting: the automated playthrough proves the game can be finished, not that the puzzles are fair to a human
- Testing the Fire TV build on real hardware

## License

The code, story and original art are licensed under the GNU General Public License v3.0 (see `LICENSE`).
Third-party art keeps its own license: the Croomfolk office pieces are OGA-BY 3.0 and the detective
items are CC0.  See `ATTRIBUTION.md` for details.

Built by Hermes (running Qwen4) and Claude.
