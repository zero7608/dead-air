/* DEAD AIR v2 game logic: handlers, chapters, goals, finale.  See DESIGN_V2.md for the walkthrough. */
"use strict";

/* ---------- asset manifest ---------- */
const ASSET_MANIFEST = {};
for (const sid of Object.keys(SCENES).concat(['studio_night_dark'])) ASSET_MANIFEST['bg_' + sid] = 'assets/bg/' + sid + '.png';
for (const c of ['marlow', 'announcer', 'roxie', 'eddie', 'sally', 'doc', 'velma', 'earl', 'cadence', 'zoom', 'mabel', 'graves', 'philo', 'dobbs', 'gus', 'pemberton', 'dot'])
  for (const d of [1, 2]) for (const k of ['walk', 'talk']) ASSET_MANIFEST[c + '_' + k + '_' + d] = 'assets/sprites/' + c + '_' + k + '_' + d + '.png';
for (const o of ['ov_effects', 'ov_script', 'ov_chain', 'ov_thread', 'ov_cat', 'ov_disc', 'ov_shed_open', 'ov_mic_rig']) ASSET_MANIFEST[o] = 'assets/ov/' + o + '.png';
ASSET_MANIFEST.fg_dead_yagi = 'assets/ov/fg_dead_yagi.png';
ASSET_MANIFEST.fg_diner = 'assets/ov/fg_diner.png';

/* ---------- helpers ---------- */
const me = () => CHAR_NAMES[Game.char];
function hasClue(c) { return Game.clues.includes(c); }
function hasItem(i) { return Game.inv.includes(i); }
function setFlag(k, v = true) { Game.flags[k] = v; }
function line(text, opts) { say(me(), text, opts); }
function byChar(map) { return map[Game.char] !== undefined ? map[Game.char] : map.default; }

function switchChar(id) {
  Game.char = id;
  Game.selItem = null;
  UI.setCharName();
  spawnPlayer();
}

/* ================================================================ chapters */
const CHAPTER_TITLES = {
  1: 'CHAPTER 1: JACK MARLOW, P.I.',
  2: 'CHAPTER 2: THE ANNOUNCER',
  3: 'CHAPTER 3: ROXIE WRITE',
  4: 'CHAPTER 4: THE MIDNIGHT BROADCAST',
};

function chapterGoals() {
  const f = Game.flags, ch = chapter();
  const G = (text, done) => ({ text, done: !!done });
  const lists = {
    1: [G('Hear Eddie out', f.talked_eddie), G('Examine where Bill was found', hasClue('c_staged')),
        G('Find out what glints under the backstage stairs', hasClue('c_cufflink')),
        G("Get the coroner's real findings", hasClue('c_coroner')), G("See what the sheriff is sitting on", hasClue('c_watch')),
        G("Learn what Bill was planning for tonight's show", hasClue('c_threat'))],
    2: [G('Tune in to the four radios on Main Street (' + (f.dial_done || 0) + '/4)', (f.dial_done || 0) >= 4),
        G('Get Captain Zoom to talk', hasClue('c_witness')), G('Get up on the catwalk', hasClue('c_catwalk')),
        G('Find out what really aired at 6 PM', hasClue('c_disc')), G('Find out who armed the clock-start timer', hasClue('c_timer')),
        G("Get Sally's switchboard log", hasClue('c_phone'))],
    3: [G('Get past the night janitor', f.philo_ok), G("Search Eddie's office", hasClue('c_ledger') && hasClue('c_checkbook')),
        G("Read what's on Bill's desk", hasClue('c_holdings')), G("Break Eddie's alibi", hasClue('c_alibi')),
        G('Get a look at the Rotary sign-in book', hasClue('c_signin')),
        G('Get a bait jingle written', f.got_lure || f.trap_set), G('Rig the transmitter', f.trap_set)],
    4: [G('Announcer: put the board live', f.board_live), G('Roxie: cue the disc', f.disc_cued),
        G('Marlow: kill the ON AIR light', f.sign_dark), G('Confront Eddie', f.game_over)],
  };
  return { title: CHAPTER_TITLES[ch], items: lists[ch] || [] };
}

function chapterReady() {
  const ch = chapter(), f = Game.flags;
  if (ch === 1) return ['c_staged', 'c_cufflink', 'c_coroner', 'c_watch', 'c_threat'].every(hasClue);
  if (ch === 2) return ['c_witness', 'c_catwalk', 'c_disc', 'c_timer', 'c_phone'].every(hasClue);
  if (ch === 3) return !!f.trap_set;
  return false;
}

/* called by dialogue.js every time a dialogue closes */
function afterDialogue() {
  if (Script.next) { const f = Script.next; Script.next = null; f(); return; }   // a cutscene is waiting on this line
  if (Game.flags._after_win) {
    const next = Game.flags._after_win - 1;
    Game.flags._after_win = 0;
    setFlag('q_index', next);
    if (next < KEY_QUESTIONS.length) askQuestion(next); else finishCase();
    return;
  }
  saveGame();
  if (Game.flags.game_over && !Game.flags.credits_shown) { setFlag('credits_shown'); showEnding(); return; }
  if (chapterReady() && !Game.flags['ch_end_' + chapter()]) { endChapter(chapter()); return; }
  if (Game.flags._next_chapter) { const n = Game.flags._next_chapter; Game.flags._next_chapter = 0; startChapter(n); return; }
  if (chapter() === 4 && Game.flags.board_live && Game.flags.disc_cued && Game.flags.sign_dark && !Game.flags.eddie_arrived) eddieArrives();
}

function endChapter(n) {
  setFlag('ch_end_' + n);
  setFlag('_next_chapter', n + 1);
  const outro = {
    1: ['JACK MARLOW', "A twenty-foot fall in a building with eight-foot stairs.  A cufflink under the steps with Eddie's initials.  A man who was going to name a station manager on the air tonight.\n\nI don't know radio.  I need somebody who does.  Somebody who never blinks."],
    2: ['THE ANNOUNCER', '(ANNOUNCER VOICE) "Ladies and gentlemen, the facts!  A man on the ladder at 3:40.  A call from the manager\'s office at 3:38.  A dead man\'s rehearsal, played at six to fool a whole town!"\n\n(normal voice, for the first time in eleven years) We need to know why.  And we need him to say it on the air.'],
    3: ['ROXIE WRITE', 'The jingle is on the air every hour.  The trap is set.  Midnight, Studio A.  Forty years of soap opera have taught me one thing: the villain always comes back for the last scene.'],
  }[n];
  say(outro[0], outro[1]);
}

function startChapter(n) {
  setFlag('chapter', n);
  if (n === 2) {
    switchChar('announcer');
    UI.addItem('keys'); UI.addItem('mic');
    goToScene('main_street');
    say(null, '', {
      nodes: [[null, CHAPTER_TITLES[2] + '\n\nThe next night.  Bill\'s sidekick, the man who introduced him every evening for eleven years.  He only speaks in announcer voice.  He never blinks.  He has the station keys.'],
              ['THE ANNOUNCER', '(ANNOUNCER VOICE) "Tonight on WDFL: one man, one radio, and four frequencies on Main Street that are absolutely not private!"  (USE the blinking spots to tune in.)']],
    });
  } else if (n === 3) {
    switchChar('roxie');
    goToScene('main_street');
    say(null, '', {
      nodes: [[null, CHAPTER_TITLES[3] + '\n\nThe third night.  Roxie Write: four hundred episodes, two amnesias, one evil twin.  Real life is just an episode with worse lighting.'],
              ['ROXIE WRITE', "We know how and when.  Now we need why, and we need to knock out Eddie's alibi.  Then we lure him somewhere with a live microphone.  I've played this scene before.  Twice."]],
    });
  } else if (n === 4) {
    switchChar('marlow');
    setFlag('can_switch');
    goToScene('studio_night');
    Dlg.start('stage_intro');
  }
}

defineHandler('switch_character', () => {
  if (!Game.flags.can_switch || Dlg.active) return;
  const order = ['marlow', 'announcer', 'roxie'];
  switchChar(order[(order.indexOf(Game.char) + 1) % 3]);
  UI.toast('Now playing: ' + me());
});

/* ================================================================ scene entry */
function npc(id, spr, x, y, patrol, face) { spawnActor({ id, sprPrefix: spr, x, y, speed: 22, patrol, face }); }

defineHandler('enter_studio_a', (o) => {
  if (chapter() === 1) npc('eddie', 'eddie', 474, 330, [[474, 330], [438, 330]]);
  if (!Game.flags.intro_done && !(o && o.quiet)) {
    setFlag('intro_done');
    say(null, '', { nodes: [
      [null, CHAPTER_TITLES[1] + '\n\nStatic Falls, 1953.  WDFL Studio A, 8 PM.\n\nAt six o\'clock tonight, Whistling Bill Braddock went on the air live, started a joke, and stopped halfway: "So Bill walks into a bar, and... and..."  Then dead air.  They found him on the studio floor at 6:03.'],
      ['JACK MARLOW', "The station manager called me.  Not the police: me.  A private eye who hates radio.  My old man was a weatherman.  We don't talk about it.\n\nThe chalk is still fresh.  The ON AIR light is still on.  Somebody forgot to turn it off, or wanted it on."],
      [null, '(Pick a verb, then click on things.  Click an inventory item to use it on something.  Press N or click NOTES for your case notebook.)'],
    ] });
  }
});
defineHandler('enter_backstage', () => { if (chapter() === 3 && !Game.flags.philo_ok) npc('philo', 'philo', 524, 344, null, 2); });
defineHandler('enter_eddie_office', () => { if (chapter() === 2) npc('eddie', 'eddie', 425, 334, null, 2); });
defineHandler('enter_main_street', () => {});
defineHandler('enter_elm_street', () => {});
defineHandler('enter_coroner', () => npc('graves', 'graves', 218, 322, null, 1));
defineHandler('enter_dead_yagi', () => npc('mabel', 'mabel', 382, 288, [[382, 288], [450, 288]]));
defineHandler('enter_bill_apartment', () => {});
defineHandler('enter_archive', () => {});
defineHandler('enter_studio_b', () => { if (chapter() === 2) npc('zoom', 'zoom', 365, 326, [[365, 326], [330, 326]]); });
defineHandler('enter_catwalk', () => {});
defineHandler('enter_switchboard', () => npc('sally', 'sally', 300, 322, [[300, 322], [266, 322]]));
defineHandler('enter_reverb_clinic', () => npc('doc', 'doc', 322, 312, [[322, 312], [362, 312]]));
defineHandler('enter_velma_dressing', () => npc('velma', 'velma', 322, 314, [[322, 314], [290, 314]]));
defineHandler('enter_earl_shack', () => npc('earl', 'earl', 338, 318, [[338, 318], [300, 318]]));
defineHandler('enter_hotel_suite', () => npc('cadence', 'cadence', 492, 318, [[492, 318], [512, 318]]));
defineHandler('enter_transmitter', () => {});
defineHandler('enter_studio_night', () => { if (Game.flags.eddie_arrived) npc('eddie', 'eddie', 460, 332, null, 2); });

