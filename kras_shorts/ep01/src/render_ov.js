// node render_ov.js startFrame endFrame out.mov  -> RGBA PNG-in-MOV overlay segment (transparent background)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
(async () => {
  const [s, e, out] = process.argv.slice(2); const fps = 30, startF = +s, endF = +e;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', er => console.log('PAGEERR', er.message));
  await p.goto('http://127.0.0.1:8766/overlay.html');
  await p.evaluate(() => window.READY);
  const cdp = await p.context().newCDPSession(p);
  await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  for (let t = 0; t < startF / fps; t += 0.5) await p.evaluate(x => window.seek(x), t);
  const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
    '-c:v', 'png', '-pix_fmt', 'rgba', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = startF; f < endF; f++) {
    await p.evaluate(x => window.seek(x), f / fps);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
    const buf = Buffer.from(data, 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  console.log(`[${startF}-${endF}] done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
})();
