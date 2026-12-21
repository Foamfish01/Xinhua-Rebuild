import bpy as B
from pathlib import Path
from mathutils import Vector,Matrix
import math
p=Path(__file__).resolve().parents[1]/'build'/'v5'
B.context.preferences.filepaths.save_version=0
def verify(file):
 B.ops.wm.open_mainfile(filepath=str(file))
 S=B.context.scene
 mesh=[o for o in S.objects if o.type=='MESH']
 assert mesh and not [i.name for i in B.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
 assert all(not ob.data.validate() for ob in mesh)
 print(file.name,len(mesh),'meshes',sum(len(o.data.vertices) for o in mesh),'vertices',len([o for o in S.objects if o.type=='CAMERA']),'cameras')
 return S

s=verify(p/'XinhuaCampus.blend')
B.context.view_layer.update()
dg=B.context.evaluated_depsgraph_get()
a=math.atan2(.605,.796)
ex=Vector((math.cos(a),math.sin(a),0))
ey=Vector((-math.sin(a),math.cos(a),0))
up=Vector((0,0,1))
def point(x,y,z):return Vector((-14.93,-102,z))+x*ex+y*ey
def cast(x,y,z,dir,d):
 start=point(x,y,z)
 hit,loc,norm,idx,ob,M=s.ray_cast(dg,start,dir,distance=d)
 return (ob.name,round((loc-start).length,3)) if hit else None
entry=[cast(-4.,62.08+j*.45,z,ex,98.) for z in [1.65,3.7,4.8] for j in range(-6,7)]
lane=[cast(30.13+j*.37,62.08,z,-ey,39.03) for z in [.22,1.65,2.36,3.6] for j in range(-3,4)]
walk=[cast(-4,62.08+j*.37,z,ex,34.13) for z in [.22,1.65,2.36] for j in range(-3,4)]
sky=[cast(x,y,1.6,up,65.) for x in (18.7,22.8,26.8,31.31,35.9) for y in (20.18,23.51,27.15,31.21,36.)]
above=[cast(x,y,1.6,up,11) for x in (28.55,30.13,34.91,36.7) for y in (40.3,43.41,46.9,51.33)]
ground=[cast(30.13,62.08-j*.8,1.6,-up,3.5) for j in range(50)]
for n,ls in [('Gate axis',entry),('Gate to turn',walk),('Right turn to courtyard',lane),('Courtyard sky',sky)]:
 bad=[(i,x) for i,x in enumerate(ls) if x]
 print(n,'obstructed',len(bad),'of',len(ls),bad[:3])
print('Floor samples',len(ground),[q for q in ground if q is None or abs(q[1]-1.6)>.125][:3])
print('Ceiling',len(above),[q for q in above if q is None or not 2.75<q[1]<3.62][:4])
assert not any(entry+lane+walk+sky)
assert all(g and abs(g[1]-1.6)<.125 for g in ground)
assert all(g and 2.75<g[1]<3.62 for g in above)
for name in ['Grandstand','Gym | concave','Gym | three','Fan | radial','Lab | courtyard','Lab | split','Xinhua | west','Portal | stone','Shenggong | stepped','Fan | opposing','Gate roof | laminated','Fan | glazed skybridge','Court | arc wall','Arcade | split','Street | courtyard','Rear and west','Shenggong | rear fired brick']:
 assert any(o.name.startswith(name) for o in s.objects),name
for name in ['Tree study','Court | layered foliage','Street plane tree']:
 ob=next(x for x in s.objects if x.name.startswith(name))
 assert max((ob.matrix_world@v.co).x for v in ob.data.vertices)<45,name
cams=[o for o in s.objects if o.type=='CAMERA']
assert len(cams)==31,len(cams)
mesh=[o for o in s.objects if o.type=='MESH' and o.name!='Plinth']
assert all(o.data.uv_layers.get('Surface_metres') is not None for o in mesh)
print('UV checked:',len(mesh),'objects. Materials:',len(set(m.name for o in mesh for m in o.data.materials)))
import json
cc={}
for o in cams:
 m=o.matrix_world
 R=m.to_quaternion()
 cc[int(o.name[:2])]=dict(name=o.name,pos=list(m.translation),up=list(R@Vector((0,1,0))),fwd=list(R@Vector((0,0,-1))),hf=math.degrees(2*math.atan(18/o.data.lens)),ortho=o.data.ortho_scale if o.data.type=='ORTHO' else 0)
(p.parent.parent/'tools'/'cams5.json').write_text(json.dumps(cc,ensure_ascii=False,indent=2),encoding='utf8')
print('V5 VALIDATED')