/* ================================================================ CHAPTER 1 */
defineHandler('look_eddie', () => line(byChar({
  marlow: 'Milestone Eddie.  Station manager.  Navy pinstripe suit, gold watch chain, a smile like a used-car lot at closing time.  He sweats like a man carrying something heavy.  Ledgers, maybe.',
  announcer: '(ANNOUNCER VOICE) "Our station manager, folks!  Sweating through a three-piece suit since 1946!"',
  roxie: "Eddie.  Every soap has one: the smiling man in the good suit who turns out to be the villain in sweeps week.",
})));

defineHandler('talk_eddie', () => {
  const ch = chapter();
  if (ch === 1) {
    if (!Game.flags.talked_eddie) { Dlg.start('eddie_hire'); return; }
    say('MILESTONE EDDIE', hasItem('claim_form') && !Game.flags.policy_read
      ? 'Signed that form yet, Marlow?  Bottom line.  The one that says "accident."  It\'s a very nice line.'
      : 'Still looking around?  Look faster.  Grief is expensive, and I\'m paying by the hour.');
    return;
  }
  if (ch === 2) {
    say('MILESTONE EDDIE', '', { nodes: [
      ['MILESTONE EDDIE', "You!  Why are you in my office?  Shouldn't you be announcing something?  ANYTHING?  The ratings are in the cellar and the cellar has a cellar."],
      ['THE ANNOUNCER', '(ANNOUNCER VOICE) "Mr. Milestone!  Where were you at 3:40 yesterday afternoon?"'],
      ['MILESTONE EDDIE', 'Rotary!  The whole afternoon!  Thirty witnesses!  Now get out before I make you read the farm report.'],
    ] });
  }
});

defineHandler('look_console', () => line(byChar({
  marlow: 'The broadcast console.  Dials, needles, a sign that says "DON\'T TOUCH: EDDIE."  Everything in this station has Eddie\'s name on it.  Even the warnings.',
  announcer: '(ANNOUNCER VOICE) "The WDFL board!  I could run it blindfolded!"  (He has never blinked, so he can\'t tell.)',
  roxie: 'Knobs and needles.  The Announcer understands it.  I understand that it makes me sound wonderful.',
})));
defineHandler('use_console', () => line(byChar({
  marlow: "I'm not touching anything that goes out over the air.  Radio and I have an understanding: it doesn't talk to me, I don't talk back.",
  announcer: '(ANNOUNCER VOICE) "Board check!  All channels nominal!"  Nothing here but the turntable on the left wing.',
  roxie: 'I press one button and an organ plays "Here Comes the Bride."  I un-press it.',
})));
defineHandler('look_turntable', () => {
  if (Game.flags.disc_taken) { line(byChar({ default: 'An empty turntable with a clock-start timer.  Set it, walk away, and it plays on its own.  A machine for being in two places at once.' })); return; }
  line(byChar({
    marlow: "A turntable with a record still on it, and some kind of clock attached.  Radio people.  I don't know what it does and I don't want to.  Somebody who knows radio should look at this.",
    announcer: '(ANNOUNCER VOICE) "A transcription disc, still on the clock-start turntable!"  Why is a disc on the board during a LIVE show?  Bill was live at six.  I introduced him myself.',
    roxie: 'A record on a turntable.',
  }));
});
defineHandler('pick_turntable', () => {
  if (Game.flags.disc_taken) { line('Nothing left on it.'); return; }
  if (Game.char !== 'announcer') { line(byChar({ marlow: "I'm not touching the radio machine.  Somebody who speaks radio should do that." })); return; }
  setFlag('disc_taken');
  say('THE ANNOUNCER', '(ANNOUNCER VOICE) "A transcription disc!  Label, in Mr. Milestone\'s handwriting: SOUNDCHECK 3:35.  AIR AT 6:00.  E.M."', {
    give: 'disc',
    nodes: [['THE ANNOUNCER', '(ANNOUNCER VOICE) "A transcription disc!  Label, in Mr. Milestone\'s handwriting: SOUNDCHECK 3:35.  AIR AT 6:00.  E.M."'],
            ['THE ANNOUNCER', '(normal voice, quietly) I introduced Bill at six.  I heard his voice come out of the booth speaker.  I never saw him.  I need to play this.  The playback turntable is down in the records room.']],
  });
});
defineHandler('use_turntable', () => HANDLERS.pick_turntable());

defineHandler('look_chalk', () => {
  if (hasClue('c_staged')) { line(byChar({ default: 'Ten feet from the stairs door.  Nobody rolls ten feet.  Not even in radio.' })); return; }
  if (Game.char !== 'marlow') { line('The chalk outline where Bill was found.'); return; }
  say('JACK MARLOW', '', { clue: 'c_staged', nodes: [
    ['JACK MARLOW', "The chalk says Bill lay here, flat on his back, ten feet from the stairs door.  The official story: he walked off mid-joke, went to the stairs, fell down them, and landed... here."],
    ['JACK MARLOW', "A man who falls down stairs lands at the bottom of the stairs.  He doesn't bounce ten feet into the room, lie down neatly, and fold his hands.  And the stairs are behind a door.  Doors don't open themselves for falling men."],
  ] });
});
defineHandler('look_catwalk_edge', () => line(byChar({
  marlow: 'High up, the edge of a steel catwalk where they hang the lights.  Right over the chalk outline.  Funny place to be standing, if you want to stand over a man.',
  announcer: '(ANNOUNCER VOICE) "The lighting catwalk, twenty-two feet up!  Access by the ladder backstage, chained since 1949!"',
  roxie: 'The catwalk.  Where the lights live.  I always look up at it when I fluff a line.',
})));
defineHandler('look_mic', () => line(byChar({
  marlow: "Bill's microphone.  Still live, the engineer says.  Everything this man said for ten years went through that thing.  It didn't hear the last part.",
  announcer: '(ANNOUNCER VOICE) "The finest ribbon microphone money can buy, folks!  Money Eddie did not want to spend!"',
  roxie: "Bill's mic.  I did a guest spot on his show once.  He let me have the last line.  Nobody does that.",
})));
defineHandler('talk_mic', () => {
  if (Game.char === 'announcer' && chapter() <= 3) { Dlg.start('gus_mic'); return; }
  talkMicDefault();
});
const talkMicDefault = () => line(byChar({ marlow: 'I lean in.  "Testing."  Somewhere in town, a radio says "Testing."  I lean out.  I hate this business.', default: '"Testing, testing..."  Live, all right.' }));
defineHandler('look_script', () => line("Bill's script for tonight.  The last page is on top."));
defineHandler('pick_script', () => {
  setFlag('script_taken');
  say(me(), "Bill's last script.  The joke runs out halfway down the page: \"So Bill walks into a bar, and...\"  And in the margin, in pencil, circled twice: 4471.  Not a joke.  Not a price.  A number somebody wanted to remember.", { give: 'script', clue: 'c_joke' });
});
defineHandler('look_on_air', () => line(byChar({
  marlow: 'ON AIR.  Still lit.  When that light is on, the whole town is listening.  When it\'s off, people say what they really think.',
  announcer: '(ANNOUNCER VOICE) "The ON AIR sign!  When it\'s lit, mind your language!"', roxie: 'The most flattering light in show business.',
})));
defineHandler('look_crows', () => line(byChar({
  marlow: 'Three crows on the sill outside.  One caws.  It sounds like "four point two."  Another caws back: "down from six."  Even the birds here know the ratings.',
  default: 'Three crows on the windowsill, cawing what sound like ratings numbers.  They\'re not good numbers.',
})));

/* backstage */
defineHandler('look_stairs', () => {
  if (Game.flags.cufflink_taken) { line('The backstage stairs.  Eight feet, top to bottom.  Nothing under the third step anymore but dust.'); return; }
  line(byChar({
    marlow: "The backstage stairs.  Eight feet, top to bottom, freshly painted.  Not a scuff, not a smudge, not a drop of Bill.  And something small glints in the gap under the third step.  Something gold.",
    default: 'The backstage stairs.  Something glints in the gap under the third step.',
  }));
});
defineHandler('pick_stairs', () => {
  if (Game.flags.cufflink_taken) { line('Nothing left under there.'); return; }
  line(byChar({ marlow: "I try to reach it.  The gap under the step is a finger and a half wide.  I have two fingers and no half.  I need something long, thin and bendable.", default: "Too narrow to reach." }));
});
defineHandler('use_coat_hanger_stairs', () => {
  if (Game.flags.cufflink_taken) { line('Nothing else under there.'); return; }
  setFlag('cufflink_taken');
  say(me(), '', { give: 'cufflink', clue: 'c_cufflink', nodes: [
    [me(), 'I unbend the hanger, fish around in the gap, and out it comes: a gold cufflink, engraved "M.E."'],
    ['JACK MARLOW', "Milestone Eddie.  The man shook my hand an hour ago with one cufflink on.  Somebody came down these stairs in a hurry, and somebody's cuff came undone."],
  ] });
});
defineHandler('look_ladder', () => {
  if (Game.flags.ladder_open) { line('The catwalk ladder, unchained.  Up is the catwalk.  Down is a long way.'); return; }
  line(byChar({
    marlow: 'A ladder up to the lighting catwalk, chained and padlocked.  "NO ENTRY."  The padlock is newer than the chain.',
    announcer: '(ANNOUNCER VOICE) "The catwalk ladder!  Chained since the lighting man quit in 1949!"  The padlock looks new.  My keys open every lock in this station.  Probably.',
    roxie: 'A ladder.  In heels.  I\'ve done stairs in heels, a staircase on fire in heels, but a ladder?  Only for the right motivation.',
  }));
});
defineHandler('climb_ladder', () => {
  if (!Game.flags.ladder_open) { line(byChar({ marlow: "It's chained shut.  No key, no climb.", announcer: 'Chained.  My keys might open the padlock.', roxie: 'Chained.  Good.' })); return; }
  Audio.sfx('door');
  goToScene('catwalk');
});
defineHandler('use_keys_ladder', () => {
  if (Game.flags.ladder_open) { HANDLERS.climb_ladder(); return; }
  setFlag('ladder_open');
  UI.removeItem('keys');
  say('THE ANNOUNCER', '(ANNOUNCER VOICE) "Key number nine!  The one nobody remembers!"  Click.  The chain drops.  (normal voice) Somebody has been up here.  The rungs are clean in the middle, where shoes go.');
});
defineHandler('locked_office', () => {
  if (chapter() === 1) { line("Locked.  Eddie said his office was open to me.  Eddie didn't mean it until he hands me the form."); return; }
  if (chapter() === 3) {
    line("Philo the janitor is mopping right in front of the door, and he's not letting anybody past.  Not without a very good performance.");
    return;
  }
  line("Locked.");
});
defineHandler('look_philo', () => line('Philo, the night janitor.  He mops the same square yard of floor in front of Eddie\'s door, over and over, with total devotion.  A fan type.  I know fan types.'));
defineHandler('talk_philo', () => {
  if (Game.flags.philo_ok) { say('PHILO', 'Go on in, Miss Vex!  I didn\'t see a thing.  I never see anything.  It\'s why they hired me.'); return; }
  Dlg.start('philo');
});

