/* DEAD AIR engine: canvas renderer, scenes, verb/hotspot dispatch, item use, sprites, save/load.
   No dependencies.  Logical res 640x400, pixel-scaled by CSS. */
"use strict";

const Game = {
  cv: null, ctx: null, W: 640, H: 400,
  scene: null,          // current scene definition (data.js)
  char: 'marlow',       // active playable character id
  verb: 'look',         // active verb id
  inv: [],              // inventory item ids (shared case box)
  flags: {},            // story flags
  clues: [],            // discovered clue ids
  selItem: null,        // inventory item picked up for USE ... ON
  dialogue: null,       // active dialogue controller (dialogue.js)
  time: 0,
  hotspots: [],         // live hotspot list for the current scene
  hover: null,          // hotspot under the mouse
  hoverItem: null,      // inventory item under the mouse
  playing: false,       // false on the title screen
  touch: false,         // last input was a finger: hotspots take two taps (name, then act)
  armed: null,          // touch: hotspot named by the first tap, acted on by the second
  pending: null,        // hotspot to act on once the player has walked up to it
  walkMul: 1,           // player walk-speed multiplier (the automated playthrough speeds it up)
  cutscene: false,      // a scripted scene is playing: clicks on the room do nothing
  fade: 0,              // 0..1 black over the whole picture
};

const CHAR_NAMES = { marlow: 'JACK MARLOW', announcer: 'THE ANNOUNCER', roxie: 'ROXIE WRITE' };

/* ---------- image loading ---------- */
const IMG = {};
function loadImg(key, src) {
  return new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => { IMG[key] = im; res(im); };
    im.onerror = () => rej(new Error('img fail ' + src));
    im.src = src;
  });
}

/* ---------- save / load ---------- */
const SAVE_KEY = 'deadair_save_v2';
function saveGame() {
  if (!Game.playing || !Game.scene) return false;
  try {
    localStorage.setItem(SAVE_KEY, JSON.stringify({
      char: Game.char, inv: Game.inv, flags: Game.flags, clues: Game.clues,
      scene: Game.scene.id, ts: Date.now(),
    }));
  } catch (e) { return false; }
  return true;
}
function hasSave() { try { return !!localStorage.getItem(SAVE_KEY); } catch (e) { return false; } }
function loadGame() {
  const raw = hasSave() && localStorage.getItem(SAVE_KEY);
  if (!raw) return false;
  const d = JSON.parse(raw);
  Game.char = d.char; Game.inv = d.inv || []; Game.flags = d.flags || {}; Game.clues = d.clues || [];
  Game.playing = true; Game.scene = null;
  UI.refreshInv();
  goToScene(d.scene || 'studio_a', { force: true, quiet: true });
  return true;
}

/* ---------- scene management ---------- */
function goToScene(id, opts = {}) {
  const sc = SCENES[id];
  if (!sc) { console.warn('no scene', id); return; }
  if (Game.scene && Game.scene.id === id && !opts.force) return;
  if (Dlg.active) Dlg.end();   // never carry dialogue across scenes
  Game.scene = sc;
  Game.hotspots = (sc.hotspots || []).map(hs => Object.assign({ kind: 'thing', x: 0, y: 0, w: 0, h: 0 }, hs));
  Game.selItem = null; Game.hover = null; Game.armed = null; Game.pending = null;
  UI.refreshVerbBar();
  clearActors();
  if (sc.onEnter && !opts.quiet) runHandler(sc.onEnter);
  else if (sc.onEnter) runHandler(sc.onEnter, { quiet: true });
  spawnPlayer();
  if (sc.music) Audio.play(sc.music);
  Audio.room(sc.room);
  saveGame();
}

/* ---------- handlers ---------- */
const HANDLERS = {};
function defineHandler(name, fn) { HANDLERS[name] = fn; }
function runHandler(name, arg) {
  if (name && HANDLERS[name]) { HANDLERS[name](arg); return true; }
  return false;
}

