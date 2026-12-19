/* DEAD AIR playthrough v4: follows actual scene graph and chapter gates */
const puppeteer = require('puppeteer-core');
const PORT = 8796;
const URL = `http://127.0.0.1:${PORT}/`;

(async () => {
  const browser = await puppeteer.launch({
    executablePath: '/usr/bin/chromium',
    args: ['--no-sandbox', '--disable-gpu', '--autoplay-policy=no-user-gesture-required'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 900, height: 700 });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(URL, { waitUntil: 'networkidle0' });

  const evalIn = (fn, arg) => page.evaluate(fn, arg);

  async function clickHotspot(hid) {
    return evalIn((hid) => {
      const h = Game.hotspots.find(h => h.id === hid);
      if (!h) return 'no-hotspot:' + hid;
      const r = Game.cv.getBoundingClientRect();
      const s = r.width / Game.W;
      onCanvasClick({ clientX: r.left + (h.x + h.w / 2) * s, clientY: r.top + (h.y + h.h / 2) * s });
      return 'clicked:' + hid;
    }, hid);
  }

  async function setVerb(v) { return evalIn((v) => { UI.setVerb(v); return 'verb:' + v; }, v); }

  async function advanceDlg() {
    for (let i = 0; i < 80; i++) {
      const active = await evalIn(() => !!(Game.dialogue && Game.dialogue.active));
      if (!active) return i;
      await evalIn(() => { if (Game.dialogue && Game.dialogue.active) Game.dialogue.click(); });
      await new Promise(r => setTimeout(r, 50));
    }
    return -1;
  }

  async function walkTree(maxSteps = 40, matchText = null) {
    for (let i = 0; i < maxSteps; i++) {
      const st = await evalIn(() => {
        if (!Dlg.active) return 'inactive';
        const chEl = document.getElementById('choices');
        const vis = chEl.style.display !== 'none' && chEl.children.length > 0;
        return vis ? 'choices' : 'line';
      });
      if (st === 'inactive') break;
      if (st === 'choices') {
        await evalIn((matchText) => {
          const btns = document.getElementById('choices').querySelectorAll('button');
          let btn = btns[0];
          if (matchText) for (const b of btns) if (b.textContent.includes(matchText)) { btn = b; break; }
          if (btn) btn.click();
        }, matchText);
      } else {
        await evalIn(() => { if (Dlg.active) Dlg.click(); });
      }
      await new Promise(r => setTimeout(r, 50));
    }
  }

  const results = {};
  const log = [];

  await evalIn(() => { UI.newGame(); });
  await advanceDlg();
  results.scene0 = await evalIn(() => Game.scene.id);
  log.push('start: ' + results.scene0);

  /* ---- CH1: Marlow in studio_a ---- */
  // look_body -> c_staged + cufflink_revealed
  await setVerb('look'); await clickHotspot('body'); await advanceDlg();
  // pick_script -> c_joke
  await setVerb('pick'); await clickHotspot('script'); await advanceDlg();
  // look_desk -> office_afterhours
  await setVerb('look'); await clickHotspot('desk'); await advanceDlg();
  // talk_eddie -> office_unlocked
  await setVerb('talk'); await clickHotspot('eddie'); await walkTree();
  results.ch1_studio = await evalIn(() => ({
    clues: Game.clues.slice(), office_unlocked: !!Game.flags.office_unlocked,
    afterhours: !!Game.flags.office_afterhours,
  }));
  log.push('ch1 studio_a: ' + JSON.stringify(results.ch1_studio));

  // go to backstage -> pick_cufflink
  await evalIn(() => { goToScene('backstage'); });
  await advanceDlg();
  await setVerb('pick'); await clickHotspot('cufflink'); await advanceDlg();
  results.ch1_backstage = await evalIn(() => ({
    clues: Game.clues.slice(), inv: Game.inv.slice(),
  }));
  log.push('ch1 backstage: ' + JSON.stringify(results.ch1_backstage));

  // ch2 should trigger now (c_cufflink + c_staged)
  await new Promise(r => setTimeout(r, 500));
  results.ch2_gate = await evalIn(() => ({
    char: Game.char, ch2: !!Game.flags.ch2_started, scene: Game.scene.id,
  }));
  log.push('ch2 gate: ' + JSON.stringify(results.ch2_gate));
  await advanceDlg(); // ch2 intro dialogue

  /* ---- CH2: Announcer in main_street ---- */
  // talk_sally -> c_phone
  await evalIn(() => { goToScene('switchboard'); });
  await advanceDlg();
  await setVerb('talk'); await clickHotspot('sally'); await walkTree();
  results.ch2_sally = await evalIn(() => ({ clues: Game.clues.slice() }));
  log.push('ch2 sally: ' + JSON.stringify(results.ch2_sally));

  // dial_earl, dial_sally, dial_doc, dial_zoom
  await evalIn(() => { goToScene('main_street'); });
  await advanceDlg();
  for (const d of ['earl', 'sally', 'doc', 'zoom']) {
    await setVerb('use'); await clickHotspot('dial_' + d); await walkTree();
    await advanceDlg();
  }
  results.ch2_dials = await evalIn(() => ({
    dial_done: Game.flags.dial_done, witness: Game.clues.includes('c_witness'),
    catwalk_unlocked: !!Game.flags.catwalk_unlocked,
  }));
  log.push('ch2 dials: ' + JSON.stringify(results.ch2_dials));

  // go to catwalk via backstage (look_upstairs requires catwalk_unlocked)
  await evalIn(() => { goToScene('backstage'); });
  await advanceDlg();
  await setVerb('look'); await clickHotspot('look_upstairs'); await advanceDlg();
  results.ch2_catwalk = await evalIn(() => ({
    scene: Game.scene.id, catwalk: Game.clues.includes('c_catwalk'),
  }));
  log.push('ch2 catwalk: ' + JSON.stringify(results.ch2_catwalk));
  
  // now in catwalk, click scuffs to get c_catwalk
  if (results.ch2_catwalk.scene === 'catwalk') {
    await setVerb('look'); await clickHotspot('scuffs'); await advanceDlg();
    results.ch2_catwalk2 = await evalIn(() => ({ catwalk: Game.clues.includes('c_catwalk') }));
    log.push('ch2 catwalk scuffs: ' + JSON.stringify(results.ch2_catwalk2));
  }

  // ch3 should trigger now (dial_done === 4)
  await new Promise(r => setTimeout(r, 500));
  results.ch3_gate = await evalIn(() => ({
    char: Game.char, ch3: !!Game.flags.ch3_started, scene: Game.scene.id,
  }));
  log.push('ch3 gate: ' + JSON.stringify(results.ch3_gate));
  await advanceDlg(); // ch3 intro

  /* ---- CH3: Roxie ---- */
  // eddie_office: look desk (sets office_afterhours), then re-enter to trigger adlib tree
  await evalIn(() => { goToScene('eddie_office'); });
  await advanceDlg();
  await setVerb('look'); await clickHotspot('desk'); await advanceDlg();
  // re-enter so enter_eddie_office sees afterhours && !done -> adlib_office
  await evalIn(() => { goToScene('backstage'); });
  await advanceDlg();
  await evalIn(() => { goToScene('eddie_office'); });
  await advanceDlg();
  await walkTree(40, 'wig'); // choice 2 = wig stylist -> office_afterhours + adlib_office_done
  results.ch3_adlib = await evalIn(() => ({
    afterhours: !!Game.flags.office_afterhours, done: !!Game.flags.adlib_office_done,
  }));
  log.push('ch3 adlib: ' + JSON.stringify(results.ch3_adlib));

  await setVerb('open'); await clickHotspot('vent'); await advanceDlg();
  results.ch3_ledger = await evalIn(() => ({ c_ledger: Game.clues.includes('c_ledger') }));
  log.push('ch3 ledger: ' + JSON.stringify(results.ch3_ledger));

  // go to transmitter -> open_shed -> trap_setup
  await evalIn(() => { goToScene('transmitter'); });
  await advanceDlg();
  await setVerb('open'); await clickHotspot('shed_door'); await walkTree();
  await advanceDlg();
  results.ch3_trap = await evalIn(() => ({ trap: !!Game.flags.trap_set }));
  log.push('ch3 trap: ' + JSON.stringify(results.ch3_trap));

  // ch4 should trigger now (trap_set)
  await new Promise(r => setTimeout(r, 500));
  results.ch4_gate = await evalIn(() => ({
    char: Game.char, ch4: !!Game.flags.ch4_started, scene: Game.scene.id,
  }));
  log.push('ch4 gate: ' + JSON.stringify(results.ch4_gate));
  await advanceDlg(); // ch4 intro

  /* ---- CH4: Accusation ---- */
  // talk_eddie_finale -> eddie_finale dialogue -> accuse Eddie
  await setVerb('talk'); await clickHotspot('eddie_finale'); await walkTree(30, 'Eddie');
  await advanceDlg();
  results.ending = await evalIn(() => Game.flags.ending || null);
  results.keyClues = await evalIn(() => ['c_catwalk','c_cufflink','c_ledger','c_joke','c_phone'].filter(c => Game.clues.includes(c)));
  log.push('ENDING: ' + results.ending + ' | keyClues: ' + results.keyClues.join(','));

  console.log('=== RESULTS ===');
  console.log(JSON.stringify(results, null, 2));
  console.log('=== LOG ===');
  log.forEach(l => console.log(l));
  console.log('=== PAGE ERRORS: ' + errors.length + ' ===');
  errors.slice(0, 10).forEach(e => console.log(e));

  await browser.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });