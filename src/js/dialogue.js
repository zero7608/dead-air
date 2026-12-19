/* Dialogue engine: trees of nodes {speaker, text, next, choices[], flags, clue, give, take, act, scene}.
   choices may be an array or a function returning one (for evidence menus built at runtime). */
"use strict";

const Dlg = {
  active: false,
  tree: null, node: null, typing: false, typewriter: null, seq: 0,

  start(treeId, opts = {}) {
    const tree = typeof treeId === 'string' ? DIALOG[treeId] : treeId;
    if (!tree) { console.warn('no dialogue', treeId); return; }
    this.tree = tree;
    this.seq++;
    this.active = true;
    Game.dialogue = this;
    UI.showDialogue(true);
    this.goto(opts.node || tree.start);
  },

  goto(nodeId) {
    const n = this.tree && this.tree.nodes[nodeId];
    if (!n) { this.end(); return; }
    this.node = n;
    applyEffects(n);
    if (n.scene) goToScene(n.scene);
    if (n.act) {
      const seq = this.seq;
      runHandler(n.act, n);
      if (this.seq !== seq || !this.active) return;   // the handler started or ended a dialogue
    }
    this.render(n);
  },

  render(n) {
    document.getElementById('speaker').textContent = n.speaker || '';
    const chEl = document.getElementById('choices');
    chEl.style.display = 'none'; chEl.innerHTML = '';
    document.getElementById('continue').style.display = 'none';
    this.type(document.getElementById('text'), n.text || '');
  },

  type(el, text) {
    clearInterval(this.typewriter);
    this.typing = true; el.textContent = '';
    if (!text) { this.typing = false; this.showTail(); return; }
    let i = 0;
    this.typewriter = setInterval(() => {
      el.textContent += text[i++];
      if (i >= text.length) { clearInterval(this.typewriter); this.typing = false; this.showTail(); }
    }, 14);
  },

  choicesFor(n) {
    const list = typeof n.choices === 'function' ? n.choices() : (n.choices || []);
    return list.filter(c => !c.cond || runCond(c.cond));
  },

  showTail() {
    const n = this.node; if (!n) return;
    const choices = this.choicesFor(n);
    if (choices.length) {
      const chEl = document.getElementById('choices');
      chEl.style.display = 'block';
      choices.forEach((c, idx) => {
        const b = document.createElement('button');
        b.textContent = (idx + 1) + '. ' + c.text;
        b.onclick = (e) => { e.stopPropagation(); this.choose(c); };
        chEl.appendChild(b);
      });
    } else {
      document.getElementById('continue').style.display = 'block';
    }
  },

  choose(c) {
    Audio.sfx('blip');
    applyEffects(c);
    const seq = this.seq;
    if (c.act) runHandler(c.act, c);
    if (this.seq !== seq || !this.active) return;   // the act opened a new dialogue: leave it alone
    if (c.next) this.goto(c.next); else this.end();
  },

  click() {
    if (!this.active) return;
    if (this.typing) {
      clearInterval(this.typewriter); this.typing = false;
      document.getElementById('text').textContent = this.node.text || '';
      this.showTail(); return;
    }
    const n = this.node;
    if (!n || this.choicesFor(n).length) return;
    Audio.sfx('blip');
    if (n.next) this.goto(n.next); else this.end();
  },

  end() {
    clearInterval(this.typewriter);
    this.active = false; this.tree = null; this.node = null; this.typing = false;
    Game.dialogue = null;
    UI.showDialogue(false);
    if (typeof afterDialogue === 'function') afterDialogue();
  },
};

function applyEffects(n) {
  if (n.flags) for (const [k, v] of Object.entries(n.flags)) Game.flags[k] = v;
  if (n.take) for (const it of [].concat(n.take)) UI.removeItem(it);
  if (n.give) for (const it of [].concat(n.give)) UI.addItem(it);
  if (n.clue) for (const c of [].concat(n.clue)) addClue(c);
}

function addClue(c) {
  if (Game.clues.includes(c)) return false;
  Game.clues.push(c);
  UI.clueFlash(c);
  return true;
}

/* say(speaker, text) or say(speaker, text, {nodes:[[speaker,text,extra],...], ...effects})
   Effects on opts apply with the first node. */
let _adhocSeq = 0;
function say(speaker, text, opts = {}) {
  const { nodes: nodeDefs, ...rest } = opts;
  const nodes = nodeDefs || [[speaker, text]];
  const ns = {};
  nodes.forEach(([sp, tx, o], i) => {
    ns['n' + i] = Object.assign({ speaker: sp, text: tx }, i === 0 ? rest : {}, o || {});
    if (i < nodes.length - 1 && !ns['n' + i].choices) ns['n' + i].next = 'n' + (i + 1);
  });
  const id = '_adhoc_' + (++_adhocSeq);
  Dlg.start({ start: 'n0', nodes: ns, id });
}

function runCond(cond) {
  // {flag} | {notFlag} | {clue} | {notClue} | {item} | {notItem} | {char} | {notChar} | {ch:n} | {all:[]} | {any:[]}
  if (cond.all) return cond.all.every(runCond);
  if (cond.any) return cond.any.some(runCond);
  let ok = true;
  if (cond.flag !== undefined) ok = ok && !!Game.flags[cond.flag];
  if (cond.notFlag !== undefined) ok = ok && !Game.flags[cond.notFlag];
  if (cond.clue !== undefined) ok = ok && Game.clues.includes(cond.clue);
  if (cond.notClue !== undefined) ok = ok && !Game.clues.includes(cond.notClue);
  if (cond.item !== undefined) ok = ok && Game.inv.includes(cond.item);
  if (cond.notItem !== undefined) ok = ok && !Game.inv.includes(cond.notItem);
  if (cond.char !== undefined) ok = ok && [].concat(cond.char).includes(Game.char);
  if (cond.notChar !== undefined) ok = ok && Game.char !== cond.notChar;
  if (cond.ch !== undefined) ok = ok && [].concat(cond.ch).includes(chapter());
  return ok;
}

function chapter() { return Game.flags.chapter || 1; }
