/* Hotspot audit: overlaps (only between hotspots that can be visible together) + labeled renders. */
const puppeteer = require('puppeteer-core'); const fs = require('fs');
const OUT = process.argv[2];
// state to view each scene in (so NPCs and conditional hotspots show)
const STATE = {
  studio_a: { chapter: 1, char: 'marlow' }, eddie_office: { chapter: 2, char: 'announcer' },
  backstage: { chapter: 3, char: 'roxie' }, studio_b: { chapter: 2, char: 'announcer' },
  main_street: { chapter: 2, char: 'announcer' }, catwalk: { chapter: 2, char: 'announcer' },
  studio_night: { chapter: 4, char: 'marlow', flags: { eddie_arrived: true } },
};
(async () => {
  const b = await puppeteer.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox'] });
  const p = await b.newPage(); await p.setViewport({ width: 1000, height: 760 });
  await p.goto('' + (process.argv[3] || 'http://127.0.0.1:8386/') + '', { waitUntil: 'networkidle0' });
  await p.evaluate(() => localStorage.clear()); await p.click('#btn-new');
  await p.evaluate(() => { while (Dlg.active) { Dlg.typing = false; Dlg.click(); } });
  const ids = await p.evaluate(() => Object.keys(SCENES));
  const report = [];
  for (const id of ids) {
    const st = STATE[id] || { chapter: 3, char: 'roxie' };
    await p.evaluate(([id, st]) => {
      Game.flags = Object.assign({ chapter: st.chapter, intro_done: true }, st.flags || {}); Game.char = st.char;
      goToScene(id, { force: true }); while (Dlg.active) { Dlg.typing = false; Dlg.click(); }
      window._sweep = {};
      for (const a of Actors) {
        const xs = [a.x].concat((a.patrol || []).map(q => q[0])).concat(a.tx != null ? [a.tx] : []);
        window._sweep[a.id] = [Math.min(...xs), Math.max(...xs), a.y];
        a.patrol = null; a.tx = null;                                   // freeze NPCs at spawn for the picture
      }
    }, [id, st]);
    await new Promise(r => setTimeout(r, 250));
    const res = await p.evaluate((id) => {
      render(0.0001);
      const c = Game.ctx;
      syncActorHotspots();
      const hs = Game.hotspots.filter(h => !h.actor || h._present).map(h => {
        if (!h.actor) return h;
        const [x0, x1, y] = window._sweep[h.actor];
        return Object.assign({}, h, { x: x0 - 17, y: y - 92, w: x1 - x0 + 34, h: 92 });   // whole walk range
      });
      const exclusive = (a, b) => { const A = a.cond || {}, B = b.cond || {};
        if (a.unless === b.id || b.unless === a.id) return true;
        return (A.flag && A.flag === B.notFlag) || (A.notFlag && A.notFlag === B.flag); };
      const col = h => h.kind === 'goto' ? '#ffd24a' : h.cond ? '#ff4ad2' : '#4aff7a';
      for (const h of hs) {
        c.strokeStyle = col(h); c.lineWidth = 1; c.setLineDash(h.cond ? [3, 2] : []);
        c.strokeRect(h.x + .5, h.y + .5, h.w - 1, h.h - 1);
      }
      c.setLineDash([]); c.font = 'bold 9px monospace';
      for (const h of hs) { c.fillStyle = '#000'; c.fillText(h.id, h.x + 3, h.y + 10); c.fillStyle = col(h); c.fillText(h.id, h.x + 2, h.y + 9); }
      // NPC sprite boxes vs their hotspot
      const npcs = Actors.filter(a => a.id !== 'player').map(a => {
        const img = IMG[a.sprPrefix + '_walk_1']; const fw = img ? img.width / 4 : 48, fh = img ? img.height : 96;
        return { id: a.id, x: a.x - fw / 2, y: a.y - fh, w: fw, h: fh, patrolNote: '' };
      });
      // overlaps: two static hotspots overlap if rects intersect; cond-only pairs are flagged with their conds
      const ov = [];
      for (let i = 0; i < hs.length; i++) for (let j = i + 1; j < hs.length; j++) {
        const a = hs[i], b = hs[j];
        const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
        if (ix > 0 && iy > 0 && !exclusive(a, b)) ov.push(a.id + ' x ' + b.id + ' (' + ix + 'x' + iy + ')' + (a.cond || b.cond ? ' [cond: ' + JSON.stringify(a.cond || '') + ' / ' + JSON.stringify(b.cond || '') + ']' : ''));
      }
      return { png: Game.cv.toDataURL(), ov, npcs, hs: hs.map(h => [h.id, h.x, h.y, h.w, h.h]) };
    }, id);
    fs.writeFileSync(OUT + '/hs_' + id + '.png', Buffer.from(res.png.split(',')[1], 'base64'));
    report.push({ id, overlaps: res.ov, npcs: res.npcs.map(n => n.id + ' sprite ' + [n.x, n.y, n.w, n.h].map(Math.round).join(',')) });
  }
  fs.writeFileSync(OUT + '/hs_report.json', JSON.stringify(report, null, 1));
  for (const r of report) console.log(r.id.padEnd(15), r.overlaps.length ? '\n   ' + r.overlaps.join('\n   ') : 'no overlaps', r.npcs.length ? '\n   NPC ' + r.npcs.join('; ') : '');
  await b.close();
})();
