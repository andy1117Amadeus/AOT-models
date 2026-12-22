"""Run from the Rumbling project root to check the district cut's 3D staging."""
import json
from pathlib import Path
import numpy as np
from ward_stage import scene

summary={}
with np.load('full-cut/review-geometry.npz') as src:
    legs={k:src[k][:,:3] for k in src if k.startswith('leg')}
for t in (54,55,56,57,57.958):
    groups=scene(t)[4]
    z=[float((verts@rot[2]).min()+pos[2]) for key,verts in legs.items() for pos,rot,_ in groups.get(key,())]
    # Ocean vertex displacement is bounded by 0.49 + 0.23 + 0.21 m.
    assert len(z)>0 and max(z)<-.93,(t,max(z))
    summary[str(t)]={'leg_meshes':len(z),'highest_sole_m':round(max(z),3)}
for t in (60.25,61,62.25,66,67,68,69):
    groups=scene(t)[4]
    soles=[p[2]-(-.12+2.72*np.clip((p[1]+10.8)/6.8,0.,1.)) for key in groups if key.startswith('shoe') for p,m,_ in groups[key]]
    n=[len(groups['coat'+str(j)]) for j in range(8)]
    assert abs(min(soles))<1e-5 and sum(n[:2]) and sum(n[2:]) and len(soles)==2*sum(n)
    summary[str(t)]={'soldier_instances':sum(n[:2]),'civilian_instances':sum(n[2:]),'lowest_shoe_offset_m':round(float(min(soles)),5)}
for t in (84.75,87,89.5,90.04):
    _,cam,aim,lens,groups,*_=scene(t)
    f=aim-cam
    f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1])
    r/=np.linalg.norm(r)
    front=-159.38-8.8*(t-81)
    rows=[[] for _ in range(12)]
    for key in groups:
        if key.startswith('torso'):
            for pos,rot,_ in groups[key]:
                cen=pos+rot@[0,0,26]
                rows[round((cen[1]-front)/24.5)].append(cen)
    spans=[]
    for row in rows:
        a=np.asarray(sorted(row,key=lambda p:p[0]))
        assert np.diff(a[:,0]).max()<25
        projection=((a-cam)@r)/((a-cam)@f)*lens/18
        spans.append([float(projection.min()),float(projection.max())])
    assert max(s[0] for s in spans)<-1 and min(s[1] for s in spans)>1
    summary[str(t)]={'continuous_rows':len(rows),'submitted_after_culling':sum(map(len,rows))}
print(summary)
Path('district-cut/blocking.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
