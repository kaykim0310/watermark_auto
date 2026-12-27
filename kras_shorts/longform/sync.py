"""sync.py clip voice : seconds by which the voice inside a lip-synced clip starts later than the clean recording."""
import subprocess,numpy as np,sys
def L(f): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ar','8000','-ac','1','-f','f32le','-']),np.float32)
def env(x): n=len(x)//80; return np.log(np.sqrt((x[:n*80].reshape(n,80)**2).mean(1))+1e-3)
for clip,voice in zip(sys.argv[1::2],sys.argv[2::2]):
    a,b=env(L(clip)),env(L(voice)); best=(-1,0)
    for k in range(-100,150):
        x=a[max(0,k):]; y=b[max(0,-k):]; n=min(len(x),len(y))
        if n>150:
            c=np.corrcoef(x[:n],y[:n])[0,1]
            if c>best[0]: best=(c,k*.01)
    print(clip,'offset',round(best[1],2),'corr',round(float(best[0]),3))
