from route import *
from math import atan2
people={};count=0
def add(s,name,x,y,angle,speed,offset=0,r=.34):
 f=np.arange(shots[s][0])
 people.setdefault(s,[]).append((name,np.array([x+cos(angle)*(speed*f+offset),y+sin(angle)*(speed*f+offset)]).T,r))
def walk(s,id,x,y,ang,scale=1,bridge=False):
 period=[24,27,25,28,23,26,25,28,26,25,27,24,25,26,27,24][id]
 add(s,'p%d_%g_%g'%(id,x,y),x,y,ang,scale*1.305/period)
def wagon(s,x,y,ang,i):
 for j in range(-1,5):add(s,'w%d'%i,x,y,ang,1.64/(28+i%3),j,1.04 if j<=1 else .58)
src=open('routes.py',encoding='utf-8-sig').read()
exec(src[src.index('NORTH='):src.index("group('16")])
exec(src[src.index('# Outbound'):src.index("print('Pedestrians")])
for s,l in sorted(people.items()):
 cam=np.array([pose(s,f)[0] for f in range(shots[s][0])])
 cam[cam[:,2]>3,0]=10000
 l.append(('cam',cam[:,:2],1.13))
 seen=set()
 for i,(n,pos,r) in enumerate(l):
  for m,q,R in l[i+1:]:
   if m==n or (m,n) in seen:continue
   d=np.linalg.norm(pos-q,axis=1)
   if d.min()<r+R:
    print(s,n,m,round(d.min(),2),d.argmin())
    seen.add((m,n))
