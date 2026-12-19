# DEAD AIR — Story Bible (P1)

> Superseded in part by DESIGN_V2.md (2026-12-18): where they disagree on timeline, clues or puzzles, DESIGN_V2.md is canon.

Point & click murder mystery, LucasArts style. Static Falls, 1953.
Tone: noir satire. Every NPC takes themselves seriously; the game does not.

## The Hook

Whistling Bill Braddock, Static Falls' beloved radio star, is found dead
mid-broadcast during his evening show, microphone still live. His final
sentence — "So Bill walks into a bar and — and —" — loops on every radio in
town for weeks. Nobody in Static Falls can hear a weather report without
hearing the end of his life.

Official story: he fell down the backstage stairs.
Real story: he was pushed from the lighting catwalk during the afternoon
soundcheck, and staged on the stairs afterward.

## The Solution (fair-play clue graph)

TRUE CULPRIT: **Milestone Eddie**, station manager.
Motive: Bill found Eddie's embezzlement ledger and planned to expose him
live on air — the "unfinished joke" was actually Bill reading coded numbers
from the ledger before Eddie silenced him.
Method: Pushed from the catwalk during soundcheck; body carried down and
staged on the backstage stairs. Eddie then kept the station running (alibi
of busyness) and tried to locate/destroy the ledger page Bill took.

### Clues (id -> what it proves)
- c_catwalk     Lighting catwalk: scuff marks + paint chip. PROves push. (Studio/catwalk scene)
- c_cufflink    Backstage stairs: gold cufflink that doesn't match the fall. PROves staging.
- c_ledger      Torn ledger page hidden in Eddie's office vent. PROves motive.
- c_joke        Bill's script at the mic: coded numbers = ledger entries. PROves motive+exposure plan.
- c_phone       Sally's switchboard log: Eddie faked the 4pm soundcheck meeting cancel. PROves opportunity.
- c_tonic       (RED HERRING) Reverb-tonic bottle near body. Refuted: it's Bill's own cough medicine; his raspy voice is consumption, not poison.
- c_velma       (RED HERRING) Velma's dressing room: desperate love letters + torn contract. Motive = vanity/rejection, not murder.
- c_earl        (RED HERRING) Earl's jingle drafts: "I'll bury him in a two-part harmony." Just Earl being Earl.
- c_sally       (RED HERRING) Sally's blackmail notes implicate half the town. She sells info; she doesn't push people.
- c_cadence     (RED HERRING) Sponsor rep Clement Cadence: Bill was quitting him anyway. No motive.

