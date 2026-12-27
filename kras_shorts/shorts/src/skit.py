"""Vertical skit: skit.py <n> [plan | still t ...] -> t<n>.json, app<n>.json, voices in ../skit<n>/audio, picture track $LF_WORK/v/<n>/base.mp4
The clip of every shot is bent in time so that the mouth follows the recorded line; zooms and camera jumps come from skit<n>.py"""
import importlib, json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); N = sys.argv[1]; D = f'{HERE}/../skit{N}'; O = f"{os.environ['LF_WORK']}/v/{N}"; os.makedirs(O, exist_ok=True); sys.path.insert(0, HERE); P = importlib.import_module(f'skit{N}')
FPS, SR, CW, CH = 30, 48000, 1080, 1920


def voice(rec, pieces, gaps, tempo):
    """cut pauses out of a recording and speed it up a little -> audio/<rec>.mp3; returns second in the recording -> second in the new file, and its length"""
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{D}/voice/{rec}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32); out = []; at = []; t = 0
    for j, (a, b) in enumerate(pieces):
        s = x[int(a * SR):int(b * SR)].copy(); f = int(.006 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); at += [(a, t), (b, t + len(s) / SR)]; out.append(s); t += len(s) / SR
        if j < len(gaps): out.append(np.zeros(int(gaps[j] * SR), np.float32)); t += gaps[j]
    os.makedirs(f'{D}/audio', exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={tempo}', '-c:a', 'libmp3lame', '-b:a', '192k', f'{D}/audio/{rec}.mp3'], input=np.concatenate(out).tobytes(), check=True)
    X, Y = zip(*at); return (lambda s: float(np.interp(s, X, Y)) / tempo + min(0, s - X[0]) / tempo + max(0, s - X[-1]) / tempo), t / tempo


def plan():
    t = 0; T = dict(skit=1, title=P.TITLE, voice=[], shots=[], caps=[], mute=[], soft=[], cues=[], jumps=[]); R = lambda x: round(x, 3)
    for k in P.SHOTS:
        t0 = t
        if 'voice' in k:
            f, d = voice(*k['voice']); st = t0 + k['lead']; at = lambda s, f=f, st=st: st + f(s); t = round((st + d + k['hold']) * FPS) / FPS
            T['voice'].append(dict(id=k['voice'][0], file=f"../../shorts/skit{N}/audio/{k['voice'][0]}", ss=0, start=R(st), dur=R(d))); warp = [(at(a), b) for a, b in k['lips']]
        else: t = round((t0 + k['dur']) * FPS) / FPS; warp = [(t0, k['ss']), (t, k['ss'] + k['dur'])]; at = None
        W = lambda w, s: at(s) if w == 'v' else t0 + s if w == 's' else t - s
        z = [(R(W(q[0], q[1])), *q[2:5]) for q in k['zoom']]; T['jumps'] += [R(W(q[0], q[1])) for q in k['zoom'] if len(q) > 5]
        T['shots'].append(dict(t0=R(t0), t1=R(t), src=k['clip'], warp=[(R(a), b) for a, b in warp], zoom=z)); T['cues'] += [dict(t=R(W(a, s)), type=c, vol=v) for a, s, c, v in k.get('cues', [])]
        T['caps'] += [dict(t0=R(max(t0, at(a))), t1=R(min(t, at(b) + .1)), en=e) for a, b, e in k.get('caps', [])]
        if k.get('silence'): T['mute'].append([R(t0), R(t)])
        if 'soft' in k: T['soft'].append([R(t0), R(t), k['soft']])
        if 'papers' in k: T['papers'] = [R(at(k['papers'])), R(at(k['circle'])), R(t)]
        if 'dur' in k: T['dots'] = [R(t0), R(t)]
        if 'phone' in k: T['app'] = dict(on=R(t0 + k['phone'])); T['jumps'].append(R(t0 + k['phone'] + .07)); say = [(s, R(10 + at(a) - at(P.SAY[0][1])), R(10 + at(b) - at(P.SAY[0][1]))) for s, a, b in P.SAY]; v0 = at(P.SAY[0][1]); T['app']['warp'] = [(R(t0), R(10 + t0 - v0)), (R(t), R(10 + t - v0))]
        if 'app' in k: T['app']['warp'] += [(R(max(t0 + .001, at(a))), b) for a, b in P.FAST]; T['app']['off'] = R(t)
        if 'bye' in k: T['bye'] = R(at(k['voice'][1][-1][1]) + .42); T['titleOff'] = R(next(s['t0'] for s, q in zip(T['shots'], P.SHOTS) if 'dur' in q))
    T['total'] = R(t)
    for a, b in zip(T['caps'], T['caps'][1:]): a['t1'] = min(a['t1'], b['t0'])
    json.dump(T, open(f'{HERE}/t{N}.json', 'w'), ensure_ascii=False, indent=1); L = json.load(open(f'{HERE}/../../longform/src/timing.json'))
    json.dump(dict(total=40, lead=L['lead'], S={**{k: 9000 + v for k, v in L['S'].items()}, 'n24': 10, 'n25': 20}, voice=[], shots=[], caps=[], chapters=[], v=dict(only=1, say=[(s, R(a - 10), R(b - 10)) for s, a, b in say])), open(f'{HERE}/app{N}.json', 'w'), ensure_ascii=False, indent=1)
    return T


def shade():
    r = np.arange(CH, dtype=np.float32); return np.maximum(.50 * np.clip((330 - r) / 330, 0, 1) ** 1.2, .66 * np.clip((r - 1480) / 440, 0, 1) ** 1.1)[:, None, None]


def frame(F, k, t):
    """one output picture: the clip moment that belongs to t, cropped by the zoom"""
    n, h, w = len(F), F.shape[1], F.shape[2]; X, Y = zip(*k['warp']); s = np.interp(t, X, Y) + min(0, t - X[0]) + max(0, t - X[-1]); im = Image.fromarray(F[int(np.clip(s * 24 + .25, 0, n - 1))])
    q = k['zoom']; i = max([j for j in range(len(q)) if q[j][0] <= t + 1e-6] or [0]); a, b = q[i], q[min(i + 1, len(q) - 1)]; u = 0 if b[0] <= a[0] else min(1, (t - a[0]) / (b[0] - a[0])); u = u * u * (3 - 2 * u) if b[0] - a[0] < .8 else u; z, cx, cy = [a[j] + (b[j] - a[j]) * u for j in (1, 2, 3)]
    cw, ch = min(w, h * CW / CH) / z, min(h, w * CH / CW) / z; x, y = min(max(cx * w - cw / 2, 0), max(w - cw, 0)), min(max(cy * h - ch / 2, 0), max(h - ch, 0))
    return im.resize((CW, CH), Image.LANCZOS, box=(x, y, min(x + cw, w), min(y + ch, h))).filter(ImageFilter.UnsharpMask(2.2, 45, 2))


def clip(name):
    w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{D}/clips/{name}.mp4'], text=True).split('\n')[0].strip(',').split(','))
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{D}/clips/{name}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, h, w, 3)


