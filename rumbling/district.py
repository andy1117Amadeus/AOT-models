import bpy,numpy as np
from pathlib import Path
data={}
for m in bpy.data.meshes:
 if not m.name.startswith('Burgher house'):continue
 vs=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3)
 m.calc_loop_triangles(); ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
 mat=np.empty(len(ix),'i');m.loop_triangles.foreach_get('material_index',mat)
 print(m.name,len(ix),np.round(np.ptp(vs,0),2))
 if not data: print([(s.name,list(s.diffuse_color)) for s in m.materials])
 key='h'+str(len(data));data[key]=vs[ix];data[key+'m']=np.array([s.name for s in m.materials])[mat]
np.savez_compressed(Path(__file__).with_name('district.npz'),**data)