### Accusation logic
Accuse at the finale in Studio A. Correct = Eddie.
Ending grade by clue count: <3 key clues (catwalk/cufflink/ledger/joke/phone) =
"Right man, flimsy case" (Eddie's lawyer walks); 3-4 = solid conviction;
5 = full confession scene + epilogue broadcast gag.

## Playable Characters (story-gated switching)

1. JACK "FLATLINE" MARLOW — ex-cop P.I. who hates radio (his dad was a
   weatherman; the family blames radio). Hired by Milestone Eddie himself to
   "find who killed Bill" — Eddie has no idea Jack will find HIS motive.
   Chapter 1. Verbs+tools: can search offices, read documents.
2. THE ANNOUNCER — Bill's sidekick. Speaks only in announcer voice. Never
   blinks. Carries a spare mic "for emergencies." Chapter 2 mechanic: RADIO
   DIAL — switch stations to eavesdrop on suspects' broadcasts/phone calls
   (alibi-gathering missions around town).
3. ROXIE "ROXIE WRITE" RYDER — soap star, 400 episodes, treats real life like
   an episode. Chapter 3 mechanic: AD-LIB — dialogue mini-encounters where you
   pick the right lie to infiltrate spaces (Eddie's office after hours, the
   sponsor's hotel suite, the transmitter shed).
4. CHAPTER 4 FINALE: quick scripted switches between all three in Studio A at
   night to stage the trap (Full Throttle style), then the accusation.

## Cast (suspects + town)

- WHISTLING BILL BRADOCK (victim) — the town's favorite son. His unfinished
  joke is the town's shared trauma.
- MILESTONE EDDIE — station manager. Sweats, smiles, "numbers guy." CULPRIT.
- VELMA VEX — soap star, "The Guiding Light of My Life." Changes wigs between
  scenes. Blackmails nobody, but everyone thinks she does.
- EARL FOGG — jingle writer. Nasal, bitter, writes odes to his own misery.
  Wrote the sponsor jingle; Bill was replacing him with a "mood organ."
- DOC REVERB (Dr. Walter Echostar) — radio doctor selling Reverb-tonic.
  Infomercial patter. Quack, but not a murderer. Secretly Bill's real doctor.
- SALLY STATIC — switchboard operator. Hears everything, sells everything,
  kills nothing. Speaks in quoted gossip: "'So-and-so was seen—' that's what
  she said, and she said a lot."
- CLEMENT CADENCE — sponsor rep for Soggy Wheeties bran flakes. Pitches
  everything, including the eulogy ("sponsored by—").
- CAPTAIN ZOOM — kids' show host, ex-con, comic relief. Polka-dotted
  suspenders. Actually helpful: saw Eddie on the catwalk ladder. (Key witness
  unlockable via Chapter 2 radio dial or Chapter 3 ad-lib.)

## Scene List (12)

1.  studio_a       WDFL broadcast booth — crime scene, mic live
2.  backstage      Stairs + hallway — staged fall, cufflink
3.  catwalk        Lighting catwalk above Studio A — scuff marks (Ch2+)
4.  eddie_office   Station manager's office — vent w/ ledger page (Ch1 search, Ch3 ad-lib after-hours)
5.  switchboard    Sally's domain — phone logs (Ch1 talk, Ch2 dial)
6.  velma_dressing Soap opera dressing room — letters, wigs (Ch3 ad-lib)
7.  earl_shack     Jingle shack / home booth — drafts, mood organ (Ch2 dial broadcast)
8.  reverb_clinic  Back-room pharmacy — tonic shelves, cough syrup truth (Ch1)
9.  main_street    Static Falls main st: diner + The Dead Yagi bar (Ch2 hub)
10. hotel_suite    Soggy Wheeties suite at the Static Falls Hotel (Ch3 ad-lib)
11. transmitter    Radio tower shed — finale trap staging (Ch3/Ch4)
12. studio_night   Studio A after dark — accusation + endings (Ch4)

## Chapter / Mission Map

- CH1 (Jack): body found -> backstage -> interview Eddie/Velma/Sally/Doc ->
  find cufflink + tonic red herring -> Eddie "assigns" Jack to town scenes.
  Ends: Jack realizes the fall is staged (c_cufflink) or finds ledger hint.
- CH2 (Announcer): radio dial missions — eavesdrop 4 broadcasts (Earl, Doc,
  Sally, Captain Zoom) -> unlock c_catwalk + c_phone + witness. Ends: Eddie
  panics, tries to burn the office records.
- CH3 (Roxie): ad-lib infiltrations — Eddie's office vent (c_ledger), hotel
  suite (c_cadence refutation + Cadence confesses Bill was quitting),
  transmitter shed (trap setup). Ends: trap sprung — Eddie lured to Studio A.
- CH4 (all three, scripted): stage the studio, Eddie arrives, accusation
  screen (pick suspect), graded ending + epilogue: Bill's joke finally
  completed on air, sponsored by Soggy Wheeties.

## Humor rules (irreverent, PG-13)
- Every NPC monologue has a joke or a straightman gag.
- Death treated as bureaucratic inconvenience (Eddie more upset about the
  broadcast deadline than the corpse).
- Point-and-click classics nods: "inconceivable"-style inventory gags,
  vulture-crow equivalents = crows outside the studio window that caw
  ratings numbers.
- No real-world trademarks; all brands invented (Soggy Wheeties, Reverb-tonic).

## Asset list (for P3/P4)
- Palette: 32-color EGA-ish, shared across everything.
- Backgrounds: 12 scenes, 640x400, layered (bg + 2-3 animated props).
- Sprites: 3 PCs + 7 NPCs/Suspects; walk cycle 4 frames, side-facing
  (SCUMM side-scroller style, like Full Throttle/Thimbleweed side view).
- Items: ~14 inventory icons (cufflink, ledger page, script, tonic bottle,
  mic, phone log, wig, jingle draft, hotel key, transmitter keycard->1953:
  key, etc.), 32x32.
- UI: verb cursor icons (5), inventory bar, dialogue box, radio dial widget,
  accusation screen. Font: bitmap pixel font (generate, no license issues).
- Audio (P5): 4-6 chiptune tracks (noir theme, comedy theme, per-character
  themes, chase/trap theme), sfx bank (click, pickup, door, radio static,
  phone ring, laugh track sting).