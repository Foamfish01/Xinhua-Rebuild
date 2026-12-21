"""Render spherical views using the campus .blend. Blender 5.3 background script."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
small='--test' in args
width=1280 if small else 4096
base=(root/'build'/'test') if small else (root/'web'/'world')
base.mkdir(parents=True,exist_ok=True)
spots=json.loads((root/'web'/'places.json').read_text(encoding='utf8'))
bpy.ops.wm.open_mainfile(filepath=str(root/'Blender'/'XinhuaCampus.blend'))
s=bpy.context.scene
s.render.resolution_percentage=100
s.render.resolution_x=width
s.render.resolution_y=width//2
s.render.use_persistent_data=True
s.cycles.samples=3 if small else 10
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.045
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=90 if small else 93
s.view_settings.exposure=.36
s.render.film_transparent=False
sun=bpy.data.objects['September']
sun.data.energy=4.38;sun.data.angle=.091
sun.data.color=(1,.91,.80)
data=bpy.data.cameras.new('Tour');c=bpy.data.objects.new('Tour',data)
s.collection.objects.link(c);s.camera=c;data.type='PANO';data.panorama_type='EQUIRECTANGULAR'
data.clip_start=.045;data.clip_end=1700
# A cooler high sky with a pale horizon, visible only to the viewing camera.
world=s.world.node_tree; l=world.links.new
def node(t):return world.nodes.new('ShaderNode'+t)
def connect(inp,out):l(inp,out)
tex=node('TexCoord'); sep=node('SeparateXYZ'); l(tex.outputs['Generated'],sep.inputs[0])
grad=node('ValToRGB');a,b=grad.color_ramp.elements
a.position=0.;a.color=(1.16,1.48,1.71,1)
b.position=.85;b.color=(.073,.29,.646,1)
k=grad.color_ramp.elements.new(.35);k.color=(.236,.625,1.16,1)
l(sep.outputs[2],grad.inputs[0])
noise=node('TexNoise');noise.inputs['Scale'].default_value=4.2;noise.inputs['Detail'].default_value=6
noise.inputs['Roughness'].default_value=.61
mul=node('VectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1.32,1.15,3.78);l(tex.outputs['Generated'],mul.inputs[0]);l(mul.outputs[0],noise.inputs[0])
whites=node('ValToRGB');a,b=whites.color_ramp.elements
a.position=.538;b.position=.715;b.color=(.81,.81,.81,1);l(noise.outputs['Fac'],whites.inputs[0])
mix=node('MixRGB');l(whites.outputs[0],mix.inputs[0]);l(grad.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(1.82,1.99,2.1,1)
sky=node('Background');l(mix.outputs[0],sky.inputs[0]);sky.inputs[1].default_value=.84
combined=node('MixShader');l(node('LightPath').outputs[0],combined.inputs[0]);l(world.nodes.get('Background').outputs[0],combined.inputs[1]);l(sky.outputs[0],combined.inputs[2])
out=next(n for n in world.nodes if n.type=='OUTPUT_WORLD');l(combined.outputs[0],out.inputs[0])
labels=[i for i in args if not i.startswith('--')]
if labels == ['sky']:
 # Same visible sky as the panoramas. No city silhouettes on the horizon.
 for o in s.objects:
  if o.type=='MESH':o.hide_render=True
 c.location=(0,0,160)
 c.rotation_euler=(math.pi/2,0,0)
 s.render.resolution_x=2048;s.render.resolution_y=1024
 s.cycles.samples=3
 s.render.filepath=str(root/'build'/'sky.jpg')
 bpy.ops.render.render(write_still=True)
for pt in spots:
 uid=pt['id']
 if labels and uid not in labels:continue
 c.location=pt['eye'];c.rotation_euler=(math.pi/2,0,0)
 v={'gate':(.36,.86,-.91),'bird':(-.56,-.82,-1.10),'xinhua':(-.64,-.8,-1.14),'historic':(.23,-.68,-.84),'arcade':(-.53,-.47,-1.17),'court':(.22,-.49,-1.3),'lab':(-.44,-.8,-1.03)}.get(uid,(-.57,-.76,-1.04))
 sun.rotation_euler=Vector(v).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(base/(uid+'.jpg'))
 bpy.ops.render.render(write_still=True)
