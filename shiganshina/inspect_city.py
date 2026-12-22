import bpy,os
s=bpy.context.scene
print('info',bpy.app.version_string,s.camera,s.view_settings.exposure,s.cycles.samples,len(bpy.data.objects),len(bpy.data.actions),len(bpy.data.libraries))
for o in s.objects:
 if not o.name.startswith('House '):
  print(o.name,*[tuple(round(i,2) for i in t) for t in (o.location,o.dimensions)], [(m.name,m.type) for m in o.modifiers], o.hide_render)
  if o.type=='LIGHT':print('sun',o.rotation_euler[:],o.data.color[:],o.data.energy)
print('MATS',[m.name for m in bpy.data.materials])
print('files',[i.name for i in bpy.data.images if not i.packed_file])
for n in ('Giant wall','Houses far','Houses street','Canal','Church','Market square'):
 o=bpy.data.objects[n]
 print(n,[(i,m.name) for i,m in enumerate(o.data.materials)])
print('world',[(n.name,getattr(n,'sun_elevation',None),getattr(n,'sun_rotation',None)) for n in s.world.node_tree.nodes if n.type=='TEX_SKY'])
