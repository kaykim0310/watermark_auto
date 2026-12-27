"""recheck.py outdir : 12 frames of every clip, over the part that the video uses, 6 clips per sheet (to spot AI glitches)"""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); O=sys.argv[1]; os.makedirs(O,exist_ok=True); T=json.load(open(H+'/timing.json')); R={}
for s in T['shots']:
    for k in s.get('panels',[s]):
        a=k.get('ss',0) or 0; d=(s['t1']-s['t0'])/(k.get('slow') or 1); r=R.setdefault(k['src'],[a,a]); r[0]=min(r[0],a); r[1]=max(r[1],a+d)
def one(c):       # one ffmpeg run per clip: 12 evenly spaced frames in a 6x2 grid
    p=f'{H}/../../ep01/clips/{c[4:]}.mp4' if c.startswith('ep1/') else f'{H}/../clips/{c}.mp4'; f=f'{O}/_{c.replace("/","_")}.jpg'
    L=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',p]).split()[0]); a,b=R[c][0],min(R[c][1],L)
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',p,'-vf',f'fps={12/(b-a):.4f},scale=316:178:force_original_aspect_ratio=decrease,pad=316:178:(ow-iw)/2:(oh-ih)/2,tile=6x2','-frames:v','1','-q:v','3',f],check=True)
    im=Image.new('RGB',(1896,356)); im.paste(Image.open(f)); ImageDraw.Draw(im).text((6,4),f'{c}  {a:.1f}-{b:.1f}s',fill='red'); return c,im
with ThreadPoolExecutor(4) as ex: L=list(ex.map(one,sorted(R)))
for n in range(0,len(L),6):
    g=L[n:n+6]; s=Image.new('RGB',(1896,360*len(g)),'white')
    for i,(c,im) in enumerate(g): s.paste(im,(0,i*360))
    s.save(f'{O}/sheet{n//6}.jpg',quality=88); print(f'sheet{n//6}',[c for c,_ in g])