/* An action in scene data can be: a handler name, a line of text (said by the current
   character), or {marlow:..., announcer:..., roxie:..., default:...} with either of those. */
function doAction(a, h) {
  if (a == null) return false;
  if (typeof a === 'object' && !Array.isArray(a)) a = a[Game.char] !== undefined ? a[Game.char] : a.default;
  if (a == null) return false;
  if (typeof a === 'string' && HANDLERS[a]) { HANDLERS[a](h); return true; }
  if (typeof a === 'string') { say(CHAR_NAMES[Game.char], a); return true; }
  return false;
}

/* ---------- input ---------- */
function canvasPos(ev) {
  const r = Game.cv.getBoundingClientRect();
  return {
    x: Math.floor((ev.clientX - r.left) * (Game.W / r.width)),
    y: Math.floor((ev.clientY - r.top) * (Game.H / r.height)),
  };
}
/* NPC hotspots ({actor:'eddie'}) follow the NPC's sprite instead of a fixed rect. */
const ACTOR_BOX = { dx: -22, dy: -120, w: 44, h: 120 };   // sprites are 62x125 (v3, 1.3x)
function syncActorHotspots() {
  for (const h of Game.hotspots || []) {
    if (!h.actor) continue;
    const a = Actors.find(x => x.id === h.actor);
    h._present = !!a;
    if (a) {
      h.x = Math.round(a.x + ACTOR_BOX.dx); h.y = Math.round(a.y + ACTOR_BOX.dy); h.w = ACTOR_BOX.w; h.h = ACTOR_BOX.h;
      if (h.clipY != null) h.h = Math.max(0, Math.min(h.h, h.clipY - h.y));   // hidden below a counter
    }
  }
}
function hotspotVisible(h) {
  if (h.actor) { syncActorHotspots(); if (!h._present) return false; }
  if (h.unless) { const o = (Game.hotspots || []).find(x => x.id === h.unless); if (o && hotspotVisible(o)) return false; }
  return !h.cond || runCond(h.cond);
}
function hotspotAt(x, y) {
  // later entries win (they are drawn/defined on top)
  for (let i = Game.hotspots.length - 1; i >= 0; i--) {
    const h = Game.hotspots[i];
    if (!hotspotVisible(h)) continue;
    if (x >= h.x && x < h.x + h.w && y >= h.y && y < h.y + h.h) return h;
  }
  return null;
}

function onCanvasClick(ev) {
  if (!Game.playing) return;
  if (Dlg.active) { Dlg.click(); return; }
  if (Game.cutscene) return;
  const p = canvasPos(ev);
  const h = hotspotAt(p.x, p.y);
  if (!h) { Game.pending = null; playerWalkTo(p.x); Game.selItem = null; Game.armed = null; Game.hover = null; return; }
  const pl = Actors.find(a => a.id === 'player');
  // No hover on a touch screen: the first tap names the hotspot (sentence line plus a
  // highlight) and walks toward it; a second tap on the same hotspot acts.
  if (Game.touch && Game.armed !== h) {
    Game.armed = h; Game.hover = h; Game.pending = null; Audio.sfx('blip');
    if (pl && h.kind !== 'goto') playerWalkTo(approachX(h, pl.x));
    return;
  }
  Game.armed = null;
  if (!pl) { handleHotspot(h); return; }
  // walk up to it first, then act (tickPending fires when the player arrives)
  playerWalkTo(approachX(h, pl.x));
  Game.pending = h;
}

/* where the player stands to use a hotspot: beside a person, in a doorway, or at the
   nearest point in front of a thing */