/* Eddie's office */
defineHandler('look_vent', () => {
  if (hasClue('c_ledger')) { line('The vent, empty now.  Whatever Bill hid in there is in my hands.'); return; }
  line(byChar({
    marlow: 'An air vent.  The screws are bright and new, like somebody had it open recently.  There\'s a corner of paper inside.  Someone hid something, or someone found a hiding place.',
    default: 'An air vent with four shiny screws.  A corner of paper sticks out behind the grille.',
  }));
});
defineHandler('open_vent', () => {
  if (hasClue('c_ledger')) { line("It's open.  It's empty."); return; }
  line(byChar({ marlow: "The grille is screwed shut.  I'd need a screwdriver, and I left mine in 1946.", announcer: '(ANNOUNCER VOICE) "Screwed shut, folks!"  And Eddie is right there.', roxie: 'Screwed shut.  I need something thin and flat.  A girl always has something thin and flat.  Somewhere.' }));
});
defineHandler('use_nail_file_vent', () => {
  if (hasClue('c_ledger')) { line('Already open.'); return; }
  say('ROXIE WRITE', '', { give: 'ledger_page', take: 'nail_file', clue: 'c_ledger', nodes: [
    ['ROXIE WRITE', 'Four screws, one nail file, eleven seconds.  The file snaps on the last screw.  Velma will never know.  Velma never looks anywhere but the mirror.'],
    ['ROXIE WRITE', 'Inside: a page torn out of the station ledger.  "Soggy Wheeties, sponsorship, $600," week after week, in Eddie\'s handwriting.  And look at the sixes.  Every one of them used to be a nine.'],
  ] });
});
defineHandler('look_cabinet', () => line(byChar({ default: "Eddie's file cabinet.  RATINGS, SPONSORS, COMPLAINTS (FULL), and a drawer labeled \"PERSONAL - DO NOT\" that's stuffed with dinner menus." })));
defineHandler('look_desk', () => line(byChar({
  marlow: "Eddie's desk.  Clean.  Too clean.  A man who keeps no paper on his desk keeps it somewhere else.  A nameplate, a phone, and a lamp that's been left on since yesterday.",
  default: "Eddie's desk.  Tidy as a lie.",
})));
defineHandler('open_desk', () => {
  if (chapter() < 3) { line(byChar({ marlow: "Locked.  Eddie keeps the key on his watch chain, right next to his conscience.", default: 'Locked, and Eddie is right there.' })); return; }
  if (hasItem('shed_key') || Game.flags.shed_open) { line('Rubber bands, a ratings report he\'s been hiding from himself, and nothing else useful.'); return; }
  say('ROXIE WRITE', 'Eddie left in a hurry tonight; the drawer isn\'t even locked.  Inside, under a pile of unpaid bar tabs: a key tagged "TOWER.  DO NOT LOSE.  -E."  I\'ll lose it for him.', { give: 'shed_key' });
});
defineHandler('look_safe', () => line(byChar({
  default: 'A big black safe with a four-number dial.  Eddie keeps the important things in here.  The unimportant things he keeps on the books.',
})));
defineHandler('open_safe', () => {
  if (hasClue('c_checkbook')) { line('Open and empty.  Like Eddie\'s defense.'); return; }
  if (chapter() !== 3) { line(byChar({ marlow: "If I spin that dial with Eddie in the building, he'll hear it from the studio.  Later.", announcer: '(ANNOUNCER VOICE) "Mr. Milestone is sitting RIGHT THERE, folks."' })); return; }
  Dlg.start('safe');
});
defineHandler('safe_wrong', () => say('ROXIE WRITE', 'Click, click, click, clunk.  Nothing.  The safe has better poker face than I do.'));
defineHandler('safe_right', () => {
  say('ROXIE WRITE', '', { give: 'checkbook', clue: 'c_checkbook', nodes: [
    ['ROXIE WRITE', '4-4-7-1.  Click.  Click.  The door swings open like the last act of a mystery.  Sentimental man, our Eddie.  Same number in Bill\'s margin and on his safe.'],
    ['ROXIE WRITE', 'A checkbook: "M.E. HOLDINGS, account 4471, Static Falls Savings."  Deposits of three hundred dollars, every week, back to January.  M.E. Milestone Eddie.  Darling, you\'re not even trying.'],
  ] });
});
defineHandler('look_coat_rack', () => line(hasItem('coat_hanger') || Game.flags.hanger_taken
  ? 'A coat rack with one coat on it, now one hanger short.' : 'A coat rack.  One coat, two hangers, one of them wire.'));
defineHandler('pick_coat_rack', () => {
  if (Game.flags.hanger_taken) { line("One hanger is enough.  I'm not running a laundry."); return; }
  setFlag('hanger_taken');
  say(me(), byChar({ marlow: 'I take the wire hanger.  Eddie won\'t miss it.  He hangs his conscience somewhere else.', default: 'A wire coat hanger.' }), { give: 'coat_hanger' });
});

/* Main Street dials (chapter 2) */
defineHandler('dial_hint', () => line('(ANNOUNCER VOICE) "A strong signal on this frequency, folks!"  (USE it to tune in.)'));
function dialDone(flag) {
  setFlag(flag + '_done');
  const n = ['dial_earl_done', 'dial_sally_done', 'dial_doc_done', 'dial_zoom_done'].filter(f => Game.flags[f]).length;
  setFlag('dial_done', n);
  UI.toast('Tuned in: ' + n + '/4');
}
defineHandler('dial_earl', () => {
  Audio.sfx('static'); dialDone('dial_earl');
  say(null, 'RADIO: EARL FOGG, LIVE FROM THE JINGLE SHACK.\n\n"...Bill, my Bill, why\'d it have to be a fade-out / You walked into a bar and you never walked out..."\n\nHe\'s writing a funeral jingle.  In E minor.  With a sponsor slot in the bridge.', { clue: 'c_earl' });
});
defineHandler('dial_sally', () => {
  Audio.sfx('static'); dialDone('dial_sally');
  say(null, 'RADIO: SALLY STATIC, ON A PARTY LINE.\n\n"...and I said to Doris, I said, the coroner wrote STAIRS, and Doris said everything in this town is stairs, and I said Doris, not everything, there\'s the CATWALK..."\n\nShe hangs up on herself.  Classic Sally.', { clue: 'c_sally' });
});
defineHandler('dial_doc', () => {
  Audio.sfx('static'); dialDone('dial_doc'); setFlag('heard_doc');
  say(null, 'RADIO: DOC REVERB, REMOTE BROADCAST.\n\n"...Reverb-tonic, friends!  Eighty percent pure Lake Static water, twenty percent... wait, is this thing on?  Is it ON?  Cut the..."\n\nThat is going to be very interesting to somebody.  Somebody who trades in secrets.', { clue: 'c_tonic' });
});
defineHandler('dial_zoom', () => {
  Audio.sfx('static'); dialDone('dial_zoom'); setFlag('zoom_invite');
  say(null, 'RADIO: THE CAPTAIN ZOOM HOUR.\n\n"...and Polka-Dot Patrol, the Captain saw something SCARY yesterday!  From my window!  I\'m not allowed to say on the air.  But if a certain man who never blinks wants to visit Studio B after the show, the Captain will be right here..."');
});

/* Elm Street */
defineHandler('look_payphone', () => line(Game.flags.nickel_taken ? 'A payphone.  The coin return is empty now.  I emptied it.  Crime pays, a nickel at a time.'
  : 'A payphone.  Something silver in the coin return.  Somebody walked off without their change.  Somebody always does.'));
defineHandler('pick_payphone', () => {
  if (Game.flags.nickel_taken) { line('Empty.'); return; }
  line(byChar({ marlow: 'There\'s a nickel wedged way up in the coin return.  I get one finger in and it goes nowhere.  I need something thin, stiff and bendable.  I\'m none of those.', default: 'A nickel, wedged up in the coin return.  Fingers won\'t reach.' }));
});
defineHandler('use_coat_hanger_payphone', () => {
  if (Game.flags.nickel_taken) { line('Empty.  I checked twice.  A man has to have hobbies.'); return; }
  setFlag('nickel_taken');
  say(me(), 'Two minutes of hanger surgery and out pops a nickel.  Finders keepers.  The Static Falls Police Department would agree, if it were awake.', { give: 'nickel' });
});
defineHandler('use_payphone', () => line(byChar({ marlow: "Who would I call?  My mother thinks I sell insurance.  Tonight I'm a little closer than she knows.", default: 'Nobody to call.' })));
defineHandler('locked_bill', () => line(hasItem('bill_key') ? "Bill's door.  Locked.  I have his spare key." : "Apartment 12B.  Bill's place.  Locked.  Somebody in this town must have a key; a man with a cat always leaves a key with somebody."));
defineHandler('use_bill_key_to_bill', () => {
  setFlag('bill_door_open');
  UI.removeItem('bill_key');
  Audio.sfx('door');
  goToScene('bill_apartment');
});
defineHandler('look_bank', () => line('Static Falls Savings.  CLOSED.  Somewhere in there is an account called M.E. Holdings, if Bill was right about anything.'));

/* Coroner */
defineHandler('look_graves', () => line('Dr. Mortimer Graves, county coroner.  Tall, thin and pale, like a man who was assembled from a filing cabinet.  He has never been surprised in his life and does not intend to start.'));
defineHandler('talk_graves', () => {
  if (Game.flags.report_got) { say('DR. MORTIMER GRAVES', 'Twenty feet, Mr. Marlow.  Find me the twenty feet.'); return; }
  Dlg.start('graves');
});
defineHandler('use_claim_form_graves', () => {
  if (Game.flags.report_got) { say('DR. MORTIMER GRAVES', 'You already have the report.  Paperwork only works once.  That is the tragedy of paperwork.'); return; }
  Dlg.start('graves_form');
});
defineHandler('use_coroner_report_graves', () => say('DR. MORTIMER GRAVES', 'I know what it says.  I wrote it.  Twice.'));

/* Dead Yagi */
defineHandler('look_jukebox', () => line(Game.flags.jukebox_fixed ? 'The jukebox is playing a song about a train.  Mabel is humming.  The world is briefly correct.'
  : 'The jukebox is stuck on the Soggy Wheeties jingle: "Soggy Wheeties, soggy and sweet, the bran that\'s fun to almost eat..."  The selector is jammed until somebody pays for a new song.  5 cents a play.'));
defineHandler('use_jukebox', () => line(Game.flags.jukebox_fixed ? 'It\'s playing.  Leave it.' : 'It wants a nickel.  I have opinions, not nickels.'));
defineHandler('use_nickel_jukebox', () => {
  if (Game.flags.jukebox_fixed) { line('One song is plenty.'); return; }
  setFlag('jukebox_fixed');
  Audio.sfx('pickup');
  say(me(), 'Clunk.  Whirr.  The cereal jingle chokes mid-"soggy" and a man starts singing about a train.  Every person in the bar exhales at once.', { take: 'nickel' });
});
defineHandler('look_yagi', () => line('A Yagi antenna, mounted over the bar like a fish.  A sign under it says "R.I.P."  Hence the name.  In this town even the antennas die mysteriously.'));
defineHandler('look_mabel', () => line('Mabel.  She has run the Dead Yagi for thirty years and has heard every story twice, once sober.'));
defineHandler('talk_mabel', () => {
  if (!Game.flags.jukebox_fixed) { Dlg.start('mabel_closed'); return; }
  if (Game.flags.mabel_key) { say('MABEL', byChar({ marlow: "You've got his key, gumshoe.  Go feed his cat.  Then go get whoever did this.", default: 'Get whoever did this, honey.  Bill was the only one who tipped in this town.' })); return; }
  Dlg.start('mabel');
});

