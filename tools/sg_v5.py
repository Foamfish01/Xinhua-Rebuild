# Xinhua-Rebuild | Architectural study
import bpy as B, math, random, json, sys, os, time
from math import pi,cos,sin,radians,sqrt
from mathutils import Vector, Matrix
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parents[1]
lab=Path(__file__).resolve().parent
out=lab.parent/'build'
fbx=lab/'stage5'
S=B.context.scene
B.ops.wm.read_factory_settings(use_empty=True)
S=B.context.scene
S.name='圣功楼 · 外观研究'
S.render.engine='CYCLES'
S.cycles.samples=12; S.cycles.use_denoising=True
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=3
S.cycles.use_adaptive_sampling=True
S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.threads_mode='FIXED'; S.render.threads=12
S.render.use_persistent_data=True
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.render.film_transparent=False
S.unit_settings.system='METRIC'
B.context.preferences.filepaths.save_version=0
R=random.Random(3301)
rn=R.uniform
pick=R.choice
def col(h):
 h=h.lstrip('#')
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def mat(n,h,rough=.7,metal=.0,grain=0):
 m=B.data.materials.new(n);m.use_nodes=True
 c=col(h);m.diffuse_color=c;m.roughness=rough;m.metallic=metal
 nd=m.node_tree.nodes; link=m.node_tree.links.new
 P=nd.get('Principled BSDF')
 for key,v in [('Base Color',c),('Roughness',rough),('Metallic',metal)]:P.inputs[key].default_value=v
 if grain:
  def node(t,x,y):
   q=nd.new('ShaderNode'+t);q.location=(x,y);return q
  geo=node('NewGeometry',-1130,0)
  def noise(s,x,y):
   n=node('TexNoise',x,y);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=4.2;n.inputs['Roughness'].default_value=.72
   link(geo.outputs['Position'],n.inputs['Vector']);return n
  low=noise(.7,-900,400);high=noise(grain,-900,0)
  mix=node('MixRGB',-630,320);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.7
  link(low.outputs[0],mix.inputs[1]);link(high.outputs[0],mix.inputs[2])
  ramp=node('ValToRGB',-402,325)
  hardfired=n.startswith(('Clay','RedClay'))
  for a,k,v in zip(ramp.color_ramp.elements,[.116,.591],[.24,1.72] if hardfired else [.62,1.48]):
   a.position=k;a.color=tuple(j*v for j in c[:3])+(1.,)
  link(mix.outputs[0],ramp.inputs[0]); link(ramp.outputs[0],P.inputs['Base Color'])
  bump=node('Bump',-292,-95);bump.inputs['Strength'].default_value=.49;bump.inputs['Distance'].default_value=.009
  if hardfired:
   pits=noise(132,-882,-278)
   w=node('MixRGB',-607,-171);w.blend_type='MULTIPLY';w.inputs[0].default_value=.71
   link(high.outputs[0],w.inputs[1]);link(pits.outputs[0],w.inputs[2]);link(w.outputs[0],bump.inputs['Height'])
   bump.inputs['Strength'].default_value=.51;bump.inputs['Distance'].default_value=.0043
   variation=node('MapRange',-305,-527)
   variation.inputs['To Min'].default_value=.48;variation.inputs['To Max'].default_value=.89
   link(pits.outputs[0],variation.inputs['Value']);link(variation.outputs['Result'],P.inputs['Roughness'])
  else:link(high.outputs[0],bump.inputs['Height'])
  link(bump.outputs[0],P.inputs['Normal'])
 return m
