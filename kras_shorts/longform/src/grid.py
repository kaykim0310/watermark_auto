"""grid.py out.jpg cols img... : labelled contact sheet"""
import sys
from PIL import Image,ImageDraw
o,n,f=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; W=1900//n; H=W*9//16
s=Image.new('RGB',(W*n,(H+4)*-(-len(f)//n)),'white')
for i,x in enumerate(f):
    im=Image.open(x).convert('RGB').resize((W,H),Image.LANCZOS); ImageDraw.Draw(im).text((6,4),x.split('/')[-1][:-4],fill='red'); s.paste(im,(i%n*W,i//n*(H+4)))
s.save(o,quality=88)
