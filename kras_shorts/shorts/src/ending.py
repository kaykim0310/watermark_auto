"""New closing scenes for a finished Short that stops without an answer.
EP=1|2 ending.py plan | still t ... | old | base | sound | join     (needs $LF_WORK with the long form's pip files; the finished Short is given in $SHORT; the scenes are in ep1.py, ep2.py)
plan -> ending<EP>.json (read by ending.html)   base -> pictures on the Short's own background   sound -> its music and level carried on   old -> the old part with a new title and first caption (only if the episode has TITLE)   join -> old part + new part in one file"""
import importlib, json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
from endkit import HERE, K, L, W, CW, CH
EP = os.environ.get('EP', '1'); ep = importlib.import_module('ep' + EP); FPS, CUT, TOTAL, VOICE, E, picture = ep.FPS, ep.CUT, ep.TOTAL, ep.VOICE, ep.E, ep.picture; SR = 48000
O = f'{W}/v/end{EP}'; os.makedirs(O, exist_ok=True); SRC = os.environ.get('SHORT', '')
X0, Y0 = 20, 604                              # place of the picture card inside the 1080x1920 frame


def grab(sec, n=4):
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(sec), '-i', SRC, '-frames:v', str(n), '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, 1920, 1080, 3); return np.median(x, 0)


def ground(cap=None):
    """background, title and buttons without a caption; ep.REST = frames right before the cut (same compression), ep.TITLE = new title"""
    bg = grab(ep.CALM)
    if hasattr(ep, 'REST'): r = grab(ep.REST); r[1205:1445] = bg[1205:1445]; bg = r
    if hasattr(ep, 'TITLE'): import retitle; bg = retitle.sheet(bg, ep.TITLE, cap)
    return np.clip(bg, 0, 255)


def plate():
    """the Short's own background, title and buttons, taken from its last calm frames; the card gets a clean mask, the same blue line and the same fine inner line"""
    q = 4; m = Image.new('L', (CW * q, CH * q)); ImageDraw.Draw(m).rounded_rectangle((3 * q, 3 * q, (CW - 3) * q - 1, (CH - 3) * q - 1), 25 * q, fill=255)
    n = Image.new('L', m.size); ImageDraw.Draw(n).rounded_rectangle((5 * q, 5 * q, (CW - 5) * q - 1, (CH - 5) * q - 1), 23 * q, outline=46, width=q); down = lambda i: i.resize((CW, CH), Image.LANCZOS)
    return Image.fromarray(ground().astype(np.uint8)), down(m), down(n)


def frame(t, P=[]):
    if not P: P += plate()
    bg, m, n = P; im = bg.copy(); im.paste(picture(t), (X0, Y0), m); im.paste(Image.new('RGB', (CW, CH), 'white'), (X0, Y0), n); return im