/* Bill's apartment */
defineHandler('look_typewriter', () => line('A sheet still in the typewriter: "Tonight\'s joke.  A station manager walks into a bank.  The teller says, \'Deposit or withdrawal?\'  He says, \'Neither, I\'m just here to visit my money.\'"  Not his best.  Somebody made sure it was his last.'));
defineHandler('look_notes', () => line(Game.flags.cat_moved ? "Bill's notebook, open on the desk." : "Bill's notebook, under a cat.  The cat is part of the security system."));
defineHandler('pick_notes', () => {
  if (!Game.flags.cat_moved) { say(me(), byChar({ marlow: 'I reach for the notebook.  Static the cat puts one paw on it and looks at me like I owe him money.  I probably do.', default: 'Static the cat is sitting on it.  Static is not moving.' })); return; }
  if (hasClue('c_holdings')) { line("I've read it.  It's the kind of thing you only need to read once."); return; }
  say(me(), '', { clue: 'c_holdings', nodes: [
    [me(), "Bill's notebook.  The last page, in his handwriting: \"Soggy Wheeties pays $900 a week.  Station books say $600.  Where's the other $300?  Went to the bank as a customer.  Teller says the deposits go to M.E. HOLDINGS, acct 4471.\""],
    [me(), '"Told Eddie I know.  He laughed.  Tuesday night, on the air, I tell everybody.  Feed Static before the show."'],
  ] });
});
defineHandler('look_bowl', () => line(Game.flags.cat_moved ? 'A bowl, licked so clean you could shave in it.' : 'An empty cat bowl with "STATIC" painted on it.  Empty since yesterday.  Somebody in this room is very aware of that.'));
defineHandler('open_cupboard', () => {
  if (Game.flags.food_taken) { line('One plate, one cup, thirty-nine cans of cat food.  I only need one.'); return; }
  setFlag('food_taken');
  say(me(), 'One plate, one cup, and forty cans of Kitty Supper.  I take one.  Bill would want Static fed.', { give: 'cat_food' });
});
defineHandler('use_cat_food_bowl', () => {
  setFlag('cat_moved');
  say(me(), "I open the can and fill the bowl.  Static is off the desk before the can hits the counter.  Then, fed, he strolls to Bill's armchair, sits in the exact middle of it, and stares at me with the dignity of a widow.", { take: 'cat_food' });
});
defineHandler('use_cat_food_cat', () => line("He wants it in the bowl.  Cats have standards.  Eddie could learn something."));
defineHandler('look_cat', () => line('Static, an orange tomcat, sitting squarely on Bill\'s notebook.  He has not been fed since yesterday, and he holds the whole building personally responsible.'));
defineHandler('talk_cat', () => line(byChar({ marlow: '"Move."  The cat does not move.  I have interrogated hardened criminals with better results.', announcer: '(ANNOUNCER VOICE) "Kitty, kitty!"  The cat looks at me as if I am the farm report.', roxie: '"Static, darling, you\'re upstaging me."  He knows.  He doesn\'t care.' })));
defineHandler('pick_cat', () => line('I try to lift him.  He turns into forty pounds of liquid and claws.  I stop trying.'));
defineHandler('use_bill_radio', () => { Audio.sfx('static'); line('I switch it on.  Earl\'s Soggy Wheeties jingle.  I switch it off.  Some things a man does for himself.'); });

/* Archive */
defineHandler('look_shelves', () => line('(ANNOUNCER VOICE) "Every show since 1947, on transcription disc!"  (normal voice) Every soundcheck too.  Eddie made us cut a disc of every soundcheck.  "For quality," he said.  I never asked whose.'));
defineHandler('look_gap', () => line(Game.flags.disc_taken || hasItem('disc') ? 'The slot for yesterday\'s 6 PM is empty.  I know where that disc went: onto the board, to play Bill to a whole town.' : 'A gap in yesterday\'s row, in the 6 PM slot.  Somebody took that disc out and didn\'t bring it back.'));
defineHandler('look_archive_turntable', () => line(Game.flags.needle_fitted ? 'The playback turntable, needle fitted.  Ready to play.' : 'The playback turntable.  Somebody took the needle.  Of course they did.  A turntable without a needle is just a very slow plate.'));
defineHandler('use_archive_turntable', () => line(Game.flags.needle_fitted ? 'It needs a disc.' : 'No needle.'));
defineHandler('use_needle_turntable', () => {
  if (Game.scene.id !== 'archive') { failLine('use'); return; }
  setFlag('needle_fitted');
  say('THE ANNOUNCER', '(ANNOUNCER VOICE) "And the Duck, Distant needle fits perfectly!"  We are back in business.', { take: 'needle' });
});
defineHandler('use_disc_turntable', () => {
  const sid = Game.scene.id;
  if (sid === 'studio_night') { HANDLERS.cue_disc(); return; }
  if (sid !== 'archive') { line('Not this turntable.'); return; }
  if (!Game.flags.needle_fitted) { line('No needle.  It just spins, silent, like Eddie at a deposition.'); return; }
  if (hasClue('c_disc')) { line("I've heard it.  I don't need to hear it again.  I'll hear it for the rest of my life."); return; }
  Audio.sfx('static');
  say(null, '', { clue: 'c_disc', nodes: [
    [null, '*crackle*  BILL BRADDOCK: "...testing, testing, this is the 3:35 soundcheck.  Tonight\'s opener, folks: So Bill walks into a bar, and... and..."'],
    [null, '*RRRING*  BILL: "Hang on, phone."  *click*  "Eddie?  ...The catwalk?  Now?  ...Fine.  But I\'m telling the joke tonight either way, Eddie.  Every word."  *footsteps*  *a door*'],
    [null, '*Forty seconds of an empty room.*  *Then, faint, from far above: a shout, a clang of metal, and a sound the Announcer will not describe.*  *The disc runs out.*'],
    ['THE ANNOUNCER', '(no announcer voice at all) That\'s what went out at six.  The first part, up to "and... and...".  Eddie set the clock-start and lifted the arm before the phone.  I introduced a dead man to the whole town.  He was dead at 3:42.'],
  ] });
});
defineHandler('read_log', () => line('(ANNOUNCER VOICE) "The program log!"  Yesterday: "3:35 Soundcheck, disc cut per E.M.  6:00 Bill Braddock Hour, LIVE."  "LIVE" is written in Eddie\'s handwriting, over an erasure.'));

/* Studio B */
defineHandler('look_phonograph', () => line(Game.flags.needle_taken ? 'The sound-effects phonograph, needle-less.  Sergeant Socks will have to make his own duck noises.' : 'The sound-effects phonograph, for galloping horses, doors, and "Duck, Distant."  It has a perfectly good needle.'));
defineHandler('pick_needle', () => {
  if (Game.flags.needle_taken) { line('Already took it.'); return; }
  if (Game.char !== 'announcer') { line(byChar({ marlow: 'Not my department.  Not my needle.', roxie: "I don't need a needle.  I need a motive." })); return; }
  if (!Game.flags.zoom_free) { say('CAPTAIN ZOOM', '(Hey!  Hands off the effects, pal!  I\'m on the air!  You need that, you wait \'til I sign off!)'); return; }
  setFlag('needle_taken');
  say('THE ANNOUNCER', '(ANNOUNCER VOICE) "One phonograph needle, courtesy of the Captain Zoom Hour!"', { give: 'needle' });
});
defineHandler('look_zoom_window', () => line(byChar({
  announcer: '(ANNOUNCER VOICE) "From Studio B, a perfect view down the stairwell, straight onto the catwalk ladder!"  Anyone standing here at 3:40 saw everything.',
  default: "A window looking down into the backstage stairwell.  You can see the catwalk ladder from here.  Every rung of it.",
})));
defineHandler('look_zoom', () => line('Captain Zoom: kids\' show host, polka-dot suspenders, captain\'s hat from a ship that never existed.  Did eight years for something involving a mail truck.  Best eyesight in the building.'));
defineHandler('talk_zoom', () => {
  if (Game.flags.zoom_free) { say('CAPTAIN ZOOM', 'Navy pinstripe, pal.  Shiny shoes, shiny head.  And grab the needle off the sound-effects table if you need it.  Sergeant Socks can quack for himself.'); return; }
  Dlg.start('zoom_show');
});

/* Catwalk */
defineHandler('look_rail', () => {
  if (hasClue('c_catwalk')) { line('The bent rail.  Directly over the chalk outline, twenty-two feet down.'); return; }
  say(me(), '', { clue: 'c_catwalk', nodes: [
    [me(), '(ANNOUNCER VOICE) "The catwalk rail, ladies and gentlemen!"  (normal voice)  Bent outward.  Fresh scrapes in the paint.  Two long scuffs on the grating, like heels being dragged.'],
    [me(), 'And directly below, twenty-two feet down: the chalk outline.  Bill didn\'t fall down any stairs.  He came down from here.'],
  ] });
});
defineHandler('look_below', () => line('Twenty-two feet down: Studio A, the console, the table, and the chalk outline, small as a signature.'));
defineHandler('look_thread', () => line('A few threads of navy cloth with a white pinstripe, snagged on a burr in the rail.'));
defineHandler('pick_thread', () => {
  setFlag('thread_taken');
  say(me(), '(ANNOUNCER VOICE) "A souvenir from the scene, folks!  Navy, with a pinstripe, the kind of suit you buy when the sponsor pays nine hundred and the books say six!"', { give: 'thread', clue: 'c_thread' });
});

/* Switchboard */
defineHandler('look_board', () => line('A two-hundred-line switchboard.  Every phone call in Static Falls goes through these jacks, and through Sally.'));
defineHandler('look_sally', () => line('Sally Static, switchboard operator.  She hears everything, sells everything, and remembers everything twice.'));
defineHandler('talk_sally', () => {
  if (Game.char === 'announcer' && !hasClue('c_phone')) { Dlg.start('sally_trade'); return; }
  if (hasClue('c_phone')) { say('SALLY STATIC', '"Lake water!"  That\'s what I\'ve been saying all day.  To everyone.  It\'s wonderful.'); return; }
  if (Game.char === 'marlow') { say('SALLY STATIC', '', { nodes: [['SALLY STATIC', '"A private eye!"  That\'s what I said.  "Private eyes don\'t tip," I said, "and they don\'t trade."'], ['JACK MARLOW', 'She knows something.  She knows everything.  But she won\'t sell it to me, and I have nothing she wants.  Maybe somebody from the station would have better luck.']] }); return; }
  say('SALLY STATIC', '"Roxie Write!  Is it true you\'re leaving the show?"  That\'s what she said, and then she told six people I was leaving the show.', { clue: 'c_sally' });
});

