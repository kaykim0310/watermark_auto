// node render.js startFrame endFrame out.mp4 [fps]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
(async () => {
  const [s, e, out, fpsArg] = process.argv.slice(2); const fps = +(fpsArg || 30); const startF = +s, endF = +e;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(process.env.W || 1920), height: +(process.env.H || 1080) }, deviceScaleFactor: 1 });
  p.on('pageerror', er => console.log('PAGEERR', er.message));
  await p.goto('http://127.0.0.1:8765/' + (process.env.PAGE || 'index.html'));
  await p.evaluate(() => window.READY);
  const cdp = await p.context().newCDPSession(p);
  for (let t = 0; t < startF / fps; t += 0.5) await p.evaluate(x => window.seek(x), t);
  const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-g', String(fps * 2), '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = startF; f < endF; f++) {
    await p.evaluate(x => window.seek(x), f / fps);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
    const buf = Buffer.from(data, 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - startF) % 300 === 0) console.log(`[${startF}-${endF}] frame ${f} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  console.log(`[${startF}-${endF}] done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
})();
