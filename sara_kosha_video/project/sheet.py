import sys, glob
from PIL import Image, ImageDraw
d=sys.argv[1]; fs=sorted(glob.glob(d+'/t_*.jpg'))
for k in range(0,len(fs),4):
    c=Image.new('RGB',(1920,1080),(40,40,40)); dr=ImageDraw.Draw(c)
    for j,f in enumerate(fs[k:k+4]):
        im=Image.open(f).resize((954,536)); x=(j%2)*962+2; y=(j//2)*542+2; c.paste(im,(x,y)); dr.text((x+8,y+8),f.split('/')[-1],fill=(255,0,255))
    c.save(f'{d}/sheet_{k//4}.jpg',quality=88)