function approachX(h, px) {
  if (h.actor) {
    const a = Actors.find(x => x.id === h.actor);
    if (a) return a.x + (px < a.x ? -46 : 46);
  }
  if (h.kind === 'goto') return h.x + h.w / 2;
  const m = Math.min(12, h.w / 2);
  return Math.max(h.x + m, Math.min(h.x + h.w - m, px));
}
function tickPending() {
  const h = Game.pending;
  if (!h) return;
  const pl = Actors.find(a => a.id === 'player');
  if (pl && pl.tx != null) return;          // still walking
  Game.pending = null;
  if (Dlg.active || !hotspotVisible(h)) return;
  if (pl) {                                  // turn to face it
    const cx = h.actor ? (Actors.find(a => a.id === h.actor) || { x: pl.x }).x : h.x + h.w / 2;
    if (Math.abs(cx - pl.x) > 4) pl.dir = cx < pl.x ? 2 : 1;
  }
  handleHotspot(h);
}

/* touch: corner brackets around the armed hotspot */
function drawArmed(ctx) {
  const h = Game.armed;
  if (!Game.touch || !h || Dlg.active || !hotspotVisible(h)) return;
  const a = 0.55 + 0.45 * Math.sin(Game.time * 6), L = 6;
  ctx.globalAlpha = a; ctx.fillStyle = '#ffd24a';
  const x0 = h.x, y0 = h.y, x1 = h.x + h.w - 2, y1 = h.y + h.h - 2;
  for (const [x, y, dx, dy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]) {
    ctx.fillRect(dx > 0 ? x : x - L + 2, y, L, 2);
    ctx.fillRect(x, dy > 0 ? y : y - L + 2, 2, L);
  }
  ctx.globalAlpha = 1;
}

function onCanvasMove(ev) {
  if (!Game.playing) return;
  const p = canvasPos(ev);
  Game.hover = hotspotAt(p.x, p.y);
  Game.cv.style.cursor = Game.hover ? 'pointer' : 'crosshair';
}

const VERB_WORDS = { look: 'Look at', talk: 'Talk to', use: 'Use', pick: 'Pick up', open: 'Open' };
function sentenceLine() {
  const h = Game.hover;
  if (Game.selItem) return 'Use ' + itemName(Game.selItem) + ' on ' + (h ? h.name || h.id : '...');
  if (Game.hoverItem) return (Game.verb === 'look' ? 'Look at ' : 'Use ') + itemName(Game.hoverItem);
  if (!h) return VERB_WORDS[Game.verb] || '';
  if (h.kind === 'goto') return 'Go to ' + (h.name || h.target);
  return (VERB_WORDS[Game.verb] || '') + ' ' + (h.name || h.id);
}

function handleHotspot(h) {
  Audio.sfx('click');
  if (Game.selItem) { const it = Game.selItem; Game.selItem = null; useItemOn(it, h); return; }
  if (h.kind === 'goto') {
    if (h.lock && !runCond(h.lock)) { doAction(h.locked || "It won't open.", h); return; }
    Audio.sfx('door');
    goToScene(h.target);
    return;
  }
  const verb = Game.verb || 'look';
  if (doAction(h[verb], h)) return;
  defaultResponse(verb, h);
}

function useItemOn(item, h) {
  if (runHandler('use_' + item + '_' + h.id, h)) return;
  if (h.items && h.items[item] && doAction(h.items[item], h)) return;
  if (h.items && h.items['*'] && doAction(h.items['*'], h)) return;
  failLine('use');
}

function combineItems(a, b) {
  if (runHandler('combine_' + a + '_' + b) || runHandler('combine_' + b + '_' + a)) return;
  failLine('combine');
}

