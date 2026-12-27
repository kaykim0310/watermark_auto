"""sheet.py out.png clip... : contact sheet, 5 frames per clip, clip name on the left."""
import sys,subprocess,io
from PIL import Image,ImageDraw
out,cl=sys.argv[1],sys.argv[2:]; W,H=380,214
s=Image.new('RGB',(W*5,(H+16)*len(cl)),'white'); dr=ImageDraw.Draw(s)
for r,c in enumerate(cl):
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',c]))
    dr.text((4,r*(H+16)+2),f'{c}  {d:.2f}s',fill='black')
    for k in range(5):
        b=subprocess.check_output(['ffmpeg','-v','error','-ss',str(d*(k+.5)/5),'-i',c,'-frames:v','1','-f','image2pipe','-c:v','mjpeg','-q:v','3','-'])
        s.paste(Image.open(io.BytesIO(b)).resize((W,H)),(k*W,r*(H+16)+16))
s.save(out)
