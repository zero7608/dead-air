# DEAD AIR v2: design and walkthrough

This replaces the v1 chapter map in STORY_BIBLE.md.  The cast and tone are unchanged.

## What really happened (the timeline the player reconstructs)

| Time | Event | Proven by |
|---|---|---|
| 2:30 PM | Bill tells Mabel at the Dead Yagi he'll tell "a joke about a station manager and a bank" on tonight's show, and leaves his spare key with her. | c_threat |
| 3:35 PM | Soundcheck in Studio A.  Eddie makes them cut a transcription disc of every soundcheck "for quality." Bill rehearses the bar joke. | c_disc |
| 3:38 PM | Eddie phones Studio A from his office (line 7).  Sally logs it.  The disc keeps recording: the phone rings mid-joke, Bill answers, "Eddie?  The catwalk?  Now?" | c_phone, c_disc |
| 3:40 PM | Captain Zoom, prepping his 4:00 show in Studio B, sees Eddie climb the catwalk ladder behind Bill. | c_witness |
| 3:42 PM | Eddie pushes Bill off the catwalk.  The rail bends, a pinstripe thread snags.  Bill lands on the Studio A floor, ten feet from the stairs door. | c_catwalk, c_thread, c_coroner, c_staged |
| 3:45 PM | Eddie leaves the disc cued on the console turntable with the clock-start set for 6:00, then flees down the backstage stairs.  A cufflink drops through the gap under the third step. | c_cufflink |
| 3:58 PM | Eddie arrives at the Rotary dinner (4:00 to 6:30) at the hotel, out of breath, one cufflink short.  He borrows one from Cadence. | c_alibi |
| 6:00 PM | The "Bill Braddock Hour" goes out: it's the soundcheck disc.  The tone arm lifts at Eddie's mark, right before the phone rings: "...walks into a bar and, and..." Dead air.  The Announcer finds the body at 6:03. | c_disc |
| After | The coroner rules "fell down the stairs around six."  Eddie needs an accidental-death ruling: a $50,000 key-man policy on Bill pays the station, and it would cover the hole in the books. | c_policy |

