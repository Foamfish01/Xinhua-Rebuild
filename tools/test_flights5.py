import bpy as B
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent.parent/'build'/'v5'
B.ops.wm.open_mainfile(filepath=str(out/'Shenggong.blend'))
S=B.context.scene
B.context.view_layer.update()
dg=B.context.evaluated_depsgraph_get()
def depth(x,y):
 h,p,n,i,o,m=S.ray_cast(dg,Vector((x,y,3.7)),Vector((0,0,-1)),distance=4)
 assert h,('no tread',x,y)
 return p.z
probes=0
for y in [-2.68,-1.83,-.86]:
 a=[depth(10.227+(i+.5)*.352,y) for i in range(10)]
 b=[depth(13.747+x,y) for x in [.25,.61,1.04,1.59,1.958]]
 c=[depth(15.847+(i+.5)*.352,y) for i in range(6)]
 print('profile',y,[round(j,3) for j in a+b+c])
 assert max(abs(h-(16-i)*.144) for i,h in enumerate(a+c))<.022
 assert max(abs(h-.864) for h in b)<.022
 probes+=len(a+b+c)
print('Checked',probes,'positions: upper flight, intermediate landing, lower flight')
