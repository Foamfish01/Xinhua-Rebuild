"""Camera path from walk5.py, in Blender coordinates at time t (seconds)."""
import math
from mathutils import Vector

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
