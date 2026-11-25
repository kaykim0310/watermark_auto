// Usage: node preview.js outdir t1 t2 ...   -> JPEG stills at given times (seconds)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(process.env.W || 1920), height: +(process.env.H || 1080) }, deviceScaleFactor: 1 });
  p.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log('CONSOLE', m.type(), m.text()); });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('http://127.0.0.1:8765/' + (process.env.PAGE || 'index.html'));
  await p.evaluate(() => window.READY);
  const times = ts.map(Number).sort((a, b) => a - b);
  let cur = 0;
  for (const t of times) {
    while (cur + 0.5 < t) { cur += 0.5; await p.evaluate(x => window.seek(x), cur); }
    cur = t; await p.evaluate(x => window.seek(x), t);
    await p.screenshot({ path: `${out}/t_${t.toFixed(2).padStart(7, '0')}.jpg`, type: 'jpeg', quality: 85 });
  }
  if (process.env.DUMP_SFX) fs.writeFileSync(process.env.DUMP_SFX, JSON.stringify(await p.evaluate(() => window.SFX)));
  await b.close();
})();
