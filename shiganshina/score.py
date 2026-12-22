"""Fit the supplied stereo track to the 2700-frame picture. The WebM remains unchanged."""
from pathlib import Path
import sys,subprocess as sp
import numpy as np
here=Path(__file__).resolve().parent
rate=48000
def ix(t):return round(t*rate)
source=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-map','0:a:0','-ar',str(rate),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
def smooth(t):return .5-.5*np.cos(np.pi*np.clip(t,0,1))
def ramp(t1,t2):
 return smooth(np.linspace(0,1,ix(t2)-ix(t1),endpoint=False))[:,None]
# Align the first attack with the midpoint of the south-gate dissolve.
lead=1.06
out=np.zeros((ix(112.5),2),np.float32)
out[ix(lead):]=source[:len(out)-ix(lead)]
# Use the opening instrumental pad to bridge the first fade from black.
pad=source[ix(.83):ix(.83)+ix(1.90)][::-1]
out[:len(pad)]+=pad*smooth(np.linspace(0,1,len(pad)))[:,None]*smooth(np.linspace(1,0,len(pad))*5)[:,None]*.68
# The first vocal cadence and the last drum roll share a pulse. Align the downbeats.
sync=lead+109.643
endhit=161.346
start=sync-.746
stop=sync-.19
fill=source[ix(endhit-(sync-start)):][:len(out)-ix(start)]
assert len(fill)==len(out)-ix(start)
a=ix(start);b=ix(stop)
cross=ramp(start,stop)
out[a:b]=out[a:b]*np.sqrt(1-cross)+fill[:b-a]*np.sqrt(cross)
out[b:]=fill[b-a:]
out[ix(111.72):]*=1-ramp(111.72,112.5)
out*=10**(-2.35/20)
print('duration',len(out)/rate,'peak dBFS',20*np.log10(abs(out).max()),'last impact',sync+.519)
assert np.max(abs(out))<1 and np.isfinite(out).all()
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','aac','-b:a','320k','-movflags','+faststart',str(here/'walkthrough-music.m4a')],input=out.astype('<f4').tobytes(),check=True)

