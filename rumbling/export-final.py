import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
out=root/'full-cut'
out.mkdir(exist_ok=True)
D=bpy.data
meshes={}
def get(o,smooth=True):
 m=o.data;m.calc_loop_triangles()
 vs=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',vs.ravel())
 norm=np.empty_like(vs);m.vertices.foreach_get('normal',norm.ravel())
 ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
 ids=np.empty(len(ix),'i');m.loop_triangles.foreach_get('material_index',ids)
 colors=np.array([list(a.diffuse_color[:3]) for a in m.materials],dtype='f')**.68
 for j,ma in enumerate(m.materials):
  if ma.diffuse_color[1]>ma.diffuse_color[0]*1.75 and 'Eren' in o.name:
   colors[j]=[.16,2.1,.67]
 xf=np.array(o.matrix_basis,dtype='f')
 vs=vs@xf[:3,:3].T+xf[:3,3]
 norm=norm@np.linalg.inv(xf[:3,:3])
 if smooth:n=norm[ix.ravel()]
 else:
  n=np.empty((len(ix),3),'f');m.loop_triangles.foreach_get('normal',n.ravel());n=n.repeat(3,0)
 return np.c_[vs[ix.ravel()],n,colors[ids].repeat(3,0)].astype('f')
def simplify(ar,step):
 v=ar[:,:3]
 # Weld within a cell, drop degenerate triangles, retain original per-corner smooth normals
 xyz=np.floor(v/step+.5).astype('i')
 key=xyz[:,0]*1000000+xyz[:,1]*1000+xyz[:,2]
 keys,inv=np.unique(key,return_inverse=True);inv=inv.ravel()
 pos=np.stack([np.bincount(inv,weights=q)/np.bincount(inv) for q in v.T],1)
 i,j,k=inv.reshape(-1,3).T
 good=(i!=j)&(i!=k)&(j!=k)
 a=ar.copy();a[:,:3]=pos[inv]
 return a.reshape(-1,27)[good].reshape(-1,9)
for o in D.scenes['Review | founder'].objects:
 if o.type!='MESH':continue
 key='vault' if o.name.startswith('01') else 'thorax' if o.name.startswith('02') else 'locks' if 'curtain' in o.name else 'mask'
 a=get(o)
 print(key,o.name,len(a),a[:,:3].min(0),a[:,:3].max(0),a[:,6:].max(0),flush=True)
 meshes[key]=np.concatenate([meshes[key],a]) if key in meshes else a
for o in D.scenes['Review | anatomy'].objects:
 if o.type!='MESH':continue
 key=o.name.split('| ')[-1].split()[0]
 if key in ['leg','arm']:key+=o.name.split()[-1]
 if key=='fascia':key='torso'
 a=get(o);meshes[key]=np.concatenate([meshes[key],a]) if key in meshes else a
 print(key,len(a),a[:,:3].min(0),a[:,:3].max(0))
for key in ['torso','cranium','arm-1','arm1','leg-1','leg1']:
 for i,step in enumerate([.38,.96,1.85]):
  meshes[key+'_'+str(i+1)]=simplify(meshes[key],step)
 print(key,[len(meshes[key+'_'+str(i+1)])//3 for i in range(3)])
for j in range(6):
 o=D.objects['Liberio • Tenement %02d'%j]
 clone=o.copy();clone.location=(0,0,0);clone.rotation_euler=(0,0,0);clone.scale=(1,1,1)
 a=get(clone,False);meshes['villa'+str(j)]=a
 print('villa',j,len(a),a[:,:3].min(0),a[:,:3].max(0))
 bpy.data.objects.remove(clone,do_unlink=True)
np.savez(out/'review-geometry.npz',**meshes)
