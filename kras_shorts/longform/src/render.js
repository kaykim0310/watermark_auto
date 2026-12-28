// node render.js startFrame endFrame out.mp4 [base.mp4 timing] : draws the overlay frame by frame and lays it on the same frames of base.mp4
const open = require('./page'), { spawn, execFileSync } = require('child_process'); const FPS = +process.env.FPS || 30, W = process.env.LF_WORK;
(async () => {
  const [a, b, out, base = `${W}/base.mp4`, tm] = process.argv.slice(2), s = +a, e = +b, { b: br, p, cdp } = await open(tm);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-ss', ((s - .4) / FPS > 0 ? (s - .4) / FPS : 0).toFixed(5), '-i', base, '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-filter_complex', `[0:v]setpts=N/${FPS}/TB${process.env.EXACT ? ',scale=in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=gbrp' : ''}[v];[1:v]setpts=N/${FPS}/TB[o];[v][o]overlay=eof_action=endall:format=auto,${process.env.EXACT ? 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,' : ''}format=yuv420p[x]`, '-map', '[x]', '-frames:v', String(e - s), '-r', String(FPS),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', process.env.CRF || '17', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '2', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now(); let buf = null, shots = 0; await p.evaluate(t => window.seek(t), s / FPS);
  for (let f = s; f < e; f++) {
    if (await p.evaluate(([a, b]) => { window.seek(b); return window.moved(a, b) }, [(f - 1) / FPS, f / FPS]) || !buf) {   // nothing moving: reuse the last picture
      buf = Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true })).data, 'base64'); shots++;
    }
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - s) % 600 === 599) console.log(`${s}: ${f - s + 1}/${e - s} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); const code = await new Promise(r => ff.on('close', r)); await br.close();
  const got = +execFileSync('ffprobe', ['-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out]).toString().trim().split(',')[0];
  if (got !== e - s) { console.log(`PROBLEM ${s}-${e}: ${got} frames instead of ${e - s}`); process.exit(1) }
  console.log(`[${s}-${e}] exit ${code}, ${shots} drawn, ${((Date.now() - t0) / 1000).toFixed(0)}s`); process.exit(code);
})();
