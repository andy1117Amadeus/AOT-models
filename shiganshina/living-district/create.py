import bpy,os,sys,time
home=os.path.dirname(os.path.abspath(__file__))
os.chdir(home)
sys.path.insert(0,home)
args=sys.argv[sys.argv.index('--')+1:]
def runfile(file):
 with open(file,encoding='utf-8-sig') as f:exec(compile(f.read(),file,'exec'),globals())
runfile('base.py')
runfile('water.py')
if not args[0].startswith('wet'):
 runfile('people.py')
 runfile('carriage.py')
 runfile('routes.py')
if args[0]=='save':
 runfile('cameras.py')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(home,'shiganshina-motion.blend'),compress=True)
else:
 runfile('render_life.py')
