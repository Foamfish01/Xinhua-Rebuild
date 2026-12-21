"""Prepare a redistributable .blend copy. Run only on the release checkout."""
import bpy as B
from pathlib import Path
root=Path(__file__).resolve().parents[1]
B.context.preferences.filepaths.save_version=0
for name in ['XinhuaCampus','Shenggong']:
 path=root/'Blender'/(name+'.blend')
 B.ops.wm.open_mainfile(filepath=str(path))
 for w in B.data.scenes:
  w.render.filepath='//renders/'+name+'/'
 for f in list(B.data.fonts):
  if f.filepath and not f.users:B.data.fonts.remove(f,do_unlink=True)
 for scr in B.data.screens:
  for a in scr.areas:
   if a.type=='FILE_BROWSER' and a.spaces.active.params:
    a.spaces.active.params.directory=b'//'
 for t in list(B.data.texts):
  B.data.texts.remove(t)
 assert not [p for p in B.utils.blend_paths(absolute=False,packed=True,local=True) if p and not p.startswith('//')],B.utils.blend_paths(absolute=False,packed=True,local=True)
 assert not B.data.libraries
 B.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 B.ops.wm.open_mainfile(filepath=str(path))
 print(name,sum(len(ob.data.vertices) for ob in B.context.scene.objects if ob.type=='MESH'),[s.name for s in B.data.scenes])
