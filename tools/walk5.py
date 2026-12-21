import bpy as B, math
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
out=base.parent/'build'/'v5'
file=out/'XinhuaCampus.blend'
B.context.preferences.filepaths.save_version=0
B.ops.wm.open_mainfile(filepath=str(file))
s=B.context.scene
assert not any(t.name.startswith('漫游') for t in B.data.scenes)
B.context.view_layer.update()
dg=B.context.evaluated_depsgraph_get()
a=math.atan2(.605,.796)
ex=Vector((math.cos(a),math.sin(a),0))
ey=Vector((-math.sin(a),math.cos(a),0))
up=Vector((0,0,1))
def point(x,y,z):return Vector((-14.93,-102,z))+x*ex+y*ey
def smooth(a,b,t):
 t=max(0,min(1,(t-a)/(b-a)))
 return t*t*(3-2*t)
def follow(t):
 d=67.94*(t/23-.035*math.sin(t/23*math.pi*2))
 t0=min(math.pi/2,max(0,(d-30.13)/6))
 x=-6+min(d,30.13)+6*math.sin(t0)-2.82*smooth(52,67.94,d)
 y=56.08+6*math.cos(t0)-max(0,d-30.13-math.pi*3)
 yaw=-math.pi*.5*smooth(25.1,44.1,d)-.206*smooth(42.5,55,d)+.112*smooth(59,67.94,d)
 pitch=math.radians(7.0-4.5*smooth(0,13,d)+3.7*smooth(21,31,d)-3.6*smooth(35,44,d)+11.7*smooth(50,67.94,d))
 v=(ex*math.cos(yaw)+ey*math.sin(yaw))*math.cos(pitch)+up*math.sin(pitch)
 return point(x,y,1.68),v
walk=s.copy();walk.use_fake_user=True;walk.name='漫游 | 正门右转进天井'
data=B.data.cameras.new('步行视角');cam=B.data.objects.new('31 门内右转 · 23 秒连续镜头',data);walk.collection.objects.link(cam)
walk.camera=cam;cam.rotation_mode='QUATERNION'
data.lens=20.;data.sensor_fit='HORIZONTAL';data.sensor_width=36.;data.clip_start=.054;data.clip_end=750
walk.render.fps=24;walk.frame_start=1;walk.frame_end=553
walk.render.resolution_x=1920;walk.render.resolution_y=1080
walk.render.filepath='//walk/Frame_'
walk.cycles.samples=12
walk['路线']='选择相机视图后按空格播放。全程视点高 1.68 米，转角与速度为演示设定。'
prev=None;count=0
for i in range(553):
 pos,vec=follow(i/24)
 if prev is not None:
  path=pos-prev
  for pad in (-.28,0,.28):
   side=path.normalized().cross(up)*pad
   for z in (.27,1.05,1.68,2.02):
    hit,p,n,k,o,m=s.ray_cast(dg,prev+side+up*(z-1.68),path.normalized(),distance=path.length+.005)
    assert not hit,(i,o.name if hit else '')
    count+=1
 prev=pos
 cam.location=pos;cam.rotation_quaternion=vec.to_track_quat('-Z','Y')
 cam.keyframe_insert(data_path='location',frame=i+1)
 cam.keyframe_insert(data_path='rotation_quaternion',frame=i+1)
for frame,name in [(1,'正门'),(195,'开始右转'),(331,'架空层'),(477,'天井'),(553,'教学楼入口')]:
 walk.timeline_markers.new(name,frame=frame)
walk.frame_set(1)
B.context.window.scene=s
B.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
B.ops.wm.open_mainfile(filepath=str(file))
w=next(scene for scene in B.data.scenes if scene.name.startswith('漫游'))
assert w.camera and w.camera.animation_data and len(w.objects)>70
B.context.window.scene=w
for frame in (1,150,272,330,494,553):
 w.frame_set(frame);B.context.view_layer.update()
 print(frame, w.camera.location,follow((frame-1)/24)[0])
 assert (w.camera.location-follow((frame-1)/24)[0]).length<.003
print('WALK V5 verified',count,'clear segments and',w.frame_end,'camera frames',len(w.objects),'objects')