SH = shade(); INK = np.array([9, 18, 40], np.float32)
dark = lambda im: (np.asarray(im, np.float32) * (1 - SH) + INK * SH + .5).astype(np.uint8)


def render(a):
    i, k = a; F = clip(k['src']); out = f'{O}/s{i:02d}.mp4'; f0, f1 = round(k['t0'] * FPS), round(k['t1'] * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setsar=1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '1', out], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(dark(frame(F, k, f / FPS)).tobytes())
    p.stdin.close(); return i, p.wait(), f1 - f0


if __name__ == '__main__':
    T = plan(); print(f"skit {N}: total {T['total']}s"); mode = sys.argv[2] if len(sys.argv) > 2 else ''
    if mode == 'plan':
        for s in T['shots']: print(f"  {s['t0']:6.2f} {s['t1']:6.2f} {s['src']}  {s['t1'] - s['t0']:.2f}s")
        for c in T['caps']: print(f"     {c['t0']:6.2f} {c['t1']:6.2f} {c['en']}")
    elif mode == 'still':
        for t in map(float, sys.argv[3:]): k = next(s for s in T['shots'] if s['t1'] > t); Image.fromarray(dark(frame(clip(k['src']), k, t))).save(f'{O}/still_{t:05.2f}.png')
    else:
        with Pool(4) as p: R = p.map(render, list(enumerate(T['shots'])), 1)
        bad = [r for r in R if r[1]]; assert not bad, bad
        open(f'{O}/list.txt', 'w').write(''.join(f"file 's{i:02d}.mp4'\n" for i in range(len(T['shots'])))); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{O}/list.txt', '-c', 'copy', f'{O}/base.mp4'], check=True); print('base', sum(r[2] for r in R), 'frames')
