"""Changes the title of a finished blind-spot Short, and the caption of its first line. The old letters are taken away by filling the area smoothly from its edges."""
import json, os, subprocess, tempfile
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
T, C, NAVY = np.s_[250:462, 30:1050], np.s_[1205:1445, 20:1060], np.array([7, 20, 41.])      # title area, caption area, the colour the Short fades in from


def clean(m):
    z = m.astype(float); y0, y1, x0, x1 = T[0].start, T[0].stop, T[1].start, T[1].stop; lo = gaussian_filter(z, (2, 2, 0)); h, w = y1 - y0, x1 - x0
    a, b, l, r = (gaussian_filter1d(q, 9, axis=0) for q in (lo[y0 - 1, x0:x1], lo[y1, x0:x1], lo[y0:y1, x0 - 1], lo[y0:y1, x1])); v = ((np.arange(h) + 1) / (h + 1))[:, None, None]; u = ((np.arange(w) + 1) / (w + 1))[None, :, None]
    z[T] = (1 - v) * a[None] + v * b[None] + (1 - u) * l[:, None] + u * r[:, None] - ((1 - u) * (1 - v) * a[0] + u * (1 - v) * a[-1] + (1 - u) * v * b[0] + u * v * b[-1]); return z


def sheet(m, title, cap=None):
    """m = the Short's background without caption (float or uint8 picture); gives it the new title, and the caption if asked"""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 't.png'); subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'retitle.js'), f, json.dumps(dict(title, cap=cap))], check=True); p = np.asarray(Image.open(f)).astype(float)
    a = p[..., 3:] / 255; return clean(m) * (1 - a) + p[..., :3] * a