/* Clinic */
defineHandler('look_doc', () => line('Doc Reverb, "radio physician."  Head mirror, white coat, a diploma that arrived by mail and a voice that arrives by echo.'));
defineHandler('talk_doc', () => {
  if (Game.char === 'roxie' && !Game.flags.got_tonic && !Game.flags.got_lure) { Dlg.start('doc_r'); return; }
  if (!hasClue('c_tonic') || !Game.flags.doc_talked) {
    setFlag('doc_talked');
    say('DOC REVERB', '', { clue: 'c_tonic', nodes: [
      ['DOC REVERB', 'Dr. Walter Echostar, radio physician!  You\'ve heard of Reverb-tonic, surely?  The tonic that adds PRESENCE!'],
      [me(), byChar({ marlow: 'I ask him about Bill.  He asks me about my sinuses.  Then, for one honest second, he drops the act.', default: '"Doc.  Bill."  He drops the act.' })],
      ['DOC REVERB', 'Bill was my patient.  Really my patient.  That cough was bad, and getting worse.  But a cough doesn\'t throw a man off anything.  It just makes him want to say his piece while he still can.'],
    ] });
    return;
  }
  say('DOC REVERB', 'Reverb-tonic: now with thirty percent more echo!  Echo!  ...echo.');
});

/* Velma */
defineHandler('look_mirror', () => line(byChar({ roxie: 'Velma\'s mirror.  It has seen more of Velma than any of her husbands, and it has kept its opinion to itself.', default: 'A mirror ringed with bulbs.  Somebody wrote "YOU\'RE A STAR" on it in lipstick.  Somebody signed it "Velma."' })));
defineHandler('look_vanity', () => line(Game.flags.file_taken ? 'Lipstick, powder, and one fewer nail file.' : 'Lipstick, powder, perfume, and a steel nail file sharp enough to sign a contract with.'));
defineHandler('pick_vanity', () => {
  if (Game.flags.file_taken) { line("I've got what I need."); return; }
  if (Game.char !== 'roxie') { line(byChar({ marlow: 'I am not going through a lady\'s vanity with the lady watching.  I have some standards left.  Two, I think.', default: 'Not with Velma watching.' })); return; }
  setFlag('file_taken');
  say('ROXIE WRITE', 'I borrow her nail file while she adjusts her wig in the mirror.  Velma never looks anywhere but the mirror.  It\'s her one reliable flaw.', { give: 'nail_file' });
});
defineHandler('look_velma', () => line('Velma Vex, star of "The Guiding Light of My Life."  Black beehive, green gown, a cigarette holder long enough to point at people across the room.'));
defineHandler('talk_velma', () => {
  if (Game.char === 'roxie' && !Game.flags.got_wig) { Dlg.start('velma_r'); return; }
  if (Game.flags.got_wig) { say('VELMA VEX', 'Is my beehive behaving?  It has a mind of its own.  It once got a better contract than I did.'); return; }
  say('VELMA VEX', '', { clue: 'c_velma', nodes: [
    ['VELMA VEX', 'You\'re here about Bill.  Everyone is here about Bill.  Bill was going to cut my character.  After nine years of amnesia, he wanted me to remember something and leave.'],
    ['VELMA VEX', 'I wrote him letters.  Desperate ones.  It\'s what we do, darling, it keeps the wrists supple.  But I was in makeup from three to six.  Ask my powder puff.'],
  ] });
});

/* Earl */
defineHandler('look_drafts', () => line('A typewriter surrounded by crumpled drafts.  The top sheet: "I\'ll bury him in a two-part harmony / with a sponsor in the bridge and a fade-out on me."'));
defineHandler('look_organ', () => line('The MOOD-O-MATIC: an electric organ that plays sad when you\'re sad and billing when you\'re billing.  Bill bought it to replace Earl.  The tag says "replaces 1 (one) Earl."'));
defineHandler('use_organ', () => { Audio.sfx('sting'); line('I press a key.  The MOOD-O-MATIC plays a minor chord, then a commercial for itself.'); });
defineHandler('look_earl', () => line('Earl Fogg, jingle writer.  Cardigan, glasses, pencil behind the ear, and the posture of a man who rhymes "despair" with "air time."'));
defineHandler('talk_earl', () => {
  if (Game.flags.got_lure) { say('EARL FOGG', '"Don\'t be late"!  "Tape straight"!  It\'s the best thing I\'ve ever written!  I hate it already!'); return; }
  if (!Game.flags.earl_talked) {
    setFlag('earl_talked');
    say('EARL FOGG', '', { clue: 'c_earl', nodes: [
      ['EARL FOGG', 'Earl Fogg.  Jingle writer.  Seventeen station IDs and one operatic plea to a bran flake.  Bill was replacing me with THAT.  The organ.  Look at it.  It doesn\'t even need lunch.'],
      ['EARL FOGG', 'Yes, I wrote "I\'ll bury him in a two-part harmony."  It\'s a JINGLE.  I write those about everyone.  I wrote one about my mother.  She loved it.  She\'s sponsored by Soggy Wheeties now.'],
    ] });
    return;
  }
  if (Game.char === 'roxie' && chapter() === 3) { say('EARL FOGG', '', { nodes: [['ROXIE WRITE', 'Earl, I need a jingle.  A very particular one.'], ['EARL FOGG', "Can't.  Blocked.  Dry.  No presence.  I haven't felt present since 1947.  If only something could make me feel present..."]] }); return; }
  say('EARL FOGG', 'Leave me with my despair.  It\'s in three-four time.');
});
defineHandler('use_tonic_earl', () => Dlg.start('earl_lure'));

/* Hotel */
defineHandler('look_cadence', () => line('Clement Cadence, sponsor rep for Soggy Wheeties.  Plaid suit, boater hat, a smile you could sell cereal off of.  He\'s holding a box of the stuff, just in case.'));
defineHandler('talk_cadence', () => Dlg.start('cadence'));
defineHandler('use_cufflink_cadence', () => {
  if (hasClue('c_alibi')) { say('CLEMENT CADENCE', 'Yes, yes, Eddie\'s.  I still want my spare back.'); return; }
  say('CLEMENT CADENCE', '', { clue: 'c_alibi', nodes: [
    ['CLEMENT CADENCE', "That's it!  That's what he borrowed!  A cufflink!  Eddie came into Rotary at 3:58, puffing like a tugboat, one cuff flapping.  He was supposed to give the toast at 3:30.  He asked for my spare."],
    ['ROXIE WRITE', '3:58.  So his "thirty witnesses from four o\'clock" start at 3:58.  And Bill went off the catwalk at 3:42.'],
    ['CLEMENT CADENCE', 'Is that bad?  It sounds bad.  It sounds like a sponsorship opportunity for a lawyer.'],
  ] });
});
defineHandler('use_ledger_page_cadence', () => {
  if (hasClue('c_checks')) { say('CLEMENT CADENCE', 'Nine hundred, darling.  Every week.  I want an audit and a hug.'); return; }
  say('CLEMENT CADENCE', '', { clue: 'c_checks', nodes: [
    ['CLEMENT CADENCE', 'Six hundred?  SIX?  Soggy Wheeties pays nine hundred a week for that time slot!  Here, my carbon copies.  Nine hundred, nine hundred, nine hundred...'],
    ['ROXIE WRITE', 'And every check made out to "WDFL, care of M.E. Holdings."  Care of.  He was taking care of it, all right.'],
  ] });
});
defineHandler('use_tonic_cadence', () => say('CLEMENT CADENCE', 'No thank you, I sell my own miracle products.'));

/* Transmitter */
defineHandler('look_rig', () => {
  if (Game.flags.trap_set) { line('The rig is broadcasting Earl\'s bait jingle every hour.  Somewhere, a man in pinstripe is listening.'); return; }
  line(Game.flags.rig_mic ? 'The rig, with our mic plugged into the auxiliary input.  Now it needs something to say.'
    : Game.flags.shed_open ? "The rig is humming now that the breaker's on.  The auxiliary mic input is empty.  It needs a microphone."
      : "The transmitter rig: tubes, dials, '50,000 WATTS.'  An auxiliary input for remote broadcasts.  Everything's dead.  The breakers must be in the shed.");
});
defineHandler('look_shed', () => line(Game.flags.shed_open ? 'The shed is open.  Breakers on.  The rig is humming.' : 'A shed with a DANGER HIGH VOLTAGE sign and a padlock.  The breakers for the rig must be inside.'));
defineHandler('open_shed', () => line(Game.flags.shed_open ? "It's open." : 'Padlocked.  Eddie keeps the tower key somewhere.  Philo said his desk.'));
defineHandler('use_shed_key_shed_door', () => {
  setFlag('shed_open');
  Audio.sfx('door');
  say('ROXIE WRITE', 'The padlock opens.  Inside: a wall of breakers labeled in Eddie\'s handwriting.  I flip the one marked "AUX - REMOTE."  Outside, the rig starts to hum.', { take: 'shed_key' });
});
defineHandler('use_mic_rig', () => {
  if (!Game.flags.shed_open) { line('No power.  The breakers are in the shed.'); return; }
  setFlag('rig_mic');
  say('ROXIE WRITE', 'The Announcer\'s spare mic, plugged into the auxiliary input.  "Testing."  Three counties and a cow hear me say "testing."  The cow seems interested.', { take: 'mic' });
});
defineHandler('use_lure_rig', () => {
  if (!Game.flags.rig_mic) { line(Game.flags.shed_open ? 'I need a microphone in that input first.' : 'No power yet.'); return; }
  const motive = ['c_checkbook', 'c_checks', 'c_holdings', 'c_ledger'].some(hasClue);
  if (!hasClue('c_alibi') || !hasClue('c_signin') || !motive) {
    say('ROXIE WRITE', 'Not yet.  If we lure him in tonight, he\'ll talk his way out.  ' + (!hasClue('c_alibi') ? 'Nobody has said out loud what Eddie looked like when he got to Rotary.  ' : '') + (!hasClue('c_signin') ? 'And I want his arrival time in writing, from the Rotary itself.  ' : '') + (!motive ? 'We still can\'t prove why he did it.  ' : '') + 'A villain only confesses when every exit is closed.');
    return;
  }
  setFlag('trap_set');
  Audio.sfx('sting');
  say('ROXIE WRITE', '', { take: 'lure', nodes: [
    ['ROXIE WRITE', '(on the air, in her finest voice) "WDFL listeners!  A special announcement!"  Earl\'s jingle, sung live: "Tune in at midnight, folks, don\'t be late / Bill\'s last disc plays the whole tape straight!"'],
    ['ROXIE WRITE', 'The whole tape.  Including the part after the phone rings.  Eddie will hear that and he\'ll come running to stop it.  Midnight, Studio A.  Places, everyone.'],
  ] });
});

