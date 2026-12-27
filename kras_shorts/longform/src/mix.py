"""Soundtrack: SARA + foreman voices, ducked music, synthesized SFX -> mix.wav (48k stereo, -14 LUFS).
Usage: mix.py out.wav [timing.json sfx.json]   (default: the ones next to this file; voices and bgm.mp3 from ../audio)"""
import json, os, subprocess, sys
import numpy as np
import pyloudnorm as pyln

SR = 48000
P = os.path.dirname(os.path.abspath(__file__)); A = f'{P}/../audio'
OUT = sys.argv[1]; MUSIC_OFFSET = 0; SHORT = len(sys.argv) > 3
TIMING, SFXF = sys.argv[2:4] if SHORT else (f'{P}/timing.json', f'{P}/sfx.json')
rng = np.random.default_rng(7)


def load(path, ch):
    raw = subprocess.check_output(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', path, '-ar', str(SR), '-ac', str(ch), '-f', 'f32le', '-'])
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x


T = json.load(open(TIMING))
N = int(round(T['total'] * SR)) + SR // 2
meter = pyln.Meter(SR)

# ---------------- narration ----------------
narr = np.zeros(N)
for v in T['voice']:
    a = load(f"{A}/{v['file']}.mp3", 1)[int(v['ss'] * SR):int((v['ss'] + v['dur']) * SR)].copy()
    a *= 10 ** ((-16.0 - meter.integrated_loudness(a)) / 20)        # every line at the same loudness
    i = int(.0015 * SR); a[:i] *= np.linspace(0, 1, i)               # very short: a longer fade eats the first consonant
    f = int(.008 * SR); a[-f:] *= np.linspace(1, 0, f)
    st = int(round(v['start'] * SR)); narr[st:st + len(a)] += a

# ---------------- music + ducking ----------------
m = load(f'{A}/bgm.mp3', 2)
off = int(MUSIC_OFFSET * SR)
m = m[off:off + N]
if len(m) < N: m = np.vstack([m, np.zeros((N - len(m), 2))])
FADE_IN = .15 if SHORT else .6
fi = max(1, int(FADE_IN * SR)); m[:fi] *= np.linspace(0, 1, fi)[:, None] ** 2
m *= 10 ** ((-23.5 - meter.integrated_loudness(m[: int(T['total'] * SR)])) / 20)
# voice activity (20 ms RMS), held 0.45 s, smoothed attack/release
w = int(0.02 * SR); nb = N // w
rms = np.sqrt((narr[: nb * w].reshape(nb, w) ** 2).mean(1) + 1e-12)
act = (20 * np.log10(rms) > -42).astype(float)
hold = int(0.45 / 0.02)
act = np.convolve(act, np.ones(2 * hold + 1), 'same') > 0
target = np.where(act, 10 ** (-9 / 20), 1.0)
g = np.empty(nb); cur = 1.0
a_dn, a_up = 1 - np.exp(-0.02 / 0.12), 1 - np.exp(-0.02 / 0.7)
for i in range(nb):
    k = a_dn if target[i] < cur else a_up
    cur += k * (target[i] - cur); g[i] = cur
gain = np.interp(np.arange(N), np.arange(nb) * w + w / 2, g)
m *= gain[:, None]
for a, b, k in T.get('soft', []):   # stretches of a skit with quieter music, k = how loud
    tt = np.arange(N) / SR; m *= (1 - (1 - k) * np.clip(np.minimum((tt - a) / .15 + 1, (b - tt) / .15 + 1), 0, 1))[:, None]
for a, b in T.get('mute', []):      # silences of a skit
    tt = np.arange(N) / SR; m *= np.clip(np.maximum((a - tt) / .02 + 1, (tt - b) / .02 + 1), 0, 1)[:, None]
# end: let music's own outro play, then a gentle tail fade over the last 1.2 s
tail = int(2.6 * SR); endi = int(T['total'] * SR)
m[endi - tail:endi] *= np.linspace(1, 0, tail)[:, None] ** 1.5
m[endi:] = 0

# ---------------- SFX synthesis ----------------
def t_(d): return np.arange(int(d * SR)) / SR
def onepole_lp(x, fc):
    y = np.empty_like(x); s = 0.0
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(fc, x.shape) / SR)
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y
def hp(x, fc): return x - onepole_lp(x, fc)
def bell(f, d, partials=((1, 1, 1.0), (2.76, .35, .45), (5.4, .15, .22))):
    t = t_(d); y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (tau)) for r, a, tau in partials)
    y *= np.minimum(1, t / 0.003); return y
