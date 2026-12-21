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
# Make a separate, centered and editable copy of the revised brick building
tr=Matrix.Translation(Vector((-16.37,26.72,.029)))@Matrix.Rotation(math.pi+math.atan2(9.17,33.06),4,'Z')
for o in list(s.objects):
 if (o.type=='LIGHT' and o.name=='September') or o.name=='Plinth':continue
 if o.type=='MESH' and any(g.name[:2] in ('01','02','03') for g in o.users_collection):
  o.matrix_world=tr.inverted()@o.matrix_world
 else:B.data.objects.remove(o,do_unlink=True)
for g in list(B.data.collections):
 if not g.objects:B.data.collections.remove(g)
B.data.objects['Plinth'].location.z=.99
s.name='圣功楼 | 立面细部 v5'
c=B.data.cameras.new('立面');cam=B.data.objects.new('圣功楼外阶',c);s.collection.objects.link(cam)
cam.location=(28.2,-36.1,8.7);cam.rotation_euler=(Vector((0,0,7.5))-cam.location).to_track_quat('-Z','Y').to_euler()
c.lens=28;s.camera=cam;s.render.resolution_x=1600;s.render.resolution_y=920
B.data.objects['September'].rotation_euler=Vector((-.44,.84,-.67)).to_track_quat('-Z','Y').to_euler()
s.render.filepath='//renders/Shenggong-study.png'
for screen in B.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
B.context.view_layer.update()
B.ops.wm.save_as_mainfile(filepath=str(p/'Shenggong.blend'),compress=True)
s=verify(p/'Shenggong.blend')
assert abs(B.data.objects['East end / solid brick'].matrix_world.translation.x)<.01
B.ops.object.select_all(action='DESELECT')
for ob in s.objects:
 if ob.type=='MESH' and ob.name!='Plinth':ob.select_set(True)
B.ops.export_scene.fbx(filepath=str(p.parent.parent/'tools'/'stage5'/'Shenggong.fbx'),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,bake_anim=False,mesh_smooth_type='OFF',use_custom_props=True,add_leaf_bones=False)
print('V5 DETAIL VALIDATED')
s.render.filepath=str(p/'Shenggong-study.png')
s.cycles.samples=15
B.ops.render.render(write_still=True)