def base(parts=3):
    """drawn in three pieces at the same time, then put together"""
    from multiprocessing import get_context
    N0, N = round(CUT * FPS), round(TOTAL * FPS); c = [N0 + (N - N0) * i // parts for i in range(parts + 1)]; P = [get_context('fork').Process(target=piece, args=(c[i], c[i + 1], f'{O}/base{i}.mp4')) for i in range(parts)]
    [p.start() for p in P]; [p.join() for p in P]
    if any(p.exitcode for p in P): sys.exit('a piece failed')
    open(f'{O}/bases.txt', 'w').write(''.join(f"file '{O}/base{i}.mp4'\n" for i in range(parts))); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{O}/bases.txt', '-c', 'copy', f'{O}/base.mp4'], check=True); print('base', N - N0, 'frames')


def writer(out, crf=10):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,setsar=1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-threads', '2',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)


def piece(a, b, out):
    ff = writer(out)
    for i in range(a, b): ff.stdin.write(np.asarray(frame(i / FPS + .001)).tobytes())
    ff.stdin.close(); sys.exit(1) if ff.wait() else None


def old():
    """the old part with the new title, and the new first caption until ep.CAP1[0]; both follow the fade-in of the first five frames"""
    if not hasattr(ep, 'TITLE'): return
    from retitle import T, C, NAVY
    p = ground(ep.CAP1[1]); n, nb = round(CUT * FPS), 1920 * 1080 * 3; ff = writer(f'{O}/old.mp4', 8); src = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-frames:v', str(n), '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for i in range(n):
        f = np.frombuffer(src.stdout.read(nb), np.uint8).reshape(1920, 1080, 3).copy(); g = min(1, i / 5)
        for z in ((T, C) if i / FPS < ep.CAP1[0] else (T,)): f[z] = (p[z] * g + NAVY * (1 - g)).astype(np.uint8)
        ff.stdin.write(f.tobytes())
    ff.stdin.close(); src.wait(); print('old part', n, 'frames'); sys.exit(1) if ff.wait() else None


def sound():
    import pyloudnorm as pyln
    load = lambda f, ch, *a: np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, *a, '-ar', str(SR), '-ac', str(ch), '-f', 'f32le', '-']), np.float32).astype(float).reshape(-1, ch)
    M = pyln.Meter(SR); N = round(TOTAL * SR); old = load(SRC, 2); voice = np.zeros(N)
    for f, a, b, sp, st in VOICE:
        x = load(f'{K}/shorts/ending{EP}/voice/{f}.mp3', 1, '-af', f'atrim={a}:{b},asetpts=PTS-STARTPTS' + (f',atempo={sp}' if sp != 1 else ''))[:, 0]; full = load(f'{K}/shorts/ending{EP}/voice/{f}.mp3', 1)[:, 0]
        x *= 10 ** ((-17.15 - M.integrated_loudness(full)) / 20); k = int(.006 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); i = round(st * SR); voice[i:i + len(x)] += x[:N - i]
    # music: same recording, place, speed and level as in the old part (ep.LEVEL under the voice, 9 dB more when nobody speaks)
    m = load(f'{L}/audio/bgm.mp3', 2, '-t', '400', *(['-af', f'atempo={ep.TEMPO}'] if ep.TEMPO != 1 else []))[round(ep.MUSIC / ep.TEMPO * SR):][:N].copy(); w = SR // 50; act = np.zeros(N // w + 1); last = VOICE[-1]; act[:round((last[4] + (last[2] - last[1]) / last[3] + .25) * 50)] = 1; cur = 1; gain = []
    for a in act: cur += ((1 if a else 2.82) - cur) * (1 - np.exp(-.02 / (.12 if a else .5))); gain.append(cur)
    t = np.arange(N) / SR; m *= (ep.LEVEL * np.interp(t, np.arange(len(gain)) * .02, gain) * np.clip((TOTAL - .04 - t) / 1.0, 0, 1) ** 1.3)[:, None]
    s = open(f'{L}/src/mix.py').read(); h = dict(np=np, SR=SR, rng=np.random.default_rng(7)); exec(s[s.index('def t_(d)'):s.index('sfx = np.zeros(N)')], h); fx = np.zeros(N)
    for x, kind, vol in ep.SFX:
        fn, db = h['SYN'][kind]; y = fn(); y = y / np.abs(y).max() * 10 ** ((db - 1.2) / 20) * vol; i = round(x * SR); fx[i:i + len(y)] += y[:N - i]
    new = m + (voice + fx)[:, None]; c, k = round(ep.HUSH * SR), round(.05 * SR); u = np.zeros(N); u[:c] = 1; u[c:c + k] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    if hasattr(ep, 'HEAD'): h = round(ep.HEAD * SR); u[:h] = 0; u[h:h + k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2      # new first line: the old sound starts in the pause after it
    mix = new * (1 - u)[:, None]; n = min(len(old), N); mix[:n] += old[:n] * u[:n, None]; ce = 10 ** (-1 / 20); mix = np.where(np.abs(mix) > ce * .8, np.sign(mix) * (ce * .8 + ce * .2 * np.tanh((np.abs(mix) - ce * .8) / (ce * .2))), mix); q = round(CUT * SR)
    print('old part %.2f, new part %.2f, all %.2f LUFS, peak %.2f' % (M.integrated_loudness(mix[:q]), M.integrated_loudness(mix[q:]), M.integrated_loudness(mix), 20 * np.log10(np.abs(mix).max())))
    with wave.open(f'{O}/mix.wav', 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())


def join(out):
    n = round(CUT * FPS); c = 'scale=in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p,setsar=1'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{O}/old.mp4' if hasattr(ep, 'TITLE') else SRC, '-i', f'{O}/new.mp4', '-i', f'{O}/mix.wav', '-filter_complex', f'[0:v]trim=end_frame={n},setpts=N/{FPS}/TB,{c}[a];[1:v]setpts=N/{FPS}/TB,{c}[b];[a][b]concat=n=2:v=1[v]', '-map', '[v]', '-map', '2:a', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-g', str(FPS * 2),
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-aspect', '9:16', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
    print(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_type,width,height,sample_aspect_ratio,pix_fmt,nb_read_packets,duration:format=size', '-of', 'csv=p=0', out], text=True))


if __name__ == '__main__':
    do = sys.argv[1]
    if do == 'plan': json.dump(E, open(f'{HERE}/ending{EP}.json', 'w'), ensure_ascii=False, indent=0); print({k: round(v, 2) for k, v in E.items() if isinstance(v, float)})
    if do == 'still': [frame(float(t)).save(f'{O}/st_{float(t):05.2f}.png') for t in sys.argv[2:]]
    if do == 'old': old()
    if do == 'base': base()
    if do == 'sound': sound()
    if do == 'join': join(sys.argv[2])
