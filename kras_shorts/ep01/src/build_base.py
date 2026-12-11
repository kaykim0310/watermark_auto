"""Cut the AI-generated live-action clips to the narration timeline -> base.mp4 (1080x1920, 30fps, no audio)."""
import json, os, subprocess
FPS = 30
T = json.load(open('timing.json')); M = T['map']
st = lambda i: M[i]['start']; en = lambda i: M[i]['end']; sg = lambda i, k: M[i]['segs'][k][0]
C = lambda n: f'clips/v{n:02d}.mp4'
S = lambda n: f'clips/s{n:02d}.mp4'

# (t_end, kind, args) — each shot runs from the previous shot's end to t_end
SHOTS = [
    # A hook: pour -> spray
    (sg('a', 1) - .25, 'full', dict(src=C(1), ss=.3)),
    (en('a'), 'full', dict(src=C(2), ss=1.0)),
    # B KRAS method: office -> bottle -> split pour|spray
    (st('b') + 4.75, 'full', dict(src=C(3), ss=0)),
    (sg('b', 2) - .05, 'full', dict(src=C(4), ss=1.2)),
    (en('b'), 'split', dict(l=C(1), lss=0, lx=150, r=C(2), rss=.2, rx=250)),
    # C field: spray close-up -> mixing -> brushing
    (sg('c', 2) - .15, 'full', dict(src=C(5), ss=.3)),
    (sg('c', 3) - .15, 'full', dict(src=C(6), ss=1.5)),
    (en('c'), 'full', dict(src=C(7), ss=.8)),
    # D factors: clock -> distance -> LEV -> (checklist over slow-mo spray)
    (sg('d', 1) - .1, 'full', dict(src=C(8), ss=1.0)),
    (sg('d', 2) - .1, 'full', dict(src=C(9), ss=1.5)),
    (sg('d', 3) - .2, 'full', dict(src=C(14), ss=.5)),
    (en('d'), 'full', dict(src=C(2), ss=0, slow=1.45)),
    # E TRA/ART: hygienist -> PROC montage -> ART
    (sg('e', 1) - .1, 'full', dict(src=C(11), ss=.5)),
    (sg('e', 1) + .45, 'full', dict(src=C(5), ss=2.0)),
    (sg('e', 2) - .05, 'full', dict(src=C(6), ss=2.5)),
    (sg('e', 3) - .1, 'full', dict(src=C(1), ss=1.0)),
    (sg('e', 3) + 1.9, 'full', dict(src=C(2), ss=1.5)),
    (en('e'), 'full', dict(src=C(9), ss=.3)),
    # F SARA character: TBM listening -> recording waveform -> presenting hazards
    (st('f') + 2.75, 'full', dict(src=S(21), ss=.2)),
    (sg('f', 1) - .1, 'full', dict(src=S(22), ss=.3)),
    (en('f'), 'full', dict(src=S(23), ss=.2)),
    # G/H SARA waving (tagline) -> end card over the same shot
    (T['total'], 'full', dict(src=S(24), ss=0, slow=1.12)),
]
os.makedirs('seg_base', exist_ok=True)
SCALE = 'scale=1080:1920:flags=lanczos,setsar=1'
prev = 0; files = []
for k, (t1, kind, a) in enumerate(SHOTS):
    f0, f1 = round(prev * FPS), round(t1 * FPS); n = f1 - f0; prev = t1
    out = f'seg_base/{k:02d}.mp4'; files.append(out)
    if kind == 'full':
        pts = f"setpts={a['slow']}*PTS," if a.get('slow') else ''
        vf = f"{pts}fps={FPS},{SCALE},tpad=stop_mode=clone:stop_duration=4"
        cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(a['ss']), '-i', a['src'], '-an', '-vf', vf]
    else:
        half = lambda x: f"fps={FPS},crop=360:1280:{x}:0,scale=540:1920:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=4"
        fc = f"[0:v]{half(a['lx'])}[l];[1:v]{half(a['rx'])}[r];[l][r]hstack=inputs=2[v]"
        cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(a['lss']), '-i', a['l'], '-ss', str(a['rss']), '-i', a['r'],
               '-filter_complex', fc, '-map', '[v]', '-an']
    cmd += ['-frames:v', str(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS), out]
    subprocess.run(cmd, check=True)
    print(k, kind, f0, f1, n)
open('seg_base/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in files))
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'seg_base/list.txt', '-c', 'copy', 'base.mp4'], check=True)
print('frames total', round(T['total'] * FPS))
