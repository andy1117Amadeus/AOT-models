import bpy,numpy as np,collections
from mathutils import Vector
D=bpy.data;S=bpy.context.scene
print('LIGHT',[(o.name,o.data.energy,tuple(o.rotation_euler),tuple(o.data.color)) for o in S.objects if o.type=='LIGHT'][:8])
print("WORLD",[(o.name,o.type) for o in S.world.node_tree.nodes][:30])
print('LAYERS',[(c.name,len(c.objects)) for c in D.collections if len(c.objects)>1][:55])
seen=set()
for o in S.objects:
 if o.type!='MESH' or o.data.name in seen or o.hide_render:continue
 seen.add(o.data.name)
 xy=np.array([list(o.matrix_world@Vector(q)) for q in o.bound_box])
 print('OBJ',o.name,'|',o.data.name,'|',len(o.data.polygons),'|',xy.min(0).round(1),xy.max(0).round(1),'|',[m.name for m in o.data.materials if m][:5])
for m in D.materials:
 print("MAT",m.name,np.array(m.diffuse_color[:3]).round(3),[(n.name,n.image.name) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image][:3] if m.node_tree else '')
