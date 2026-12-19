const puppeteer = require('puppeteer-core');
const OUT = process.argv[2];
(async () => {
  const browser = await puppeteer.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--disable-gpu'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1300, height: 900 });
  const errors = [], failed = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('requestfailed', r => failed.push(r.url()));
  page.on('response', r => { if (r.status() >= 400) failed.push(r.status() + ' ' + r.url()); });
  await page.goto('http://127.0.0.1:8797/', { waitUntil: 'networkidle0' });
  await page.click('#btn-new');
  await new Promise(r => setTimeout(r, 500));
  const imgs = await page.evaluate(() => Object.keys(IMG).length + '/' + Object.keys(ASSET_MANIFEST).length);
  const plan = [['studio_a', 'marlow', 380], ['backstage', 'marlow', 300], ['main_street', 'announcer', 300], ['velma_dressing', 'roxie', 200],
                ['eddie_office', 'roxie', 300], ['studio_night', 'marlow', 330]];
  for (const [sc, ch, wx] of plan) {
    await page.evaluate((sc, ch, wx) => {
      if (Dlg.active) Dlg.end();
      Game.char = ch; if (sc === 'studio_night') Game.flags.eddie_arrived = true;
      goToScene(sc, { force: true }); if (Dlg.active) Dlg.end();
      playerWalkTo(wx);
    }, sc, ch, wx);
    await new Promise(r => setTimeout(r, 1400));
    await page.evaluate(() => { if (Dlg.active) Dlg.end(); });
    const el = await page.$('#game');
    await el.screenshot({ path: `${OUT}/${sc}.png` });
  }
  console.log('images loaded', imgs, 'errors', JSON.stringify(errors), 'failed', JSON.stringify(failed));
  await browser.close();
})();
