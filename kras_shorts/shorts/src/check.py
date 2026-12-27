"""check.py n ... : finished Shorts: frame count, sound level, frozen or black pictures, SARA's lines at the planned times, contact sheet of every second -> $LF_WORK/v/check<n>_<k>.jpg"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.environ['LF_WORK'] + '/v'
run = lambda *c: subprocess.run(c, capture_output=True)


def check(n):
    T = json.load(open(f'{HERE}/t{n}.json')); F = f'{V}/{n}/final.mp4'; msg = []; w, h = 270, 480
    raw = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', F, '-vf', f'scale={w}:{h}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-').stdout, np.uint8).reshape(-1, h, w, 3); want = round(T['total'] * 30)
    sar = run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,sample_aspect_ratio,pix_fmt', '-of', 'csv=p=0', F).stdout.decode().strip()
    if sar != '1080,1920,1:1,yuv420p': msg.append('wrong picture format ' + sar)
    if len(raw) != want: msg.append(f'{len(raw)} frames, planned {want}')
    d = np.array([np.abs(raw[i + 1, ::3, ::3].astype(int) - raw[i, ::3, ::3]).mean() for i in range(len(raw) - 1)]); still = 0
    for i, x in enumerate(d):
        still = still + 1 if x < .05 else 0
        if still == 20: msg.append(f'picture stands still at {i / 30:.1f}s')
    if raw.mean((1, 2, 3)).min() < 25: msg.append(f'black picture at {raw.mean((1, 2, 3)).argmin() / 30:.1f}s')
    cuts = [round(t * 30) for t in [s['t0'] for s in T['shots'][1:]] + T.get('jumps', [])]; jumps = [i + 1 for i in np.where(d > 18)[0] if min(abs(i + 1 - c) for c in cuts) > 1]
    if jumps: msg.append('unplanned jump at ' + ', '.join(f'{j / 30:.2f}s' for j in jumps))
    e = run('ffmpeg', '-hide_banner', '-nostats', '-i', F, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode()[-900:]; lufs, peak = re.search(r'I:\s+(-[\d.]+)', e)[1], re.search(r'Peak:\s+(-?[\d.]+)', e)[1]
    a = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', F, '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, np.float32)
    for v in T['voice']:      # each recording must sit where the plan says (correlation with the finished sound)
        x = np.frombuffer(run('ffmpeg', '-v', 'error', '-ss', str(v['ss']), '-t', str(min(v['dur'], 4)), '-i', f"{HERE}/../../longform/audio/{v['file']}.mp3", '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, np.float32); o = max(0, int((v['start'] - .25) * 8000))
        lag = (np.correlate(a[o:o + len(x) + 4000], x, 'valid').argmax() + o) / 8000 - v['start']
        if abs(lag) > .03: msg.append(f"line {v['id']} is off by {lag:.2f}s")
    I = [Image.fromarray(raw[min(i, len(raw) - 1)]) for i in range(8, len(raw), 20)]; c = 12
    for k in range(0, len(I), 36):
        S = Image.new('RGB', (c * 274, 3 * 484), 'white')
        for j, im in enumerate(I[k:k + 36]): ImageDraw.Draw(im).text((6, 4), f'{(8 + 20 * (k + j)) / 30:.1f}', fill='yellow'); S.paste(im, (j % c * 274, j // c * 484))
        S.save(f'{V}/check{n}_{k // 36}.jpg', quality=90)
    return f"Short {n}: {len(raw)} frames, {lufs} LUFS, peak {peak} dBFS, {os.path.getsize(F) / 1e6:.0f} MB | " + ('PROBLEM ' + '; '.join(msg) if msg else 'all fine')


with ThreadPoolExecutor(3) as ex: print('\n'.join(ex.map(check, sys.argv[1:] or ['1', '2', '3'])))