const FAIL = {
  marlow: {
    look: ['Nothing there but a story nobody tells.', 'I look.  It looks back.  Neither of us learns anything.'],
    talk: ['I could talk to it.  I could also talk to the wall, and the wall has better posture.'],
    use: ["That doesn't work.  Most things don't.", 'I try it.  The universe declines.'],
    pick: ["I'm not carrying that around.", "It's staying right where it is."],
    open: ["It doesn't open.  Neither do most people in this town."],
    combine: ["Those two don't go together.  Like me and radio."],
  },
  announcer: {
    look: ['(ANNOUNCER VOICE) "A fine object.  Brought to you by... no one."'],
    talk: ['(ANNOUNCER VOICE) "It has declined to comment, folks."'],
    use: ['(ANNOUNCER VOICE) "And that, listeners, did absolutely nothing!"'],
    pick: ['(ANNOUNCER VOICE) "The item remains in the studio.  Stay tuned."'],
    open: ['(ANNOUNCER VOICE) "Closed, folks.  Closed for the evening."'],
    combine: ['(ANNOUNCER VOICE) "Two great products that do NOT go together!"'],
  },
  roxie: {
    look: ['Hmm.  No subplot here, darling.'],
    talk: ["I've had better scene partners.  Not many, but some."],
    use: ["That's not in the script, sweetheart."],
    pick: ["A lady doesn't carry that.  Not in these heels."],
    open: ["It's not opening.  Nothing opens for me before act three."],
    combine: ['Those two have no chemistry.  Trust me, I know chemistry.'],
  },
};
let _failSeq = 0;
function failLine(verb) {
  const set = (FAIL[Game.char] || FAIL.marlow)[verb] || FAIL.marlow.use;
  say(CHAR_NAMES[Game.char], set[(_failSeq++) % set.length]);
}
function defaultResponse(verb, h) {
  if (verb === 'look' && h.desc) { doAction(h.desc, h); return; }
  failLine(verb);
}

/* ---------- inventory clicks ---------- */
function itemName(id) { return ITEM_NAMES[id] || id; }
function onItemClick(id) {
  if (!Game.playing || Dlg.active) return;
  Game.pending = null;
  Audio.sfx('blip');
  if (Game.selItem && Game.selItem !== id) { const a = Game.selItem; Game.selItem = null; combineItems(a, id); return; }
  if (Game.verb === 'look') {
    if (!runHandler('look_item_' + id)) say(CHAR_NAMES[Game.char], ITEM_DESC[id] || itemName(id) + '.');
    return;
  }
  if (Game.selItem === id) { Game.selItem = null; return; }
  Game.selItem = id;
  if (Game.verb !== 'use') UI.setVerb('use');
}

/* ---------- actors ---------- */
const Actors = []; // {id, sprPrefix, dir, x, y, speed, patrol:[[x,y],...], idx, tx}
function spawnActor(a) { Actors.push(Object.assign({ dir: 1, frame: 0, ftime: 0, idx: 0 }, a)); }
function clearActors() { Actors.length = 0; }

function tickActors(dt) {
  for (const a of Actors) {
    let moving = false;
    if (a.tx != null) {
      const dx = a.tx - a.x;
      if (Math.abs(dx) > 2) {
        const sp = (a.speed || 90) * (a.id === 'player' ? Game.walkMul : 1);
        a.x += Math.sign(dx) * Math.min(sp * dt, Math.abs(dx));
        a.dir = dx < 0 ? 2 : 1;
        moving = true;
      } else { a.tx = null; }
    } else if (Dlg.active && a.id !== 'player') {
      // conversations: NPCs stop pacing and turn to the player
      const pl = Actors.find(x => x.id === 'player');
      if (pl && Math.abs(pl.x - a.x) > 4) a.dir = pl.x < a.x ? 2 : 1;
    } else if (a.patrol && a.patrol.length > 1) {
      const [tx, ty] = a.patrol[a.idx];
      const dx = tx - a.x, dy = ty - a.y;
      const d = Math.hypot(dx, dy);
      if (d < 2) { a.idx = (a.idx + 1) % a.patrol.length; a.wait = a.pause || 1.5; }
      else if (a.wait > 0) { a.wait -= dt; }
      else {
        const sp = (a.speed || 40) * dt;
        a.x += dx / d * sp; a.y += dy / d * sp;
        a.dir = dx < -1 ? 2 : dx > 1 ? 1 : a.dir;
        moving = true;
      }
    } else if (a.face) { a.dir = a.face; }
    a._moving = moving;
    if (moving) {
      a.ftime += dt;
      if (a.ftime > 0.14) {
        a.ftime = 0; a.frame = (a.frame + 1) % 4;
        if (a.id === 'player' && a.frame % 2 === 0 && Game.walkMul === 1) Audio.step(Game.scene && Game.scene.floor);
      }
    } else { a.frame = 0; a.ftime = 0; }
  }
}

