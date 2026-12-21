from pathlib import Path
import bpy as B, math, json
from mathutils import Matrix,Vector
base=Path(__file__).resolve().parent
out=base.parent/'build'/'v5'
B.ops.wm.open_mainfile(filepath=str(out/'XinhuaCampus.blend'))
s=B.context.scene
a=math.atan2(.605,.796)
rot=Matrix.Rotation(a,3,'Z')
sun=B.data.objects['September']
sun.data.energy=2.15;sun.data.angle=.47
sun.rotation_euler=Vector((-.74,.25,-1.21)).to_track_quat('-Z','Y').to_euler()
for n,d in json.loads((base/'ground5.json').read_text(encoding='utf8')).items():
 data=B.data.cameras.new(n)
 obj=B.data.objects.new(n,data);s.collection.objects.link(obj)
 x,y,z=d['basis'];obj.rotation_mode='QUATERNION'
 obj.rotation_quaternion=(rot@Matrix([x,y,[-k for k in z]]).transposed()).to_quaternion()
 obj.location=rot@Vector(d['cam'][:3])+Vector((-14.93,-102,0))
 data.lens=d['lens'];data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.clip_end=500
 s.camera=obj;s.cycles.samples=9;s.view_settings.exposure=.62
 s.render.resolution_x=d['w']*2;s.render.resolution_y=d['h']*2
 s.render.filepath=str(out/(n+'.png'))
 B.ops.render.render(write_still=True)