/* ================================================================ CHAPTER 4 */
defineHandler('finale_stay', () => line(byChar({ marlow: "We stay put.  The trap only works if the cheese doesn't leave.", announcer: '(ANNOUNCER VOICE) "Stay tuned, folks!"  We stay right here.', roxie: 'Nobody leaves before the last scene, darling.' })));
defineHandler('look_console_night', () => line(Game.flags.board_live ? 'The board is live.  Every word in this room goes out to the town.' : byChar({ announcer: '(ANNOUNCER VOICE) "The board!"  Pot up Studio A and every word in this room goes out live.', default: "The board.  The Announcer knows how to make it go live." })));
defineHandler('use_console_night', () => {
  if (Game.flags.board_live) { line('Already live.'); return; }
  if (Game.char !== 'announcer') { line(byChar({ marlow: "If I touch that board, the farm report plays backwards.  This is the Announcer's job.", roxie: "I'd ruin it.  This is the Announcer's job." })); return; }
  setFlag('board_live');
  say('THE ANNOUNCER', '(whispering, in announcer voice, which is still loud) "Studio A is LIVE, folks.  But the ON AIR light doesn\'t need to know that."');
});
defineHandler('look_turntable_night', () => line(Game.flags.disc_cued ? 'The disc is cued, right at the phone ring.' : byChar({ roxie: 'The clock-start turntable.  Put Bill\'s disc on it and Eddie will see it the second he walks in.', default: 'The turntable.  Roxie has the disc.' })));
defineHandler('use_turntable_night', () => line(Game.flags.disc_cued ? 'Cued and ready.' : 'It needs the disc.'));
defineHandler('cue_disc', () => {
  if (Game.flags.disc_cued) { line('Already cued.'); return; }
  if (Game.char !== 'roxie') { line(byChar({ marlow: 'Roxie should do it.  She has the steadiest hands in show business.  I have the shakiest hands in private investigation.', announcer: '(ANNOUNCER VOICE) "This one\'s for our leading lady!"' })); return; }
  setFlag('disc_cued');
  say('ROXIE WRITE', 'Bill\'s disc, on the turntable, needle right at the groove where the phone rings.  Center stage.  The best props are the ones the villain can\'t stop looking at.');
});
defineHandler('look_sign_night', () => line(Game.flags.sign_dark ? 'Dark.  As far as Eddie knows, nobody\'s listening.' : byChar({ marlow: 'ON AIR, lit up red.  If Eddie sees that, he won\'t say a word.  It needs to go dark without the board going dead.', default: 'The ON AIR light.  Marlow said it has to go dark.' })));
defineHandler('use_sign_night', () => line(Game.flags.sign_dark ? 'Already dark.' : "It's up high.  I need something to reach the bulb with."));
defineHandler('use_coat_hanger_on_air', () => {
  if (chapter() !== 4) { line("I'd rather not electrocute myself on the first night."); return; }
  if (Game.flags.sign_dark) { line('Already dark.'); return; }
  if (Game.char !== 'marlow') { line(byChar({ announcer: '(ANNOUNCER VOICE) "Mr. Marlow will handle the dangerous part, folks!"', roxie: "Marlow's job.  He's the one who isn't afraid of electricity.  Or of anything.  It's unsettling." })); return; }
  setFlag('sign_dark');
  say('JACK MARLOW', 'I hook the bulb with the coat hanger and give it a quarter turn.  The ON AIR sign goes dark.  The board stays live.  Eddie will think he\'s talking to a room.  He\'ll be talking to a town.');
});
defineHandler('look_mic_night', () => line('The mic is live.  The whole town is listening to an empty room.  It won\'t be empty for long.'));

function eddieArrives() {
  setFlag('eddie_arrived');
  spawnActor({ id: 'eddie', sprPrefix: 'eddie', x: 600, y: 332, tx: 460, speed: 60, face: 2 });
  Audio.sfx('door');
  say(null, '', { nodes: [
    [null, '11:59 PM.  The stairs door bangs open.'],
    ['MILESTONE EDDIE', 'Who\'s in here?  Who\'s been playing that jingle?  That disc is STATION PROPERTY, and the station is ME!  ...Oh.  It\'s you three.  The private eye, the mannequin and the soap opera.'],
    [me(), '(TALK to Eddie.  Have your evidence ready.)'],
  ] });
}

/* ---------- the confrontation ---------- */
const EDDIE_QUIPS = [
  'That?  THAT\'S your evidence?  I\'ve seen better evidence on a cereal box.  I\'ve PUT better evidence on a cereal box.',
  'Ha!  That proves nothing, except that you\'ve been in my station without a pass.',
  'Is that supposed to scare me?  I run a radio station.  I\'m scared of the farm report.',
  'You\'re reaching.  You\'re reaching like a man trying to change the dial with his foot.',
  'Objection!  I don\'t know what I\'m objecting to, but I object to it firmly.',
];

function evidenceChoices(qi) {
  return () => Game.clues.map(c => ({ text: CLUE_NAMES[c], act: 'present_evidence', ev: c, qi }))
    .concat([{ text: '(Check the notebook first.)', act: 'finale_notes', qi }]);
}

function askQuestion(qi) {
  const q = KEY_QUESTIONS[qi];
  Dlg.start({ start: 'a', nodes: {
    a: { speaker: 'MILESTONE EDDIE', text: q.eddie, next: 'b' },
    b: { speaker: me(), text: '(Present evidence: ' + q.ask + ')', choices: evidenceChoices(qi) },
  } });
}

defineHandler('finale_notes', (c) => {
  Dlg.end();
  UI.toggleNotes(true);
  setFlag('_resume_q', c.qi + 1);
});

defineHandler('present_evidence', (c) => {
  const q = KEY_QUESTIONS[c.qi];
  if (q.accept.includes(c.ev)) {
    const next = c.qi + 1;
    Dlg.start({ start: 'a', nodes: {
      a: { speaker: me(), text: q.win },
    } });
    setFlag('_after_win', next + 1);
    return;
  }
  setFlag('strikes', (Game.flags.strikes || 0) + 1);
  Dlg.start({ start: 'a', nodes: {
    a: { speaker: 'MILESTONE EDDIE', text: EDDIE_QUIPS[(Game.flags.strikes - 1) % EDDIE_QUIPS.length] + '  (Strike ' + Game.flags.strikes + ')', next: 'b' },
    b: { speaker: me(), text: '(Present evidence: ' + q.ask + ')', choices: evidenceChoices(c.qi) },
  } });
});

defineHandler('talk_eddie_finale', () => {
  if (Game.flags.game_over) { say('MILESTONE EDDIE', '...'); return; }
  if (!Game.flags.accused) {
    Dlg.start({ start: 'a', nodes: {
      a: { speaker: me(), next: 'b', text: 'Sit down, Eddie.  Bill\'s joke has a punchline, and we\'re going to tell it.  Somebody in this town killed Bill Braddock.' },
      b: { speaker: me(), text: 'It was...', choices: SUSPECTS.map(s => ({ text: s.name, act: 'accuse', who: s.id })) },
    } });
    return;
  }
  askQuestion(Game.flags.q_index || 0);
});

defineHandler('accuse', (c) => {
  if (c.who !== 'eddie') {
    setFlag('wrong_accusations', (Game.flags.wrong_accusations || 0) + 1);
    const s = SUSPECTS.find(x => x.id === c.who);
    say('MILESTONE EDDIE', '', { nodes: [
      ['MILESTONE EDDIE', s.name.split(',')[0] + '?  HA!  You hear that, folks?  Oh, wait, nobody\'s listening.  ' + s.name.split(',')[0] + ' was nowhere near that catwalk, and you know it.'],
      [me(), '(That was wrong.  Check the notebook and TALK to Eddie again.)'],
    ] });
    return;
  }
  setFlag('accused');
  setFlag('q_index', 0);
  say(null, '', { nodes: [
    [me(), 'You, Eddie.  Milestone Eddie killed Bill Braddock.'],
    ['MILESTONE EDDIE', 'Me?  ME?  Prove it.  Go on.  You can\'t.  I\'ve got an answer for everything.  I\'ve had three days to think of them.'],
  ], flags: { _after_win: 1 } });
});


function finishCase() {
  const s = Game.flags.strikes || 0;
  const ending = s <= 1 ? 'full' : s <= 4 ? 'solid' : 'flimsy';
  setFlag('ending', ending);
  setFlag('game_over');
  const texts = {
    full: [['MILESTONE EDDIE', '...Fine.  FINE.  Yes!  He found the account.  He was going to say it on the air.  On MY air!  I took him up to "check a light."  I just wanted to talk.  He said "every word, Eddie."  So I...'],
           ['MILESTONE EDDIE', "...Why is it so quiet?  Why are you all looking at the board like... the light's off.  The LIGHT is OFF.  It's off, isn't it?"],
           ['THE ANNOUNCER', '(ANNOUNCER VOICE, at full volume, for the last time) "Ladies and gentlemen of Static Falls: you have been listening to a confession, live, on WDFL."'],
           [null, 'ENDING: LIVE CONFESSION.\n\nThe whole town heard it.  The coroner amends the certificate.  Mutual of Static Falls cancels the policy.  Soggy Wheeties pulls its sponsorship and gets its $300 a week back, plus interest, plus a hug from Clement.'],
           [null, 'EPILOGUE.\n\nThe next night, the Announcer plays Bill\'s soundcheck disc one more time, up to the phone ring, and then finishes the joke himself, on the air:\n\n"So Bill walks into a bar, and the bartender says, \'Bill, you\'re dead.\'  And Bill says, \'I know, Mabel.  Put it on Eddie\'s tab.\'"\n\nMabel laughs for the first time in thirty years.  Static the cat moves in with her.  Jack Marlow still hates radio.  He listens anyway.']],
    solid: [['MILESTONE EDDIE', "I want a lawyer.  I want two lawyers.  I want the lawyer who did the jingle for the furniture store."],
            [null, 'ENDING: SOLID CASE.\n\nEddie never confesses, but he doesn\'t need to.  The ledger, the checkbook and the disc go to the county prosecutor, who listens to the disc twice and then goes for a long walk.  Eddie gets twenty years.  WDFL gets a new manager: Sally Static, who already knew everything.'],
            [null, 'EPILOGUE.\n\nThe Dead Yagi names a drink after Bill: club soda, a twist, and a nickel in the jukebox.  Mabel keeps his stool empty.  Static the cat keeps it warm.']],
    flimsy: [['MILESTONE EDDIE', "That's it?  That's your case?  I've heard better cases from Captain Zoom's sock.  Good NIGHT."],
             [null, 'ENDING: FLIMSY CASE.\n\nEddie walks out of Studio A whistling.  The prosecutor says the evidence is "suggestive, like a nightclub."  But the whole town heard it, and a town that hears something never forgets it.  Eddie resigns within the week.  He moves to a station in another state, where nobody listens to the radio, which is the worst punishment anybody could think of.'],
             [null, '(You can do better.  Every piece of evidence answers one of Eddie\'s excuses exactly.  Try again with fewer strikes.)']],
  }[ending];
  // the confession (or the walk-out) is spoken first; then the closing scene plays in the
  // studio; then the narration cards; then fade to the title with the score
  const cut = texts.findIndex(n => n[0] === null);
  const talk = texts.slice(0, cut), cards = texts.slice(cut);
  setFlag('credits_shown');          // afterDialogue must not jump to the title early
  Script.run([{ nodes: talk }].concat(EPILOGUE_SCENES[ending](), [{ nodes: cards }, { fade: 1.6 }, { call: showEnding }]));
}

