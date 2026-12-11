"""Composite overlay PNG stills onto base.mp4 frames -> contact sheet. usage: comp_preview.py ovdir out.jpg cols"""
import glob, os, subprocess, sys
from PIL import Image
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(f'{d}/o_*.png')); tiles = []
for f in fs:
    t = float(os.path.basename(f)[2:-4])
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{t:.3f}', '-i', 'base.mp4', '-frames:v', '1', f'{d}/b.png'], check=True)
    bg = Image.open(f'{d}/b.png').convert('RGBA'); ov = Image.open(f).convert('RGBA')
    im = Image.alpha_composite(bg, ov).convert('RGB'); im.save(f.replace('o_', 'c_').replace('.png', '.jpg'), quality=88)
    tiles.append(im.resize((360, 640)))
rows = (len(tiles) + cols - 1) // cols
sh = Image.new('RGB', (360 * cols, 640 * rows), 'black')
for i, im in enumerate(tiles): sh.paste(im, ((i % cols) * 360, (i // cols) * 640))
sh.save(out, quality=85)
