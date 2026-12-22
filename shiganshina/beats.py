import numpy as np
sr=48000
au=np.fromfile('score.f32','f4').reshape(-1,2)
print(len(au)/sr)
m=au.mean(1)
def analyze(m):
 win=2400
 blocks=np.lib.stride_tricks.sliding_window_view(m,win)[::240]
 p=[]
 w=np.hanning(win)
 for i in range(0,len(blocks),1000):
  tmp=np.abs(np.fft.rfft(blocks[i:i+1000]*w,axis=1))
  p.append(tmp)
 p=np.vstack(p)
 t=np.arange(len(p))*.005+.025
 rms=np.sqrt((p**2).sum(1))
 db=20*np.log10(np.maximum(rms/1040,1e-8))
 df=np.maximum(p[3:]**.6-p[:-3]**.6,0)
 onset=np.sum(df,axis=1)+2*np.sum(df[:,:10],axis=1)
 onset=np.r_[0,0,0,onset]
 best=[]
 for i in onset.argsort()[::-1]:
  if onset[i]<np.max(onset)*.1:break
  if all(abs(i-j)>37 for j in best):best.append(i)
 best.sort()
 for a in range(0,166,5):
  print('%03d dB'%a,' '.join('%3d'%db[(t>=i)&(t<i+.5)].mean() for i in np.arange(a,min(a+5,165.1),.5)), ' '.join('%.3f/%d'%(t[i],onset[i]) for i in best if a<=t[i]<a+5))
 np.savez('beat-map.npz',t=t,db=db,onset=onset)
analyze(m)