function spawnPlayer() {
  for (let i = Actors.length - 1; i >= 0; i--) if (Actors[i].id === 'player') Actors.splice(i, 1);
  if (!Game.char || !Game.scene) return;
  const [x, y] = Game.scene.player || [150, 362];
  spawnActor({ id: 'player', sprPrefix: Game.char, x, y, speed: 120 });
}
function playerWalkTo(x) {
  const p = Actors.find(a => a.id === 'player');
  if (p) p.tx = Math.max(30, Math.min(Game.W - 30, x));
}

/* ---------- ambient life: per-scene procedural effects (scene.ambient in data.js) ---------- */
function hash1(n) { const s = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); }
const AMBIENT = {
  // rain streaks falling inside a window pane
  rain(ctx, e, t) {
    const [x, y, w, h] = e.rect;
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
    ctx.fillStyle = e.color || '#7d8fb0'; ctx.globalAlpha = 0.75;
    for (let i = 0; i < (e.n || 16); i++) {
      const rx = x + hash1(i + 1) * w, sp = 120 + hash1(i + 50) * 60;
      const ry = y - 8 + ((t * sp + hash1(i + 9) * 400) % (h + 8));
      for (let k = 0; k < 5; k++) ctx.fillRect(Math.round(rx - k * 0.4), Math.round(ry + k), 1, 1);
    }
    ctx.restore();
  },
  // a neon tube that stutters now and then
  flicker(ctx, e, t) {
    const slot = Math.floor(t * 14), burst = Math.floor(t / 3);
    const inBurst = hash1(burst * 7 + (e.seed || 0)) > 0.55 && (slot % 42) < 6;
    if (!(inBurst && hash1(slot + (e.seed || 0)) > 0.35)) return;
    const [x, y, w, h] = e.rect;
    ctx.globalAlpha = e.alpha || 0.6; ctx.fillStyle = e.color || '#0a0c14';
    ctx.fillRect(x, y, w, h); ctx.globalAlpha = 1;
  },
  // a breathing glow (ON AIR sign, vacuum tubes)
  pulse(ctx, e, t) {
    const k = 0.5 + 0.5 * Math.sin(t * (2 * Math.PI / (e.period || 2)) + (e.phase || 0));
    const a = (e.min || 0.05) + ((e.max || 0.2) - (e.min || 0.05)) * k;
    const g = ctx.createRadialGradient(e.x, e.y, 0, e.x, e.y, e.r);
    g.addColorStop(0, 'rgba(' + e.rgb + ',' + a + ')'); g.addColorStop(1, 'rgba(' + e.rgb + ',0)');
    ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g;
    ctx.fillRect(e.x - e.r, e.y - e.r, e.r * 2, e.r * 2); ctx.globalCompositeOperation = 'source-over';
  },
  // aircraft beacon: on, off, on, off
  beacon(ctx, e, t) {
    if ((t % 1.6) < 0.8) { AMBIENT.pulse(ctx, { x: e.x, y: e.y, r: 34, rgb: '255,60,40', min: 0.35, max: 0.35 }, t); return; }
    ctx.fillStyle = '#3a1418'; ctx.beginPath(); ctx.arc(e.x, e.y, 4, 0, 2 * Math.PI); ctx.fill();
  },
  // dust drifting through a light cone
  motes(ctx, e, t) {
    const [x, y, w, h] = e.rect;
    ctx.fillStyle = e.color || '#fff1c8';
    for (let i = 0; i < (e.n || 10); i++) {
      const mx = x + hash1(i + 3) * w + Math.sin(t * 0.4 + i * 1.7) * 8;
      const my = y + ((hash1(i + 11) * h + t * (3 + hash1(i + 5) * 5)) % h);
      ctx.globalAlpha = 0.4 + 0.3 * Math.sin(t * 1.3 + i);
      ctx.fillRect(Math.round(mx), Math.round(my), 1, 1);
    }
    ctx.globalAlpha = 1;
  },
  // a grid of panel lamps lighting up and going out (the switchboard)
  lamps(ctx, e, t) {
    let k = 0;
    for (let r = 0; r < e.rows; r++) for (let c = 0; c < e.cols; c++, k++) {
      const per = 1.2 + hash1(k + 40) * 3.5;
      const lit = hash1(k * 3 + Math.floor((t + hash1(k) * per) / per) * 17) > 0.8;
      ctx.fillStyle = lit ? (e.on || '#ffd27a') : (e.off || '#2a2014');
      ctx.fillRect(e.x + c * e.dx, e.y + r * e.dy, e.w, e.h);
    }
  },
  // a meter needle that twitches, and once in a while swings all the way over
  needle(ctx, e, t) {
    const swing = (t % 9) > 8.2 ? Math.sin(((t % 9) - 8.2) / 0.8 * Math.PI) : 0;
    const a = e.from + (e.to - e.from) * swing + 0.07 * Math.sin(t * 13) + 0.04 * Math.sin(t * 7.3);
    ctx.strokeStyle = e.color || '#9c2a2a'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(e.x + 0.5, e.y + 0.5); ctx.lineTo(e.x + 0.5 + Math.cos(a) * e.len, e.y + 0.5 + Math.sin(a) * e.len); ctx.stroke();
    ctx.fillStyle = '#0b0a10'; ctx.fillRect(e.x - 1, e.y - 1, 3, 3);
  },
  // a cat's tail, swishing: crisp pixel squares along a curve (no antialiasing)
  tail(ctx, e, t) {
    const sw = Math.sin(t * 2.2) * 0.55 + Math.sin(t * 5.1) * 0.12;
    const tip = [e.x - 6 + Math.sin(sw) * 9, e.y - 15 + Math.abs(Math.sin(sw)) * 3];
    const ctl = [e.x - 9, e.y - 2];
    const pts = [];
    for (let k = 0; k <= 12; k++) {
      const u = k / 12, v = 1 - u;
      pts.push([Math.round(v * v * e.x + 2 * v * u * ctl[0] + u * u * tip[0]), Math.round(v * v * e.y + 2 * v * u * ctl[1] + u * u * tip[1])]);
    }
    ctx.fillStyle = '#0b0a10'; for (const [x, y] of pts) ctx.fillRect(x - 2, y - 2, 4, 4);
    ctx.fillStyle = e.color || '#d8a030'; for (const [x, y] of pts) ctx.fillRect(x - 1, y - 1, 2, 2);
    ctx.fillStyle = '#8a5532'; const [bx, by] = pts[9]; ctx.fillRect(bx - 1, by - 1, 2, 1);   // a stripe
  },
};
function drawAmbient(ctx) {
  for (const e of (Game.scene.ambient || [])) {
    if (e.cond && !runCond(e.cond)) continue;
    if (AMBIENT[e.fx]) AMBIENT[e.fx](ctx, e, Game.time);
  }
}