/* ---------- cutscenes: a list of steps run one after another ---------- */
const Script = {
  next: null, running: false,
  run(steps) {
    this.running = true; Game.cutscene = true;
    let i = 0;
    const step = () => {
      if (i >= steps.length) { this.running = false; Game.cutscene = false; return; }
      const s = steps[i++];
      if (s.nodes || s.say) {                         // wait for the player to click through
        const nodes = s.nodes || [s.say];
        if (!nodes.length) { step(); return; }
        this.next = step; say(null, '', { nodes }); return;
      }
      if (s.spawn) { const [id, spr, x, y, face] = s.spawn; spawnActor({ id, sprPrefix: spr, x, y, face: face || 2, speed: 60 }); }
      if (s.walk) { const [id, x] = s.walk; const a = Actors.find(q => q.id === id); if (a) { a.tx = x; a.speed = s.speed || 60; a.patrol = null; } }
      if (s.remove) { for (let k = Actors.length - 1; k >= 0; k--) if (Actors[k].id === s.remove) Actors.splice(k, 1); }
      if (s.face) { const a = Actors.find(q => q.id === s.face[0]); if (a) { a.face = s.face[1]; a.dir = s.face[1]; } }
      if (s.flag) { for (const [k, v] of Object.entries(s.flag)) Game.flags[k] = v; }
      if (s.sfx) Audio.sfx(s.sfx);
      if (s.toast) UI.toast(s.toast);
      if (s.call) s.call();
      if (s.untilStill) {                             // wait until these actors stop walking
        const ids = s.untilStill;
        const poll = () => (Actors.some(a => ids.includes(a.id) && a.tx != null) ? setTimeout(poll, 60) : step());
        setTimeout(poll, 60); return;
      }
      if (s.fade) {                                   // fade to black over s.fade seconds
        const t0 = Game.time;
        const poll = () => { Game.fade = Math.min(1, (Game.time - t0) / s.fade); Game.fade < 1 ? setTimeout(poll, 40) : step(); };
        poll(); return;
      }
      if (s.wait) { setTimeout(step, s.wait * 1000); return; }
      step();
    };
    step();
  },
};

/* the closing scene for each ending, in Studio A (studio_night) */
function announcerToMic() {
  // the Announcer walks to the mic, unless the player is the Announcer already
  if (Game.char === 'announcer') return [{ call: () => playerWalkTo(318) }, { wait: 1.2 }];
  return [{ spawn: ['ann', 'announcer', 40, 334, 1] }, { walk: ['ann', 300], speed: 70 }, { untilStill: ['ann'] }, { face: ['ann', 1] }];
}
const BACK_ON_AIR = [{ wait: 0.4 }, { flag: { sign_dark: false } }, { sfx: 'sting' }, { toast: 'WDFL 1450 AM: BACK ON THE AIR' }, { wait: 1.0 }];
const EPILOGUE_SCENES = {
  full: () => [
    { spawn: ['dobbs', 'dobbs', 640, 334, 2] }, { sfx: 'door' }, { walk: ['dobbs', 530], speed: 55 }, { untilStill: ['dobbs'] },
    { nodes: [['SHERIFF BUCK DOBBS', 'Eddie Milestone, I heard every word.  So did my mother, my deputy, and the Muskrats\' bullpen.  You\'re under arrest.'],
              ['MILESTONE EDDIE', 'On what charge?'],
              ['SHERIFF BUCK DOBBS', 'Murder.  Fraud.  And whatever it is you did to that jingle.'],
              ['MILESTONE EDDIE', 'The jingle was EARL\'S!']] },
    { walk: ['dobbs', 640], speed: 45 }, { walk: ['eddie', 610], speed: 45 }, { untilStill: ['eddie'] }, { remove: 'eddie' }, { untilStill: ['dobbs'] }, { remove: 'dobbs' }, { sfx: 'door' },
  ].concat(announcerToMic(), BACK_ON_AIR, [
    { nodes: [['THE ANNOUNCER', '(ANNOUNCER VOICE) "Good evening, Static Falls.  This is WDFL, 1450 on your dial, and we are, once again, on the air."'],
              ['THE ANNOUNCER', '(quietly, off mic) Every word, Bill.']] },
  ]),
  solid: () => [
    { spawn: ['dobbs', 'dobbs', 640, 334, 2] }, { sfx: 'door' }, { walk: ['dobbs', 530], speed: 55 }, { untilStill: ['dobbs'] },
    { nodes: [['SHERIFF BUCK DOBBS', 'Come on, Eddie.  The county prosecutor wants a word.  Several words.  Most of them are in the ledger.'],
              ['MILESTONE EDDIE', 'This station will fall apart without me!']] },
    { walk: ['dobbs', 640], speed: 45 }, { walk: ['eddie', 610], speed: 45 }, { untilStill: ['eddie'] }, { remove: 'eddie' }, { untilStill: ['dobbs'] }, { remove: 'dobbs' }, { sfx: 'door' },
    { spawn: ['sally', 'sally', 40, 322, 1] }, { walk: ['sally', 200], speed: 60 }, { untilStill: ['sally'] },
    { nodes: [['SALLY STATIC', 'Station manager Static, speaking.  First order of business: everybody gets a raise.  Second: nobody goes up that catwalk.  Third: somebody turn that sign back on.']] },
  ].concat(announcerToMic(), BACK_ON_AIR, [
    { nodes: [['THE ANNOUNCER', '(ANNOUNCER VOICE) "WDFL, 1450 on your dial.  Under new management, and still standing."']] },
  ]),
  flimsy: () => [
    { walk: ['eddie', 640], speed: 50 }, { wait: 0.6 },
    { nodes: [['MILESTONE EDDIE', '(whistling the Soggy Wheeties jingle, off key, all the way down the stairs)']] },
    { untilStill: ['eddie'] }, { remove: 'eddie' }, { sfx: 'door' },
    { nodes: [[me(), 'He walked.  For now.  But the whole town heard the questions, and a town remembers questions longer than answers.']] },
  ].concat(announcerToMic(), BACK_ON_AIR, [
    { nodes: [['THE ANNOUNCER', '(ANNOUNCER VOICE, with a sigh) "WDFL, 1450 on your dial.  We\'re still here, folks.  Somebody has to be."']] },
  ]),
};

function showEnding() {
  Game.fade = 0;
  const names = { full: 'LIVE CONFESSION', solid: 'SOLID CASE', flimsy: 'FLIMSY CASE' };
  const tag = document.querySelector('#title .tag');
  tag.innerHTML = 'THE END: ' + (names[Game.flags.ending] || '') + '<br>Strikes: ' + (Game.flags.strikes || 0) + '.  Evidence found: ' + Game.clues.filter(c => !RED_HERRINGS.includes(c)).length + ' of ' + (Object.keys(CLUE_NAMES).length - RED_HERRINGS.length) + '.<br>Thanks for playing.';
  try { localStorage.removeItem(SAVE_KEY); } catch (e) {}
  UI.showTitle();
}


/* ================================================================ v3: Sheriff, control booth, Rotary */
defineHandler('enter_sheriff_office', () => npc('dobbs', 'dobbs', 402, 334, null, 2));
defineHandler('enter_control_booth', () => { if (chapter() <= 3) npc('gus', 'gus', 600, 334, null, 2); });
defineHandler('enter_hotel_ballroom', () => npc('pemberton', 'pemberton', 512, 334, [[512, 334], [538, 334]]));

defineHandler('look_dobbs', () => line(byChar({
  marlow: 'Sheriff Buck Dobbs.  Campaign hat, sandwich, a badge he polishes more than he uses.  Elected four times, mostly because nobody else knew the job was open.',
  default: 'Sheriff Buck Dobbs, with a sandwich in one hand and the other hand on a sandwich.',
})));
defineHandler('talk_dobbs', () => {
  if (Game.flags.radio_fixed) { say('SHERIFF BUCK DOBBS', 'Shh!  Shh!  Bases loaded!  Take whatever you need, just don\'t stand between me and the radio.'); return; }
  if (Game.char !== 'marlow') {
    say('SHERIFF BUCK DOBBS', byChar({ announcer: 'Unless you\'re here to announce the Muskrats\' lineup, I\'m busy.  Real busy.  With this sandwich.',
      roxie: 'Miss Roxie Write!  I\'d ask for your autograph, but my hands are full of evidence.  It\'s ham.' }));
    return;
  }
  if (!Game.flags.met_dobbs) { Dlg.start('dobbs'); return; }
  Dlg.start('dobbs', { node: 'b' });
});
defineHandler('look_moose', () => line('Deputy Moose, mounted over the radio, with a tin star pinned to his neck.  He looks like he\'s seen the case files and has opinions.'));
defineHandler('open_dobbs_desk', () => line(Game.flags.radio_fixed ? 'Ham sandwich.  Ham sandwich.  A pair of handcuffs, never opened.  Another ham sandwich.' : 'Dobbs looks over.  "That\'s my lunch drawer, Marlow.  A man\'s lunch is sacred."'));
defineHandler('look_dobbs_radio', () => line(Game.flags.radio_fixed
  ? 'The radio, now with a coat-hanger antenna and the Muskrats coming in loud and clear.  The plaque still says "GIFT OF E.M."'
  : 'A big police radio with a brass plaque: "GIFT OF E.M., TUESDAY."  Its antenna is a sad little stub, about as long as Dobbs\'s investigation.  All it gets is static.'));
defineHandler('use_dobbs_radio', () => line(Game.flags.radio_fixed ? 'I\'m not touching it.  Dobbs would shoot me, if he knew where his gun was.' : 'I turn the dial.  Static.  Static.  Farm report.  Static.  It needs a better antenna, not a better dial.'));
defineHandler('use_coat_hanger_radio', () => {
  if (Game.flags.radio_fixed) { line('It\'s working.  Don\'t fix what isn\'t broken.  That\'s Eddie\'s job.'); return; }
  setFlag('radio_fixed');
  say(me(), '', { nodes: [
    [me(), 'I untwist the coat hanger, jam one end into the antenna socket, and point the other at Lake Vista.  The static clears like a hangover.'],
    [null, 'RADIO: "...and it\'s a long fly ball to left, the Muskrats\' Lefty Pruitt is going back, back..."'],
    ['SHERIFF BUCK DOBBS', 'MARLOW.  You beautiful, beautiful man.  Take whatever you want.  Take the moose.  Just let me hear this inning.'],
  ] });
});
defineHandler('look_case_file', () => {
  if (!Game.flags.radio_fixed) { say('SHERIFF BUCK DOBBS', 'That\'s police business, Marlow.  Hands where I can see them.  Not that I\'m looking.'); return; }
  if (hasClue('c_dobbs')) { line('"Closed 6:24 PM."  Four minutes from a phone call to a closed case.  You could boil an egg slower.'); return; }
  say(me(), '', { clue: 'c_dobbs', nodes: [
    [me(), 'Case file: BRADDOCK, W.  "Cause of death: fell down stairs.  Source: telephone call from E. Milestone, 6:20 PM.  Case closed: 6:24 PM."  Signed B. Dobbs, in crayon.'],
    [me(), 'Stapled to the back, a receipt: "One (1) police radio, a gift to the department from E. Milestone, delivered Tuesday."  The day before Bill died.  Eddie buys his lunches in advance, it seems.'],
  ] });
});
defineHandler('look_effects', () => line('A cardboard box marked "BRADDOCK, W. PERSONAL EFFECTS."  It\'s been sitting on the cabinet since last night, waiting for a cat to claim it.'));
defineHandler('pick_effects', () => {
  if (!Game.flags.radio_fixed) { say('SHERIFF BUCK DOBBS', 'Ah ah ah.  Evidence.  Next of kin only.  Unless you\'re a cat, Marlow, and I checked.'); return; }
  setFlag('effects_taken');
  say(me(), '', { give: 'watch', clue: 'c_watch', nodes: [
    [me(), 'Bill\'s box.  A wallet: three dollars and a photo of an orange cat.  Keys.  A pack of throat lozenges.  And his wristwatch.'],
    [me(), 'The crystal is smashed flat and the hands are stopped at 3:42.  A watch breaks when it hits a floor hard.  It stops at the time it hit.  At 3:42 Bill was hitting the Studio A floor, and at six he was "live on the air."'],
    ['SHERIFF BUCK DOBBS', '(without looking away from the radio) Sign for that on your way out.  Or don\'t.  Run, Lefty, RUN!'],
  ] });
});
defineHandler('use_coroner_report_dobbs', () => {
  if (!Game.flags.radio_fixed) { say('SHERIFF BUCK DOBBS', 'Paperwork?  During a ballgame?  Not a chance, son.'); return; }
  if (Game.flags.dobbs_doubts) { say('SHERIFF BUCK DOBBS', 'I read it, Marlow.  I\'m thinking.  It\'s slow going.'); return; }
  setFlag('dobbs_doubts');
  say('SHERIFF BUCK DOBBS', '', { nodes: [
    ['SHERIFF BUCK DOBBS', '(reading during the seventh-inning stretch) Twenty feet?  The stairs are eight.  Huh.  Huh.  I\'m no mathematician, Marlow, but those numbers don\'t match.'],
    ['SHERIFF BUCK DOBBS', 'Tell you what.  You bring me something I can\'t ignore, and I\'ll reopen it.  Quietly.  After the game.  Don\'t tell Eddie.  He\'s paying for the new antenna.'],
  ] });
});
defineHandler('use_watch_dobbs', () => say('SHERIFF BUCK DOBBS', 'Three forty-two?  Bill went on at six.  Unless... no.  No, I heard him myself.  Didn\'t I?  ...Didn\'t I?'));

