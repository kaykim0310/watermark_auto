"""Helpers shared by the closing scenes of all episodes (ep1.py, ep2.py ...): clips of the long form, camera view, mouth timing, SARA's bubble."""
import os, subprocess
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(HERE)); L = f'{K}/longform'; W = os.environ['LF_WORK']
CW, CH = 1040, 534                            # the picture card
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, u)))


def talk(VOICE): return lambda i, x: VOICE[i][4] + (x - VOICE[i][1]) / VOICE[i][3]          # moment of a recording on the timeline


g = {}; s = open(f'{L}/src/base.py').read(); exec(s[s.index('CROP = '):s.index('def path')], g)
CL = {}


def clip(n):
    if n not in CL:
        w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{L}/clips/{n}.mp4'], text=True).split()[0].split(',')[:2]); vf = []
        if len(CL) > 5: del CL[next(iter(CL))]                              # keeps the memory small
        if n in g['CROP']: w, h = g['CROP'][n][:2]; vf.append('crop=%d:%d:%d:%d' % g['CROP'][n])
        if n in g['GRADE']: vf.append(g['GRADE'][n])
        CL[n] = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{L}/clips/{n}.mp4', '-vf', ','.join(vf + ['scale=in_color_matrix=bt709:out_color_matrix=bt709']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, h, w, 3)
    CL[n] = CL.pop(n); return CL[n]


def view(n, s, w, h, zoom, x, y):
    """second s of clip n, filling w x h; zoom 1 = as large as fits, x y = where the middle of the view lies in the clip (0..1)"""
    F = clip(n); f = Image.fromarray(F[int(np.clip(round(s * 24), 0, len(F) - 1))]); a = min(f.width / w, f.height / h) / zoom; bw, bh = a * w, a * h
    l = np.clip(x * f.width - bw / 2, 0, f.width - bw); t = np.clip(y * f.height - bh / 2, 0, f.height - bh); return f.resize((w, h), Image.LANCZOS, box=(l, t, l + bw, t + bh)).filter(ImageFilter.UnsharpMask(1.2, 45, 0))


def bend(t, pts): X, Y = zip(*pts); return float(np.interp(t, X, Y)) + min(0, t - X[0]) + max(0, t - X[-1])      # clip time that makes the mouth follow the voice


pip = None
def bubble(im, u):
    global pip
    if pip is None:
        r = CW / 1920; d = round(232 * r); m = Image.open(f'{W}/pip_mask.png').resize((d, d), Image.LANCZOS); ring = Image.open(f'{W}/pip_ring.png'); ring = ring.resize((round(ring.width * r),) * 2, Image.LANCZOS)
        P = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-t', '12', '-i', f'{W}/pip.mp4', '-vf', f'fps=24,scale={d}:{d}:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, d, d, 3); pip = (P, m, ring, r)
    P, m, ring, r = pip; im.paste(Image.fromarray(P[int(u * 24 + .5) % len(P)]), (round(44 * r), round(746 * r)), m); im.paste(ring, (round(24 * r), round(726 * r)), ring); return im