/* who is talking: dialogue speaker names -> sprite ids */
const SPEAKER_SPRITE = {
  'JACK MARLOW': 'marlow', 'THE ANNOUNCER': 'announcer', 'ROXIE WRITE': 'roxie', 'MILESTONE EDDIE': 'eddie',
  'SHERIFF BUCK DOBBS': 'dobbs', 'VELMA VEX': 'velma', 'CLEMENT CADENCE': 'cadence', 'EARL FOGG': 'earl',
  'SALLY STATIC': 'sally', 'MRS. AGNES PEMBERTON': 'pemberton', 'MABEL': 'mabel', 'DR. MORTIMER GRAVES': 'graves',
  'DOC REVERB': 'doc', 'CAPTAIN ZOOM': 'zoom', 'PHILO': 'philo', 'GUS': 'gus', 'DOT': 'dot',
};
function speakingActor() {
  if (!Dlg.active || !Dlg.node) return null;
  const spr = SPEAKER_SPRITE[Dlg.node.speaker];
  if (!spr) return null;
  return Actors.find(a => (a.id === 'player' ? Game.char : a.sprPrefix) === spr) || null;
}

function drawActors(ctx) {
  // scene "fronts" (e.g. a bar counter) are cut-outs of the background that sort
  // with the actors by their base line, so an NPC can stand behind them.
  const fronts = ((Game.scene && Game.scene.fronts) || []).filter(f => (!f.cond || runCond(f.cond)) && IMG[f.img])
    .map(f => ({ front: f, y: f.base }));
  const sorted = Actors.slice().concat(fronts).sort((a, b) => a.y - b.y);
  const speaker = speakingActor();
  for (const a of sorted) {
    if (a.front) { ctx.drawImage(IMG[a.front.img], a.front.x, a.front.y); continue; }
    if (a.hidden) continue;
    const pre = a.id === 'player' ? Game.char : a.sprPrefix;
    // standing still in a conversation: talk frames (mouth flaps while the line types)
    const talking = Dlg.active && a.tx == null && !a._moving && IMG[pre + '_talk_' + a.dir];
    const img = talking ? IMG[pre + '_talk_' + a.dir] : IMG[pre + '_walk_' + a.dir];
    if (!img) continue;
    const nf = talking ? 2 : 4;
    const fw = img.width / nf, fh = img.height;
    const fr = talking ? (a === speaker && Dlg.typing ? Math.floor(Game.time * 9) % 2 : 0) : a.frame;
    const s = a.scale || 1;
    ctx.drawImage(img, fr * fw, 0, fw, fh,
      Math.round(a.x - fw * s / 2), Math.round(a.y - fh * s), Math.round(fw * s), Math.round(fh * s));
  }
}