defineHandler('look_gus', () => line(byChar({
  announcer: '(ANNOUNCER VOICE) "Gus Knobbe, WDFL chief engineer, thirty years on the board!"  (normal voice) He has heard every word broadcast on this station and not one word spoken to his face.',
  default: 'Gus the engineer: cardigan, coffee, and a pair of headphones he hasn\'t taken off since the Coolidge administration.',
})));
defineHandler('talk_gus', () => {
  if (Game.flags.gus_talked) { say('GUS', '(He can\'t hear a word.  He gives a thumbs-up and points through the window at Bill\'s microphone.  "THE BOARD," he mouths.  "TALK THROUGH THE BOARD.")'); return; }
  say('GUS', '', { nodes: [
    ['GUS', 'WHAT?'],
    [me(), byChar({ marlow: '"Were you on duty yesterday?"', announcer: '(ANNOUNCER VOICE) "Gus!  Were you on the board yesterday afternoon?"', roxie: '"Gus, darling.  A word?"' })],
    ['GUS', 'WHAT?  ...I CAN\'T HEAR YOU.  I CAN\'T HEAR ANYBODY.  IT\'S A WONDERFUL WAY TO LIVE.'],
    [me(), byChar({ marlow: 'He taps the headphones, points through the window at the microphone in Studio A, and goes back to his coffee.  The only way into Gus\'s ears is through that board.  And I don\'t do radio.',
      announcer: '(normal voice) He taps the headphones and points through the window at Bill\'s microphone.  Of course.  He only hears what comes through the board.  I should talk to him the way I talk to everybody: on the air.',
      roxie: 'He points at Bill\'s microphone through the glass.  Not my scene.  This is a job for someone who speaks fluent microphone.' })],
  ] });
});
defineHandler('look_booth_window', () => line(byChar({
  announcer: 'Through the glass: Studio A, the chalk outline, and Bill\'s microphone.  Anything said into that mic goes straight into Gus\'s headphones.',
  default: 'Through the glass: Studio A, the chalk outline, and Bill\'s microphone, standing there like it\'s still waiting for its cue.',
})));
defineHandler('look_booth_board', () => line('The main mixing board.  Every voice in Studio A comes through these faders before it goes out to town.  Including, at six o\'clock yesterday, a dead man\'s.'));
defineHandler('use_booth_board', () => say('GUS', '(Gus slaps my hand away without looking.  Thirty years of practice.)'));
defineHandler('look_timer_drawer', () => line(hasClue('c_timer') ? 'The clock-start log drawer.  Empty now, except for the cards nobody cares about.' : 'The master clock-start, with its clock still showing 3:46, and a locked drawer below: "CLOCK-START LOG."'));
defineHandler('open_timer_drawer', () => line(hasClue('c_timer') ? 'Already got the card that matters.' : 'Locked.  Gus has the key.  Gus also has selective hearing, but in his case it\'s total.'));
defineHandler('use_drawer_key_drawer', () => {
  if (hasClue('c_timer')) { line('Already open.'); return; }
  say(me(), '', { take: 'drawer_key', give: 'timer_card', clue: 'c_timer', nodes: [
    [me(), '(ANNOUNCER VOICE) "The drawer opens, ladies and gentlemen!"  Punch cards, a year of them.  The top one is yesterday\'s.'],
    [me(), '"CLOCK-START ARMED: 3:46 PM.  CUE: 6:00:00.  OPERATOR: E.M."  (normal voice)  Bill\'s watch stopped at 3:42.  Four minutes later, Eddie set up the dead man\'s show.'],
  ] });
});

defineHandler('look_pemberton', () => line('Mrs. Agnes Pemberton, Rotary recording secretary: cat-eye glasses, pearls, and a minutes book she holds the way other women hold a baby.  Or a grudge.'));
defineHandler('talk_pemberton', () => {
  if (Game.flags.got_signin) { say('MRS. AGNES PEMBERTON', 'Four-oh-five.  Absent friends.  I\'ve typed it twice and underlined it once.  Thank you, dear.'); return; }
  if (Game.char !== 'roxie') { say('MRS. AGNES PEMBERTON', 'This ballroom is reserved for the Rotary.  Unless you\'re a member, or a ham, I must ask you to leave.'); return; }
  Dlg.start('pemberton', { node: Game.flags.pem_asked ? 'b' : 'a' });
});
defineHandler('look_signin', () => line(hasClue('c_signin') ? 'The Rotary sign-in book.  I have the carbon that matters.' : 'The Rotary sign-in book, open to Wednesday.  Mrs. Pemberton guards it like a dragon guards gold, if the dragon wore pearls.'));
defineHandler('open_signin', () => {
  if (hasClue('c_signin')) { line('I have the carbon.  The book can rest.'); return; }
  say('MRS. AGNES PEMBERTON', 'Ah-ah!  Members only, dear.  Or people who have done the Rotary a service.  I\'m in desperate need of a service.');
});

/* inventory look overrides */
defineHandler('look_item_claim_form', () => {
  if (Game.flags.policy_read) { line(ITEM_DESC.claim_form); return; }
  setFlag('policy_read');
  say(me(), '', { clue: 'c_policy', nodes: [
    [me(), ITEM_DESC.claim_form],
    [me(), 'Small print: a $50,000 key-man policy on Bill Braddock, payable to the station, "in the event of ACCIDENTAL death only."  Fifty thousand reasons to want the word "accident" on a certificate.'],
  ] });
});

/* combos */
defineHandler('combine_coat_hanger_nail_file', () => line('A coat hanger with a nail file taped to it.  The world\'s worst fencing foil.  I separate them again.'));

function initGame() {
  // reopen the confrontation if the notebook was opened mid-question
  const close = UI.toggleNotes.bind(UI);
  UI.toggleNotes = function (on) {
    close(on);
    if (!this.notesOpen && Game.flags._resume_q) { const q = Game.flags._resume_q - 1; Game.flags._resume_q = 0; askQuestion(q); }
  };
}


/* ================================================================ v4: the Sunny Side Diner */
defineHandler('enter_diner', () => npc('dot', 'dot', 396, 288, [[396, 288], [420, 288]]));
defineHandler('look_dot', () => line(byChar({
  marlow: 'The waitress.  Name pin says DOT.  Red hair, a coffeepot, and the look of a woman who has heard every line a man can say over a cup of coffee.',
  announcer: '(ANNOUNCER VOICE) "Dot!  Static Falls\' finest waitress!"  She waves the coffeepot at me.  It\'s a friendly wave, mostly.',
  default: 'Dot, the waitress.  She has the coffeepot, so she has the power.',
})));
defineHandler('talk_dot', () => Dlg.start('dot'));
defineHandler('look_diner_paper', () => line('The Static Falls Gazette.  Headline: "BELOVED DEEJAY IN TRAGIC STAIR MISHAP."  Under it, smaller: "Station Manager Bravely Carries On."  Eddie wrote that headline.  I would bet the pie on it.'));
defineHandler('look_diner_pies', () => line(Game.flags.dot_gus
  ? 'Three pies left of four.  One empty slot.  Gus had two slices of that one, on Eddie\'s nickel.'
  : 'Cherry, cherry, cherry, and one empty slot.  Somebody had a very good Wednesday afternoon.'));
defineHandler('look_spindle', () => line(Game.flags.dot_gus
  ? 'Order tickets, stabbed onto a spike.  Gus\'s is near the bottom, the one with "CHARGE: E.M." in Dot\'s handwriting.'
  : 'Order tickets, stabbed onto a spike.  Every lunch in Static Falls, in order.  Dot runs a tight kitchen.'));
defineHandler('pick_spindle', () => {
  if (!Game.flags.dot_gus) { say('DOT', 'Hands off my spindle, hon.  That\'s private.  Ask nice and I might tell you what\'s on it.'); return; }
  if (hasClue('c_tab')) { line('I already copied down Gus\'s ticket.  The rest are just meat loaf.'); return; }
  say(null, '', { nodes: [
    [me(), 'Gus\'s ticket: "Blue plate, pie, pie.  3:05 in, 4:40 out.  CHARGE TO E. MILESTONE, phoned 3:02."'],
    ['DOT', 'Take it, hon.  Eddie\'s never going to pay it anyway.'],
  ], clue: 'c_tab' });
});
defineHandler('look_bill_booth', () => line('Bill\'s booth.  His coffee cup is turned upside down on the saucer, the way you do when you\'re done.  The funnies, folded to the crossword.  A napkin with writing on it.'));
defineHandler('pick_bill_napkin', () => {
  if (hasClue('c_napkin')) { line('I leave the napkin where Bill left it.  Dot would never forgive me otherwise.'); return; }
  say(null, '', { nodes: [
    [me(), 'The napkin, in Bill\'s handwriting: "Last one, Dot.  Sorry."  Under it, a five-dollar bill.'],
    [me(), byChar({ marlow: 'That reads like a goodbye note.  It is one, but not the kind the Gazette would like.  Bill was leaving the station, not the planet.',
      default: 'It reads like a goodbye.  It was one.  Bill was leaving radio, not this world.  Somebody else made that decision for him.' })],
  ], clue: 'c_napkin' });
});