def whoosh(d=.75, f0=350, f1=3800, bright=1.0):
    t = t_(d); x = rng.standard_normal(len(t)); u = t / d
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 2 * (1 - .35 * u)
    fc = f0 + (f1 - f0) * np.sin(np.pi * u) ** 1.5
    y = onepole_lp(onepole_lp(x, fc), fc * 1.3)
    y = hp(y, 120) * env * bright
    return y / (np.abs(y).max() + 1e-9)
def pop(f0=820, f1=430, d=.16):
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t / .025); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / .045) * np.minimum(1, t / .002)
    c = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / .004) * .25
    return y + c
def click():
    y = np.zeros(int(.12 * SR))
    for o in (0, int(.055 * SR)):
        t = t_(.02); s = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t / .003) + .5 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t / .004)
        y[o:o + len(s)] += s * (1 if o == 0 else .6)
    return y
def tap():
    t = t_(.18); y = pop(1300, 700, .18) * .8
    y += hp(rng.standard_normal(len(t)), 1800) * np.exp(-t / .006) * .4
    return y
def ding(): return bell(1318.5, 1.4)
def chime():
    y = np.zeros(int(1.6 * SR)); a = bell(1318.5, 1.1, ((1, 1, .7), (2.0, .3, .35), (3.0, .12, .2)))
    b = bell(1975.5, 1.3, ((1, 1, .8), (2.0, .3, .35), (3.0, .12, .2))); y[:len(a)] += a * .8
    o = int(.09 * SR); y[o:o + len(b)] += b
    return y
def rise(d=1.3):
    t = t_(d); u = t / d; x = rng.standard_normal(len(t))
    y = onepole_lp(x, 300 + 5000 * u ** 2) * (u ** 1.6) * (1 - np.clip((u - .93) / .07, 0, 1))
    ph = 2 * np.pi * np.cumsum(220 + 600 * u ** 2) / SR; y = y / (np.abs(y).max() + 1e-9) + .25 * np.sin(ph) * u ** 2
    return y
def impact(d=1.0):
    t = t_(d); f = 38 + 40 * np.exp(-t / .08); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / .28) * np.minimum(1, t / .002)
    y += onepole_lp(rng.standard_normal(len(t)), 260) * np.exp(-t / .07) * 3
    y += hp(rng.standard_normal(len(t)), 2000) * np.exp(-t / .006) * .3
    return y
def buzz():
    y = np.zeros(int(.3 * SR))
    for o in (0, int(.13 * SR)):
        t = t_(.09); s = sum(np.sin(2 * np.pi * 185 * k * t) / k for k in (1, 3, 5, 7)) * np.minimum(1, t / .004) * np.exp(-t / .07)
        y[o:o + len(s)] += s
    return onepole_lp(y, 1600)
def dissolve(d=1.5):
    y = np.zeros(int(d * SR))
    for _ in range(90):
        st = int((rng.random() ** 1.8) * (d - .06) * SR); f = 1800 + rng.random() * 4800; t = t_(.05)
        g = np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / .05) ** 2 * (1 - st / len(y)) * (.4 + .6 * rng.random())
        y[st:st + len(g)] += g
    t = t_(d); y += hp(rng.standard_normal(len(t)), 3500) * np.exp(-t / .35) * .5
    return y
def sprout():
    t = t_(.55); f = 330 + 900 * (1 - np.exp(-t / .09)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .3 * np.sin(2 * ph)) * np.exp(-t / .22) * np.minimum(1, t / .005)

