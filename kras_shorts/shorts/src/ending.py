"""New closing scenes for a finished Short that stops without an answer.
ending.py plan | still t ... | base | sound | join     (needs $LF_WORK with the long form's pip files; the finished Short is given in $SHORT)
plan -> ending1.json (read by ending.html)   base -> pictures on the Short's own background   sound -> its music and level carried on   join -> old part + new part in one file"""
import json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(HERE)); L = f'{K}/longform'; W = os.environ['LF_WORK']; O = f'{W}/v/end1'; os.makedirs(O, exist_ok=True); SRC = os.environ.get('SHORT', '')
FPS, CUT, SR = 24, 990 / 24, 48000            # the old part ends just before the next chapter's green slide
MUSIC = 23.0                                  # the Short's second 0 is second 23 of the long form's music
X0, Y0, CW, CH = 20, 604, 1040, 534           # the picture card inside the 1080x1920 frame

# voice: file, from, to, speed, start
VOICE = [('k31', .03, 1.48, 1.05, 41.51), ('k31', 1.72, 2.72, 1.05, 43.32), ('k31', 3.00, 7.62, 1.05, 44.46), ('k32', .03, 5.06, 1.0, 49.07), ('k33', .03, 4.59, 1.04, 54.38)]
TOTAL = 1435 / 24
say = lambda i, x: VOICE[i][4] + (x - VOICE[i][1]) / VOICE[i][3]          # moment of a recording on the timeline
B, C1, C2, D = say(0, 1.4) + .05, say(2, 7.62) + .06, say(3, 2.80), 54.18
f24 = lambda t: round(t * FPS) / FPS
B, C1, C2, D = map(f24, (B, C1, C2, D))
E = dict(cut=CUT, total=TOTAL, B=B, C1=C1, C2=C2, D=D, stamp=say(1, 1.74), move=say(2, 4.60), much=say(3, .60), how=say(3, 2.93), next=say(4, .05),
         caps=[[CUT + .2, B, '그래서 정답은,'], [say(1, 1.72), say(2, 3.0), '다릅니다!'], [say(2, 3.0), C1, '같은 1리터라도, 뿌리면<br>공기 중으로 훨씬 많이 퍼져요.'], [C1 + .04, C2, '그러니 얼마나 쓰는지만<br>보지 말고,'],
               [C2, D, '어떻게 쓰는지도<br>함께 보세요.'], [D + .1, TOTAL, '다음 편! 발암물질이면,<br>무조건 최고 위험일까요?']])
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, u)))
split = lambda t: .5 - .2 * ease((t - E['move']) / 1.1)                    # the spraying side takes over the picture

g = {}; s = open(f'{L}/src/base.py').read(); exec(s[s.index('CROP = '):s.index('def path')], g)
CL = {}


def clip(n):
    if n not in CL:
        w, h = 1280, 704 if n[0] in 'qs' else 720; vf = []
        if n in g['CROP']: w, h = g['CROP'][n][:2]; vf.append('crop=%d:%d:%d:%d' % g['CROP'][n])
        if n in g['GRADE']: vf.append(g['GRADE'][n])
        CL[n] = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{L}/clips/{n}.mp4', '-vf', ','.join(vf + ['scale=in_color_matrix=bt709:out_color_matrix=bt709']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, h, w, 3)
    return CL[n]


def view(n, s, w, h, zoom, x, y):
    """second s of clip n, filling w x h; zoom 1 = as large as fits, x y = where the middle of the view lies in the clip (0..1)"""
    F = clip(n); f = Image.fromarray(F[int(np.clip(round(s * 24), 0, len(F) - 1))]); a = min(f.width / w, f.height / h) / zoom; bw, bh = a * w, a * h
    l = np.clip(x * f.width - bw / 2, 0, f.width - bw); t = np.clip(y * f.height - bh / 2, 0, f.height - bh); return f.resize((w, h), Image.LANCZOS, box=(l, t, l + bw, t + bh)).filter(ImageFilter.UnsharpMask(1.2, 45, 0))


def bend(t, pts): X, Y = zip(*pts); return float(np.interp(t, X, Y)) + min(0, t - X[0]) + max(0, t - X[-1])      # clip time that makes the mouth follow the voice


