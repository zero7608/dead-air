/* DEAD AIR v2 full playthrough.
   Plays DESIGN_V2.md's walkthrough the way a player would: real clicks on hotspot pixels (the test
   refuses to click a point covered by another hotspot), navigation only through visible exits,
   items used from the inventory bar, dialogue choices picked by their text.
   Usage: node playthrough.js [url] [shotDir]      (needs puppeteer-core and /usr/bin/chromium) */
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const URL = process.argv[2] || 'http://127.0.0.1:8386/';
const SHOTS = process.argv[3] || null;

(async () => {
  const browser = await puppeteer.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--disable-gpu', '--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1000, height: 760 });
  const errors = [], transcript = [], fails = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) errors.push('HTTP ' + r.status() + ' ' + r.url()); });
  page.on('console', m => { if ((m.type() === 'warning' || m.type() === 'error') && !m.text().startsWith('Failed to load resource')) errors.push('console: ' + m.text()); });
  await page.goto(URL, { waitUntil: 'networkidle0' });
  await page.evaluate(() => localStorage.clear());
  await page.click('#btn-new');
  await page.evaluate(() => { Game.walkMul = 12; });
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const ev = (fn, a) => page.evaluate(fn, a);
  let step = 0, clicks = 0, hops = 0;
  const die = (msg) => { throw new Error('step ' + step + ': ' + msg); };

  /* click a hotspot at a pixel where it is actually the top hotspot */
  async function click(hid) {
    const r = await ev((hid) => {
      const h = Game.hotspots.find(x => x.id === hid);
      if (!h) return 'missing';
      if (!hotspotVisible(h)) return 'hidden';
      for (let yy = 0.5; yy > 0; yy -= 0.1) for (let xx = 0.5; xx > 0; xx -= 0.1) {
        for (const [px, py] of [[h.x + h.w * xx, h.y + h.h * yy], [h.x + h.w * (1 - xx), h.y + h.h * (1 - yy)]]) {
          if (hotspotAt(Math.floor(px), Math.floor(py)) === h) {
            const rc = Game.cv.getBoundingClientRect(), s = rc.width / Game.W;
            onCanvasClick({ clientX: rc.left + (Math.floor(px) + 0.5) * s, clientY: rc.top + (Math.floor(py) + 0.5) * s });
            return 'ok';
          }
        }
      }
      return 'covered';
    }, hid);
    clicks++;
    // the player walks up before acting: wait for the pending action to fire
    for (let i = 0; i < 400 && await ev(() => !!Game.pending); i++) await sleep(20);
    if (r !== 'ok') die('cannot click ' + hid + ' in ' + await ev(() => Game.scene.id) + ': ' + r);
  }

  async function drain(picks = []) {
    picks = picks.slice();
    for (let i = 0; i < 400; i++) {
      const st = await ev(() => {
        if (!Dlg.active) return { s: 'off' };
        if (Dlg.typing) { Dlg.click(); }
        const ch = [...document.querySelectorAll('#choices button')].map(b => b.textContent);
        return { s: ch.length ? 'choices' : 'line', ch, sp: Dlg.node && Dlg.node.speaker, tx: Dlg.node && Dlg.node.text };
      });
      if (st.s === 'off') { if (picks.length) die('unused picks: ' + picks.join(' | ')); return; }
      if (st.s === 'line') {
        transcript.push((st.sp || '--') + ': ' + st.tx);
        const isFail = await ev((t) => Object.values(FAIL).some(per => Object.values(per).flat().includes(t)), st.tx);
        if (isFail) fails.push('step ' + step + ': ' + st.tx);
        await ev(() => Dlg.click());
        continue;
      }
      const want = picks.shift();
      if (!want) die('unexpected choice menu: ' + st.ch.join(' | '));
      const idx = st.ch.findIndex(c => c.includes(want));
      if (idx < 0) die('choice "' + want + '" not in: ' + st.ch.join(' | '));
      transcript.push('  > ' + st.ch[idx]);
      await ev((idx) => document.querySelectorAll('#choices button')[idx].click(), idx);
    }
    die('dialogue never ended');
  }

  /* walk through exits (breadth-first over the current scene graph, honoring locks) */
  async function goTo(target) {
    for (let hop = 0; hop < 12; hop++) {
      const next = await ev((target) => {
        const cur = Game.scene.id;
        if (cur === target) return null;
        const seen = { [cur]: null }, q = [cur];
        while (q.length) {
          const s = q.shift();
          for (const h of SCENES[s].hotspots) {
            if (h.kind !== 'goto' || seen[h.target] !== undefined) continue;
            if (h.cond && !runCond(h.cond)) continue;
            if (h.lock && !runCond(h.lock)) continue;
            seen[h.target] = { from: s, via: h.id };
            q.push(h.target);
          }
        }
        if (seen[target] === undefined) return 'unreachable';
        let t = target;
        while (seen[t].from !== cur) t = seen[t].from;
        return seen[t].via;
      }, target);
      if (next === null) return;
      if (next === 'unreachable') die('cannot reach ' + target + ' from ' + await ev(() => Game.scene.id));
      hops++;
      await click(next);
      await drain();
    }
    die('too many hops to ' + target);
  }

  async function act(verb, scene, hid, picks) {
    step++;
    await goTo(scene);
    await ev((v) => UI.setVerb(v), verb);
    await click(hid);
    await drain(picks);
  }
  async function use(item, scene, hid, picks) {
    step++;
    await goTo(scene);
    const has = await ev((it) => Game.inv.includes(it), item);
    if (!has) die('missing item ' + item);
    await ev((it) => { UI.setVerb('use'); document.querySelector('#inv .slot[data-item="' + it + '"]').click(); }, item);
    await click(hid);
    await drain(picks);
  }
  async function lookItem(item) {
    step++;
    await ev((it) => { UI.setVerb('look'); document.querySelector('#inv .slot[data-item="' + it + '"]').click(); }, item);
    await drain();
  }
  async function expect(label, { clues = [], items = [], flags = {}, chapter, char } = {}) {
    const s = await ev(() => ({ clues: Game.clues, inv: Game.inv, flags: Game.flags, char: Game.char }));
    for (const c of clues) if (!s.clues.includes(c)) die(label + ': missing clue ' + c);
    for (const i of items) if (!s.inv.includes(i)) die(label + ': missing item ' + i);
    for (const [k, v] of Object.entries(flags)) if (s.flags[k] !== v) die(label + ': flag ' + k + '=' + s.flags[k] + ' want ' + v);
    if (chapter && (s.flags.chapter || 1) !== chapter) die(label + ': chapter ' + s.flags.chapter + ' want ' + chapter);
    if (char && s.char !== char) die(label + ': char ' + s.char + ' want ' + char);
    console.log('OK  ' + label + '  (clues ' + s.clues.length + ', items ' + s.inv.length + ')');
  }
  async function shot(name) {
    if (!SHOTS) return;
    await sleep(350);
    await page.screenshot({ path: SHOTS + '/' + name + '.png' });
  }
  const sw = async (who) => { for (let i = 0; i < 3 && await ev(() => Game.char) !== who; i++) await page.click('#btn-switch'); };

  try {
    await drain();                                     // intro
    await shot('01_studio_a');
    /* ---------------- CHAPTER 1: MARLOW ---------------- */
    await act('look', 'studio_a', 'turntable');
    await act('talk', 'studio_a', 'eddie');
    await lookItem('claim_form');
    await act('look', 'studio_a', 'chalk');
    await act('pick', 'studio_a', 'script');
    await act('look', 'backstage', 'stairs');
    await act('pick', 'backstage', 'stairs');
    await act('pick', 'eddie_office', 'coat_rack');
    await shot('02_office');
    await use('coat_hanger', 'backstage', 'stairs');
    await shot('03_backstage');
    await act('look', 'elm_street', 'payphone');
    await act('pick', 'elm_street', 'payphone');
    await use('coat_hanger', 'elm_street', 'payphone');
    await act('talk', 'sheriff_office', 'dobbs', ['personal effects', 'Who decided', 'Nice moose', "That's all"]);
    await act('pick', 'sheriff_office', 'effects');
    await act('look', 'sheriff_office', 'radio');
    await use('coat_hanger', 'sheriff_office', 'radio');
    await act('look', 'sheriff_office', 'case_file');
    await act('pick', 'sheriff_office', 'effects');
    await shot('04b_sheriff');
    await shot('04_elm');
    await act('talk', 'coroner', 'graves', ['about Bill Braddock']);
    await use('claim_form', 'coroner', 'graves');
    await use('coroner_report', 'sheriff_office', 'dobbs');
    await shot('05_coroner');
    await act('talk', 'dead_yagi', 'mabel');
    await use('nickel', 'dead_yagi', 'jukebox');
    await shot('06_yagi');
    await expect('ch1 before Mabel', { clues: ['c_policy', 'c_staged', 'c_joke', 'c_cufflink', 'c_coroner', 'c_watch', 'c_dobbs'], chapter: 1 });
    await act('talk', 'dead_yagi', 'mabel', ['Was Bill in here', 'Eddie Milestone', "That's all"]);   // gate closes here -> chapter 2
    await expect('chapter 2 begins', { clues: ['c_threat'], items: ['bill_key', 'keys', 'mic', 'cufflink'], chapter: 2, char: 'announcer' });
    await shot('07_main_street_dials');

    /* ---------------- CHAPTER 2: THE ANNOUNCER ---------------- */
    for (const d of ['dial_earl', 'dial_sally', 'dial_doc', 'dial_zoom']) await act('use', 'main_street', d);
    await act('pick', 'studio_a', 'turntable');
    await act('talk', 'control_booth', 'gus');
    await act('open', 'control_booth', 'drawer');
    await act('talk', 'studio_a', 'mic', ['How do you hear', 'Where were you', 'Who set the clock-start', "That's all"]);
    await use('drawer_key', 'control_booth', 'drawer');
    await shot('07b_booth');
    await act('talk', 'eddie_office', 'eddie');
    await act('pick', 'backstage', 'ladder').catch(() => {});      // a non-handled verb is fine
    await act('use', 'backstage', 'ladder');
    await use('keys', 'backstage', 'ladder');
    await shot('08_backstage_unchained');
    await act('use', 'backstage', 'ladder');
    await shot('09_catwalk');
    await act('look', 'catwalk', 'rail');
    await act('pick', 'catwalk', 'thread');
    await act('pick', 'studio_b', 'phonograph');
    await act('talk', 'studio_b', 'zoom', ['farm report', 'the bran that fights back']);
    await act('pick', 'studio_b', 'phonograph');
    await shot('10_studio_b');
    await use('disc', 'archive', 'turntable');
    await use('needle', 'archive', 'turntable');
    await use('disc', 'archive', 'turntable');
    await act('look', 'archive', 'logbook');
    await shot('11_archive');
    await expect('ch2 before Sally', { clues: ['c_witness', 'c_catwalk', 'c_thread', 'c_disc', 'c_tonic', 'c_earl', 'c_sally', 'c_gus', 'c_timer'], chapter: 2 });
    await act('talk', 'switchboard', 'sally', ['wears a wig', 'lake water']);
    await expect('chapter 3 begins', { clues: ['c_phone'], chapter: 3, char: 'roxie' });

    /* ---------------- CHAPTER 3: ROXIE ---------------- */
    await act('talk', 'backstage', 'philo', ['Velma Vex."', '(Leave.)']);
    await act('talk', 'velma_dressing', 'velma', ['About Bill', 'signature beehive', 'second-best', 'amnesia']);
    await act('pick', 'velma_dressing', 'vanity');
    await shot('12_velma');
    await act('talk', 'backstage', 'philo', ['I left my script']);
    await use('nail_file', 'eddie_office', 'vent');
    await act('open', 'eddie_office', 'desk');
    await act('open', 'eddie_office', 'safe', ['1-9-5-3']);
    await act('open', 'eddie_office', 'safe', ['4-4-7-1']);
    await use('bill_key', 'elm_street', 'to_bill');
    await act('pick', 'bill_apartment', 'notes');
    await act('open', 'bill_apartment', 'cupboard');
    await use('cat_food', 'bill_apartment', 'bowl');
    await act('pick', 'bill_apartment', 'notes');
    await shot('13_apartment');
    await act('talk', 'hotel_ballroom', 'pemberton', ['sign-in book', 'seem upset', 'Goodbye']);
    await act('pick', 'hotel_ballroom', 'signin');
    await act('talk', 'hotel_suite', 'cadence', ['ending your account', 'Rotary', 'When exactly', 'Goodbye']);
    await act('talk', 'hotel_ballroom', 'pemberton', ['The toast was at 4:05']);
    await shot('13b_ballroom');
    await use('cufflink', 'hotel_suite', 'cadence');
    await use('ledger_page', 'hotel_suite', 'cadence');
    await act('talk', 'reverb_clinic', 'doc', ['budget', 'say on the air']);
    await act('talk', 'earl_shack', 'earl');
    await act('talk', 'earl_shack', 'earl');
    await use('tonic', 'earl_shack', 'earl');
    await use('shed_key', 'transmitter', 'shed_door');
    await use('mic', 'transmitter', 'rig');
    await shot('14_transmitter');
    await expect('ch3 before trap', { clues: ['c_ledger', 'c_checkbook', 'c_holdings', 'c_alibi', 'c_checks', 'c_cadence', 'c_velma', 'c_signin'], items: ['lure'], chapter: 3 });
    await use('lure', 'transmitter', 'rig');
    await expect('chapter 4 begins', { flags: { can_switch: true }, chapter: 4 });
    await shot('15_studio_night');

    /* ---------------- CHAPTER 4: THE MIDNIGHT BROADCAST ---------------- */
    await act('use', 'studio_night', 'console');           // Marlow refuses
    await sw('announcer'); await act('use', 'studio_night', 'console');
    await sw('roxie'); await use('disc', 'studio_night', 'turntable');
    await sw('marlow'); await use('coat_hanger', 'studio_night', 'on_air');
    await expect('trap staged', { flags: { board_live: true, disc_cued: true, sign_dark: true, eddie_arrived: true } });
    await shot('16_eddie_arrives');
    await act('talk', 'studio_night', 'eddie', ['Velma Vex']);
    await act('talk', 'studio_night', 'eddie', ['Milestone Eddie',
      "The coroner's real finding",
      'Bill was sick', 'Captain Zoom saw a man',
      'The 6 PM broadcast was a recording',
      "Bill's watch stopped at 3:42",
      'Eddie arrived at 3:58',
      "Gus's free lunch",
      'Cufflink under the stairs',
      'The four-minute investigation',
      'M.E. Holdings']);
    await expect('case closed', { flags: { game_over: true, ending: 'full', strikes: 1, wrong_accusations: 1 } });
    await shot('17_end');
    // the closing scene: Dobbs takes Eddie out, the ON AIR sign comes back, fade to the title
    let shotOnAir = false;
    for (let i = 0; i < 600; i++) {
      const st = await ev(() => ({ run: Script.running, dlg: Dlg.active, lit: !Game.flags.sign_dark }));
      if (!st.run && !st.dlg) break;
      if (st.lit && !shotOnAir && st.dlg) { shotOnAir = true; await shot('17b_back_on_air'); }
      if (st.dlg) await drain(); else await sleep(100);
    }
    const fin = await ev(() => ({ run: Script.running, title: !document.getElementById('title').classList.contains('hidden'), tag: document.querySelector('#title .tag').textContent }));
    if (fin.run || !fin.title) die('epilogue did not finish: ' + JSON.stringify(fin));
    console.log('OK  epilogue -> title: ' + fin.tag.slice(0, 60));
    await shot('18_title_after');
  } catch (e) {
    console.log('FAIL ' + e.message);
    errors.push(e.message);
    if (SHOTS) await page.screenshot({ path: SHOTS + '/zz_fail.png' });
  }
  const tx = transcript.join('\n');
  fs.writeFileSync((SHOTS || '/tmp') + '/transcript.txt', tx);
  console.log('lines of dialogue: ' + transcript.length + ', words: ' + tx.split(/\s+/).length);
  const words = tx.split(/\s+/).length, mins = words / 200 + (clicks * 4 + hops * 2) / 60;
  console.log('clicks: ' + clicks + ', scene changes: ' + hops + ', estimated time for a player who knows the solution: ' + mins.toFixed(1) + ' min (200 wpm reading, 4 s per click, 2 s per scene change)');
  console.log('fail-lines hit: ' + fails.length); fails.forEach(f => console.log('   ' + f));
  console.log('errors: ' + errors.length); errors.forEach(e => console.log('   ' + e));
  await browser.close();
  process.exit(errors.length ? 1 : 0);
})();
