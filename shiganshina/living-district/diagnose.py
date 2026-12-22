import bpy,sys,os
sys.path.insert(0,os.path.expanduser('~/.codex/skills/blender-asset-qa/scripts'))
import qa_check
sc=bpy.context.scene;sc.frame_set(376)
def report(fr,evt,r):
 if evt!='return' or fr.f_code.co_name!='run' or 'zf_pairs' not in fr.f_locals:return
 d=fr.f_locals;vs=d['verts'];ts=d['tris']
 ob=bpy.data.objects[name]
 for a,b in sorted(d['zf_pairs'])[::max(1,len(d['zf_pairs'])//7)]:
  print(name,'overlap',a,b,'at',[round(v,4) for v in ob.matrix_world.inverted() @ ((vs[ts[a][0]]+vs[ts[a][1]]+vs[ts[a][2]])/3)])
for name in ['Draught horse 00','Citizen 01','Carrier 00 | coachwork']:
 sys.setprofile(report)
 r=qa_check.run(objects=[name],profile='render',uv=False,tol=.018)
 sys.setprofile(None)
