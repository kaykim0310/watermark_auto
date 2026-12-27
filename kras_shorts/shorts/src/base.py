"""Vertical picture track of one Short: base.py <n> [shot ...] -> $LF_WORK/v/<n>/base.mp4 (1080x1920, 30 fps, no sound).   still: base.py <n> still t1 t2 ... -> frames as png"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(HERE)); W = os.environ['LF_WORK']; N = sys.argv[1]; O = f'{W}/v/{N}'; os.makedirs(O, exist_ok=True)
FPS = 30; T = json.load(open(f'{HERE}/t{N}.json')); CW, CH = 1080, 1920
src = open(f'{K}/longform/src/base.py').read(); g = {}; exec(src[src.index('CROP = '):src.index('def path')], g); CROP, GRADE = g['CROP'], g['GRADE']     # same bars and light correction as the long-form cut
path = lambda n: f'{K}/ep01/clips/{n[4:]}.mp4' if n.startswith('ep1/') else f'{K}/longform/clips/{n}.mp4'


def mask(h, y):
    """white where the soft continuation shows, fading over the last rows of the real picture; and the shade that keeps title and captions readable"""
    f = f'{O}/m_{h}_{y}.png'; r = np.arange(CH, dtype=float); m = np.clip(np.maximum((y + 46 - r) / 46, (r - (y + h - 60)) / 60), 0, 1); m = m * m * (3 - 2 * m)
    Image.fromarray(np.repeat((m * 255).astype(np.uint8)[:, None], CW, 1)).save(f); return f


def shade():
    r = np.arange(CH, dtype=float); a = np.maximum(.62 * np.clip((300 - r) / 300, 0, 1) ** 1.3, .72 * np.clip((r - 1430) / 490, 0, 1) ** 1.1); im = np.zeros((CH, CW, 4), np.uint8); im[..., :3] = (9, 18, 40); im[..., 3] = (a * 255).astype(np.uint8)[:, None]
    Image.fromarray(im).save(f'{O}/shade.png')


def graph(k):
    f = []; w0, h0 = 1280, None
    if k['src'] in CROP: f.append('crop=%d:%d:%d:%d' % CROP[k['src']])
    if k.get('flip'): f.append('hflip')
    h, y = k['h'], k['y']; f.append(f"scale=-2:{h}:flags=lanczos,crop={CW}:{h}:'min(iw-{CW},iw*{k['x']})':0,setsar=1")
    if k['src'] in GRADE: f.append(GRADE[k['src']])
    f.append('unsharp=5:5:0.5:5:5:0'); a = ','.join(f); ss, sl = k['ss'], k.get('slow', 1)
    if k.get('pp'): t = f"[0:v]split[a][b];[a]trim=start={ss},setpts=PTS-STARTPTS[f];[b]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[r];[f][r]concat=n=2:v=1,setpts={sl}*PTS,fps={FPS}"
    else: t = f"[0:v]trim=start={ss},setpts={sl}*(PTS-STARTPTS),fps={FPS}"
    b = CH - y - h; t += f",{a},tpad=stop_mode=clone:stop_duration=3"
    if y <= 0 and b <= 0: return t + f",crop={CW}:{CH}:0:{-y}[s]"
    up = f"[p1]crop={CW}:16:0:0,scale={CW}:{y}:flags=bicubic[u];" if y > 0 else ''; t += f",split={2 + (y > 0) - (b <= 0)}{'[p1]' if y > 0 else ''}[p2]{'[p3]' if b > 0 else ''};{up}"
    if b > 0: q = int(min(b, h) / 2.4) // 2 * 2; t += f"[p3]crop={CW}:{q}:0:{h - q},vflip,scale={CW}:{b}:flags=bicubic[d];"
    return t + f"{'[u]' if y > 0 else ''}[p2]{'[d]' if b > 0 else ''}vstack={1 + (y > 0) + (b > 0)},split[c1][c2];[c2]scale=270:480,gblur=sigma=6:sigmaV=10,scale={CW}:{CH}:flags=bicubic[bl];[1:v]format=gray,format=yuv420p[mk];[c1]format=yuv420p[c3];[bl]format=yuv420p[b3];[c3][b3][mk]maskedmerge[s]"


def cmd(k, extra):
    c = ['ffmpeg', '-v', 'error', '-y', '-i', path(k['src']), '-loop', '1', '-i', mask(k['h'], k['y']), '-loop', '1', '-i', f'{O}/shade.png']; g = graph(k) + ';[s][2:v]overlay=shortest=0,format=yuv420p[z]'; m = '[z]'
    if 'pip' in k:      # SARA in a bubble: talking loop, circle mask, white ring (made by the long-form base.py)
        c += ['-ss', str(k['pip']), '-i', f'{W}/pip.mp4', '-loop', '1', '-i', f'{W}/pip_mask.png', '-loop', '1', '-i', f'{W}/pip_ring.png']; X, Y = 56, 1270
        g += f";[4:v]format=gray[pm];[3:v]setpts=N/{FPS}/TB[pt];[pt][pm]alphamerge[pp];[z][pp]overlay={X}:{Y}[pq];[pq][5:v]overlay={X - 20}:{Y - 20},format=yuv420p[pz]"; m = '[pz]'
    return c + ['-filter_complex', g + f';{m}setsar=1[out]', '-map', '[out]', '-an'] + extra      # square pixels: the scaling above leaves a wrong pixel shape in the file, and Windows then refuses to open it


def render(n):
    sh = T['shots'][n]; f = round(sh['t1'] * FPS) - round(sh['t0'] * FPS); out = f'{O}/s{n:02d}.mp4'
    r = subprocess.run(cmd(sh, ['-frames:v', str(f), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-r', str(FPS), '-threads', '2', out]), capture_output=True, text=True)
    got = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip(); return n, f, got, r.stderr[-400:]


shade()
if len(sys.argv) > 2 and sys.argv[2] == 'still':
    def still(t):
        k = next(s for s in T['shots'] if s['t1'] > t); r = subprocess.run(cmd(k, ['-ss', str(t - k['t0']), '-frames:v', '1', f'{O}/still_{t:05.2f}.png']), capture_output=True, text=True); r.stderr and print(t, r.stderr[-400:])
    with ThreadPoolExecutor(4) as ex: list(ex.map(still, map(float, sys.argv[3:])))
    sys.exit()
ids = [int(x) for x in sys.argv[2:]] or range(len(T['shots']))
with ThreadPoolExecutor(3) as ex:
    for n, want, got, err in ex.map(render, ids):
        if err or str(want) != got: print('PROBLEM', n, T['shots'][n], want, got, err)
open(f'{O}/list.txt', 'w').write(''.join(f"file 's{i:02d}.mp4'\n" for i in range(len(T['shots']))))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{O}/list.txt', '-c', 'copy', f'{O}/base.mp4'], check=True)
print('base', subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{O}/base.mp4'], text=True).strip(), 'want', T['total'])
