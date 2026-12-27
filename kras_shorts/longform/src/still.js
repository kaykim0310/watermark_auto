// node still.js outdir t1 t2 ...  -> composited preview stills (base frame + overlay), also writes sfx.json
const open = require('./page'), { execFileSync } = require('child_process'), fs = require('fs'); const W = process.env.LF_WORK;
(async () => { const [dir, ...ts] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true }); const { b, p, cdp } = await open();
  fs.writeFileSync(__dirname + '/sfx.json', JSON.stringify(await p.evaluate(() => window.SFX)));
  for (const t of ts.map(Number)) { await p.evaluate(t => { window.seek(0); window.seek(t) }, t); const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' }); const o = `${dir}/ov.png`; fs.writeFileSync(o, Buffer.from(data, 'base64'));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(t), '-i', `${W}/base.mp4`, '-i', o, '-filter_complex', '[0][1]overlay', '-frames:v', '1', '-q:v', '3', `${dir}/${t.toFixed(2).padStart(6, '0')}.jpg`]) }
  await b.close() })();
