/* UI: verb bar, inventory, case notebook, character switch, toasts, title screen */
"use strict";

const ITEM_NAMES = {};  // filled by data.js
const ITEM_DESC = {};   // filled by data.js
const CLUE_NAMES = {};  // filled by data.js
const CLUE_DESC = {};   // filled by data.js

const UI = {
  VERBS: [
    { id: 'look', label: 'LOOK' },
    { id: 'talk', label: 'TALK' },
    { id: 'use',  label: 'USE' },
    { id: 'pick', label: 'PICK UP' },
    { id: 'open', label: 'OPEN' },
  ],
  notesOpen: false,

  init() {
    const vb = document.getElementById('verbs');
    for (const v of this.VERBS) {
      const b = document.createElement('button');
      b.textContent = v.label; b.dataset.verb = v.id;
      b.onclick = () => { Audio.sfx('click'); Game.selItem = null; this.setVerb(v.id); };
      vb.appendChild(b);
    }
    document.getElementById('btn-new').onclick = () => { Audio.sfx('click'); this.newGame(); };
    document.getElementById('btn-continue').onclick = () => {
      Audio.sfx('click');
      if (loadGame()) { this.hideTitle(); this.setVerb('look'); }
    };
    document.getElementById('btn-notes').onclick = () => { Audio.sfx('click'); this.toggleNotes(); };
    const mute = document.getElementById('btn-mute');
    const muteLabel = () => { mute.textContent = Audio.muted ? 'SOUND' : 'MUTE'; };
    mute.onclick = () => { Audio.setMuted(!Audio.muted); muteLabel(); };
    this._muteLabel = muteLabel;
    const full = document.getElementById('btn-full');
    if (document.fullscreenEnabled) document.body.classList.add('fs-ok');
    full.onclick = () => {
      Audio.sfx('click');
      if (document.fullscreenElement) { document.exitFullscreen(); return; }
      document.documentElement.requestFullscreen().then(() => {
        if (screen.orientation && screen.orientation.lock) screen.orientation.lock('landscape').catch(() => {});
      }).catch(() => {});
    };
    // portrait phone: suggest turning it sideways (once; "Play anyway" dismisses)
    const rot = document.getElementById('rotate');
    const checkRot = () => {
      const portraitPhone = matchMedia('(pointer: coarse)').matches && innerHeight > innerWidth && innerWidth < 700;
      rot.classList.toggle('hidden', !portraitPhone || this._rotDismissed);
    };
    document.getElementById('btn-rotate-ok').onclick = () => { this._rotDismissed = true; checkRot(); };
    addEventListener('resize', checkRot); checkRot();
    document.getElementById('btn-switch').onclick = () => { Audio.sfx('click'); runHandler('switch_character'); };
    const inv = document.getElementById('inv');
    inv.addEventListener('wheel', (e) => { if (e.deltaY) { inv.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false });
    document.getElementById('notes-close').onclick = () => this.toggleNotes(false);
    document.getElementById('dialogue').onclick = () => { if (Dlg.active) Dlg.click(); };
    document.getElementById('btn-continue').disabled = !hasSave();
    this.setVerb('look');
    this.refreshInv();
  },

  showTitle() {
    Game.playing = false;
    document.getElementById('btn-continue').disabled = !hasSave();
    document.getElementById('title').classList.remove('hidden');
  },
  hideTitle() { document.getElementById('title').classList.add('hidden'); },

  newGame() {
    Game.char = 'marlow'; Game.inv = []; Game.flags = { chapter: 1 }; Game.clues = [];
    Game.playing = true; Game.scene = null;
    this.refreshInv();
    this.hideTitle();
    goToScene('studio_a');
  },

  setVerb(id) {
    Game.verb = id;
    for (const b of document.querySelectorAll('#verbs button'))
      b.classList.toggle('active', b.dataset.verb === id);
  },

  refreshVerbBar() {
    this.setVerb(Game.verb || 'look');
    this.setCharName();
    document.getElementById('btn-switch').style.display = Game.flags.can_switch ? 'block' : 'none';
  },

  setCharName() {
    const names = { marlow: 'JACK MARLOW, P.I.', announcer: 'THE ANNOUNCER', roxie: 'ROXIE WRITE' };
    document.getElementById('charname').textContent = names[Game.char] || Game.char;
  },

  addItem(itemId) {
    if (Game.inv.includes(itemId)) return;
    Game.inv.push(itemId);
    Audio.sfx('pickup');
    this.refreshInv();
    this.toast('Got: ' + itemName(itemId));
  },

  removeItem(itemId) {
    Game.inv = Game.inv.filter(i => i !== itemId);
    if (Game.selItem === itemId) Game.selItem = null;
    this.refreshInv();
  },

  refreshInv() {
    const el = document.getElementById('inv');
    el.innerHTML = '';
    for (const id of Game.inv) {
      const slot = document.createElement('div'); slot.className = 'slot';
      slot.dataset.item = id;
      const img = document.createElement('img');
      img.src = 'assets/items/' + id + '.png';
      img.alt = itemName(id);
      img.onerror = () => { img.style.display = 'none'; slot.textContent = itemName(id).slice(0, 6); };
      slot.appendChild(img);
      slot.onclick = () => onItemClick(id);
      slot.onmouseenter = () => { Game.hoverItem = id; };
      slot.onmouseleave = () => { Game.hoverItem = null; };
      el.appendChild(slot);
    }
  },

  clueFlash(clueId) {
    this.toast('CLUE: ' + (CLUE_NAMES[clueId] || clueId));
    Audio.sfx('clue');
    const b = document.getElementById('btn-notes');
    b.classList.add('flash'); setTimeout(() => b.classList.remove('flash'), 2400);
  },

  toast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg; t.style.display = 'block';
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => t.style.display = 'none', 2800);
  },

  showDialogue(on) {
    document.getElementById('dialogue').classList.toggle('hidden', !on);
  },

  toggleNotes(on) {
    this.notesOpen = on === undefined ? !this.notesOpen : on;
    const el = document.getElementById('notes');
    el.classList.toggle('hidden', !this.notesOpen);
    if (!this.notesOpen) return;
    const goals = (typeof chapterGoals === 'function') ? chapterGoals() : { title: '', items: [] };
    let html = '<h2>' + goals.title + '</h2><ul class="goals">';
    for (const g of goals.items) html += '<li class="' + (g.done ? 'done' : '') + '">' + (g.done ? '&#10003; ' : '&#9633; ') + g.text + '</li>';
    html += '</ul><h2>Evidence (' + Game.clues.length + ')</h2><ul class="clues">';
    for (const c of Game.clues) html += '<li><b>' + (CLUE_NAMES[c] || c) + '.</b> ' + (CLUE_DESC[c] || '') + '</li>';
    if (!Game.clues.length) html += '<li>Nothing yet.  LOOK at everything.</li>';
    html += '</ul>';
    document.getElementById('notes-body').innerHTML = html;
  },
};
