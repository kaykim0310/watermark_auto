"""Cut every shot of timing.json to a clean 1920x1080 30fps segment and join them -> $LF_WORK/base.mp4 (no audio).
Usage: base.py [shot numbers...]   (no numbers = all). Shots are rendered 4 at a time."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = os.environ['LF_WORK']
FPS = 30; T = json.load(open(f'{HERE}/timing.json')); os.makedirs(f'{W}/seg', exist_ok=True)
# letterbox bars baked into some generated clips (ffmpeg cropdetect, rounded inwards)
CROP = {'b01': (1280, 632, 0, 44), 'b05': (1264, 692, 8, 14), 'b06': (1280, 692, 0, 14), 'b11': (1280, 612, 0, 80), 'b12': (1280, 684, 0, 18), 'b13': (1280, 684, 0, 18),
        'b14': (1280, 708, 0, 8), 'b16': (1256, 672, 12, 30), 'b28': (1280, 712, 0, 6), 'b32': (1280, 704, 0, 12), 'b41': (1244, 668, 18, 26), 'b42': (1280, 540, 0, 90), 'b45': (1280, 704, 0, 14)}
GRADE = {k: 'eq=gamma=1.18:saturation=1.06' for k in ('b01', 'b02', 'b04', 'b13', 'b16', 'b28', 'b12')}


def path(n): return f'{ROOT}/../ep01/clips/{n[4:]}.mp4' if n.startswith('ep1/') else f'{ROOT}/clips/{n}.mp4'


def chain(k, w, h, i):
    """filter chain for one source -> w x h, constant 30 fps, held on its last frame if it runs out"""
    f = []
    if k['src'] in CROP: f.append('crop=%d:%d:%d:%d' % CROP[k['src']])
    if k.get('zoom'): z, zx, zy = k['zoom']; f.append(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{zx}:(ih-ih/{z})*{zy}")
    pan = k.get('pan', .5)
    if k.get('flip'): f.append('hflip')
    f.append(f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-{w})*{pan}:(ih-{h})/2,setsar=1")
    if k['src'] in GRADE: f.append(GRADE[k['src']])
    f.append('unsharp=5:5:0.45:5:5:0')
    a = ','.join(f); sl = k.get('slow', 1); ss = k['ss']
    if k.get('loop'):   # short ping-pong loop
        n = int(k['loop'] * 24)
        return (f"[{i}:v]trim=start={ss}:duration={k['loop']},setpts=PTS-STARTPTS,split[a{i}][b{i}];[b{i}]reverse,trim=start_frame=1:end_frame={n - 1},setpts=PTS-STARTPTS[r{i}];"
                f"[a{i}][r{i}]concat=n=2:v=1,loop=loop=20:size={2 * n - 2},setpts=N/24*{sl}/TB,fps={FPS},{a}[v{i}]")
    if k.get('pp'):     # forward, then backwards
        return (f"[{i}:v]split[a{i}][b{i}];[a{i}]trim=start={ss},setpts=PTS-STARTPTS[f{i}];[b{i}]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[r{i}];"
                f"[f{i}][r{i}]concat=n=2:v=1,setpts={sl}*PTS,fps={FPS},{a},tpad=stop_mode=clone:stop_duration=3[v{i}]")
    return f"[{i}:v]trim=start={ss},setpts={sl}*(PTS-STARTPTS),fps={FPS},{a},tpad=stop_mode=clone:stop_duration=3[v{i}]"


def render(n):
    sh = T['shots'][n]; f0, f1 = round(sh['t0'] * FPS), round(sh['t1'] * FPS); out = f'{W}/seg/{n:03d}.mp4'
    src = sh.get('panels') or [sh]; cmd = ['ffmpeg', '-v', 'error', '-y']
    for k in src: cmd += ['-i', path(k['src'])]
    if len(src) == 1: fc = chain(src[0], 1920, 1080, 0); fin = '[v0]'
    else:
        g = 10; w = (1920 - g * (len(src) - 1)) // len(src); w -= w % 2
        fc = ';'.join(chain(k, w, 1080, i) for i, k in enumerate(src))
        fc += f";color=white:s=1920x1080:r={FPS}[bg]"; last = 'bg'
        for i in range(len(src)): fc += f";[{last}][v{i}]overlay={i * (w + g)}:0[o{i}]"; last = f'o{i}'
        fin = f'[{last}]'
    if 'pip' in sh:     # SARA bubble: talking loop, circle mask, white ring
        i = len(src); cmd += ['-ss', str(sh['pip'] % 22), '-i', f'{W}/pip.mp4', '-i', f'{W}/pip_mask.png', '-i', f'{W}/pip_ring.png']
        fc += f";[{i + 1}:v]format=gray[pm];[{i}:v]setpts=N/{FPS}/TB[pt];[pt][pm]alphamerge[pp];{fin}[pp]overlay=44:746[pq];[pq][{i + 2}:v]overlay=24:726[pz]"; fin = '[pz]'
    cmd += ['-filter_complex', fc, '-map', fin, '-an', '-frames:v', str(f1 - f0), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-threads', '2', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    got = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
    return n, f1 - f0, got, r.stderr[-300:]


from PIL import Image, ImageDraw, ImageFilter
D = 232; q = 4      # bubble diameter, supersampling
m = Image.new('L', (D * q, D * q)); ImageDraw.Draw(m).ellipse((0, 0, D * q - 1, D * q - 1), fill=255); m.resize((D, D), Image.LANCZOS).save(f'{W}/pip_mask.png')
r = Image.new('RGBA', ((D + 40) * q,) * 2); a = Image.new('L', r.size); ImageDraw.Draw(a).ellipse((14 * q, 14 * q, (D + 26) * q, (D + 26) * q), outline=255, width=9 * q)
r.paste((255, 255, 255, 255), mask=a); r.resize((D + 40, D + 40), Image.LANCZOS).save(f'{W}/pip_ring.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path('q6x'), '-filter_complex', f'[0:v]crop=336:336:96:6,scale={D}:{D}:flags=lanczos,unsharp=5:5:0.4,split[a][b];[b]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[r];'
                '[a][r]concat=n=2:v=1,split=3[x][y][z];[x][y][z]concat=n=3:v=1,setpts=N/24/TB,fps=30[v]', '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', f'{W}/pip.mp4'], check=True)
ids = [int(x) for x in sys.argv[1:]] or range(len(T['shots']))
with ThreadPoolExecutor(4) as ex:
    for n, want, got, err in ex.map(render, ids):
        if err or str(want) != got: print('PROBLEM', n, T['shots'][n], want, got, err)
open(f'{W}/seg/list.txt', 'w').write(''.join(f"file '{i:03d}.mp4'\n" for i in range(len(T['shots']))))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/seg/list.txt', '-c', 'copy', f'{W}/base.mp4'], check=True)
print('base', subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{W}/base.mp4'], text=True).strip(), 'want', T['total'])