/* ---------- main loop ---------- */
function drawSentence(ctx) {
  const s = sentenceLine();
  if (!s || Dlg.active) return;
  ctx.font = 'bold 13px monospace';
  ctx.textAlign = 'center';
  ctx.fillStyle = '#000';
  ctx.fillText(s, Game.W / 2 + 1, Game.H - 7);
  ctx.fillStyle = Game.selItem ? '#ffd24a' : '#cfe0ff';
  ctx.fillText(s, Game.W / 2, Game.H - 8);
  ctx.textAlign = 'left';
}

function render(dt) {
  const ctx = Game.ctx;
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, Game.W, Game.H);
  if (!Game.scene) return;
  const sc = Game.scene;
  let bgKey = sc.bg;
  for (const alt of (sc.bgAlt || [])) if (runCond(alt.cond)) { bgKey = alt.bg; break; }
  const bgImg = IMG[bgKey];
  if (bgImg) ctx.drawImage(bgImg, 0, 0);
  // scene overlays: flag-dependent props drawn over the background
  for (const ov of (sc.overlays || [])) {
    if (ov.cond && !runCond(ov.cond)) continue;
    if (ov.img && IMG[ov.img]) { ctx.drawImage(IMG[ov.img], ov.x, ov.y); continue; }
    if (ov.rect) {
      ctx.fillStyle = ov.color || '#000';
      if (ov.blink && Math.floor(Game.time * 2) % 2) continue;
      ctx.globalAlpha = ov.alpha == null ? 1 : ov.alpha;
      ctx.fillRect(ov.rect[0], ov.rect[1], ov.rect[2], ov.rect[3]);
      ctx.globalAlpha = 1;
    }
  }
  drawAmbient(ctx);
  tickActors(dt);
  tickPending();
  drawActors(ctx);
  drawArmed(ctx);
  drawSentence(ctx);
  if (Game.fade > 0) { ctx.globalAlpha = Game.fade; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, Game.W, Game.H); ctx.globalAlpha = 1; }
}

