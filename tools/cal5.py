from pathlib import Path
import bpy as B, json,math
from mathutils import Matrix,Vector
lab=Path(__file__).parent
views={'Gate':5,'Entry':8,'High':9,'Fan':6,'Gym':4,'Reverse':10,'Atrium':13,'Library':14,'Science':15,'Street':16,'Corner':17,'Dome':18,'Wide':19,'North':20,'Red':21,'Vestibule':22,'Drum':23,'BrickCourt':32}
def calibrated(S,n,d):
 a=math.atan2(.605,.796);R=Matrix.Rotation(a,3,'Z')
 cam=next(o for o in S.objects if o.type=='CAMERA' and o.name.startswith('%02d '%views[n]))
 x,y,z=d['basis'];cam.rotation_mode='QUATERNION'
 cam.rotation_quaternion=(R@Matrix([x,y,[-k for k in z]]).transposed()).to_quaternion()
 cam.location=R@Vector(d['cam'][:3])+Vector((-14.93,-102,0))
 cam.data.lens=d['lens'];cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36
 cam.data.shift_x=0;cam.data.shift_y=0
 cam['图像宽高']=str(d['w'])+' / '+str(d['h'])
 return cam
