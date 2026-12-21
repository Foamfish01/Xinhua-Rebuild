import bpy as B
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for n,num in [('XinhuaCampus',2224388),('Shenggong',1035042)]:
 B.ops.wm.open_mainfile(filepath=str(root/'Blender'/(n+'.blend')))
 S=B.context.scene
 assert sum(len(o.data.vertices) for o in S.objects if o.type=='MESH')==num
 assert not [o for o in S.objects if o.type=='MESH' and o.data.validate()]
 print(n, 'OK',num)