def palette(name,seq,rough=.7,grain=0,metal=0):return [mat(name+'_%02d'%i,c,rough,metal,grain) for i,c in enumerate(seq.split())]
brick=palette('Clay','867365 9d877b 766457 665447 836d62 716057 938070 785f50 8f7b6b 746458 5f4d45 9b8579',.83,28)
earth=palette('RedClay','6f4038 814f42 845749 623b31 915e4e 723d31 90574c',.76,26)
brickpool=brick[:10]*4+brick*2+earth[:3]
mortar=mat('Pointing','baa892',.91,65)
rmortar=mat('Step grout','936655',.83,52)
brickcore=mat('Clay blocks','745246',.86,25)
cap=mat('Dressed limestone','c7c1b4',.78,17)
zinc=mat('Zinc capping','868b8f',.38,.4,22)
flash=mat('Window drip','70514a',.46,.27)
seal=mat('Rubber','241d1a',.83)
wood=mat('Oxide lacquer','592a20',.39,.12,35)
wall=mat('Return','4c3327',.8,18)
iron=mat('Steel','363533',.4,.75)
glass=palette('Blue reflective panes','627578 374044 65757a 303b42 4e5459',.234,0,.33)
gold=mat('Brushed copper','ed9c60',.32,.55)
bronze=mat('Cast Bronze','705036',.35,.52)
white=mat('Porcelain','eee4d1',.45)
bg=mat('Dark','1d2023',.84)
tile=palette('Flagstone','bcb2a4 c4bbaf b9b1a5 b7aaa0 c5bcb0 b2aba4',.72,23)
tm=mat('Paving joints','676462',.87,50)
charcoal=mat('Dark granite','635f5b',.65,12)
stem=mat('Trunk','554635',.94,9)
leaf=palette('Leaf','465d22 67823a 809338 96a749 344922 5b732a 829639',.64)
for m in leaf:
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Subsurface Weight'].default_value= .055
dry=palette('Fallen leaf','b2823a 8d5b2b c09951 a58d43 815438',.87)
groups={}
def coll(n):
 if n not in groups:
  g=B.data.collections.new(n);S.collection.children.link(g);groups[n]=g
 return groups[n]
def obj(n,data,group):
 o=B.data.objects.new(n,data);coll(group).objects.link(o);return o
def bevel(o,v):
 if v:
  a=o.modifiers.new('Rounded arris','BEVEL');a.width=v;a.segments=2 if v>.004 else 1;a.limit_method='ANGLE';a.harden_normals=True
 return o