def picture(t):
    if t < B: return view('q1', bend(t, [(CUT, 1.55), (say(0, .1), 1.72), (say(0, 1.4), 2.46), (B, 2.56)]), CW, CH, 1.30 + .05 * (t - CUT), .36, .36)
    if t < C1:
        im = Image.new('RGB', (CW, CH), 'white'); d = round(CW * split(t)); u = t - B; q = ease((t - E['move']) / 1.1)
        im.paste(view('b05', .4 + u * .8, max(2, d - 3), CH, 1.0, .475, .5), (0, 0)); im.paste(view('b01', 1.6 + u * .74, CW - d - 2, CH, 1.12 - .1 * q, .56 - .03 * q, .5), (d + 2, 0)); return bubble(im, t - B)
    if t < C2: return bubble(view('b03', 2.6 + (t - C1), CW, CH, 1.12 + .03 * (t - C1), .40, .5), t - B)
    if t < D: return view('s4', bend(t, [(say(3, 2.96), 1.72), (say(3, 4.94), 3.70)]), CW, CH, 1.16, .50, .42)
    return view('q2', bend(t, [(D, .55), (say(4, .1), .83), (say(4, .72), 1.46), (say(4, 1.2), 2.42), (say(4, 2.41), 3.05), (say(4, 2.61), 3.12), (say(4, 4.39), 4.05), (TOTAL, 5.0)]), CW, CH, 1.16, .30, .36)


pip = None
def bubble(im, u):
    global pip
    if pip is None:
        r = CW / 1920; d = round(232 * r); m = Image.open(f'{W}/pip_mask.png').resize((d, d), Image.LANCZOS); ring = Image.open(f'{W}/pip_ring.png'); ring = ring.resize((round(ring.width * r),) * 2, Image.LANCZOS)
        P = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-t', '12', '-i', f'{W}/pip.mp4', '-vf', f'fps=24,scale={d}:{d}:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, d, d, 3); pip = (P, m, ring, r)
    P, m, ring, r = pip; im.paste(Image.fromarray(P[int(u * 24 + .5) % len(P)]), (round(44 * r), round(746 * r)), m); im.paste(ring, (round(24 * r), round(726 * r)), ring); return im


def plate():
    """the Short's own background, title and buttons, taken from its last calm frames; the card gets a clean mask, the same blue line and the same fine inner line"""
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', '41.19', '-i', SRC, '-frames:v', '4', '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, 1920, 1080, 3)
    q = 4; m = Image.new('L', (CW * q, CH * q)); ImageDraw.Draw(m).rounded_rectangle((3 * q, 3 * q, (CW - 3) * q - 1, (CH - 3) * q - 1), 25 * q, fill=255)
    n = Image.new('L', m.size); ImageDraw.Draw(n).rounded_rectangle((5 * q, 5 * q, (CW - 5) * q - 1, (CH - 5) * q - 1), 23 * q, outline=46, width=q); down = lambda i: i.resize((CW, CH), Image.LANCZOS)
    return Image.fromarray(np.median(x, 0).astype(np.uint8)), down(m), down(n)


def frame(t, P=[]):
    if not P: P += plate()
    bg, m, n = P; im = bg.copy(); im.paste(picture(t), (X0, Y0), m); im.paste(Image.new('RGB', (CW, CH), 'white'), (X0, Y0), n); return im


def base():
    N0, N = round(CUT * FPS), round(TOTAL * FPS); ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,setsar=1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{O}/base.mp4'], stdin=subprocess.PIPE)
    for i in range(N0, N): ff.stdin.write(np.asarray(frame(i / FPS + .001)).tobytes())
    ff.stdin.close(); ff.wait(); print('base', N - N0, 'frames')


