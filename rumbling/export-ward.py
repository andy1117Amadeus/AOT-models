"""Pull named meshes from the owner's refined Shiganshina into the film's coordinates."""
import bpy, numpy as np, os
from pathlib import Path
base=Path(__file__).resolve().parent/'district-cut'
base.mkdir(exist_ok=True)
D=bpy.data
# Rendering uses a local coordinate frame looking south through the arch.
def triangles(o):
 m=o.data;m.calc_loop_triangles()
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
 mi=np.empty(len(ix),'i');m.loop_triangles.foreach_get('material_index',mi)
 xf=np.asarray(o.matrix_world,dtype='f')
 v=(v@xf[:3,:3].T+xf[:3,3])*np.array([-1,-1,1],'f')-[0.,330.,0.]
 rgb=np.array([list(a.diffuse_color[:3]) if a else [.2]*3 for a in m.materials],'f')**.72
 for j,ma in enumerate(m.materials):
  if not ma:continue
  if 'Glass' in ma.name:rgb[j]=[.028,.05,.088]
  if 'Colossal' in ma.name:rgb[j]*=1.35
  if 'Brick  /' in ma.name:rgb[j]*=1.6
  if 'Tile' in ma.name:rgb[j]*=[1.19,1.05,1.]
 return v[ix].astype('f'),rgb[mi]
def face(p):
 n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(n,axis=1)
 return n/np.maximum(a[:,None],1.e-9),a
def wallcells(p,c):
 # Bisect long triangles before assigning the stone, tower and rail faces to moving sections.
 for _ in range(12):
  dd=((p-np.roll(p,-1,axis=1))**2).sum(axis=2)
  split=dd.max(1)>2.2**2
  if not split.any():break
  j=dd[split].argmax(1)
  q=p[split][np.arange(len(j))[:,None],(j[:,None]+np.arange(3))%3]
  mid=(q[:,0]+q[:,1])*.5
  p=np.concatenate([p[~split],np.stack([q[:,0],mid,q[:,2]],1),np.stack([mid,q[:,1],q[:,2]],1)])
  c=np.concatenate([c[~split],c[split],c[split]])
 return p,c
names=['Giant wall','Guardhouses','Outer gate','South |','Southern arch','Southern approach','Southern lock']
ward=['House ','Houses far','Houses street','Town ground','Church','Clock dial','Lighter ','Belfry','Nave ','Yard walls','Market square','Props','Spring ','Stair lantern','Canal']
files={k:open(base/(k+'.bin'),'wb') for k in ['bulwark','ward','quarter']}
counts={k:0 for k in files}
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not len(o.data.polygons) or o.hide_render:continue
 wall=o.name.startswith(tuple(names))
 if not wall and not o.name.startswith(tuple(ward)):continue
 p,c=triangles(o)
 if wall:
  ok=(p[:,:,1].mean(1)>-333)
  p,c=wallcells(p[ok],c[ok])
  # Follow the radius of the true wall. One seed per irregular slab.
  x,y,z=p.mean(1).T
  d=np.arctan2(x,y+330)*330
  h=np.floor((z+.71*np.sin(.57*d)+.34*np.sin(1.6*d)) / 3.96)
  u=np.floor((d+.8*np.sin(z*1.35)+.67*np.sin(z*.7)+1.71*(h%2))/4.7)
  phi=(u*4.7+2.35-1.71*(h%2))/330
  pivot=np.stack([330*np.sin(phi),330*np.cos(phi)-330,h*3.96+1.98],1)
  key='bulwark'
 else:
  mid=p.mean(1)
  keep=(mid[:,1]>-334)&(mid[:,1]<10)
  if o.name.startswith('House '):
   n,area=face(p)
   # Cull sub-pixel hardware and tiny bevels. Preserve large surfaces and joinery.
   keep&=(area>.024)|((np.abs(mid[:,0])<50)&(area>.009))
  p,c=p[keep],c[keep]
  key='ward' if o.name.startswith('House ') else 'quarter'
 if len(p)==0:continue
 n,area=face(p)
 attr=np.c_[n,c,pivot] if wall else np.c_[n,c]
 ar=np.concatenate([p,np.broadcast_to(attr[:,None,:],(len(p),3,attr.shape[1]))],2).astype('f')
 ar.tofile(files[key]);counts[key]+=len(p)
 print(key,o.name,len(p),flush=True)
for f in files.values():f.close()
trees=next(o.data for o in bpy.context.scene.objects if o.name.startswith('Lindens'))
np.save(base/'linden-sites.npy',np.array([(-v.co.x,-330-v.co.y,trees.attributes['scl'].data[n].vector.z) for n,v in enumerate(trees.vertices)]))
print('EXPORTED',counts,flush=True)
img=D.images['Diffuse_4k.jpg']
w,h=img.size
pix=np.empty(w*h*4,dtype='f');img.pixels.foreach_get(pix)
lum=pix.reshape(h,w,4)[:,:,1]
np.save(base/'ashlar.npy',np.clip((lum-lum.mean())/max(lum.std(),.001)*40+128,0,255).astype('u1'))
print('PACKED LIMESTONE',w,h,lum.mean(),lum.std())