let _last = 0;
function loop(ts) {
  const dt = Math.min(0.05, (ts - _last) / 1000 || 0.016);
  _last = ts;
  Game.time += dt;
  render(dt);
  requestAnimationFrame(loop);
}

/* ---------- boot ---------- */
async function boot() {
  Game.cv = document.getElementById('game');
  Game.ctx = Game.cv.getContext('2d');
  function fit() {
    // Phones are smaller than 640x400, so the canvas may shrink below 1x.  Big screens
    // snap to half steps so the pixels stay even.
    const W = window.innerWidth, H = window.innerHeight;
    const small = W < 700 || H < 500;
    // measure the HUD at the width the canvas will have: on phones it may wrap to two rows
    let s = Math.min((W - (small ? 0 : 20)) / Game.W, (H - 56 - (small ? 0 : 34)) / Game.H);
    for (let i = 0; i < 3; i++) {
      Game.cv.style.width = Math.floor(Game.W * s) + 'px';
      const hud = document.getElementById('hud').offsetHeight || 56;
      s = Math.min((W - (small ? 0 : 20)) / Game.W, (H - hud - (small ? 0 : 34)) / Game.H);
    }
    const si = s >= 1.5 ? Math.floor(s * 2) / 2 : s;
    Game.cv.style.width = Math.floor(Game.W * si) + 'px';
    Game.cv.style.height = Math.floor(Game.H * si) + 'px';
    document.getElementById('frame').style.width = Math.floor(Game.W * si) + 'px';
  }
  window.addEventListener('resize', fit);
  window.addEventListener('orientationchange', () => setTimeout(fit, 200));
  document.addEventListener('fullscreenchange', () => setTimeout(fit, 100));
  fit();
  // remember what the last input was: a finger gets the two-tap scheme
  document.addEventListener('pointerdown', (e) => {
    const t = e.pointerType === 'touch';
    if (t !== Game.touch) { Game.touch = t; Game.armed = null; document.body.classList.toggle('touch', t); }
  }, true);

  Game.cv.addEventListener('click', onCanvasClick);
  Game.cv.addEventListener('mousemove', onCanvasMove);
  Game.cv.addEventListener('mouseleave', () => { Game.hover = null; });
  document.addEventListener('keydown', (e) => {
    if (UI.notesOpen) { if (e.key === 'Escape' || e.key === 'n') UI.toggleNotes(false); return; }
    if (e.key >= '1' && e.key <= '5') UI.setVerb(UI.VERBS[+e.key - 1].id);
    if (e.key === 'Escape') { Game.selItem = null; }
    if (e.key === 'n' && Game.playing) UI.toggleNotes(true);
    if (e.key === 'm') { Audio.setMuted(!Audio.muted); if (UI._muteLabel) UI._muteLabel(); }
    if (e.key === ' ' && Dlg.active) { e.preventDefault(); Dlg.click(); }
  });

  const loads = [];
  for (const [k, src] of Object.entries(ASSET_MANIFEST)) loads.push(loadImg(k, src).catch(() => {}));
  await Promise.all(loads);

  Audio.init();
  UI.init();
  if (UI._muteLabel) UI._muteLabel();
  fit();
  initGame();
  requestAnimationFrame(loop);
}

document.addEventListener('DOMContentLoaded', boot);
