// node still.js n t1 t2 ... -> $LF_WORK/v/n/ov_<t>.jpg : overlay on the stills of "base.py n still ..."; also writes sfx<n>.json
const open = require('../../longform/src/page'), { execFileSync } = require('child_process'), fs = require('fs'), W = process.env.LF_WORK;
(async () => {
  const [n, ...ts] = process.argv.slice(2), O = `${W}/v/${n}`, { b, p, cdp } = await open(JSON.parse(fs.readFileSync(`${__dirname}/t${n}.json`)).skit ? `../../shorts/src/skit.html?t=t${n}.json` : `../../shorts/src/t${n}.json`);
  fs.writeFileSync(`${__dirname}/sfx${n}.json`, JSON.stringify(await p.evaluate(() => window.SFX.filter(s => s.t < window.TOTAL))));
  for (const t of ts.map(Number)) {
    await p.evaluate(t => { window.seek(0); window.seek(t) }, t);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' }), k = t.toFixed(2).padStart(5, '0'); fs.writeFileSync(`${O}/o.png`, Buffer.from(data, 'base64'));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${O}/still_${k}.png`, '-i', `${O}/o.png`, '-filter_complex', '[0][1]overlay=format=gbrp', '-q:v', '2', `${O}/ov_${k}.jpg`]);
  }
  await b.close();
})();
