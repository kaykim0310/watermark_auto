"""Repair the AI clock (its hands jumped at random): rebuild the empty dial, then draw hands that run steadily from 9:00 to 17:30.
ep01/clips/v08.mp4 -> clips/b08c.mp4   (needs numpy, Pillow)"""
import os, subprocess, sys
import numpy as np
from math import cos, pi, sin
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); SRC = f'{H}/../../ep01/clips/v08.mp4'; OUT = f'{H}/../clips/b08c.mp4'
X0, Y0, BW, BH = 60, 200, 340, 420                       # box around the dial
C, AX, AY, PIN = (225, 410), (132, 8), (0, 170), (238, 410)      # dial centre, 3 o'clock vector, 6 o'clock vector, axle
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3).copy(); N = len(F); B = F[:, Y0:Y0 + BH, X0:X0 + BW].astype(np.float32)
yy, xx = np.mgrid[Y0:Y0 + BH, X0:X0 + BW]; d = np.hypot((xx - C[0]) / 128, (yy - C[1] - (xx - C[0]) * .06) / 164)
mask = np.clip((1.0 - d) / .03, 0, 1).astype(np.float32); m = mask > 0
lum = B[:, m]                                    # dark hands move, dark numerals stay: take a bright percentile over time
light = np.percentile(lum, 70, axis=1)                   # per frame and colour channel, smoothed
light = np.stack([np.convolve(np.pad(light[:, c], 6, mode='edge'), np.ones(13) / 13, 'valid') for c in range(3)], 1)
S = 4


def pt(turn, r, off=(0, 0)):
    a = 2 * pi * turn; return ((C[0] + r * (sin(a) * AX[0] - cos(a) * AY[0]) + off[0] - X0) * S, (C[1] + r * (sin(a) * AX[1] - cos(a) * AY[1]) + off[1] - Y0) * S)


def hands(t, off=(0, 0)):                                # t = hours; coverage image 0..1, motion blur over half a frame
    acc = np.zeros((BH, BW), np.float32); K = 20; axle = ((PIN[0] + off[0] - X0) * S, (PIN[1] + off[1] - Y0) * S)
    for k in range(K):
        h = t + STEP * .5 * k / K; im = Image.new('L', (BW * S, BH * S)); D = ImageDraw.Draw(im)
        for turn, r, w in ((h / 12, .52, 9), (h % 1, .80, 6)):
            tip = pt(turn, r, off); ux, uy = tip[0] - axle[0], tip[1] - axle[1]; L = np.hypot(ux, uy); ux, uy = ux / L, uy / L; nx, ny = -uy * w * S / 2, ux * w * S / 2
            tail = (axle[0] - ux * 24 * S, axle[1] - uy * 24 * S)
            D.polygon([(tail[0] + nx, tail[1] + ny), (tip[0] + nx * .55, tip[1] + ny * .55), (tip[0] - nx * .55, tip[1] - ny * .55), (tail[0] - nx, tail[1] - ny)], fill=255)
        D.ellipse((axle[0] - 7 * S, axle[1] - 7 * S, axle[0] + 7 * S, axle[1] + 7 * S), fill=255)
        acc += np.asarray(im.resize((BW, BH), Image.LANCZOS), np.float32) / 255 / K
    return acc


STEP = 8.5 / N; R = 26
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x1280', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(N):
    a, b = max(0, min(i - R, N - 2 * R - 1)), min(N, max(i + R + 1, 2 * R + 1)); idx = range(a, b, 2)
    w = np.stack([B[j] * (light[i] / light[j]) for j in idx]); plate = np.percentile(w, 88, axis=0)
    sh = Image.fromarray((hands(9 + i * STEP, (-20, 12)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)); plate = plate * (1 - .30 * np.asarray(sh, np.float32)[..., None] / 255)
    h = hands(9 + i * STEP)[..., None]; plate = plate * (1 - h) + np.array([38, 38, 40], np.float32) * (light[i] / 150) * h
    k = mask[..., None]; F[i, Y0:Y0 + BH, X0:X0 + BW] = np.clip(B[i] * (1 - k) + plate * k, 0, 255).astype(np.uint8)
    enc.stdin.write(F[i].tobytes())
enc.stdin.close(); sys.exit(enc.wait())