class Batch:
 def __init__(self,n,g,b=0):
  self.n=n;self.g=g;self.b=b;self.v=[];self.f=[];self.ms=[];self.mats={}
 def mesh(self,v,f,m):
  idx=self.mats.setdefault(m,len(self.mats));k=len(self.v)
  self.v.extend(v);self.f.extend([tuple(a+k for a in ff) for ff in f]);self.ms.extend([idx]*len(f))
 def box(self,x,y,z,w,d,h,m,a=0):
  if min(w,d,h)<.0001:return
  c,s=cos(a),sin(a);u,v,t=w*.5,d*.5,h*.5
  xy=[(x+c*i-s*j,y+s*i+c*j) for i,j in ((-u,-v),(u,-v),(u,v),(-u,v))]
  self.mesh([(i,j,z+z0) for z0 in (-t,t) for i,j in xy],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def rod(self,p,t,r,m,k=10,r2=None):
  a,b=Vector(p),Vector(t);rv=(b-a).normalized()
  ax=rv.orthogonal().normalized();ay=rv.cross(ax)
  if r2==None:r2=r
  v=[tuple(center+rad*(ax*cos(2*pi*i/k)+ay*sin(2*pi*i/k))) for center,rad in ((a,r),(b,r2)) for i in range(k)]
  f=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
  self.mesh(v,f+[tuple(reversed(range(k))),tuple(range(k,k*2))],m)
 def done(self):
  if not self.v:return
  d=B.data.meshes.new(self.n);d.from_pydata(self.v,[],self.f)
  for m in self.mats:d.materials.append(m)
  d.polygons.foreach_set('material_index',self.ms);d.update()
  o=obj(self.n,d,self.g);bevel(o,self.b)
  self.v=[];self.f=[];self.ms=[];self.mats={}
  return o
A='01  圣功楼   |   迎院立面'
E='02  入口   |   台阶、雨篷与铜字'
F='03  照片外区域   |   推测性围护结构'
P='04  庭院   |   铺地与树木示意'
L='05  镜头与日照'
H=14.88;W=48.75;D=11.75
def masonry(b,x,y,z,u,h,ang,holes=[],pool=brickpool,bw=.247,bh=.072,depth=.046,rough=.003):
 # Surface faces down local Y. All openings in wall coordinates.
 c,s=cos(ang),sin(ang)
 for row in range(round(h/bh)):
  zz=z+(row+.5)*bh
  cuts=sorted((a,b) for a,b,t,q in holes if t-.0001<zz<q+.0001)
  ix=x
  spans=[]
  for low,high in cuts:
   if low>ix:spans.append((ix,low))
   ix=max(ix,high)
  if ix<x+u:spans.append((ix,x+u))
  for p0,p1 in spans:
   p=p0
   while p<p1-.008:
    unit=bw if row%6 else bw*.5
    shift=(row%2)*.5
    nxt=min(p1,(math.floor((p-x)/unit+shift+.00001)+1-shift)*unit+x)
    if nxt-p<.009:nxt=min(p1,nxt+bw)
    v=(p+nxt)/2;yy=y+rn(-rough,rough)-.00065*cos(zz*9.7+v*4.2)
    b.box(v*c-yy*s,v*s+yy*c,zz,nxt-p-.0069,depth,bh-rn(.0054,.0084),pick(pool),ang)
    p=nxt
def sign(word,origin,size,spacing,ang,mat0,name,grp):
 font=os.environ.get('XINHUA_FONT','C:/Windows/Fonts/simkai.ttf')
 if not Path(font).is_file():raise FileNotFoundError('Set XINHUA_FONT to a Chinese TTF file')
 f=B.data.fonts.load(font,check_existing=True)
 for i,ch in enumerate(word):
  d=B.data.curves.new(name+'_'+str(i),'FONT');d.body=ch;d.font=f;d.size=size;d.align_x='CENTER';d.align_y='CENTER';d.resolution_u=10;d.extrude=size*.025;d.bevel_depth=.004;d.bevel_resolution=2
  d.materials.append(mat0);o=obj(name+'_'+str(i),d,grp);o.location=Vector(origin)+Vector((cos(ang),sin(ang),0))*((i-(len(word)-1)/2)*spacing)
  o.rotation_euler=(pi/2,0,ang)
  B.context.view_layer.objects.active=o;o.select_set(True)
  B.ops.object.convert(target='MESH');B.context.object.select_set(False)
sgroof=mat('Flat felt','403e3b',.89,0,9)
def exterior():
 shell=Batch('Front / reveals',A,.004)
 b=Batch('Front / fired brick',A)
 win=Batch('Casement frames and hardware',A,.003)
 det=Batch('Stone courses',A,.005)
 # A continuous recessed backing, piers and lintels leave true reveals at the glass.
 shell.box(0,.28,H/2,W,.16,H,wall)
 holes=[]
 levels=[(.288,1.512),(3.24,4.608),(7.56,8.928),(11.88,13.248)]
 for row,(z0,z1) in enumerate(levels):
  x0=-W/2
  for i in range(-6,7):
   if row==0 and 1<=i<=4:continue
   if row==1 and i==2:continue
   x=i*3.75;w=1.15 if row else 1.03
   h=z1-z0;z=(z0+z1)/2
   holes.append((x-w/2,x+w/2,z0,z1))
   shell.box((x0+x-w/2)/2,.132,z,x-w/2-x0,.224,h,mortar)
   x0=x+w/2
   win.box(x,.149,z,w,.07,h,seal)
   for side in (-1,1):
    win.box(x+side*(w/2-.043),.096,z,.086,.105,h,wood)
    win.box(x+side*(w*.25-.019),.084,z,w*.5-.103,.025,h-.126,pick(glass))
    win.box(x+side*.056,.048,z+.05,.012,.019,.11,bronze)
    for fz in (z0+.21,z1-.22):win.rod((x+side*(w/2-.086),.037,fz),(x+side*(w/2-.086),.037,fz+.077),.011,iron)
   win.box(x,.056,z,.061,.091,h,wood)
   for k in [-1,1]:win.box(x,.095,z+k*(h/2-.039),w,.105,.078,wood)
   win.box(x,-.019,z0-.026,w+.16,.285,.061,flash)
   win.box(x,-.161,z0-.05,w+.16,.014,.044,wood)
   for k in range(11):win.box(x+(k-5)*.112,-.009,z1+.094,.105,.042,.18,pick(earth))
   win.box(x,-.018,z1-.016,w+.06,.129,.049,wood)
  shell.box((x0+W/2)/2,.132,z,W/2-x0,.224,h,mortar)
 for a,bz in zip([0]+[l[1] for l in levels],[l[0] for l in levels]+[H]):
  shell.box(0,.132,(a+bz)/2,W,.224,bz-a,mortar)
 masonry(b,-W/2,0,0,W,H,0,holes)
 b.done();win.done();shell.done()
 b=Batch('East end / solid brick',A)
 masonry(b,0,W/-2,0,D,H,pi/2)
 b.done()
 det.box(W/2-.118,D/2,H/2,.196,D,H,mortar)
 for j,z in enumerate((5.976,10.296,14.256)):
  height=.188 if j!=1 else .152
  det.box(0,-.072,z,W+.246,.189,height,cap)
  det.box(0,-.077,z+height/2,W+.29,.214,.035,zinc)
  det.box(0,-.126,z-height/2,W+.251,.077,.035,zinc)
  for k in (-1,1):
   det.box(k*(W/2+.046),D/2,z,.182,D+.309,height,cap)
   det.box(k*(W/2+.053),D/2,z+height/2,.2,D+.369,.035,zinc)
   det.box(k*(W/2+.027),-.173,z,.21,.027,height+.022,zinc)
  for u in range(-15,17,3):det.box(u,-.17,z,.009,.01,height,tm)
 for j in range(3):
  det.box(0,-.05,.142+j*.052,W+.12,.107,.041,pick(earth))
 det.box(0,-.052,14.84,W+.18,.186,.108,brickcore)
 det.box(0,D/2,H+.02,W+.19,D+.18,.094,sgroof)
 for x in (-12.94,):
  det.rod((x,-.125,.21),(x,-.125,14.85),.049,flash,14)
  for z in range(1,15,2):det.rod((x,-.125,z),(x,-.125,z+.062),.062,iron,12)
  det.rod((x,-.125,.21),(x,-.305,.103),.052,flash)
 det.done()
 other=Batch('Rear and west | brick, window reveals and stone bands',F)
 other.box(0,D/2+.1,7.14,W-.095,D-.5,14.25,brickcore)
 other.box(0,D/2,14.18,W-.2,D-.18,.25,charcoal)
 other.box(0,D-.085,7.38,W,.17,14.76,mortar)
 other.box(-W/2+.065,D/2,7.38,.13,D,14.76,mortar)
 for z in (5.976,10.296,14.256):other.box(0,D+.031,z,W+.18,.14,.18,cap)
 bk=Batch('Shenggong | rear fired brick and recessed courses',F)
 masonry(bk,-W/2,-D-.016,0,W,H,pi,pool=brickpool+earth[:3]*3)
 masonry(bk,-D,-W/2-.017,0,D,H,-pi/2,pool=brickpool+earth[:3])
 bk.done()
 for x in [i*3.75 for i in range(-6,7)]:
  for z in (3.98,8.3,12.62):
   other.box(x,D+.071,z,2.02,.139,1.694,wood)
   for j in (-1,0,1):other.box(x+j*.615,D+.153,z,.567,.045,1.47,pick(glass))
   other.box(x,D+.144,z-.883,2.13,.315,.094,cap)
   other.box(x,D+.185,z+.435,1.92,.067,.073,wood)
   for k in range(17):other.box(x+(k-8)*.12,D+.064,z+.927,.113,.126,.172,pick(earth))
  other.box(x,D+.111,1.03,1.34,.207,1.086,wall)
  for i in range(4):other.box(x+(i-1.5)*.253,D+.237,1.03,.035,.064,.966,zinc)
 for x in (-22.8,-6.2,9.36,22.6):
  other.rod((x,D+.193,.15),(x,D+.193,14.95),.062,flash,14)
  for k in range(2,15,2):other.rod((x,D+.193,k),(x,D+.193,k+.095),.086,zinc,13)
 other.done()

def porch():
 b=Batch('Entrance vestibule / brick',E,.0015);d=Batch('Entry finish',E,.006)
 # stair climbs along front towards a projecting landing; canopy on the right return
 x=7.85;y=-1.83;z=2.304
 d.box(x-1.86,-1.735,2.78,3.42,3.33,5.56,brickcore)
 masonry(b,x-3.625,-3.46,0,3.625,5.616,0,pool=brickpool)
 d.box(x-1.82,-3.409,2.799,3.64,.054,5.598,mortar)
 masonry(b,-3.47,-x,0,3.47,5.616,pi/2,[(y-.992,y+.992,z,4.896)],pool=brickpool)
 for yy,ww in [(-3.15,.666),(-.393,.832)]:d.box(x-.099,yy,2.76,.15,ww,5.54,mortar)
 d.box(x-.099,y,5.22,.15,2.21,.672,mortar)
 for k in range(21):d.box(x+.024,-3.42+k*.164,5.42,.061,.152,.215,pick(brick))
 # doors, transom and panels
 d.box(x-.127,y,3.568,.07,2,2.61,bg)
 for j in (-1,1):
  d.box(x-.056,y+j*.946,3.592,.15,.093,2.59,wood)
  cy=y+j*.457
  d.box(x-.067,cy,3.429,.06,.892,2.22,wood)
  for cz,h in [(2.83,.71),(3.92,.993)]:
   d.box(x-.024,cy,cz,.049,.72,h,pick(glass) if cz>3.5 else wall)
   for zz in (cz-h/2,cz+h/2):d.box(x+.009,cy,zz,.031,.8,.043,wood)
  for zz in (3.21,3.53):d.rod((x, y+j*.128,zz),(x+.079,y+j*.128,zz),.018,bronze)
  d.rod((x+.079,y+j*.128,3.20),(x+.079,y+j*.128,3.54),.022,gold)
  d.box(x-.036,cy,4.703,.03,.834,.254,glass[3])
 for zz in (4.528,4.86):d.box(x-.026,y,zz,.12,2.025,.079,wood)
 d.box(x+.825,-1.759,5.296,2.05,3.56,.155,cap)
 d.box(x+.85,-1.766,5.39,2.09,3.61,.04,zinc)
 d.box(x+.858,-1.752,5.215,2.012,3.472,.035,white)
 d.rod((x+.974,y,5.204),(x+.974,y,5.172),.171,bronze,32)
 d.rod((x+.974,y,5.17),(x+.974,y,5.12),.15,white,32,.115)
 d.box(x+1.76,-1.76,5.46,.122,3.57,.127,wood)
 for j in (-1,0,1):
  for dd in (-.101,.101): d.rod((x+1.78,y+j*.897+dd,5.48),(x+1.78,y+j*.897+dd,5.945),.018,iron)
 sign('圣功楼',(x+1.805,y,5.96),.684,.897,pi/2,gold,'Letters',E)
 # Two flights and a landing visible in t18 / t23. Counts and dimensions estimated.
 start=x+2.377
 tread=.352
 upper_end=start+10*tread
 lower_start=upper_end+2.1
 toe=lower_start+6*tread
 assert abs(toe-17.959)<.001
 tile=mat('Landing quarry tile','943d34',.91,0,27)
 stone=mat('Step worn edge','956b5d',.88,0,14)
 def landing(a1,a2,top):
  mid=(a1+a2)/2
  d.box(mid,-1.737,top/2-.035,a2-a1,3.394,top-.07,rmortar)
  nx=max(1,round((a2-a1)/.26));step=(a2-a1)/nx
  for i in range(nx):
   for j in range(13):
    mat0=tile if 1<=j<12 and 0<i<nx-1 else pick(earth)
    d.box(a1+(i+.5)*step,-3.221+j*.247,top-.035,step-.005,.24,.07,mat0)
 def flight(a1,n,base):
  for i in range(n):
   xx=a1+(i+.5)*tread;top=(base-i)*.144
   d.box(xx,-1.685,top/2-.026,tread+.002,3.35,top-.052,rmortar)
   for j in range(13):
    yy=-3.248+.25*j
    d.box(xx,yy+(.049 if j==12 else 0),top-.029,tread-.004,.345 if j==12 else .245,.058,pick(earth))
    d.box(xx+tread*.5-.002,yy+(.049 if j==12 else 0),top-.095,.016,.344 if j==12 else .243,.076,pick(earth))
   d.box(xx+tread*.5-.076,-1.585,top+.005,.153,3.01,.014,stone)
 landing(x,start,z)
 flight(start,10,16)
 landing(upper_end,lower_start,.864)
 flight(lower_start,6,6)
 # The two stepped parapets stop at the same treads as their respective flights.
 def edge(s0,s1,height,oy):
  d.box((s0+s1)/2,oy,height/2,s1-s0,.284,height,rmortar)
  masonry(b,s0,oy-.158,0,s1-s0,height,0,pool=earth)
  masonry(b,-s1,-oy-.158,0,s1-s0,height,pi,pool=earth)
  masonry(b,oy-.15,-s1,max(0,height-.576),.3,min(.576,height),pi/2,pool=earth,bw=.16,depth=.022)
  num=max(1,round((s1-s0)/.123))
  for j in range(num):
   dx=(s1-s0)/num
   d.box(s0+(j+.5)*dx,oy,height+.042,dx-.006,.375,.082,pick(earth))
 profile=[(x,3.168),(start+tread*.68,2.592),(start+tread*4.42,2.16),(start+tread*7.6,1.728),(upper_end+.23,1.296),(lower_start+.23,1.008),(lower_start+3.33*tread,.72),(toe,0)]
 for (a1,h1),(a2,_) in zip(profile,profile[1:]):
  edge(a1,a2,h1,-3.298)
  if a1>x:edge(a1,a2,h1,-.241)
 # pipe and its retaining straps
 d.rod((x-.46,-3.533,.1),(x-.46,-3.533,9.62),.052,flash,12)
 d.rod((x-.46,-3.533,9.62),(x-.46,-.08,10.16),.052,flash,12)
 for z0 in (1,2.4,4,5.23): d.rod((x-.46,-3.533,z0),(x-.46,-3.533,z0+.06),.061,iron)
 # old rectangular commemorative plates, untranscribed
 for px,pw,ph,z0 in [(23.62,.596,.775,1.95),(17.27,.765,.575,2.028)]:
  d.box(px,-.06,z0,pw,.059,ph,bronze);d.box(px,-.096,z0,pw-.037,.016,ph-.037,iron)
  for sx in [-1,1]:
   for sz in [-1,1]:d.rod((px+sx*(pw/2-.041),-.091,z0+sz*(ph/2-.041)),(px+sx*(pw/2-.041),-.114,z0+sz*(ph/2-.041)),.009,gold)
  for k in range(6):d.box(px,-.11,z0+ph*(.14-.069*k),pw*(.56 if k==0 else .694),.006,.012 if k==0 else .006,bronze)
  d.rod((px,-.11,z0+ph*.302),(px,-.119,z0+ph*.302),ph*.069,bronze,22)
 b.done();d.done()
def paving():
 p=Batch('Yorkstone / plaza',P,.003)
 p.box(0,-1,-.135,77,75,.22,tm)
 for iy in range(50):
  for ix in range(56):
   x=(ix-28+.5)*.88;y=-(iy+.5)*.528
   if (x<-18.3 and y<-12) or (x>21 and y<-13):continue
   p.box(x,y,-.02+rn(-.001,.001),.874,.523,.04,pick(tile) if iy not in (8,9,30) else charcoal)
 for ix in range(16):
  for iy in range(24):p.box(W/2+.445+ix*.88,(iy+.5)*.528,-.021,.873,.52,.04,pick(tile))
 for i in range(59):
  p.box(-17+i*.576,-.108,.026,.568,.195,.052,tm)
 for x in (-12.94,9.37):
  p.box(x,-.371,.014,.544,.352,.027,iron)
  for i in range(16):p.box(x-.218+i*.029,-.371,.03,.014,.276,.017,bg)
 p.done()
def trees():
 # full 3D branched trees and individual leaves. Illustrative planting only.
 u=Batch('Branches','06  树冠与树池'); l=Batch('Broad leaves','06  树冠与树池')
 def greenball(v,rad):
  for j in range(176):
   th=rn(-pi,pi);q=rn(-1,1);sc=(1-q*q)**.5;off=rn(.22,1.02)*rad
   a=v+Vector((cos(th)*sc,sin(th)*sc,q*.8))*off
   t=rn(0,pi*2);r=rn(.081,.175);dv=Vector((cos(t),sin(t),rn(-.91,.91)))*r
   s=Vector((-sin(t)*.52,cos(t)*.52,rn(-.25,.25)))*r
   l.mesh([tuple(k) for k in (a-dv,a+s-dv*.23,a+s*.9+dv*.46,a+dv,a-s*.87+dv*.43,a-s-dv*.25,a+Vector((0,0,.024)))],[(6,i,(i+1)%6) for i in range(6)],pick(leaf))
 def arbor(p,t,w,i):
  a=p.lerp(t,rn(.37,.71))+Vector((rn(-.33,.33),rn(-.33,.33),rn(-.12,.12)))*min(.87,w*5)
  u.rod(p,a,w,stem,9,w*.75);u.rod(a,t,w*.75,stem,9,w*.535)
  if i==0:greenball(t,rn(.89,1.62));return
  for j in range(3 if i>1 else 2):
   ang=rn(-.65,.65)+2*pi*j/3+t.x*.45
   ray=Vector((cos(ang),sin(ang),rn(.08,.98)))+((t-p).normalized()*.64)
   arbor(t,t+ray.normalized()*(.94+.7*i)*rn(.7,1.16),w*rn(.46,.59),i-1)
 for x,y,r in [(-14,-5.3,.35),(-20.5,-4.1,.34),(-24,1,.4),(-23,-11,.42),(-20,11,.38),(-9,-16.9,.39),(21.7,8.7,.36),(24.9,4,.33),(25,15,.49),(-21,7,.39),(26,-14.6,.43),(-2,-17.5,.36),(26,-9,.45)]:
  center=Vector((x,y,0));joint=center+Vector((.08,-.19,rn(3.1,5.35)))
  u.rod(center,joint,r,stem,15,r*.48)
  u.rod(joint-Vector((0,0,.54)),joint+Vector((.018,0,1.02)),r*.52,stem,13,r*.173)
  for j in range(8):
   angle=j*pi/4+rn(-.3,.3)
   arbor(joint,joint+Vector((cos(angle)*rn(1,2.1),sin(angle)*rn(1,2.2),rn(1.5,5.6))),r*rn(.295,.48),2)
  for j in range(6):
   ang=j*pi/3
   u.rod(center+Vector((0,0,.4)),center+Vector((.64*cos(ang),.64*sin(ang),0)),r*.43,stem,8,.025)
  for j in (-1,1):
   u.box(x+j*.995,y,.062,.146,2.128,.17,cap);u.box(x,y+j*.993,.062,1.84,.143,.17,cap)
  u.box(x,y,.004,1.912,1.912,.018,stem)
  l.done()
 for side in (1,-1):
  for t in range(25):
   x,y=side*rn(26.8,30.4),-13+t*1.53
   u.rod((x,y,-.08),(x,y,3.25),.135,stem,8)
   for k in range(11):
    rad=rn(.98,1.76);tz=rn(1.47,7.2);xt=x+rn(-1.23,1.23);yt=y+rn(-1.23,1.23)
    u.rod((x,y,1.35),(xt,yt,tz),.066,stem,7,.019)
    greenball(Vector((xt,yt,tz)),rad*.74)
    greenball(Vector((xt,yt,tz)),rad*.97)
  l.done()
  for t in range(28):
   x=side*33;y=t*1.54-16
   u.box(x,y,2.62,.68,1.536,5.24,cap)
   for k in range(4):
    u.box(x-.38*side,y,.97+1.21*k,.2,1.51,.175,tm)
 for j in range(28):
  x=-32+j*2.45
  u.rod((x,21,-.05),(x,21,rn(3.8,6.3)),.16,stem,9,.06)
  u.box(x,24,1.97,2.5,.28,3.94,cap)
  for q in range(13):greenball(Vector((x+rn(-1,1),21+rn(-1,1),rn(3.25,6.3))),rn(1.5,2.37))
 l.done();u.done()
 for j in range(730):
  x=rn(-19,20);y=-.2-21*R.random()**2.8;v=Vector((x,y,.014));a=rn(0,pi*2);r=rn(.02,.078)
  q=Vector((cos(a),sin(a),.095))*r;v2=Vector((-sin(a),cos(a),.07))*r*.45
  l.mesh([tuple(i) for i in [v-q,v+v2,v+q,v-v2]],[(0,1,2,3)],pick(dry))
 l.done()
def camera(n,loc,target,lens,shift=0):
 dat=B.data.cameras.new(n);o=obj(n,dat,L);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 dat.lens=lens;dat.shift_y=shift;dat.clip_end=950;return o
def lightsetup():
 S.world=B.data.worlds.new('September sky');w=S.world;w.use_nodes=True
 n=w.node_tree.nodes;link=w.node_tree.links.new
 bgd=n.get('Background')
 try:
  sky=n.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_disc=False;sky.sun_elevation=radians(34);sky.sun_rotation=1.2;sky.altitude=28;sky.air_density=1.3
  link(sky.outputs['Color'],bgd.inputs[0]);bgd.inputs[1].default_value=.185
 except Exception as e:
  print('sky: ',e);bgd.inputs[0].default_value=(.62,.763,1,1);bgd.inputs[1].default_value=.74
 sun=B.data.lights.new('September','SUN');o=obj('September',sun,L)
 sun.energy=5.15;sun.color=(1,.904,.785);sun.angle=.045
 o.rotation_euler=Vector((-.53,.91,-.80)).to_track_quat('-Z','Y').to_euler()
def writefbx(names,filename):
 B.ops.object.select_all(action='DESELECT')
 for nm in names:
  for ob in groups[nm].objects:
   if ob.type=='MESH':ob.select_set(True)
 B.ops.export_scene.fbx(filepath=str(fbx/filename),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,bake_anim=False,mesh_smooth_type='OFF',use_custom_props=True,add_leaf_bones=False)
 B.ops.object.select_all(action='DESELECT')
def shot(cam,n,w,h,samples):
 S.camera=cam;S.cycles.samples=samples;S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=str(n)
 B.ops.render.render(write_still=True)
def setup_view(cam):
 S.camera=cam
 for screen in B.data.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    v=ar.spaces.active;v.clip_end=1300;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.show_shadows=True
def detail(test):
 exterior();porch();paving();trees();lightsetup()
 hero=camera('01 外观',(25.0,-26.6,3.16),(2.13,0,6.62),30,.03)
 face=camera('02 雨篷与台阶',(6.34,-3.85,2.18),(-3.2,-1.8,3.17),31,.012)
 wide=camera('03 正立面',(-.5,-29,6),(.25,0,7),25,0)
 setup_view(hero)
 S['说明']='天津市新华中学圣功楼外观研究，依公开照片估建。背立面、屋面、楼深、景观与牌匾细节为示意，不是测绘图。'
 if not test:
  S.render.resolution_x=1600;S.render.resolution_y=1000
  for font in list(B.data.fonts):
   if font.filepath and not font.users:B.data.fonts.remove(font)
  B.ops.wm.save_as_mainfile(filepath=str(out/'Shenggong.blend'),compress=True)
  writefbx([A,E,F],'Shenggong.fbx')
  shot(hero,out/'Shenggong-Court.png',1600,1000,16)
  shot(face,out/'Shenggong-Entry.png',1350,1080,15)
  groups['06  树冠与树池'].hide_render=True
  shot(wide,out/'Shenggong-Facade.png',1560,840,12)
 else:
  shot(hero,lab/'test.png',850,540,4)
  shot(face,lab/'entry.png',660,520,3)
if __name__=='__main__':detail(False)
