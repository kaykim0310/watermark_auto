import sys
from PIL import Image
import numpy as np
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(np.float32)
x0,y0,x1,y1 = 70,200,1216,572
c = im[y0:y1, x0:x1]
maxdiff = (255 - c).max(axis=2)
T = 120.0
alpha = np.clip((maxdiff - 7.0) / (T - 7.0), 0, 1)
a3 = np.maximum(alpha[...,None], 1e-4)
col = 255 - (255 - c) / a3
col = np.clip(col, 0, 255)
r,g,b = c[...,0], c[...,1], c[...,2]
H,W = alpha.shape
yy,xx = np.mgrid[0:H,0:W]
green = (g > b + 25) & (g > r + 10) & (yy < 175)
# expand leaf mask a bit for antialias edges near leaf area
from scipy.ndimage import binary_dilation
gstrict = (g > b + 25) & (g > r + 10) & (yy < 160) & (xx>350) & (xx<620)
leaf = binary_dilation(gstrict, iterations=2) & (yy < 160) & (xx>350) & (xx<620) & ~((b > g) & (alpha>0.5))
wifi = (xx > 1020) & (yy < 168)
word = ~(leaf | wifi) & ~((yy < 140) & (xx > 340) & (xx < 630))
def save(mask, name):
    a = (alpha * mask)
    rgba = np.dstack([col, a[...,None]*255]).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(f'{out}/{name}.png')
save(leaf, 'logo_leaf'); save(wifi, 'logo_wifi'); save(word, 'logo_word')
save(np.ones_like(alpha, bool), 'logo_full')
print('size', W, H)
