import bpy,math
from math import radians
sc=bpy.context.scene
def look():
 sc.view_settings.exposure=-3.79
 sky=next(n for n in sc.world.node_tree.nodes if n.type=='TEX_SKY')
 sky.sun_rotation=radians(136);sky.sun_elevation=radians(39);sky.sun_size=radians(1.8)
 for n in sc.world.node_tree.nodes:
  if n.type=='VECT_MATH' and n.operation=='DOT_PRODUCT':n.inputs[1].default_value=(math.sin(sky.sun_rotation)*math.cos(sky.sun_elevation),math.cos(sky.sun_rotation)*math.cos(sky.sun_elevation),math.sin(sky.sun_elevation))
 ng=sc.compositing_node_group
 for n in ng.nodes:
  if n.type=='RGB':n.outputs[0].default_value=(2.12,3.64,5.85,1)
  if n.type=='MATH' and n.operation=='DIVIDE' and n.inputs[1].default_value==-5200:n.inputs[1].default_value=-3720
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  t=m.node_tree;bs=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if bs==None:continue
  c=bs.inputs['Base Color']
  if m.name in ('Canal water','Fountain water'):
   for l in list(c.links):t.links.remove(l)
   c.default_value=(.039,.178,.183,1);bs.inputs['Roughness'].default_value=.145
   bs.inputs['Emission Color'].default_value=(.02,.175,.225,1);bs.inputs['Emission Strength'].default_value=.73
  if not c.is_linked:continue
  def multiply(rgb,strength=1):
   old=c.links[0].from_socket
   mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=strength
   mix.location=(bs.location.x-235,bs.location.y+460)
   t.links.new(old,mix.inputs[1])
   if isinstance(rgb,tuple):mix.inputs[2].default_value=rgb
   else:t.links.new(rgb,mix.inputs[2])
   t.links.new(mix.outputs[0],c)
  def variation(scale,lo,hi,colors):
   tc=t.nodes.new('ShaderNodeTexCoord');tc.location=(bs.location.x-1080,bs.location.y+780)
   tex=t.nodes.new('ShaderNodeTexNoise');tex.location=(bs.location.x-845,bs.location.y+780)
   tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=6;tex.inputs['Roughness'].default_value=.69
   t.links.new(tc.outputs['Object'],tex.inputs[0])
   ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(bs.location.x-590,bs.location.y+780)
   for e,p,col in zip(ramp.color_ramp.elements,(lo,hi),colors):e.position=p;e.color=col
   t.links.new(tex.outputs['Fac'],ramp.inputs[0])
   return ramp.outputs[0]
  if m.name.startswith(('Clay tile','Ridge tiles')):
   multiply(variation(.118,.365,.61,[(.29,.41,.49,1),(.89,.94,.86,1)]))
   hsv=t.nodes.new('ShaderNodeHueSaturation');hsv.location=(bs.location.x-220,bs.location.y+730)
   hsv.inputs['Saturation'].default_value=.75;hsv.inputs['Value'].default_value=.66
   t.links.new(c.links[0].from_socket,hsv.inputs['Color']);t.links.new(hsv.outputs[0],c)
   bs.inputs['Specular IOR Level'].default_value=.16
  elif m.name.startswith('Colossal ashlar'):
   multiply(variation(.095,.394,.565,[(.59,.61,.62,1),(1.09,1.12,1.13,1)]))
  elif m.name=='Fields':multiply((.53,.72,.59,1))
  elif m.name.startswith('Suevite'):multiply((1.18,1.15,1.06,1))