def sound():
    import pyloudnorm as pyln
    load = lambda f, ch, *a: np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, *a, '-ar', str(SR), '-ac', str(ch), '-f', 'f32le', '-']), np.float32).astype(float).reshape(-1, ch)
    M = pyln.Meter(SR); N = round(TOTAL * SR); old = load(SRC, 2); voice = np.zeros(N)
    for f, a, b, sp, st in VOICE:
        x = load(f'{K}/shorts/ending1/voice/{f}.mp3', 1, '-af', f'atrim={a}:{b},asetpts=PTS-STARTPTS' + (f',atempo={sp}' if sp != 1 else ''))[:, 0]; full = load(f'{K}/shorts/ending1/voice/{f}.mp3', 1)[:, 0]
        x *= 10 ** ((-17.15 - M.integrated_loudness(full)) / 20); k = int(.006 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); i = round(st * SR); voice[i:i + len(x)] += x[:N - i]
    # music: same recording, same place, same level as in the old part (.1085 under the voice, 9 dB more when nobody speaks)
    m = load(f'{L}/audio/bgm.mp3', 2, '-t', '100')[round(MUSIC * SR):][:N].copy(); w = SR // 50; act = np.zeros(N // w + 1); last = VOICE[-1]; act[:round((last[4] + (last[2] - last[1]) / last[3] + .25) * 50)] = 1; cur = 1; gain = []
    for a in act: cur += ((1 if a else 2.82) - cur) * (1 - np.exp(-.02 / (.12 if a else .5))); gain.append(cur)
    t = np.arange(N) / SR; m *= (.1085 * np.interp(t, np.arange(len(gain)) * .02, gain) * np.clip((TOTAL - .04 - t) / 1.0, 0, 1) ** 1.3)[:, None]
    s = open(f'{L}/src/mix.py').read(); h = dict(np=np, SR=SR, rng=np.random.default_rng(7)); exec(s[s.index('def t_(d)'):s.index('sfx = np.zeros(N)')], h); fx = np.zeros(N)
    for x, kind, vol in [(CUT - .03, 'swoosh', 1), (E['stamp'] - .02, 'stamp', 1.1), (E['stamp'] + .05, 'ding', .7), (E['move'], 'hiss', 1.4), (E['much'], 'pop', 1), (C2 - .05, 'swish', 1), (E['how'], 'pop', 1.2), (D - .1, 'whoosh', .8), (say(4, 4.39) + .1, 'chime', .8)]:
        fn, db = h['SYN'][kind]; y = fn(); y = y / np.abs(y).max() * 10 ** ((db - 1.2) / 20) * vol; i = round(x * SR); fx[i:i + len(y)] += y[:N - i]
    new = m + (voice + fx)[:, None]; c, k = round(41.13 * SR), round(.05 * SR); u = np.zeros(N); u[:c] = 1; u[c:c + k] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2      # the old sound up to just before the slide's whoosh
    mix = new * (1 - u)[:, None]; n = min(len(old), N); mix[:n] += old[:n] * u[:n, None]; ce = 10 ** (-1 / 20); mix = np.where(np.abs(mix) > ce * .8, np.sign(mix) * (ce * .8 + ce * .2 * np.tanh((np.abs(mix) - ce * .8) / (ce * .2))), mix); q = round(CUT * SR)
    print('old part %.2f, new part %.2f, all %.2f LUFS, peak %.2f' % (M.integrated_loudness(mix[:q]), M.integrated_loudness(mix[q:]), M.integrated_loudness(mix), 20 * np.log10(np.abs(mix).max())))
    with wave.open(f'{O}/mix.wav', 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())


def join(out):
    n = round(CUT * FPS); c = 'scale=in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p,setsar=1'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-i', f'{O}/new.mp4', '-i', f'{O}/mix.wav', '-filter_complex', f'[0:v]trim=end_frame={n},setpts=N/24/TB,{c}[a];[1:v]setpts=N/24/TB,{c}[b];[a][b]concat=n=2:v=1[v]', '-map', '[v]', '-map', '2:a', '-r', '24', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-g', '48',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-aspect', '9:16', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_type,width,height,sample_aspect_ratio,pix_fmt,nb_read_packets,duration:format=size', '-of', 'csv=p=0', out], text=True))


if __name__ == '__main__':
    do = sys.argv[1]
    if do == 'plan': json.dump(E, open(f'{HERE}/ending1.json', 'w'), ensure_ascii=False, indent=0); print({k: round(v, 2) for k, v in E.items() if k != 'caps'})
    if do == 'still': [frame(float(t)).save(f'{O}/st_{float(t):05.2f}.png') for t in sys.argv[2:]]
    if do == 'base': base()
    if do == 'sound': sound()
    if do == 'join': join(sys.argv[2])
