"""The AI pen kept marking blank paper after the last word: wipe the lime mark to the right of the text end.
clips/b20n.mp4 -> clips/b20c.mp4   (needs numpy, scipy)"""
import os, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter as G
H = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = f'{H}/../clips/b20n.mp4', f'{H}/../clips/b20c.mp4'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3).copy(); N = len(F); X0, X1, Y0, Y1 = 780, 930, 395, 475
yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(N):
    I = F[i, Y0:Y1, X0:X1].astype(np.float32); r, g, b = I[..., 0], I[..., 1] + .01, I[..., 2]
    tip = np.argwhere((r / g > 1.3) & (I.mean(2) < 135)); tipx = X0 + tip[:, 1].min() if len(tip) else X1      # brown felt tip: nothing right of it is touched
    end = 815 + 7 * i / (N - 1); zone = np.clip((xx - end) / 4, 0, 1) * (np.abs(yy - (441 - .235 * (xx - end))) < 16) * (xx < tipx - 1)      # to the right of the last word, along the line
    lime = np.clip((.90 - b / g) / .14, 0, 1) * np.clip((.985 - r / g) / .04, 0, 1)         # the pen itself is yellower (r = g)
    paper = ((r + g + b) / 3 > 165) & (np.abs(b / g - 1) < .10); w = paper.astype(np.float32)
    P = np.stack([G(I[..., c] * w, 9) / (G(w, 9) + 1e-4) for c in range(3)], -1)
    k = np.clip(G(np.clip(lime * 2, 0, 1), 1.3) * 2.2, 0, 1) * zone * np.clip((I.mean(2) - 120) / 30, 0, 1)
    F[i, Y0:Y1, X0:X1] = np.clip(I * (1 - k[..., None]) + P * k[..., None], 0, 255).astype(np.uint8); enc.stdin.write(F[i].tobytes())
enc.stdin.close(); sys.exit(enc.wait())
