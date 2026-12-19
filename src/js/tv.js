/* DEAD AIR on a TV: a pointer driven by a remote's D-pad or a game controller.
   The Android app (android/) calls TV.key(name, down), TV.stick(x, y) and TV.back().
   In a browser, add ?tv=1 to the URL to try it with the keyboard:
   arrows move, Enter acts, Backspace is back, [ ] jump between things, V verb, N notebook.
   The pointer sends ordinary mouse events, so the game itself needs no changes. */
const TV = {
  on: false, x: 0, y: 0, held: {}, holdT: 0, sx: 0, sy: 0, el: null, chain: [], last: 0,

  init() {
    this.on = !!window.DeadAirTV || /[?&]tv=1/.test(location.search);
    if (!this.on) return;
    document.body.classList.add('tv');
    const el = this.el = document.createElement('div');
    el.id = 'tvcursor';
    el.innerHTML = '<svg width="22" height="30" viewBox="0 0 22 30"><path d="M2 2 L2 24 L8 18 L12 28 L16 26 L12 17 L20 17 Z" fill="#f0d060" stroke="#1a1c2c" stroke-width="2.5" stroke-linejoin="round"/></svg>';
    document.body.appendChild(el);
    this.x = innerWidth / 2; this.y = innerHeight / 2;
    if (!window.DeadAirTV) {
      const map = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Enter: 'ok',
                    '[': 'prev', ']': 'next', v: 'verb', n: 'notes', m: 'mute' };
      addEventListener('keydown', (e) => {
        if (e.key === 'Backspace') { e.preventDefault(); if (!this.back()) this.toast('(the app would close here)'); return; }
        const k = map[e.key]; if (!k) return;
        e.preventDefault(); e.stopPropagation();
        if (!e.repeat) this.key(k, true);
      }, true);
      addEventListener('keyup', (e) => { const k = map[e.key]; if (k) { e.preventDefault(); this.key(k, false); } }, true);
    }
    requestAnimationFrame((t) => this.tick(t));
    this.place(document.getElementById('btn-new'));
  },

  /* ---------- input from the app ---------- */
  key(name, down) {
    if (['up', 'down', 'left', 'right'].includes(name)) {
      if (down && (name === 'up' || name === 'down')) {
        if (UI.notesOpen) { document.getElementById('notes-inner').scrollTop += name === 'up' ? -80 : 80; return; }
        const btns = this.menuButtons();
        if (btns.length) { this.stepMenu(btns, name === 'up' ? -1 : 1); return; }
      }
      if (down && !this.anyHeld()) this.holdT = 0;
      this.held[name] = down;
      return;
    }
    if (!down) return;
    if (name === 'ok') this.ok();
    else if (name === 'prev' || name === 'next') this.jump(name === 'next' ? 1 : -1);
    else if (name === 'verb') this.nextVerb();
    else if (name === 'notes') { if (Game.playing && !Dlg.active) UI.toggleNotes(); }
    else if (name === 'mute') { Audio.setMuted(!Audio.muted); if (UI._muteLabel) UI._muteLabel(); }
  },
  stick(x, y) { this.sx = Math.abs(x) > 0.18 ? x : 0; this.sy = Math.abs(y) > 0.18 ? y : 0; },

  /* Back: close what is open; in the game, save and go to the title; on the title, let the app close */
  back() {
    if (UI.notesOpen) { UI.toggleNotes(false); return true; }
    const title = document.getElementById('title');
    if (!title.classList.contains('hidden')) return false;
    if (Game.selItem) { Game.selItem = null; return true; }
    if (Dlg.active || (typeof Script !== 'undefined' && Script.running)) return true;
    saveGame(); UI.showTitle();
    this.place(document.getElementById('btn-continue'));
    return true;
  },

  /* ---------- the pointer ---------- */
  anyHeld() { return this.held.up || this.held.down || this.held.left || this.held.right; },
  tick(t) {
    const dt = Math.min(0.05, (t - (this.last || t)) / 1000); this.last = t;
    let dx = (this.held.right ? 1 : 0) - (this.held.left ? 1 : 0);
    let dy = (this.held.down ? 1 : 0) - (this.held.up ? 1 : 0);
    const unit = innerWidth / 960;                     // speeds are tuned for a 960 px wide screen
    let moved = false;
    if (dx || dy) {
      this.holdT += dt;
      const sp = (220 + Math.min(1, this.holdT / 0.8) * 620) * unit;   // starts fine, speeds up while held
      const n = Math.hypot(dx, dy);
      this.x += dx / n * sp * dt; this.y += dy / n * sp * dt; moved = true;
    }
    if (this.sx || this.sy) {                          // analog stick: speed follows how far it is pushed
      const m = Math.hypot(this.sx, this.sy), sp = (120 + 900 * m * m) * unit;
      this.x += this.sx / m * sp * dt * Math.min(1, m); this.y += this.sy / m * sp * dt * Math.min(1, m); moved = true;
    }
    if (moved) {
      this.x = Math.max(0, Math.min(innerWidth - 2, this.x)); this.y = Math.max(0, Math.min(innerHeight - 2, this.y));
      this.point();
    }
    this.el.style.transform = 'translate(' + Math.round(this.x - 2) + 'px,' + Math.round(this.y - 2) + 'px)';
    requestAnimationFrame((t2) => this.tick(t2));
  },
  mouse(type, el, bubbles) {
    el.dispatchEvent(new MouseEvent(type, { bubbles, cancelable: true, view: window, clientX: this.x, clientY: this.y, button: 0 }));
  },
  // send mousemove, and enter/leave as the pointer crosses elements (the inventory uses those)
  point() {
    const el = document.elementFromPoint(this.x, this.y);
    const chain = [];
    for (let e = el; e; e = e.parentElement) chain.push(e);
    for (const e of this.chain) if (!chain.includes(e)) { this.mouse('mouseleave', e, false); e.classList.remove('tvhover'); }
    for (const e of chain) if (!this.chain.includes(e)) this.mouse('mouseenter', e, false);
    this.chain = chain;
    const btn = el && el.closest('button, .slot');
    document.querySelectorAll('.tvhover').forEach(b => { if (b !== btn) b.classList.remove('tvhover'); });
    if (btn) btn.classList.add('tvhover');
    if (el) this.mouse('mousemove', el, true);
  },
  ok() {
    // during plain dialogue lines, any press advances: no need to aim
    if (Dlg.active && !document.querySelector('#choices button')) { Dlg.click(); return; }
    const el = document.elementFromPoint(this.x, this.y);
    if (!el) return;
    this.mouse('mousedown', el, true); this.mouse('mouseup', el, true); this.mouse('click', el, true);
  },
  place(el) {
    if (!el) return;
    const r = el.getBoundingClientRect();
    this.x = r.left + Math.min(r.width / 2, 40); this.y = r.top + r.height / 2;
    this.point();
  },

  /* menus (the title, dialogue choices): up and down step from button to button */
  menuButtons() {
    const vis = (sel) => [...document.querySelectorAll(sel)].filter(b => !b.disabled && b.offsetParent);
    if (!document.getElementById('title').classList.contains('hidden')) return vis('#title .btns button');
    if (!document.getElementById('rotate').classList.contains('hidden')) return vis('#rotate button');
    if (Dlg.active) return vis('#choices button');
    return [];
  },
  stepMenu(btns, d) {
    const el = document.elementFromPoint(this.x, this.y);
    let i = btns.findIndex(b => b === el || b.contains(el));
    i = i < 0 ? (d > 0 ? 0 : btns.length - 1) : (i + d + btns.length) % btns.length;
    this.place(btns[i]);
  },

  /* L1/R1 (or rewind and fast-forward): hop the pointer from one thing in the room to the next */
  jump(d) {
    if (!Game.playing || !Game.scene) return;
    syncActorHotspots();
    const r = Game.cv.getBoundingClientRect(), k = r.width / Game.W;
    const spots = (Game.hotspots || []).filter(h => hotspotVisible(h) && h.w > 0 && h.h > 0)
      .map(h => ({ h, x: r.left + (h.x + h.w / 2) * k, y: r.top + (h.y + Math.min(h.h, 120) / 2) * k }))
      .sort((a, b) => a.x - b.x || a.y - b.y);
    if (!spots.length) return;
    // the current one is whichever is under the pointer; otherwise go by position
    const cur = hotspotAt((this.x - r.left) / k, (this.y - r.top) / k);
    let i = spots.findIndex(s => s.h === cur);
    if (i < 0) i = d > 0 ? spots.findIndex(s => s.x > this.x) : spots.length - 1 - [...spots].reverse().findIndex(s => s.x < this.x);
    else i += d;
    if (i < 0 || i >= spots.length || isNaN(i)) i = d > 0 ? 0 : spots.length - 1;
    if (i < 0) i = (i + spots.length) % spots.length;
    this.x = spots[i].x; this.y = spots[i].y;
    this.point();
  },
  nextVerb() {
    if (!Game.playing) return;
    const v = UI.VERBS, i = v.findIndex(q => q.id === Game.verb);
    Game.selItem = null;
    UI.setVerb(v[(i + 1) % v.length].id);
    Audio.sfx('click');
  },
  toast(s) { if (UI.toast) UI.toast(s); },
};
window.TV = TV;   // the Android app looks for window.TV (a top-level const is not a window property)
document.addEventListener('DOMContentLoaded', () => setTimeout(() => TV.init(), 0));
