// opens the overlay page (or another page that has READY, seek and moved) with a transparent background; returns {b, p, cdp}
const { chromium } = require('playwright');
module.exports = async t => {   // t: timing file of a vertical edit, relative to overlay.html
  const b = await chromium.launch(), p = await b.newPage({ viewport: t ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => console.log('LOG', m.text())); p.on('requestfailed', r => console.log('FAILED', r.url()));
  await p.goto('http://127.0.0.1:8766/longform/src/' + (t && t.includes('.html') ? t : 'overlay.html' + (t ? '?t=' + t : ''))); await p.evaluate(() => window.READY);
  const cdp = await p.context().newCDPSession(p); await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  return { b, p, cdp };
};