def hiss(d=.95):
    t = t_(d); x = hp(rng.standard_normal(len(t)), 2600)
    env = np.minimum(1, t / .05) * np.exp(-np.maximum(0, t - .3) / .22)
    return onepole_lp(x, 9000) * env
def cricket(d=1.15):      # the sound of an awkward silence
    y = np.zeros(int(d * SR))
    for o in (.04, .62):
        for i in range(4): t = t_(.05); g = np.sin(2 * np.pi * 4350 * t) * np.sin(np.pi * t / .05) ** 2; st = int((o + i * .068) * SR); y[st:st + len(g)] += g
    return y
def scratch(d=.34):       # needle pulled off the record
    t = t_(d); u = t / d; f = 500 + 2600 * np.sin(np.pi * np.minimum(1, u * 1.25)) ** 2; ph = 2 * np.pi * np.cumsum(f) / SR
    return (.5 * np.sign(np.sin(ph)) * .4 + onepole_lp(rng.standard_normal(len(t)), f * 1.6)) * np.minimum(1, t / .004) * (1 - u) ** .6
def rim():                # ba-dum-tss
    y = np.zeros(int(1.25 * SR))
    for o, f0, g in ((0, 210, .8), (.15, 150, .95)):
        t = t_(.3); ph = 2 * np.pi * np.cumsum(f0 * (.75 + .5 * np.exp(-t / .03))) / SR; s = np.sin(ph) * np.exp(-t / .09) + hp(rng.standard_normal(len(t)), 1500) * np.exp(-t / .018) * .35; st = int(o * SR); y[st:st + len(s)] += s * g
    t = t_(.9); s = hp(rng.standard_normal(len(t)), 5200) * np.exp(-t / .26) * .55; st = int(.34 * SR); y[st:st + len(s)] += s; return y
def stamp(): return impact(.5) * .8 + np.pad(click(), (0, int(.5 * SR) - len(click())))[: int(.5 * SR)] * .5

SYN = {
    'whoosh': (lambda: whoosh(.8, 300, 3600), -17), 'swoosh': (lambda: whoosh(.42, 600, 5200, .8), -25),
    'swish': (lambda: whoosh(.3, 900, 6000), -24), 'pop': (pop, -23), 'click': (click, -20), 'tap': (tap, -19),
    'ding': (ding, -22), 'chime': (chime, -21), 'rise': (rise, -24), 'impact': (impact, -14), 'buzz': (buzz, -27),
    'dissolve': (dissolve, -19), 'sprout': (sprout, -21), 'hiss': (hiss, -26), 'stamp': (stamp, -17), 'cricket': (cricket, -25), 'scratch': (scratch, -19), 'rim': (rim, -15)}
sfx = np.zeros(N)
for ev in json.load(open(SFXF)):
    fn, db = SYN[ev['type']]; s = fn(); s = s / (np.abs(s).max() + 1e-9) * 10 ** (db / 20) * ev['vol']
    st = int(round(ev['t'] * SR))
    if st < 0: s = s[-st:]; st = 0
    e = min(N, st + len(s)); sfx[st:e] += s[:e - st]

# ---------------- mixdown ----------------
mix = m.copy()
mix[:, 0] += narr + sfx; mix[:, 1] += narr + sfx
mix = mix[: int(round(T['total'] * SR))]
mix *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
# gentle soft-knee peak control (≈ -1 dBFS ceiling)
ceil = 10 ** (-1.0 / 20)
over = np.abs(mix) > ceil * .8
mix = np.where(over, np.sign(mix) * (ceil * .8 + (ceil * .2) * np.tanh((np.abs(mix) - ceil * .8) / (ceil * .2))), mix)
print('final LUFS', round(meter.integrated_loudness(mix), 2), 'peak dBFS', round(20 * np.log10(np.abs(mix).max()), 2))
import wave
pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
with wave.open(OUT, 'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
# also stems for checking
np.save(OUT.replace('.wav', '_gain.npy'), g)