Motive: Eddie skims $300 a week from the Soggy Wheeties sponsorship (the sponsor pays $900, the books say $600) into "M.E. Holdings," account 4471 at Static Falls Savings.  Bill found out.
Proof: c_joke (4471 in the script margin), c_holdings (Bill's notes), c_ledger (doctored ledger page), c_checks (Cadence's checks), c_checkbook (M.E. Holdings checkbook in Eddie's safe).

Red herrings: c_tonic (Doc: Bill was sick), c_velma (letters), c_earl ("bury him" jingle), c_sally (gossip), c_cadence (Bill was quitting).

## Map

```
                    studio_b (upstairs, Zoom)
                         |
 catwalk --ladder-- backstage -- eddie_office
                     |    |
               studio_a  archive (basement)
                  |
 main_street: station, diner/exchange (switchboard), clinic, Dead Yagi (dead_yagi),
              Velma (velma_dressing), Earl (earl_shack), hotel (hotel_suite),
              tower (transmitter), east edge -> elm_street
 elm_street: coroner, Bill's apartment (bill_apartment), payphone, bank (closed)
```

## Walkthrough (the test harness follows this)

### Chapter 1: Jack Marlow, P.I. (the night of the death)
Goal: prove it wasn't an accident.  Gate: c_staged, c_cufflink, c_coroner, c_threat.
1. Studio A: TALK Eddie: he hires you to sign the insurer's accident certificate (claim_form).  LOOK claim_form in inventory: c_policy.
2. LOOK chalk outline: c_staged.  PICK script: script, c_joke.
3. Backstage: LOOK stairs: something glints in the gap under the third step; fingers don't fit.
4. Eddie's office: PICK coat rack: coat_hanger.  Backstage: USE coat_hanger on stairs: cufflink, c_cufflink.
5. Lobby door to Main Street, east to Elm Street.  Coroner: TALK, records are for family or employer only.  USE claim_form on Dr. Graves: Eddie's signature authorizes the bearer.  c_coroner + coroner_report.
6. Elm Street: PICK payphone: nickel from the coin return.
7. Dead Yagi: Mabel won't talk while the jukebox plays the Soggy Wheeties jingle.  USE nickel on jukebox.  TALK Mabel: c_threat, bill_key.

### Chapter 2: The Announcer (the next night)
Starts with keys (station key ring) and mic (spare microphone).  Goal: find out what happened at the station.  Gate: c_witness, c_catwalk, c_disc, c_phone.
1. Main Street: USE the four radio-dial spots.  Zoom's broadcast invites "the man who never blinks" to Studio B.  Doc's reveals his tonic is "eighty percent lake water."
2. Backstage stairs up to Studio B.  TALK Zoom: he's on the air; do his sign-off (choose the right outro).  He testifies: c_witness.  PICK the sound-effects phonograph: needle.
3. Backstage: USE keys on the ladder chain.  Catwalk: LOOK rail: c_catwalk.  PICK thread: thread, c_thread.
4. Studio A: PICK turntable on the console: disc.
5. Backstage, RECORDS door to the archive.  USE needle on turntable, then USE disc on turntable: c_disc.
6. Switchboard: TALK Sally; trade the lake-water tidbit (needs Doc's broadcast): c_phone, phone_log.

### Chapter 3: Roxie Write (the third night)
Goal: prove why, break the alibi, set the trap.  Gate: trap_set (which needs c_alibi and a motive clue).
1. Velma's dressing room: PICK vanity: nail_file.  TALK Velma, flatter her the right way: wig (black beehive).
2. Backstage: Philo the night janitor blocks the office.  TALK Philo, ad-lib as Velma (needs the wig).  He's her biggest fan and lets you in.
3. Eddie's office: USE nail_file on vent: ledger_page, c_ledger.  OPEN desk: shed_key.  OPEN safe, combination 4471 (from the script margin or Bill's notes): checkbook, c_checkbook.
4. Elm Street: USE bill_key on Bill's door.  Apartment: Static the cat sits on the notes.  OPEN cupboard: cat_food.  USE cat_food on bowl; the cat moves.  PICK notes: c_holdings.
5. Hotel: TALK Cadence (c_cadence).  USE cufflink on Cadence: c_alibi.  USE ledger_page on Cadence: c_checks.
6. Clinic: TALK Doc, give him a testimonial: tonic.  Earl's shack: USE tonic on Earl: he writes the bait jingle (lure).
7. Transmitter: USE shed_key on shed door.  USE mic on rig.  USE lure on rig: trap_set.

### Chapter 4: The Midnight Broadcast
A SWITCH button cycles Marlow, the Announcer and Roxie.
1. Announcer: USE console: board_live.
2. Roxie: USE disc on console turntable: disc_cued.
3. Marlow: USE coat_hanger on the ON AIR sign to unscrew the bulb so Eddie thinks it's off air: sign_dark.
4. Eddie walks in.  TALK Eddie: the confrontation.  Name the culprit, then answer six rebuttals by presenting evidence from the notebook:
   - How did Bill die?  c_coroner or c_catwalk
   - Who was on the catwalk?  c_witness or c_thread
   - "He was on the air at six!"  c_disc
   - "I was at Rotary from four!"  c_alibi or c_phone
   - "He fell down the stairs!"  c_staged or c_cufflink
   - "Why would I?"  c_checkbook, c_checks, c_holdings, c_ledger, c_threat or c_policy
   Wrong evidence is a strike.  0 to 1 strikes: full confession.  2 to 4: solid conviction.  5 or more: flimsy case.  Naming anyone but Eddie: try again.


## v3 additions (2026-12-18)

New scenes: Sheriff's office (Elm Street, county building), control booth (through Studio A's window), hotel ballroom (door in Cadence's suite).  New NPCs: Sheriff Buck Dobbs, Gus Knobbe (engineer), Mrs. Agnes Pemberton (Rotary secretary).

New evidence: c_watch (Bill's watch stopped 3:42), c_dobbs (case closed in 4 minutes on Eddie's 6:20 call; Eddie donated the police radio Tuesday), c_gus (Eddie sent Gus to lunch at 3:00), c_timer (clock-start armed 3:46 by E.M.), c_signin (Rotary book: E. Milestone 3:58; toast moved to 4:05).

Chapter 1 adds: payphone nickel needs the coat hanger.  Sheriff: talk (radio only gets static) > coat_hanger on radio > case file (c_dobbs) > pick up Bill's box (watch, c_watch).  Optional: coroner_report on Dobbs.  Gate adds c_watch.

Chapter 2 adds: Gus can't hear anyone face to face.  Announcer TALKs into Bill's mic in Studio A > Gus answers on the talkback (c_gus) and gives drawer_key > drawer_key on the clock-start log drawer (timer_card, c_timer).  Gate adds c_timer.

Chapter 3 adds: Mrs. Pemberton won't show the sign-in book; she missed the toast and can't finish her minutes.  Ask Cadence when the toast was (4:05) > tell Pemberton > signin carbon (c_signin).  The trap now needs c_alibi and c_signin plus a motive.

Finale: nine excuses.  Added "watch" (c_watch, c_timer), "gus" (c_gus, c_timer) and "sheriff" (c_dobbs, c_coroner); "alibi" also accepts c_signin.
