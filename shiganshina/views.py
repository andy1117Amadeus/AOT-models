import bpy,sys,os,math
from mathutils import Vector
sc=bpy.context.scene
home=os.path.dirname(os.path.abspath(__file__))
def cam(tag,desc,eye,tar,mm):
 d=bpy.data.cameras.new(desc)
 o=bpy.data.objects.new(tag+' | '+desc,d)
 bpy.data.collections['Cameras'].objects.link(o)
 o.location=eye; o.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 d.lens=mm; d.clip_end=30000;d.clip_start=.2;d.display_size=2
 return o
def cameras():
 sc.camera=cam('A','District from the south west',(-358,-793,704),(5,-12,9),33.5)
 cam('B','Eastern canal',(186,-268,62),(145,-84,12),30)
 cam('C','Gate of the vanguard',(-22,-430,6),(0,-331,25),27)
 cam('D','Over the tiles',(-102,-268,35),(30,-155,26),29)
 cam('E','From the rampart',(150,-282,65),(65,-95,23),25)
 cam('F','The river port',(210,-215,5.7),(217,-147,5.8),29)
 cam('G','On the southern wall',(-90,-313,57),(5,-205,29),29)
 cam('H','Fountain court',(-54,-179,4),(11,-160,28),19)
 cam('J','Birds over the canal',(292,-518,251),(72,-35,14),33)
 cam('K','Cathedral close',(-96,-243,39),(24,-152,24),35)
 cam('L','East gate overlook',(205,-347,104),(98,-64,29),31)
 cam('M','The long watch',(446,-785,748),(0,18,9),36)
 cam('N','Evening bells',(-54,-179,20),(16,-160,31),19)
 cam('P','View from the south',(-48,-415,125),(3,-133,17),33)
 cam('Q','The outer ward',(157,-286,61),(63,-40,17),28)
 cam('R','Bell tower and canal',(206,-355,101),(89,-79,27),30)
 cam('S','Looking down the river',(224,-219,52),(180,-12,19),31)
 cam('T','The north ward',(159,254,100),(9,-65,6),32)
 cam('U','South wall panorama',(190,-331,96),(86,-56,26),29)
 cam('V','District survey',(-274,-772,788),(0,-9,11),34)
 sc.render.resolution_percentage=100;sc.render.resolution_x=1920;sc.render.resolution_y=1080
 sc.view_settings.exposure=-3.25
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.filepath='//renders/district.png'
 sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.cycles.device='GPU'
 sc.render.use_persistent_data=False
def render():
 a=sys.argv[sys.argv.index('--')+1:]
 if not a:return
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 print('GPU',[(d.name,d.use) for d in prefs.devices],flush=True)
 sc.cycles.denoiser='OPTIX';sc.cycles.device='GPU';sc.cycles.samples=int(a[2]);sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_x=int(a[1]);sc.render.resolution_y=int(a[1])*9//16
 sc.render.use_persistent_data=True
 for tag in a[0]:
  sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(('CAM '+tag+' ') if tag.isdigit() else tag+' |'))
  sc.render.filepath=os.path.join(home,a[3]+tag+'.png')
  bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 if not any(o.name.startswith('A |') for o in sc.objects):cameras()
 render()
