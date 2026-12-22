# Stereo production effects, generated independently of the music
import numpy as np, wave, os
from pathlib import Path
os.chdir(Path(__file__).parent)
rng=np.random.default_rng(714);R=rng.uniform
sr=48000
seconds=2162/24
buf=np.zeros((4324000,2))
def add(time,y,pan=0):
 k=int(time*sr)
 for c in [0,1]:
  i=k+int((1 if c==0 else -1)*27*pan)
  n=min(len(y),len(buf)-i)
  if n>0:buf[max(i,0):i+n,c]+=y[max(-i,0):n]*np.sqrt((1-pan if c==0 else 1+pan)*.5)
def wind(t,d,band,magnitude,p,attack=.14,decay=3):
 n=int(sr*d)
 x=np.arange(n)/sr
 # interpolated random vibration and transient envelope
 count=max(5,round(2*d*band))
 noise=np.interp(x,np.linspace(0,d,count),rng.normal(0,1,count))
 env=np.minimum(x/attack,1)*np.exp(-x*decay/d)*np.minimum((d-x)/.062,1)
 add(t,magnitude*noise*env,p)
def thump(t,g=1,p=0):
 wind(t,2.7,62,.175*g,p,.032)
 wind(t,1.14,397,.059*g,p,.017)
 x=np.arange(3*sr)/sr
 add(t,.24*g*np.sin(2*np.pi*(29*x-1.74*np.exp(-24*x)+17*x*np.exp(-2.66*x)))*np.exp(-x*4.69)*np.minimum(x*125,1),p)
 wind(t+.27,2.8,84,.082*g,-p,.32)
def flint(t,g,p):
 wind(t,R(.06,.31),R(760,6700),g*.04,p,.002)
 wind(t,.154,352,.082*g,p,.004,4)
def wavebed(t,d,g,p,band):
 for k in range(3):wind(t,d,band*3**k,g*.64**k,p,d*.35,1.64)
for t in np.arange(-2,90,1.62):
 wavebed(t,4,.031,R(-.9,.9),51)
for t in (1.31,2.1,2.7,3.41,3.54,4.13,4.45,4.6,4.91,5.18,5.27):
 flint(t,.86,R(-1,1))
wind(.4,5.7,88,.137,.19,4.58,.42)
for t in (4.78,5.24,6.05,6.98,7.85,8.35,9.9,11.9,14.3):
 thump(t,.9,R(-.39,.39));wavebed(t,3.5,.094,R(-1,1),192)
for t in (4.41,69.82,73.5,76.8):
 for i in range(171):flint(t+R(.06,6.52),R(.16,.85),R(-1,1))
for t in [15.4,19.39,24.46,28.58,32.15,36.31,48.3,62.3,67,80.41,84.38]:
 wavebed(t,1.48,.125,-.43,134);wavebed(t+.19,1.41,.093,.72,114)
for start,end in [(9.68,35.6),(57,88.65)]:
 for t in np.arange(start,end,np.pi/1.72):
  thump(t,R(.76,1.05),R(-.24,.24))
  for j in range(5):thump(t+R(.09,1.61),.31,R(-1,1))
for k in range(70):
 t=R(44.02,46.99)
 x=np.arange(3360)/sr
 add(t,.013*np.sin(2*np.pi*(x*R(137,813)+x*x*941))*np.exp(-77*x),R(-1,1))
wind(43.97,3.27,76,.207,.11,.048,1.18)
for k in range(43):
 t=R(36.75,66);wavebed(t,R(1.52,4.8),.048,R(-1,1),420)
for t in [40.29,40.46,40.66,41.25,41.42,41.75,41.92,50.22,51.07,52.6,54.81,70.51,73.64,76.2,78.23,80.17,85.22,88.47]:
 p=R(-.76,.76)
 thump(t,1.17,p)
 wind(t,.5,8600,.106,p,.002,6)
 wind(t,2,486,.146,p,.018,5)
 wind(t+.31,2.23,164,.103,-p,.057,2.74)
for t in [47.1,47.47,47.8,47.92,48,49.72,50.58,51.1,54.1,55.0,57.68,59.76]:
 wavebed(t,2,.118,R(-.68,.68),482)
for t in (69.43,72.21,73.4,75.23,76.83,78.7,80.1,81.62,83.74,85.64):
 wavebed(t,2.52,.125,R(-1,1),192)
# Moving rubble, rough thermal gusts and falling debris at the point of contact.
for t in (4.45,6.9,12.6,20.1,25.91,31,49.8,56.4,60.7,66.18,70.2,73.7,75.85,79.52,85.8):
 wind(t,3.5,168,.09,R(-.75,.75),.81,2.3)
for t in (5.35,6.67,7.49,8.1,69.96,71.51,73.83,74.96,76.87,78.92,80.32,86.44):
 pan=R(-.73,.73)
 wind(t,1.3,192,.147,pan,.013,4)
 for j in range(27):
  v=t+R(.02,1.4)
  wind(v,R(.09,.73),R(450,4150),R(.012,.064),pan,.007,4.2)
# diffuse echoes
for i in range(9):
 delay=int(R(.067,.54)*sr)
 buf[delay:]+=buf[:-delay,::-1]*.102
buf=np.tanh(buf*1.08)*.89
buf[-48000:]*=np.linspace(1,0,48000)[:,None]
buf[:24000]*=np.linspace(0,1,24000)[:,None]
with wave.open('full-cut/foley.wav','wb') as f:
 f.setparams((2,2,sr,len(buf),'NONE','none'))
 f.writeframes((buf*32767).astype('<i2').tobytes())
print(len(buf)/sr,abs(buf).max(),(buf**2).mean()**.5)
