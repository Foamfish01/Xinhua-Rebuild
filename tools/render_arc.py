"""Generate the Arc panoramas and the matching place cards. No source scene writes."""
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
test='--test' in args
dest=root/'build'/'test' if test else root/'web'
for d in ('art','world'):(dest/d).mkdir(parents=True,exist_ok=True)
spots=json.loads((root/'web'/'places.json').read_text(encoding='utf8'))
src=root/'Blender/Arc/XinhuaCampus-Arc.blend'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
if '--oneapi' in args:
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='ONEAPI'
 prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='ONEAPI'
 if any(d.use for d in prefs.devices):s.cycles.device='GPU'
s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.055
s.render.image_settings.file_format='JPEG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.quality=92
s.render.film_transparent=False
s.render.use_compositing=False
data=bpy.data.cameras.new('Arc panorama')
c=bpy.data.objects.new('Arc panorama',data)
s.collection.objects.link(c)
s.camera=c
data.clip_start=.045
data.clip_end=1700
data.sensor_width=36
labels=[i for i in args if not i.startswith('--')]
def render(mode,name,w,h,samples):
 s.render.resolution_x=w
 s.render.resolution_y=h
 s.cycles.samples=samples
 target=dest/mode/(name+'.jpg') if mode else root/'build'/'sky.jpg'
 print('RENDER',mode,name,w,s.cycles.device,flush=True)
 s.render.filepath=str(target)
 bpy.ops.render.render(write_still=True)

def walk():
 sys.path.insert(0,str(root/'tools'))
 from walk_path import follow
 frames=root/'build'/'arc-walk'
 frames.mkdir(parents=True,exist_ok=True)
 data.type='PERSP'
 data.lens=20
 data.sensor_fit='HORIZONTAL'
 c.rotation_mode='QUATERNION'
 s.render.resolution_x=960
 s.render.resolution_y=540
 s.render.image_settings.file_format='PNG'
 s.render.image_settings.compression=10
 s.render.use_motion_blur=False
 s.cycles.max_bounces=2
 s.cycles.samples=2
 s.cycles.seed=11
 for i in range(552):
  target=frames/f'{i+1:04}.png'
  if '--continue-walk' in args and target.exists() and target.stat().st_size>9999:continue
  position,direction=follow(i/24)
  c.location=position
  c.rotation_quaternion=direction.to_track_quat('-Z','Y')
  s.render.filepath=str(target)
  bpy.ops.render.render(write_still=True)

if '--walk' in args:
 walk()
else:
 for p in spots:
  key=p['id']
  if labels and key not in labels:continue
  c.location=p['eye']
  if '--world-only' not in args:
   data.type='PERSP'
   data.lens={'sidegate':32,'roadbend':29,'historic':26}.get(key,21)
   c.rotation_euler=(Vector(p['look'])-Vector(p['eye'])).to_track_quat('-Z','Y').to_euler()
   render('art',key,640,400,2 if test else 5)
  if '--cards-only' not in args:
   data.type='PANO'
   data.panorama_type='EQUIRECTANGULAR'
   c.rotation_euler=(math.pi/2,0,0)
   w=1280 if test else 4096
   render('world',key,w,w//2,2 if test else 8)
 if labels==['sky'] or (not labels and '--cards-only' not in args):
  for o in s.objects:
   if o.type=='MESH':o.hide_render=True
  c.location=(0,0,160)
  c.rotation_euler=(math.pi/2,0,0)
  data.type='PANO'
  data.panorama_type='EQUIRECTANGULAR'
  render('','sky',2048,1024,3)
