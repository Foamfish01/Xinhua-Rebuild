import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from sg_v5 import *
import sg_v5 as sg
out=lab.parent/'build'/'v5';out.mkdir(parents=True,exist_ok=True)
sg.fbx=lab/'stage5';sg.fbx.mkdir(exist_ok=True)
preview='--draft5' in sys.argv
selected=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
src=json.loads((lab/'campus-data.json').read_text(encoding='utf8'))
data=src['data']
def poly(s):return data[str(1469989500+s)]
def area(p):return sum(x*b-y*a for (x,y),(a,b) in zip(p,p[1:]+p[:1]))/2
def wallbox(batch,pts,z0,z1,m,top=None):
 pts=pts if area(pts)>0 else pts[::-1]
 n=len(pts)
 batch.mesh([(x,y,z) for z in (z0,z1) for x,y in pts],[tuple(reversed(range(n)))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,n*2))],m)
 if top:batch.mesh([(x,y,z1+.013) for x,y in pts],[tuple(range(n))],top)
def line(b,p,q,z,w,h,m):
 x,y=p;u,v=q;b.box((x+u)/2,(y+v)/2,z,math.hypot(u-x,v-y)+.008,w,h,m,math.atan2(v-y,u-x))
def basis(p,q):
 a=math.atan2(q[1]-p[1],q[0]-p[0]);c=cos(a);s=sin(a)
 def pt(u,v):return (p[0]+u*c-v*s,p[1]+s*u+v*c)
 def box(b,x,y,z,w,d,h,m): b.box(*pt(x,y),z,w,d,h,m,a)
 return pt,box,a,math.dist(p,q)
def loop(b,pts,z,w,h,m):
 for a,c in zip(pts,pts[1:]+pts[:1]):line(b,a,c,z,w,h,m)
def ring(b,x,y,z,r,width,m,st=0,en=2*pi,k=50):
 v=[(x+r*cos(st+(en-st)*i/k),y+r*sin(st+(en-st)*i/k)) for i in range(k+1)]
 for a,c in zip(v,v[1:]):line(b,a,c,z,width,.018,m)

G='10 场地与铺装   |   © OpenStreetMap contributors'
Q='11 新华楼   |   西圆厅与东翼'
M='12 体育场   |   分级看台'
T='13 庭院绿化'
LAB='21 实验楼   |   观测球与端塔'
GYM='22 体育馆   |   弧墙、挑梁与独立端柱'
FAN='23 扇形楼   |   天窗、扇阶与折廊'
GATE='24 临街分栋   |   入口与角塔'
WEST='25 西侧楼   |   轮廓估计'
ivory=mat('Ceramic','c9b9ae',.67,0,22)
rim=mat('Capping','f2eee7')
grey=mat('Concrete','aba7a0')
cool=mat('Pale course','dedfe0')
red=mat('Brick vertical','974938',.76,0,9)
blue=mat('Standing seam','1495a6',.42,.13)
teal=mat('Canopies','157e8e',.39,.15)
cyan=mat('Roof ribs','58b6c6',.35,.17)
roof=mat('Dark membrane','414549',.8,0,3)
panes=palette('Steel window','264654 456a75 244755 284650 4e6973',.27,0,.31)
gla=mat('Platinum glass','58868c',.24,.37)
turf=mat('Turf','375f29',.84,0,19)
turf2=mat('Field stripe','689134',.87,0,16)
ball=mat('Sport floor','b86150')
redball=mat('Key paint','147853')
clay=mat('Track','994437',.85,0,23)
field=mat('Playing field','a09876')
court=mat('Courtyard','97695e',.85,0,46)
sur=mat('Table','d6d3c9')
bush=palette('Trees','506437 627743 365334 587353 606f32 354c2c 748348')
railing=mat('Pitch fence','1e4946')
seats=mat('Bleachers','80979b')
# Site frame in metres. Street corner origin, u along street, v along entrance side.
O=(-14.93,-102);axis=math.atan2(.605,.796)
def uv(x,y):return (O[0]+x*cos(axis)-y*sin(axis),O[1]+x*sin(axis)+y*cos(axis))
def xyz(x,y,z):return (*uv(x,y),z)
def bb(b,x,y,z,w,d,h,m,a=0):b.box(*uv(x,y),z,w,d,h,m,axis+a)
def pipe(b,p,q,r,m,k=8):b.rod(xyz(*p),xyz(*q),r,m,k)
def up(b,p,z,h,w,m,k=16):b.rod((*p,z),(*p,h),w,m,k)
def quad(b,vs,m):b.mesh(vs,[(0,1,2,3)],m)
def frame(b,a,c,n,f,h,lo=0,kind=0,arched=False):
 pt,bx,ang,l=basis(a,c)
 if n<1 or l<1:return
 w=l/n;fh=(h-lo)/f
 for i in range(n):
  u=w*(i+.5)
  for j in range(f):
   z=lo+(j+.52)*fh;ww=w*(.7 if kind!=1 else .58);wh=fh*(.48 if kind==0 else .53)
   pane=pick(panes)
   if not (arched and j==f-1):
    bx(b,u,-.043,z,ww+.19,.15,wh+.18,grey if kind==0 else cool)
    bx(b,u,-.134,z,ww,.06,wh,pane)
    for k in (-1,1):bx(b,u+k*ww*.173,-.189,z,.078,.10,wh,cool)
    bx(b,u,-.2,z+wh*.23,ww,.058,.054,cool)
    bx(b,u,-.188,z-.5*wh-.06,ww+.34,.34,.114,rim)
   if kind==1 and j in (1,3) and i%3!=0:
    bx(b,u+.32,-.399,z-.5*wh-.34,.8,.46,.53,cool)
    bx(b,u+.32,-.64,z-.5*wh-.34,.64,.034,.35,grey)
  if kind==2:
   bx(b,u-w*.5,-.23,h*.45,.41,.61,h*.9,cool)
def block(b,x,X,y,Y,h,f,n=None,d=None,side='snew',m=None,flat=True):
 bb(b,(x+X)/2,(y+Y)/2,h/2,X-x,Y-y,h,m or ivory)
 if flat:
  bb(b,(x+X)/2,(y+Y)/2,h+.02,X-x,Y-y,.09,roof)
  loop(b,[uv(x,y),uv(X,y),uv(X,Y),uv(x,Y)],h+.28,.25,.52,cool)
 for s,p,q,c in [('s',(x,y),(X,y),n),('e',(X,y),(X,Y),d),('n',(X,Y),(x,Y),n),('w',(x,Y),(x,y),d)]:
  if s in side:
   frame(b,uv(*p),uv(*q),c or max(1,round(math.dist(p,q)/3.52)),f,h,kind=0)
   line(b,uv(*p),uv(*q),.44,.36,.85,grey)
def ridge(b,x,X,y,Y,z,r,across=False):
 if across:x,X,y,Y=y,Y,x,X
 def P(i,j,k):return xyz(*((j,i,k) if across else (i,j,k)))
 mid=(y+Y)*.5
 for g in [x,X]:
  b.mesh([P(g,y,z),P(g,Y,z),P(g,mid,z+r)],[(0,1,2) if (g==X)!=across else (2,1,0)],panes[1])
  for k in range(1,16):
   t=k/16;v=y+(Y-y)*t;u=g+(.035 if g==X else -.035)
   b.rod(P(u,v,z-.11),P(u,v,z+r*(1-abs(2*t-1))),.06,cool,5)
 for s,j in enumerate([y,Y]):
  a=x-.74;c=X+.74;end=j+(-.96 if not s else .96)
  vs=[P(a,end,z-.34),P(c,end,z-.34),P(c,mid,z+r),P(a,mid,z+r)]
  quad(b,vs[::-1] if bool(s)!=across else vs,blue)
  for i in range(round((c-a)*2)+1):
   u=a+(c-a)*i/round((c-a)*2)
   b.rod(P(u,end,z-.32),P(u,mid,z+r+.024),.024,cyan,5)
  b.rod(P(a,end,z-.35),P(c,end,z-.35),.089,teal,8)
 b.rod(P(x-.8,mid,z+r),P(X+.8,mid,z+r),.11,iron,8)
def rail(b,p,q,z,h=.95,m=cool,count=None):
 pt,bx,a,l=basis(p,q);N=count or max(1,round(l/1.6))
 for i in range(N+1):up(b,pt(l*i/N,0),z,z+h,.036,m,6)
 for i in range(1,5):line(b,p,q,z+h*i/4,.064,.059,m)
def bridge(b,uvs,z,width):
 # Thin glazed elevated passage with continuous ground clearance
 for a,c in zip(uvs,uvs[1:]):
  pt,bx,ang,l=basis(uv(*a),uv(*c));n=max(2,round(l/1.15))
  bx(b,l/2,0,z,l+.66,width+.2,.36,grey)
  bx(b,l/2,0,z+1.55,l+.34,width,2.78,clearlink)
  for k in (-1,1):
   v=k*(width/2+.064)
   for h in (.61,1.97,2.96):bx(b,l/2,v,z+h,l+.49,.1,.12,rim)
   for i in range(n+1):
    u=i*l/n;bx(b,u,v,z+1.58,.06,.1,2.94,cool)
    b.rod((*pt(u,v),z+2.96),(*pt(u,0),z+4.06),.065,cool,6)
   quad(b,[(*pt(u,w),z+r) for u,w,r in [(-.16,v,2.94),(l+.16,v,2.94),(l+.16,0,4.02),(-.16,0,4.02)]][::(-k)],clearlink)
  bx(b,l/2,0,z+4.06,l+.48,.17,.135,cool)
 for a in uvs[1:-1]:
  for j in [-1,1]:bb(b,a[0]+j*.93,a[1],z*.5,.35,.48,z,grey)

ENTRY='30 校门  |  柱、额枋、校名'
LIGHT='31 校门  |  玻璃顶与桁架'
WINGS='32 门内  |  两翼阳台与装饰'
GROUND='33 门内  |  广场铺地与外阶'
LINK='34 架空连廊  |  实验楼至扇形楼'
STEPS='35 扇形楼  |  弧形双梯'
ART='36 体育馆  |  雨棚、百叶、标识'
V0=62.08
def tinted(n,c,d):
 m=mat(n,c,.21,.19)
 nt=m.node_tree;nodes=nt.nodes;ln=nt.links.new
 mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=d
 clear=nodes.new('ShaderNodeBsdfTransparent');clear.inputs[0].default_value=(.82,.94,.93,1)
 ln(nodes.get('Principled BSDF').outputs[0],mix.inputs[1]);ln(clear.outputs[0],mix.inputs[2]);ln(mix.outputs[0],nodes.get('Material Output').inputs[0])
 return m
# Metric UVs feed tile size and mortar width independently of object scale
def tilemat(n,c,c2,gr,dx,dy,grout):
 m=mat(n,c,.62)
 nt=m.node_tree;nodes=nt.nodes;ln=nt.links.new
 tile=nodes.new('ShaderNodeTexBrick');tile.location=(-585,285);tile.offset=0;tile.offset_frequency=1
 for a,value in [('Color1',col(c)),('Color2',col(c2)),('Mortar',col(gr)),('Scale',1.),('Mortar Size',grout),('Mortar Smooth',.55),('Brick Width',dx),('Row Height',dy)]:
  tile.inputs[a].default_value=value
 uvinput=nodes.new('ShaderNodeTexCoord');uvinput.location=(-890,260)
 ln(uvinput.outputs['UV'],tile.inputs['Vector'])
 bs=nodes.get('Principled BSDF')
 tex=nodes.new('ShaderNodeTexNoise');tex.location=(-530,-290)
 tex.inputs['Scale'].default_value=1.65;tex.inputs['Detail'].default_value=6.3
 ln(uvinput.outputs['UV'],tex.inputs['Vector'])
 pat=nodes.new('ShaderNodeValToRGB');pat.location=(-309,-345)
 pat.color_ramp.elements[0].position=.292;pat.color_ramp.elements[0].color=(.43,.414,.392,1)
 pat.color_ramp.elements[1].position=.641;pat.color_ramp.elements[1].color=(1.07,1.08,1.09,1)
 ln(tex.outputs['Fac'],pat.inputs[0])
 mul=nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.location=(-231,225)
 mul.inputs[0].default_value=.49
 ln(tile.outputs['Color'],mul.inputs[1]);ln(pat.outputs['Color'],mul.inputs[2]);ln(mul.outputs[0],bs.inputs['Base Color'])
 bump=nodes.new('ShaderNodeBump');bump.location=(-285,-110);bump.invert=True;bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.0028
 ln(tile.outputs['Fac'],bump.inputs['Height']);ln(bump.outputs['Normal'],bs.inputs['Normal'])
 return m
marble=tilemat('Gate sandstone','c7c3b9','d1cfc5','8b8d86',.68,.805,.0047)
porc=tilemat('Wall ceramic strips','bebab2','cac7bf','928e85',.235,.067,.0036)
offwall=tilemat('Gym offwhite tile','c8b8af','d6c8be','a59a8e',.204,.071,.0037)
limetile=tilemat('Apricot paving','bd9079','b38875','8b6654',.427,.427,.0041)
bluetint=tinted('Blue laminated canopy','3198a5',.39)
greyglass=tinted('Canopy smoky panes','688787',.48)
clearlink=tinted('Link glazing','66878c',.24)
champagne=mat('Brushed aluminium','bbb9af',.34,.57)
ox=mat('Window extrusion','336664',.31,.46)
con=mat('Steel window lining','404945',.47,.44)
pearl=mat('Pearl frame','e1e3df',.38,.28)
panel=mat('Doorhead enamel','e1ded3',.42,.19)
sig=mat('Chinese letter enamel','801a28',.32,.19)
gstone=mat('Stone reveal','87857b',.65,0,19)
onyx=mat('Black inlay','3d3733',.54)
joint=mat('Stone inlay','e2d5ba',.61)
paleBlue=mat('Pale turquoise seams','69bcc5',.43,.21)
shBlue=mat('Pale turquoise metal','4eabbc',.41,.15)
def globe(b,at,r,m):
 pts=[(at[0]+r*cos(j*pi/8)*cos(i*pi/9),at[1]+r*cos(j*pi/8)*sin(i*pi/9),at[2]+r*sin(j*pi/8)) for j in range(-3,4) for i in range(18)]
 pts.extend([(at[0],at[1],at[2]-r),(at[0],at[1],at[2]+r)])
 ff=[(j*18+i,j*18+(i+1)%18,(j+1)*18+(i+1)%18,(j+1)*18+i) for j in range(6) for i in range(18)]
 ff.extend([(126,(i+1)%18,i) for i in range(18)]+[(127,108+i,108+(i+1)%18) for i in range(18)])
 b.mesh(pts,ff,m)

def paving():
 b=Batch('Diamond paving | entry to bridge',GROUND)
 # Street edge and the fan building forecourt
 def diamonds(u,U,v,V):
  pts=[uv(u,v),uv(U,v),uv(U,V),uv(u,V)]
  wallbox(b,pts,-.022,.015,limetile)
  for k in range(-50,62):
   c=k*3.62+V0
   for slope in (-1,1):
    for offset,width,m in [(0,.153,onyx),(-.173,.067,joint),(.173,.067,joint)]:
     shift=c+offset
     low=max(u,min((v-shift)*slope,(V-shift)*slope));high=min(U,max((v-shift)*slope,(V-shift)*slope))
     if high-low>.06:line(b,uv(low,low*slope+shift),uv(high,high*slope+shift),.031+(.002 if slope==1 else 0),width,.023,m)
 diamonds(-5.82,45.8,54.02,70.36)
 diamonds(-5.77,0,70.36,91.3)
 diamonds(-5.82,-.05,47.52,54.02)
 diamonds(11.91,44.05,13.04,39.18)
 diamonds(26.55,38.91,39.18,54.02)
 # shape paved apron to the fan instead of cutting through the site
 diamonds(20.57,49.95,70.36,97.56)
 loop(b,[uv(-5.7,54.3),uv(45.6,54.3),uv(45.6,69.93),uv(-5.7,69.93)],.045,.15,.014,onyx)
 b.done()
def mainGate():
 # Front at negative u, viewer right is negative v
 pt,bx,a,w=basis(uv(0,V0),uv(0,V0-1))
 v=Batch('Portal | stone columns and upper lintels',ENTRY,.022)
 for x in [-4.67,4.67]:
  for y in [1.1,7.6]:
   bx(v,x,y,5.49,1.36,1.42,10.98,marble)
   bx(v,x,y,.26,1.395,1.46,.52,gstone)
   bx(v,x,y,10.98,1.41,1.5,.21,champagne)
   bx(v,x,y-.745,1.45,.57,.047,.86,paleBlue)
   bx(v,x,y-.781,1.5,.44,.041,.61,panel)
  bx(v,x,4.35,10.59,1.43,7.52,1.09,marble)
 for y in [1.1,7.6]:
  bx(v,0,y,10.24,8.03,1.42,1.13,marble)
  bx(v,0,y,10.82,10.7,1.48,.12,pearl)
 v.done()
 v=Batch('Portal | sign panel and open upper gallery',ENTRY,.012)
 # Opening between sign and lintel. The covered crosswalk sits at the front.
 bx(v,0,3.6,6.72,8.04,1.12,2.07,panel)
 for i in range(1,10):bx(v,-4+i*.8,3.032,6.72,.012,.021,2.07,grey)
 bx(v,0,4.74,5.84,16.54,3.44,.31,gstone)
 for x in [-6.73,6.73]:
  bx(v,x,3.22,6.39,2.81,.45,1.39,marble)
  rail(v,pt(x-1.36,3.05),pt(x+1.36,3.05),7.04,.84,champagne)
 rail(v,pt(-7.95,6.43),pt(7.95,6.43),6.02,1.26,champagne)
 sign('新华中学',(*pt(0,2.946),6.74),1.59,1.56,a,sig,'Gate',ENTRY)
 v.done()
 v=Batch('Gate roof | laminated glass',LIGHT)
 # orthogonal mullions over four triangular planes
 x0=8.51;depth=7.46;cy=4.9;z0=11.64;rise=4.63
 apex=Vector((*pt(0,cy),z0+rise))
 corners=[Vector((*pt(x,y+cy),z0)) for x,y in [(-x0,-depth),(x0,-depth),(x0,depth),(-x0,depth)]]
 for i,p in enumerate(corners):
  q=corners[(i+1)%4];v.mesh([tuple(p),tuple(q),tuple(apex)],[(0,1,2)],greyglass)
 v.done()
 v=Batch('Gate roof | orthogonal glazing grid and hips',LIGHT)
 for i,p in enumerate(corners):
  q=corners[(i+1)%4];v.rod(p,q,.091,pearl,12);v.rod(p,apex,.09,pearl,12)
  N=18 if i%2==0 else 16
  for j in range(1,N):
   t=j/N;r=p.lerp(q,t);h=2*min(t,1-t)
   top=(p if t<=.5 else q).lerp(apex,h)
   if (top-r).length>.1:v.rod(r,top,.036,ox,7)
  for j in range(1,10):v.rod(p.lerp(apex,j/10),q.lerp(apex,j/10),.039,champagne,7)
 v.done()
 v=Batch('Gate roof | purlins and globe lights',LIGHT)
 for x in (-4.67,4.67):
  for y in (1.11,7.6):
   px=pt(x,y)
   up(v,px,10.88,11.71,.182,champagne,16)
   globe(v,(*pt(x,y-.29),11.24),.368,white)
  for z in [11.16,11.57]:bx(v,x,cy,z,.157,depth*2,.142,pearl)
  for i in range(18):v.rod((*pt(x,cy-depth+2*depth*i/18),11.19+(i%2)*.35),(*pt(x,cy-depth+2*depth*(i+1)/18),11.19+((i+1)%2)*.35),.037,champagne,6)
 for j in range(8):
  y=cy-depth+2*depth*j/7
  bx(v,0,y,11.52,x0*2,.097,.13,pearl)
 v.done()

def site():
 b=Batch('Campus base',G)
 border=data['1008794738'];wallbox(b,border,-1,-.04,grey,court);loop(b,border,.03,.34,.18,cap)
 paving()
 # Paving divisions, car park north of the long wing
 for i in range(20):
  p=(-48+i*2.65,55.4+i*1.105);q=(p[0]-1.97,p[1]+4.74)
  line(b,p,q,.01,.085,.024,cap)
 line(b,(-48,55.4),(2.4,76.4),.01,.084,.02,cap)
 b.done()


YARD='42 教学楼  |  天井、弧门与采光廊'
ARCADE='43 校门右转  |  架空层与挑空教学翼'
STREET='44 临街教学楼  |  窗列、屋脊、角塔'
ROOFS='45 屋面  |  檐口、设备与采光带'
halite=tilemat('Fine cream ceramic','c2b6aa','cec1b7','9a8f87',.194,.048,.0031)
alm=mat('Light anodised aluminium','ced3cf',.38,.32)
darkrail=mat('Weathered seam','243033',.56,.16)
spandrel=mat('Deep red inter-window panels','81352b',.82,.0,6)
muted=mat('Stone shadow','706b64',.89)
jade=mat('Curtain wall mullion','296769',.41,.26)
ice=mat('Milky corrugated light panel','d9dcd7',.43,.13)
wet=mat('Pooled water','283739',.17,.42)
facestone=tilemat('Arc stone courses','858481','a5a09b','525651',.77,.483,.009)
window5=palette('Office glazing','214445 234848 24494c 2e5355 254344 36595a 315558 243e41',.26,0,.37)
def leaf5(b,x,y,z,w,d,h,c):
 bb(b,x,y,z,w,d,h,c)
def facade(b,a,c):
 # Local X goes to screen right, local Y into the building.
 pt,f,an,l=basis(uv(*a),uv(*c))
 def v(x,y,z,w,d,h,m):f(b,x,y,z,w,d,h,m)
 def grid(x,z,w,h,n=3,t=2,y=0,dep=.20,trim=alm,pane=None,capstone=True):
  v(x,y-.015,z,w+.04,.056,h+.065,muted)
  pitch=w/n
  for i in range(n):
   v(x-w/2+(i+.5)*pitch,y-.049,z,pitch-.016,.042,h-.049,pane or pick(window5))
  for i in range(n+1):
   v(x-w/2+i*pitch,y-.112,z,.062,.098,h+.009,trim)
  for i in range(t+1):
   zz=z+h*((.69 if t==2 and i==1 else i/t)-.5)
   v(x,y-.115,zz,w+.057,.102,.069,trim)
  if capstone:
   for k in [-1,1]:
    v(x+k*(w*.5+.079),y-dep*.5,z,.151,dep,h+.21,halite)
   v(x,y-dep*.67,z-h*.5-.067,w+.37,dep*1.56,.127,cap)
   v(x,y-dep*.6,z+h*.5+.083,w+.36,dep*1.39,.16,halite)
 return v,grid,l
def curtain5(b,a,c,z0,z1,n,levels,material=jade):
 f,g,w=facade(b,a,c)
 f(w/2,.12,(z0+z1)/2,w,.18,z1-z0,bg)
 for j in range(n):
  x=w*(j+.5)/n
  for i in range(levels):
   dz=(z1-z0)/levels;z=z0+(i+.5)*dz
   f(x,-.03,z,w/n-.025,.063,dz-.045,pick(window5))
   f(x,-.094,z+.25*dz,w/n-.02,.1,.075,material)
   f(x,-.088,z-.45*dz,w/n-.02,.088,.24,seal)
 for i in range(n+1):f(i*w/n,-.162,(z0+z1)/2,.077,.18,z1-z0,material)
 for i in range(levels+1):f(w/2,-.128,z0+i*(z1-z0)/levels,w,.115,.087,material)
def rooftop5(b,x,y,z,w=1.12,d=.78,h=.91,north=True):
 bb(b,x,y,z+h*.5,w,d,h,cap)
 bb(b,x,y,z+h,w+.034,d+.041,.075,cool)
 s=1 if north else -1
 y+=s*d*.5
 pipe(b,(x,y,z+h*.51),(x,y+s*.061,z+h*.51),h*.367,con,20)
 for j in range(-4,5):
  bb(b,x+j*.072*h,y+s*.075,z+h*.51,.014,.03,h*(.67-j*j*.014),zinc)
 for i in [-1,1]:bb(b,x+i*w*.36,y-s*.42,z+.046,.085,d+.28,.094,iron)
def roofEdge(b,x,X,y,Y,z,h=.62):
 bb(b,(x+X)/2,(y+Y)/2,z,X-x,Y-y,.115,roof)
 p=[uv(*a) for a in [(x,y),(X,y),(X,Y),(x,Y)]]
 loop(b,p,z+h/2,.177,h,halite);loop(b,p,z+h,.252,.064,zinc)
def pitched5(b,x,X,path,across=False,colour=None,spacing=.355,sealEnds=True):
 def p(a,u,z):return xyz(u,a,z) if across else xyz(a,u,z)
 for i,((u,z),(v,h)) in enumerate(zip(path,path[1:])):
  vs=[p(x,u,z),p(X,u,z),p(X,v,h),p(x,v,h)]
  quad(b,vs[::-1] if across else vs,colour or blue)
  for k in range(round((X-x)/spacing)+1):
   a=x+(X-x)*k/round((X-x)/spacing)
   b.rod(p(a,u,z+.024),p(a,v,h+.024),.024,cyan,6)
  for a in [x,X]:b.rod(p(a,u,z+.021),p(a,v,h+.021),.099,darkrail,8)
  if i==0:b.rod(p(x,u,z),p(X,u,z),.091,teal,8)
  b.rod(p(x,v,h),p(X,v,h),.121,darkrail if i<len(path)-2 else teal,8)
 if sealEnds:
  base=min(z for _,z in path)-.082
  for a in [x+.34,X-.34]:
   for (u,z),(v,h) in zip(path,path[1:]):
    vs=[p(a,u,base),p(a,v,base),p(a,v,h),p(a,u,z)]
    quad(b,vs if ((a>X-1)!=across) else vs[::-1],panes[0])
    for j in range(round((v-u)*1.8)+1):
     t=j/max(1,round((v-u)*1.8))
     b.rod(p(a,u+t*(v-u),base),p(a,u+t*(v-u),z+t*(h-z)),.043,alm,6)
def innerCourt5():
 # The sign faces the open court. Set it opposite the passage, on the long street wing.
 b=Batch('Court | teaching hall and recessed window bands',YARD)
 bb(b,27.86,11.27,10.77,32.11,2.5,21.54,halite)
 for x,X in [(11.83,22.29),(30.32,39.38)]:
  curtain5(b,(X,12.94),(x,12.94),.36,8.26,round((X-x)/.679),2)
  bb(b,(x+X)/2,12.92,.31,X-x,.64,.58,gstone)
  n=4;w=(X-x)/n
  f,g,l=facade(b,(X,12.61),(x,12.61))
  for j in range(3):
   z=10.24+j*3.89
   f(l/2,.031,z,l,.14,3.94,halite)
   for i in range(n):
    g(w*(i+.5),z+.36,w-.36,1.54,3,1,-.46,.23,jade,capstone=False)
    f(i*w,-.295,z,.421,.66,3.95,halite)
   f(l/2,-.327,z-1.17,l,.653,2.31,halite)
   f(l/2,-.327,z+1.62,l,.653,.72,halite)
   f(l/2,-.69,z-1.93,l,.11,.105,grey)
  for i in [0,l]:f(i,-.32,14.32,.32,.69,12.36,halite)
 bb(b,26.32,12.93,20.98,29.04,1.04,1.75,halite)
 bb(b,26.35,13.48,20.18,29.08,.143,.14,grey)
 curtain5(b,(30.38,12.77),(22.28,12.77),.39,20.07,19,5)
 bb(b,41.84,12.64,11.4,4.93,1.38,22.78,halite)
 f,g,w=facade(b,(44.23,13.34),(39.37,13.34))
 for i in range(5):
  g(4.03,2.17+i*3.91,.992,2.63,2,3,0,.2,jade)
  f(.78,-.056,3.14+i*3.91,.31,.16,.37,con)
  f(w*.5,-.084,4.01+i*3.91,w,.22,.13,grey)
 for i in range(19):bb(b,13.42+i*1.48,11.98,22.17,.136,2.06,1.02,cap)
 bb(b,26.84,13.02,22.76,27.41,.25,.28,cap)
 bb(b,26.89,12.506,22.84,28.42,2.32,.24,halite)
 for i in range(16):bb(b,13.68+i*1.76,12.91,22.98,.071,1.286,.045,zinc)
 b.done()
 b=Batch('Court | arc wall, coursed stone and curved treads',YARD)
 def pos(t,o=0):return uv(26.28+t,15.374+.026*t*t+o)
 for k in range(48):
  u=-6.62+13.24*k/48;v=u+13.24/48
  p,q=pos(u),pos(v)
  line(b,p,q,5.02,.476,2.18,facestone)
  solid=k<14 or k>=34
  if solid:line(b,p,q,1.97,.47,3.939,facestone)
  for j in range(1 if solid else 6,9):line(b,pos(u,.244),pos(v,.244),j*.713,.035,.027,con)
  line(b,p,q,6.15,.53,.347,facestone)
  wallbox(b,[p,q,uv(26.28+v,12.79),uv(26.28+u,12.79)],5.77,6.02,gstone,muted)
 for a in (-6.25,6.25):bb(b,26.28+a,14.77,3.013,.34,3.67,6.02,facestone)
 for j in range(3):
  r=5.69-j*.35
  p=[uv(26.28-r,13.38)]+[uv(26.28+r*cos(k*pi/48),14.36+(3.15-j*.355)*sin(k*pi/48)) for k in range(48,-1,-1)]+[uv(26.28+r,13.38)]
  wallbox(b,p,.078,.245+j*.164,muted,gstone)
 up(b,uv(26.28,13.755),.35,20.58,.362,halite,36)
 bb(b,26.28,13.574,20.57,8.41,1.422,.92,halite)
 bb(b,26.28,14.23,20.104,8.12,.172,.123,cap)
 bb(b,26.28,13.807,21.473,8.23,1.127,.901,halite)
 for t in (-1,1):bb(b,26.28+t*5.881,14.33,6.243,.138,3.77,.432,cap)
 for j in range(4):
  x=24.27+j*1.342
  bb(b,x,13.22,2.08,1.28,.18,3.13,window5[0])
  for k in [-1,1]:bb(b,x+k*.614,13.32,2.12,.064,.09,3.12,alm)
  bb(b,x+.42,13.39,1.85,.045,.082,.652,champagne)
 sign('教学楼',(*uv(26.28,15.78),5.12),.963,2.05,axis+pi,bronze,'Teach',YARD)
 b.done()
 b=Batch('Court | slender canopy columns and translucent grid',YARD)
 for j in range(19):
  for i in range(4):
   bb(b,38.59+i*1.117,13.97+j*1.346,7.78,1.098,1.32,.112,ice)
 for j in range(20):bb(b,40.23,13.297+j*1.346,7.87,4.49,.067,.114,zinc)
 for i in range(5):bb(b,38.04+i*1.117,26.07,7.856,.077,25.65,.151,zinc)
 for k in range(6):
  yy=14.38+k*4.57
  up(b,uv(38.49,yy),.078,7.76,.129,alm,18);up(b,uv(38.49,yy),.078,.43,.29,gstone,18)
  bb(b,41.23,yy,7.57,6.25,.134,.293,cool)
  bb(b,38.49,yy,.426,1.183,1.86,.145,cap)
 bb(b,42.82,26.21,3.97,2.63,26.17,.28,cap)
 rail(b,uv(41.49,13.3),uv(41.49,38.87),4.1,1.17,alm,18)
 f,g,l=facade(b,(44.06,39.08),(44.06,13.02))
 for k in range(7):
  x=(k+.5)*l/7
  for j in range(3):
   g(x,1.63+3.78*j,3.06,1.795 if not j else 1.2,4,1,-.078,.179,jade)
  for i in range(18):f(x,-.215,12.01+i*.115,3.19,.212,.067,grey)
 for xx,yy in [(20.14,17.78),(32.31,18.01),(34.72,16.16),(36.54,16.9),(18,15.36),(14.21,19.44),(14.21,22.84),(14.21,32.95)]:
  up(b,uv(xx,yy),.04,.54,.277,muted,12);up(b,uv(xx,yy),.451,.56,.316,cap,12)
  for j in range(16):
   a=j*2.41
   p=Vector(xyz(xx,yy,.52));v=Vector((cos(a),sin(a),0))*(.45+j%3*.081);q=v.cross(Vector((0,0,1)))*.14
   tip=p+v+Vector((0,0,.36+j%4*.126))
   mid=(tip+p)/2+Vector((0,0,.346))
   b.mesh([tuple(x) for x in (p,mid-q,tip,mid+q,mid)],[(0,1,4),(4,1,2),(4,2,3),(0,4,3)],bush[j%5])
 b.done()


def arcade5():
 # A continuous lintel and upper floors; the ground floor has two separate bearing wings.
 b=Batch('Arcade | split piers and inhabited upper span',ARCADE)
 for a,c in [(11.89,26.62),(38.73,40.59)]:
  bb(b,(a+c)/2,46.56,2.58,c-a,14.72,5.06,facestone)
 for x in (26.14,39.21):
  for y in (39.72,46.62,53.42):
   bb(b,x,y,2.63,1.04,1.09,5.14,facestone)
   bb(b,x,y,.38,1.11,1.16,.65,gstone)
   for j in range(1,8):bb(b,x,y,.12+j*.61,1.069,1.112,.027,grey)
 bb(b,26.23,46.52,12.39,28.67,14.68,14.68,halite)
 bb(b,32.62,46.56,5.09,12.27,14.91,.318,cool)
 for j in range(7):
  y=39.52+j*2.357
  bb(b,32.66,y,4.871,12.28,.224,.298,facestone)
  for x in [29.01,36.31]:bb(b,x,y+.59,4.904,1.126,.37,.092,ice)
 for x in [26.72,38.62]:
  for j in range(4):
   y=40.97+3.66*j
   bb(b,x,y,2.21,.147,3.14,2.62,con)
   bb(b,x+(.094 if x<30 else -.094),y,2.236,.057,2.871,2.36,window5[3])
   for k in (-1,0,1):bb(b,x+(.13 if x<30 else -.13),y+k*.91,2.23,.067,.046,2.38,alm)
 bb(b,25.97,46.04,20.39,28.29,12.44,1.65,halite)
 bb(b,25.97,44.79,22.24,28.29,9.88,2.98,halite)
 up(b,uv(32.29,53.69),.072,4.96,.242,facestone,24)
 up(b,uv(32.29,53.69),.072,.38,.312,cap,24)
 up(b,uv(32.29,53.69),4.55,4.98,.36,cap,24)
 b.done()
 b=Batch('Arcade | outer gallery and glass wall',ARCADE)
 f,g,l=facade(b,(26.41,53.98),(11.9,53.98))
 for k in range(6):
  for z in (2.56,6.89,10.72,14.55,18.37):
   g(1.21+2.418*k,z,1.89,1.42 if z>3 else 2.57,3,2,-.028,.219,jade)
 for z in (4.92,8.64,16.33):
  f(l*.57,-.65,z,5.65,1.46,.143,bluetint)
  f(l*.57,-1.41,z-.08,5.66,.094,.132,teal)
 bb(b,33.11,54.25,5.41,13.42,1.13,.61,facestone)
 bb(b,33.29,53.853,6.77,13.31,.42,2.27,window5[0])
 rail(b,uv(26.11,54.83),uv(39.88,54.83),5.61,1.22,champagne,11)
 curtain5(b,(39.71,55.08),(26.65,55.08),7.56,19.47,14,3)
 for x in [26.41,39.95]:
  bb(b,x,54.49,13.53,.493,1.6,12.34,halite)
  bb(b,x,54.75,7.56,2.35,2.45,.17,bluetint)
 bb(b,33.24,54.95,7.61,13.77,1.41,.21,cap)
 bb(b,33.21,54.84,19.57,13.92,2.57,.23,roof)
 bb(b,33.21,56.16,19.47,13.96,.134,.28,zinc)
 for j in range(14):bb(b,26.75+j*.996,55.68,19.738,.091,1.08,.143,iron)
 f,g,l=facade(b,(25.92,54.12),(12.02,54.12))
 for j in range(4):g(1.76+3.46*j,2.6,2.41,1.45,3,2,-.071,.27,ox)
 for x in (15.66,19.01,22.39,25.25):
  bb(b,x,54.33,1.14,2.57,.162,1.063,spandrel)
  for j in range(4):bb(b,x,54.419,.92+j*.14,1.74,.041,.018,cap)
 b.done()
 b=Batch('Arcade | inner return with vermilion spandrels',ARCADE)
 f,g,l=facade(b,(12.14,39.18),(40.41,39.18))
 for i in range(8):
  u=1.77+i*3.53
  for j in range(4):
   z=7.08+j*3.76
   g(u,z,2.56,2.21,3,3,-.034,.29,alm)
   f(u,-.171,z-1.546,2.68,.34,.864,spandrel)
  f(u-1.739,-.306,12.26,.71,.723,14.62,halite)
 for k in range(4):g(1.83+3.466*k,2.06,2.54,3.05,3,3,0,.26,jade)
 f(14.06,-.36,19.43,28.02,.81,.36,cap)
 f(14.06,.44,21.05,28.03,.28,3.24,halite)
 for j in range(9):
  g(1.58+j*3.12,21.16,2.44,1.59,3,2,.214,.14,jade)
 b.done()
 b=Batch('Arcade | setback service ledges',ROOFS)
 roofEdge(b,12.16,40.59,49.63,53.96,19.79,.58)
 for x in (14.08,16.32,17.77,19.55,21.22,22.56,23.87,25.35):rooftop5(b,x,52.24,19.89)
 for i in range(10):
  bb(b,14.1+i*2.53,52.1,21.83,.671,1.53,1.81,halite)
  bb(b,14.85+i*2.53,52.23,21.44,1.71,.32,1.53,window5[1])
 bb(b,26.42,51.48,22.96,28.53,3.39,1.02,halite)
 roofEdge(b,12.19,40.53,48.02,52.72,23.52,.43)
 for i in range(6):
  rooftop5(b,31.07+i*1.49,51.55,23.589)
  bb(b,15.72+i*3.97,49.92,24.42,3.46,.25,.42,jade)
 bb(b,26.27,49.7,25.131,28.18,.33,.89,halite)
 bb(b,26.27,46.45,24.31,28.19,6.63,.23,cap)
 pitched5(b,11.66,40.75,[(37.94,22.68),(39.82,23.19),(46.79,26.34),(49.86,25.43)],colour=shBlue)
 roofEdge(b,12.13,15.16,49.57,54.19,22.84,.6)
 bb(b,13.61,51.72,21.42,3.03,4.402,3.06,halite)
 b.done()
def street5():
 b=Batch('Street | window wall with white crosses',STREET)
 block(b,.01,11.94,.07,47.45,22.05,5,side='',m=porc,flat=False)
 f,g,l=facade(b,(0,47.44),(0,.08))
 for i in range(9):
  u=10.82+i*3.363
  for j in range(3):
   z=6.57+4.19*j
   g(u,z,2.28,2.06,2,1,-.04,.35,alm,window5[(i+2*j)%7])
   f(u,-.26,z,2.326,.15,.173,alm)
   f(u,-.256,z,.217,.156,2.07,alm)
   for k in (-1,1):f(u+k*1.218,-.229,z,.187,.412,2.23,alm)
   f(u,-.248,z+1.11,2.627,.43,.182,alm)
   f(u,-.248,z-1.11,2.627,.43,.182,alm)
  g(u,2.01,2.93,3.59,4,2,-.01,.113,jade)
 for z in (4.39,8.61,12.83,17.08):
  f(24.1,-.41,z,32.87,.87,.218,cap)
  if z<14:
   f(24.1,-1.16,z+.13,32.74,2.143,.128,bluetint)
   for j in range(26):
    u=8.21+j*1.263;f(u,-1.13,z+.056,.061,2.18,.11,teal)
    if not j%2:pipe(b,(-.14,47.44-u,z+1.26),(-2.17,47.44-u,z+.15),.022,zinc)
 for i in range(36):
  f(8.12+i*.912,-.041,18.03,.857,.267,1.68,con)
  f(8.51+i*.912,-.396,18.07,.158,.834,1.79,halite)
 f(24.1,-.37,19.62,32.94,.77,1.62,halite)
 for u in [8.17,40.744]:
  f(u,-.281,9.42,1.582,.213,18.24,window5[0])
  for k in range(24):f(u,-.407,.675+.754*k,1.56,.085,.074,jade)
  for k in (-1,1):f(u+k*.786,-.394,9.47,.15,.428,18.41,muted)
 for u in [4.59,43.42]:
  for z in (2.53,6.56,10.71,14.91,19.07):
   g(u,z,1.88,2.71,3,1,-.098,.28,alm)
   for k in (-1,1):f(u+k*.315,-.37,z,.156,.225,2.76,alm)
  f(u,-.106,21.69,2.87,.332,.326,cap)
 for i in range(10):f(9.13+i*3.363,-.196,2.16,.39,.99,4.37,halite)
 b.done()
 b=Batch('Street | courtyard classroom sashes and red tile panels',STREET)
 f,g,l=facade(b,(11.95,13.03),(11.95,39.19))
 for i in range(8):
  u=(i+.5)*l/8
  for j in range(4):
   g(u,6.51+j*3.91,2.63,2.26,3,3,-.13,.24,alm)
   f(u,-.209,4.951+j*3.91,2.656,.349,.868,spandrel)
  f(u-l/16,-.28,12.14,.53,.582,15.62,halite)
  g(u,2.17,2.74,3.51,4,1,-.142,.32,jade)
  g(u,20.67,2.831,1.136,2,1,-.011,.106,con)
  g(u,23.52,1.52,1.49,2,2,.41,.22,alm)
 f(l/2,-.64,4.1,l,1.46,.57,cap)
 f(l/2,.61,23.54,l,.282,3.13,halite)
 b.done()
 b=Batch('Street | flat membrane, high plant room and louvres',ROOFS)
 roofEdge(b,.016,11.92,1.64,47.43,22.096,.59)
 bb(b,4.06,26.08,22.37,8.06,26.89,.32,roof)
 for j in range(19):
  y=13.73+j*1.394
  bb(b,3.76,y,22.56,7.74,.058,.052,darkrail)
  bb(b,-.049,y,22.831,1.17,.47,.052,con)
  bb(b,-.057,y,22.886,1.23,.083,.128,zinc)
  if j%4:bb(b,4.91,y,22.583,1.68,.37+(j%3)*.29,.043,wet)
 for j in range(16):
  y=13.69+j*1.72
  bb(b,-.043,y,21.461,.34,.146,2.611,halite)
  bb(b,-.28,y+.84,21.917,.447,1.561,.536,window5[3])
  bb(b,-.32,y+.84,21.27,.337,1.618,.649,porc)
 bb(b,2.681,26.473,22.739,6.93,26.995,.137,darkrail)
 for j in range(10):
  y=15.315+j*2.39
  for k in range(4):bb(b,3.16+.475*k,y+.064*(k%2),22.815,.484,1.42-.26*((j+k)%3),.012,wet if j%3 else roof)
 bb(b,8.756,26.43,23.62,5.318,24.84,2.85,halite)
 bb(b,6.04,26.43,23.737,.207,24.93,2.83,con)
 roofEdge(b,6.096,11.42,14.044,38.87,25.086,.397)
 bb(b,8.76,26.44,25.161,5.03,24.65,.043,cool)
 for i in range(3):
  x,y=8.38,15.61+i*10.42
  bb(b,x,y,25.36,.61,.83,.424,zinc)
  up(b,uv(x,y),25.59,26.28,.108,grey,12)
 bb(b,6.017,8.073,22.216,11.83,10.519,.122,cool)
 for y in (3.21,8.187,13.028):
  bb(b,6.023,y,22.294,11.94,.085,.054,darkrail)
 bb(b,6.08,7.85,22.321,.063,10.81,.16,darkrail)
 bb(b,7.414,13.321,23.12,7.976,.287,1.934,halite)
 for y in (5.81,40.61):bb(b,6.21,y,22.213,11.04,4.14,.097,cool)
 bb(b,7.26,43.106,24.42,8.76,8.06,4.68,halite)
 pitched5(b,2.41,12.21,[(38.41,26.58),(43.34,30.06),(48.29,26.58)],colour=shBlue)
 f,g,w=facade(b,(2.85,47.18),(2.85,39.09))
 for j in range(6):
  for i in range(8):f(2.26+.403*i,-.051,22.732+j*.397,.271,.163,.251,con)
 for i in range(8):f(2.26+.403*i,-.205,23.695,.338,.314,.024,alm)
 for i in range(11):f(.46+i*.72,-.081,27.27,.046,.071,1.53,alm)
 rail(b,uv(2.641,39.49),uv(2.641,47.27),26.57,.94,alm)
 b.done()
 b=Batch('Street | south return and illuminated piers',STREET)
 block(b,4.53,54.02,.07,12.37,21.55,5,side='',m=halite,flat=False)
 f,g,l=facade(b,(4.56,.052),(53.96,.052))
 for i in range(12):
  u=1.96+i*4.096
  for j in range(5):
   g(u,2.23+j*3.78,2.51,2.34,3,2,-.046,.22,alm)
   f(u-1.92,-.6,2.23+j*3.78,.716,1.29,3.97,halite)
   f(u-1.92,-.629,3.22+j*3.78,.773,1.31,.28,cap)
 f(24.72,-.69,20.35,49.66,1.64,2.42,halite)
 block(b,44.07,54.04,12.32,39.02,18.23,4,side='e',m=porc)
 pitched5(b,4.31,54.52,[(-1.33,21.24),(.48,21.94),(6.46,24.42),(12.69,21.87),(13.29,21.53)],colour=shBlue)
 roofEdge(b,44.18,54.01,12.99,38.97,18.43,.58)
 bb(b,49.57,23.82,19.79,6.02,5.66,3.23,halite)
 roofEdge(b,46.56,52.59,21.02,26.64,21.48,.47)
 b.done()

def localContext5():
 # Off-site volumes are only a scale and occlusion reference, kept in one collection.
 b=Batch('Context | shops, roof silhouettes and intersection',ENV)
 rng=random.Random(2183);r=rng.uniform
 clay=palette('Roof clay','9f5d4d a54930 9f543e 8a5a4c b0503d',.81)
 palette0=palette('Plaster','817771 957869 a39c89 726962 9b564d 805b53',.78)
 bb(b,-22.21,-87.77,-.301,20.5,196.03,.471,asphalt5)
 bb(b,-61.21,-26.58,-.265,61.15,17.56,.459,asphalt5)
 bb(b,-5.91,-69.62,-.098,12.05,70.54,.151,limetile)
 bb(b,-5.91,-8.98,-.052,12.05,17.916,.144,limetile)
 bb(b,48.76,-8.993,-.18,97.41,17.94,.336,asphalt5)
 for k in range(13):bb(b,4.82+k*7.14,-5.17,.012,2.51,.125,.039,cap)
 bb(b,-52.03,-47.12,-.096,39.8,23.25,.137,limetile)
 for j in [-1,1]:
  bb(b,-22.21+j*.18,-65.64,-.013,.102,56.94,.028,cap)
  for k in range(10):
   bb(b,-22.21+j*4.6,-37.35-k*6.5,-.024,.115,3.11,.066,white)
   bb(b,-38.57-k*6.51,-26.58+j*4.2,-.021,3.21,.115,.066,white)
 for i in range(13):
  bb(b,-30.54+1.42*i,-35.55,-.01,.48,4.96,.073,cap)
  bb(b,-34.91,-34.39+i*1.37,-.019,4.94,.471,.068,white)
 for i in range(11):
  bb(b,-34.18-i*3.055,-43.86,.025,.079,15.69,.062,cap)
 for x,y in [(-10.24,-11.09),(-9.8,8.13),(-10.09,24.41),(-32.33,-36.9),(-32.56,-13.56),(14.3,-15.32)]:
  up(b,uv(x,y),0,7.17,.095,zinc,12)
  up(b,uv(x,y),0,.59,.201,iron,10)
  pipe(b,(x,y,6.58),(x-1.76,y,7.38),.057,zinc)
  bb(b,x-1.96,y,7.35,.87,.33,.16,cap)
 for x,y,w,d,h in [(-4.79,-58.84,21.24,20.7,22.4),(-45.33,-70.12,37.31,19.76,18.83),(-70.1,-15.56,23.9,20.3,19.3),(-41.33,114.6,12.11,29.1,15.2)]:
  bb(b,x,y,h/2-.1,w,d,h,halite)
  bb(b,x,y,h,w+.54,d+.56,.27,roof)
  for j in range(int(h/3.72)):
   bb(b,x,y,2.03+j*3.62,w+.12,d+.17,2.43,window5[j%4])
   bb(b,x,y,.59+j*3.62,w+.51,d+.53,.19,grey)
  for k in range(int(w/2.55)):
   bb(b,x-w/2+1.06+2.55*k,y,h*.5,.326,d+.36,h,porc)
  for k in range(int(d/2.37)):
   bb(b,x,y-d/2+.91+2.37*k,h*.5,w+.32,.41,h,halite)
 c=uv(-1.54,-47.67)
 up(b,c,.01,14.61,9.47,con,48)
 for z in [.55,4.84,9.24,13.18,14.56]:up(b,c,z,z+.427,9.76,porc,48)
 up(b,c,9.65,12.14,9.48,muted,48)
 for j in range(44):
  a=j*2*pi/44;P=(c[0]+9.494*cos(a),c[1]+9.494*sin(a))
  up(b,P,1,9.31,.071,zinc,7)
 for i in range(13):
  x=-104.73+32.5*i
  for j in range(2):
   y=-98.5-j*45+r(-7.5,7.5)
   w=r(19,29);d=r(17,23);z=r(10,22)
   bb(b,x,y,z*.5,w,d,z,rng.choice(palette0))
   roofmat=rng.choice(clay)
   for sign in [-1,1]:
    dy=sign*(d/2+.45)
    vs=[xyz(x-w*.5-.71,y+dy,z),xyz(x+w*.5+.71,y+dy,z),xyz(x+w*.377,y,z+4.437),xyz(x-w*.377,y,z+4.437)]
    quad(b,vs if sign<0 else vs[::-1],roofmat)
    q=[xyz(x+sign*(w*.5+.71),y+v*(d/2+.46),z) for v in (-1,1)]+[xyz(x+sign*w*.377,y,z+4.437)]
    b.mesh(q,[(0,1,2)],roofmat)
   for k in range(int(z/3.5)):
    bb(b,x,y,2.3+k*3.5,w+.17,d+.13,1.67,window5[(k+i)%7])
   for k in range(int(w/3.5)):bb(b,x-w*.5+1.98+k*3.5,y,z*.5,1.39,d+.23,z,halite if i%3 else red)
 for i in range(12):
  for j in range(3):
   x=-125.1-47*j+r(-8,8);y=-35.5+27.13*i+r(-4,4)
   w=r(23,31);d=r(14,20);h=r(8.45,23.42)
   bb(b,x,y,h*.5,w,d,h,rng.choice(palette0))
   for k in range(int(h/3.21)):bb(b,x,y,1.88+3.21*k,w+.17,d+.17,1.69,panes[(k+i)%4])
   for k in range(int(d/2.87)):bb(b,x,y-d/2+1.46+k*2.87,h*.5,w+.33,1.14,h,rim)
   for s in [-1,1]:
    quad(b,[xyz(x+u,y+v,h+t) for u,v,t in [(-w/2-1,s*(d/2+.5),0),(w/2+1,s*(d/2+.5),0),(w/2+1,0,3.5),(-w/2-1,0,3.5)]],clay[i%4])
 b.done()
 # Distant background vegetation is intentionally outside the campus.
 b=Batch('Context | mixed street canopy',ENV)
 import bmesh
 bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
 bm.verts.index_update();vtx=[v.co.copy() for v in bm.verts];sides=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
 for x,y,dx,dy,n0 in [(-42,-36.1,-6,0,6),(-62.82,-15.2,.13,8.31,21),(-87.53,29,-.08,7.07,22),(-92.72,-73.8,8.01,-.4,35),(-48.31,160.35,.25,6.96,9),(15.34,-36.5,6.8,.017,16),(141.7,-42.6,4.12,.13,9)]:
  for j in range(n0):
   s=x+dx*j+r(-.71,.71);t=y+dy*j+r(-.71,.71);h=r(3.53,8.01)
   up(b,uv(s,t),.017,h,.16,stem,6)
   for k in range(9):
    a=k*2.43;v=(2.11 if k<7 else .68)*h/6
    c=Vector(xyz(s+v*cos(a),t+v*sin(a),h+r(-.5,1.18)+(0 if k<7 else 1.38)))
    rad=r(.237,.371)*h
    b.mesh([tuple(c+pt*r(.74,1.23)*rad) for pt in vtx],sides,rng.choice(bush))
    for m in range(4):
     n=c+vtx[(k*3+7*m)%len(vtx)]*rad*.77
     b.mesh([tuple(n+pt*r(.27,.56)*rad) for pt in vtx],sides,rng.choice(bush))
 b.done()
def leafy5():
 # Smaller sprays in the school yard rather than a single green envelope.
 b=Batch('Court | layered foliage and forked trunks',T)
 rng=random.Random(881);r=rng.uniform
 def tree(p,h,rad,b):
  c=Vector((*p,.015));t=c+Vector((.1,.14,h*.52))
  b.rod(c,t,h*.032,stem,11,h*.017)
  for i in range(15):
   a=2.401*i;dr=Vector((cos(a),sin(a),0))
   start=c.lerp(t,r(.57,.96))
   end=t+dr*r(.24,.65)*rad+Vector((0,0,r(.03,.293)*h))
   b.rod(start,end,.083,stem,7,.033)
   for j in range(5):
    mid=end+dr*rad*r(0,.231)+Vector((r(-.29,.29)*rad,r(-.29,.29)*rad,r(.017,.184)*h))
    b.rod(end,mid,.035,stem,5,.009)
    mi=rng.choice(bush)
    for k in range(26):
     w=mid+Vector((r(-1,1),r(-1,1),r(-1.12,1.12)))*rad*.294
     t1=r(0,pi*2);L=r(.059,.142)*rad
     dx=Vector((L*cos(t1),L*sin(t1),r(-.094,.164)))
     dy=Vector((-L*sin(t1)*.57,L*cos(t1)*.57,r(-.103,.131)))
     b.mesh([tuple(w-dx),tuple(w+dy),tuple(w+dx),tuple(w-dy),tuple(w+Vector((0,0,.083)))],[(1,0,4),(2,1,4),(3,2,4),(0,3,4)],mi)
 for x,y,h,r0 in [(-10.56,35.12,10.07,3.81),(-6.01,36.41,10.53,3.28),(-2.65,37.46,9.24,3.67),(-19.03,9.96,11.27,4.45),(-14.51,11.5,9.67,3.81),(-9.18,12.56,9.89,3.95),(-4.32,13.61,10.89,3.46),(5.72,31.51,9.78,3.22),(8.46,29.23,8.25,3.48),(28.11,47.32,9.22,3.54)]:
  tree((x,y),h,r0,b)
 for y in [4.54,14.86,27.51,36.78,46.82]:tree(uv(-8.54,y),r(6.71,8.74),r(2.7,3.74),b)
 b.done()

def supplement5():
 localContext5();leafy5()
 northDetails5()
 b=Batch('Corner | octagonal cornice, bifora and folded zinc',STREET)
 c=uv(1.71,1.73)
 for a,h,r,m in [(21.97,.141,3.791,cap),(22.28,.159,3.69,halite),(25.33,.197,3.8,halite),(25.73,.182,3.88,cool),(26.34,.183,3.92,grey),(27.27,.139,3.772,iron)]:
  b.rod((*c,a),(*c,a+h),r,m,8)
 for i in range(8):
  a=pi*(i+.5)/4
  def v(x,y,z,w,d,h,m):
   b.box(c[0]+y*cos(a)-x*sin(a),c[1]+y*sin(a)+x*cos(a),z,w,d,h,m,a+pi/2)
  for dx in [-1.21,0,1.21]:v(dx,3.483,23.742,.211,.299,3.05,halite)
  for dx in [-.543,.543]:
   v(dx,3.387,23.49,.772,.117,2.43,window5[0])
   v(dx,3.412,25.012,.78,.117,.368,seal)
  for z in (22.28,24.76,25.33):v(0,3.476,z,2.696,.258,.138,halite)
  for j in range(9):
   p=Vector((c[0]+3.698*cos(a-pi/8),c[1]+3.698*sin(a-pi/8),27.39))
   q=Vector((c[0]+3.698*cos(a+pi/8),c[1]+3.698*sin(a+pi/8),27.39))
   b.rod(p.lerp(q,j/9),(c[0]+.398*cos(a),c[1]+.398*sin(a),33.663),.027,cyan,5)
 for j in range(4):b.rod((*c,33.67+j*.24),(*c,33.76+j*.24),.487-.045*j,zinc,16)
 b.done()
 b=Batch('Street | paving, grates, steps and covered edge',STREET)
 bb(b,-5.96,22.07,-.038,12,51.43,.054,limetile)
 for j in range(8):
  y=2.17+j*2.061;bb(b,-2.109,y,1.089,1.67,2.04,.083,ice)
  bb(b,-2.1,y-1.013,1.147,1.669,.079,.096,zinc)
  if j%3==0:bb(b,-2.917,y,.509,.099,.096,1.013,zinc)
 for j in range(5):
  bb(b,-1.05-j*.291,24.23,.592-.112*j,1.991,5.23,1.11-.219*j,grey)
 for k in range(11):
  a=k*1.268+17.16
  bb(b,-1.319,a,3.72,2.64,1.241,.117,clearlink)
  bb(b,-1.343,a-.624,3.71,2.67,.064,.119,zinc)
  if k%2==0:pipe(b,(-2.62,a-.62,3.76),(-.03,a-.62,6.16),.026,zinc)
 for j in range(8):
  y=1.06+j*3.618
  for k in range(3):bb(b,-2.166-2.861*k,y,.029,.113,3.56,.038,onyx)
  bb(b,-5.09,y,.025,8.91,.118,.041,onyx)
 for x in [-7.23,-4.5]:
  for y in (6.28,12.04,18.81,30.6,37.84):
   up(b,uv(x,y),-.02,.831,.088,iron,12)
   up(b,uv(x,y),.831,.882,.102,cap,12)
 for i in range(2):
  bb(b,-14.23+i*.55,14.8,.016,.071,28.82,.064,white)
  bb(b,41.66,-9.21+i*.54,.024,92.84,.084,.06,white)
 for j in range(13):
  bb(b,-18.15,-5.19+j*1.16,.024,6.32,.43,.06,cap)
  bb(b,-4.38+j*1.47,-18.42,.026,.544,6.42,.06,cap)
 bb(b,48.78,-9.99,-.227,111.81,20.24,.341,asphalt5)
 b.done()
 b=Batch('Rooftop | gym skylight and edge flashings',ROOFS)
 for k in range(13):
  y=15.06+k*1.21
  bb(b,85.01,y,13.23,6.12,1.191,.16,window5[k%7])
  bb(b,85.01,y-.584,13.353,6.42,.041,.092,zinc)
 for j in range(6):bb(b,81.95+j*1.238,22.32,13.364,.044,15.58,.074,zinc)
 for j in (-1,1):bb(b,85.09+j*3.33,22.42,13.376,.235,16.38,.682,halite)
 for i in range(7):bb(b,85.81+i*.75,6.46,13.2,.081,9.273,.153,grey)
 for i in range(11):
  bb(b,81.23,1.08+i*3.081,14.142,.331,2.91,1.418,con)
  for j in range(3):bb(b,81.41,.106+i*3.081+.973*j,14.2,.078,.083,1.423,zinc)
 b.done()
 # Actual ceiling luminaires are separately adjustable in the Blender file.
 for i,(x,y,z,power,size) in enumerate([(32.55,45.86,4.61,591,7.01),(29.77,51.43,4.61,439,4.901),(25.91,26.077,22.07,6181,18.01),(29.33,32.4,11.52,1243,10.01)]):
  dat=B.data.lights.new('Courtyard fill '+str(i+1),'AREA')
  dat.shape='DISK';dat.energy=power;dat.size=size;dat.color=(1,.934,.84)
  o=obj('Courtyard fill '+str(i+1),dat,L);o.location=xyz(x,y,z)
 # A broad sky fill in the narrow court between the two brick buildings.
 tr=Matrix.Translation(Vector((-16.37,26.72,.029)))@Matrix.Rotation(pi+math.atan2(9.17,33.06),4,'Z')
 dat=B.data.lights.new('Shenggong reflected light','AREA')
 dat.energy=5260;dat.shape='RECTANGLE';dat.size=24.0;dat.size_y=11.;dat.color=(1,.966,.919)
 o=obj('Shenggong reflected light',dat,L);o.location=tr@Vector((2.9,-10.04,12.41))
 o.rotation_euler=((tr@Vector((.4,0,6.17)))-o.location).to_track_quat('-Z','Y').to_euler()
 b=Batch('Near gate | roof stair enclosure and wired glass',ROOFS)
 bb(b,6.811,49.993,22.58,6.112,6.367,4.056,porc)
 bb(b,6.838,49.984,24.705,6.428,6.718,.231,halite)
 bb(b,6.838,49.984,24.854,6.082,6.504,.087,roof)
 for p,q in [((3.751,53.188),(3.751,46.809)),((9.863,53.188),(3.751,53.188))]:
  v,g,ln=facade(b,p,q)
  g(ln/2,22.773,ln-.441,1.696,7,2,-.097,.166,con,window5[2],False)
  for z in [21.74,23.8]:v(ln/2,-.116,z,ln+.365,.532,.143,con)
 for j in range(3):bb(b,5.39+j*1.47,49.94,24.931,.139,6.41,.06,zinc)
 b.done()
asphalt5=mat('Approach streets','515359',.85,.0,4)

def northDetails5():
 b=Batch('Xinhua | court-facing arcade and window returns',Q)
 p,bx,a,_=basis((-42.94,34.32),(2.28,53.02))
 for x in (1.3,4.47,7.64,10.81,13.98,29.58,32.75,35.92,39.09,42.26,45.43):
  up(b,p(x,21.166),.021,3.91,.156,rim,16)
  bx(b,x,20.311,4.063,3.219,2.979,.183,roof)
  bx(b,x,21.81,4.07,3.247,.189,.298,rim)
 for x in [15.34,17.12,26.43,28.08]:
  up(b,p(x,22.74),.838,6.771,.436,rim,18)
  for z in [.864,1.194,6.564]:up(b,p(x,22.74),z,z+.21,.539,cap,18)
 for x in (10.44,37.11):
  bx(b,x,17.12,20.989,1.45,1.34,1.377,halite)
  bx(b,x,17.91,20.99,1.11,.161,.845,window5[4])
 for x in (9.76,29.67):
  p0=Vector((*p(x,6.77),20.28));u=Vector((*p(x-.276,6.29),21.63))
  b.rod(p0,u,.056,iron,9)
  for i in range(7):
   k=i*.198;v=u+Vector((0,0,k-.28))
   line(b,p(x-.284,6+k*.35),p(x+.21,6+k*.35),v.z,.122,.132,grey)
 for i in range(2):
  for j in range(4):
   bx(b,45.06+.521*j,5.23+i*.731,20.59,.478,.62,.767,cap)
   up(b,p(45.06+.521*j,5.23+i*.731),20.98,21.037,.189,iron,12)
 for j in range(3):
  bx(b,72.28,5.75+j*6.16,.655,4.12,.055,.046,gstone)
 for j in range(9):
  x=51.13+1.95*j
  bx(b,x,-4.524,1.359,.064,.051,2.42,grey)
 # Shallow sloped roof beyond the service shed.
 wallbox(b,[p(31.74,13.86),p(36.39,13.86),p(36.39,16.19),p(31.74,16.19)],20.19,20.38,rim)
 quad(b,[(*p(x,y),z) for x,y,z in [(31.51,13.7,20.37),(36.61,13.7,21.38),(36.61,16.33,21.38),(31.51,16.33,20.37)]],con)
 bx(b,36.47,15.02,20.77,.136,2.43,1.064,rim)
 for y in (13.76,16.23):
  b.mesh([(*p(x,y),z) for x,z in [(31.63,20.24),(36.5,20.24),(36.5,21.36)]],[(0,1,2)],rim)
 b.done()
 b=Batch('Context | northern road and low-rise villas',ENV)
 border=data['1008794738']
 loc=[(-100.52,9.58),(-99.72,13.88),(-57.14,63.25),(-37.08,77.86),(53.41,119.43),(99.14,141.1)]
 import bmesh
 bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
 bm.verts.index_update();verts=[v.co.copy() for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
 rr=random.Random(110);r=rr.uniform
 for i,(f,g) in enumerate(zip(loc,loc[1:])):
  pt,block1,an,l=basis(f,g)
  block1(b,l/2,9.03,-.207-.007*i,l+6.78,12.38,.238,asphalt5)
  block1(b,l/2,2.51,-.129-.007*i,l+1.25,2.12,.182,limetile)
  block1(b,l/2,9.15,-.063-.004*i,l+.03,.115,.052,ochre5)
  for j in range(int(l/7)):
   block1(b,j*7+3.52,13.464,-.054,3.229,.187,.053,cap)
   block1(b,j*7+3.52,5.12,-.054,3.229,.161,.05,cap)
  if i not in (1,3):continue
  for k in range(int(l/18)):
   X=7.83+k*18.25
   z=[7.54,9.82,11.17][k%3]
   block1(b,X,34.14,z*.5,15.11,15.27,z,red if k%2 else halite)
   for j in range(4):
    for m in range(2 if k%3==0 else 3):
     block1(b,X+(j-1.5)*3.18,26.51,1.972+m*3.085,1.87,.31,1.83,panes[2])
     block1(b,X+(j-1.5)*3.18,26.33,1.972+m*3.085,.086,.093,1.84,cap)
   for side in (-1,1):
    quad(b,[(*pt(X+x,34.14+y*side),z+h) for x,y,h in [(-8,8,0),(8,8,0),(5.76,0,3.09),(-5.76,0,3.09)]],terracotta5)
    b.mesh([(*pt(X+x*side,34.14+y),z+h) for x,y,h in [(8,-8,0),(8,8,0),(5.76,0,3.09)]],[(0,1,2)],terracotta5)
   for j in range(2):
    o=pt(X+6.15*(j-.5)+r(-1,1),19.36+r(-2,2))
    up(b,o,-.1,6.15,.186,stem,8)
    for n in range(8):
     t=2.397*n
     c=Vector((o[0]+1.63*cos(t),o[1]+1.63*sin(t),6.44+1.32*sin(t*3)+r(-.5,1.12)))
     b.mesh([tuple(c+v*r(1.36,2.38)) for v in verts],faces,rr.choice(bush))
     for k0 in range(6):
      p0=c+verts[(k0*7+n*3)%len(verts)]*1.72
      b.mesh([tuple(p0+v*r(.42,.919)) for v in verts],faces,rr.choice(bush))
 b.done()
 b=Batch('Xinhua | stair landings and red service doors',Q)
 bx(b,18.63,11.81,21.28,.135,1.234,2.171,red)
 for y in (11.19,12.44):bx(b,18.52,y,21.28,.15,.115,2.17,rim)
 bx(b,18.49,11.81,22.38,.47,1.697,.117,rim)
 for x in [14.1,29.51]:
  for j in range(4):bx(b,x,20.39,1.8+j*.501,.091,.851,.084,zinc)
 b.done()
 b=Batch('Ground | north apron, vents and brickwork',GROUND)
 for j in range(2):
  x=28.11+j*6.69; y=29.01
  for k in [-1,1]:
   bx(b,x+k*2.891,y,.014,.096,5.81,.039,ochre5)
   bx(b,x,y+k*2.905,.013,5.79,.095,.042,ochre5)
  for k in range(-5,6):
   for sign in [-1,1]:
    t=k*.863;w=2.89-abs(t)/2
    line(b,p(x+t*.5-w,y+sign*(-t*.5-w)),p(x+t*.5+w,y+sign*(-t*.5+w)),.019,.067,.018,ochre5)
 for i in range(16):
  x=-3.911+3.06*i
  up(b,p(x,33.58),.09,1.219,.054,iron,6)
  up(b,p(x,33.58),.098,.23,.314,muted,9)
  globe(b,(*p(x,33.58),1.38),.646,bush[i%4])
 b.done()
ochre5=mat('Yellow paint','cca041',.69)
terracotta5=mat('Terra cotta','94523e',.76,0,13)

def laboratory():
 b=Batch('Lab | courtyard elevation and roof',LAB)
 block(b,45,89,39,57,35.51,9,side='',m=halite,flat=False)
 for side in [1,-1]:
  y=57 if side==1 else 39
  v,g,l=facade(b,(89.04,y) if side==1 else (44.96,y),(44.96,y) if side==1 else (89.04,y))
  for i in range(9):
   x=48.88+i*4.37
   a=89.04-x if side==1 else x-44.96
   if i<8:
    for j in range(8):
     u=a-side*2.185
     z=1.975+3.85*j
     g(u,z,3.31,1.884 if j>0 else 3.31,4,2,-.059,.237,jade)
     v(u,-.11,z-1.412,3.422,.24,.922,halite)
     v(u,-.246,z-1.761,3.43,.114,.086,grey)
     for k in [-1,1]:v(u+k*.638,-.291,z, .067,.186,3.86,cap)
     v(u,-.212,z-1.142,3.35,.14,.116,cap)
   if side>0:
    for off in (-.494,.494):
     v(a+off,-.66,17.41,.706,1.365,26.89,halite)
     v(a+off,-1.33,17.53,.589,.153,26.54,porc)
     v(a+off,-1.429,29.45,.471,.089,1.206,grey)
     v(a+off,-1.484,29.48,.062,.042,1.35,alm)
     v(a+off,-1.489,29.47,.512,.047,.069,alm)
    for k in range(8):v(a,-1.341,4.22+k*3.76,.121,.141,.203,zinc)
    v(a,-.59,2.13,1.16,1.287,4.11,facestone)
   else:
    up(b,uv(x,y-.72),3.7,30.86,.691,cool,22)
    for h in (3.91,30.52):up(b,uv(x,y-.71),h,h+.24,.86,cap,22)
   g(a,33.433,2.69,2.197,4,2,-.045,.261,alm)
   for k in [-1,0,1]:v(a+k*.674,-.267,33.47,.094,.186,2.17,cap)
   for j in [-1,1]:v(a+j*2.183,-.157,33.53,.095,.14,4.54,zinc)
  for j in range(8):
   for x in [46.83,86.73]:
    g((89.04-x if side==1 else x-44.96),2.12+j*3.84,1.52,1.69,2,2,-.01,.195,jade)
  v(22.37,-.79,30.91,39.65,1.933,.318,cap)
  v(22.42,-.11,35.79,39.14,.882,.23,cool)
  v(22.62,.08,36.975,39.74,.19,2.31,con)
  v(22.31,-.64,4.07,41.77,1.43,.344,facestone)
  for i in range(10):
   u=3.45+i*4.136
   for off in [-.224,.224]:v(u+off,-.92,36.74,.078,.098,2.32,alm)
   v(u,-.89,37.808,.62,1.739,.17,alm)
  rail(b,uv(47,57+side*.945 if side>0 else 38.05),uv(86.23,57+side*.945 if side>0 else 38.05),35.77,1.23,alm,18)
 b.done()
 b=Batch('Lab | split ridges, high windows and drain channel',ROOFS)
 bb(b,67,48,36.09,40.04,17.98,.72,con)
 for y in (47.83,49.19):
  bb(b,67,y,38.78,41.66,.141,4.81,window5[2])
  for j in range(29):bb(b,46.52+j*1.454,y,38.983,.076,.25,5.25,alm)
 for j in range(23):bb(b,46.69+1.84*j,48.53,36.647,.132,1.87,.137,zinc)
 pitched5(b,45.4,90.54,[(37.46,37.11),(39.26,37.57),(47.83,41.28)],colour=shBlue,sealEnds=False)
 pitched5(b,45.4,88.93,[(49.19,41.24),(56.59,37.72),(58.56,37.1)],colour=shBlue,sealEnds=False)
 for j in range(19):
  y=38.19+j*.524
  h=37.24+(y-38.19)*.419
  bb(b,90.31,y,(h+31.46)/2,.171,.56,h-31.46,window5[j%6])
  bb(b,90.47,y,(h+31.46)/2,.28,.068,h-31.4,alm)
  bb(b,90.51,y,34.95,.32,.43,1.759,grey)
  for k in range(7):bb(b,90.65,y,31.93+k*.694,.091,.556,.062,con)
 bb(b,90.53,43.02,31.57,.51,10.18,.136,cap)
 b.done()





















 b=Batch('Lab | field end and recessed balconies',LAB)
 # separated stair cores, with a high glazed end under the sloped roof
 block(b,85.6,91.73,50,57.64,40.6,9,side='')
 wallbox(b,[uv(*p) for p in [(87,38.02),(91.44,38.57),(92.57,41),(92.57,45),(91.73,47.14),(87,47.14)]],0,31.5,ivory,roof)
 for i in range(8):
  z=2.23+i*3.87
  for x,y,w in [(92.6,42.03,2.95),(92.63,45.04,1.35),(92.25,46.53,.4)]:
   bb(b,x,y,z,.075,w,1.09,panes[0])
   for j in range(round(w)):bb(b,x+.05,y+j*.85-w*.36,z,.067,.05,1.12,gla)
  bb(b,90.32,48.54,z-1.86,3.1,3.17,.22,grey)
  rail(b,uv(91.82,47.09),uv(91.82,50),z-1.74)
  bb(b,87.57,57.77,z,.93,.14,1.17,panes[0])
 for h in (31.51,35.81):bb(b,89.2,43.8,h,2.12,10.23,.24,cap)
 bb(b,89.12,44.5,34.71,.22,11,6.1,panes[2])
 for k in range(18):bb(b,89.31,39.17+k*.62,34.7,.156,.102,6.04,grey)
 for k in range(4):bb(b,89.32,44.47,34.78+k*.32,.18,10.99,.113,cool)
 for j in range(4):
  for i in range(4):bb(b,91.76,52.1+j*.66,37+i*.6,.085,.35,.32,grey)
 b.done()
 b=Batch('Lab | observatory tower',LAB)
 pts=[(40.6,41.34),(48,41.34),(48,58.24),(43,58.24),(40.6,55.86)]
 wallbox(b,[uv(*p) for p in pts],.02,38.44,halite,roof)
 # Upper open mechanical gallery, with a real reveal in front of the balcony.
 wallbox(b,[uv(*p) for p in [(41.81,41.34),(48,41.34),(48,58.24),(43,58.24),(41.81,56.72)]],38.44,42.14,halite,roof)
 for y,Y in [(41.34,49.29),(51.54,55.86)]:
  bb(b,41.16,(y+Y)/2,40.29,1.14,Y-y,3.72,halite)
 bb(b,41.16,50.42,38.79,1.15,2.38,.724,halite)
 bb(b,41.16,50.42,41.612,1.15,2.38,1.081,halite)
 bb(b,40.55,50.42,39.21,.19,2.44,.137,cap)
 line(b,uv(40.6,55.86),uv(43,58.24),40.29,.26,3.71,halite)
 bb(b,41.765,50.43,39.98,.107,2.643,1.944,con)
 for j in range(7):
  y=47.65+j*1.229
  rooftop5(b,46.74,y,42.21,1.01,.825,.82)
  if j>=3:rooftop5(b,46.74,y,43.09,1.01,.825,.82)
 for j in range(4):
  y=51.777+j*1.383
  for k in range(2):
   x=44.73;z=42.241+k*.888
   bb(b,x,y,z+.442,.77,1.199,.88,cap)
   pipe(b,(x-.337,y,z+.45),(x-.449,y,z+.45),.334,con,24)
   for i in range(-4,5):bb(b,x-.488,y+.073*i,z+.45,.044,.018,.673-.017*i*i,zinc)
   bb(b,x,y,z+.866,.914,1.287,.098,iron)
 for i in range(3):bb(b,42.142+i*.51,52.96,42.281,.089,7.363,.085,zinc)
 for j in (41.6,47.14):
  for k in (42.87,49.63):
   bb(b,j,k,43.835,.18,.18,.91,iron)
   bb(b,j,k,44.116,.43,.47,.525,alm)
   pipe(b,(j,k,44.17),(j+.32,k+.206,44.63),.073,grey)
   pipe(b,(j+.32,k+.206,44.63),(j+.59,k+.206,44.64),.066,iron)
 bb(b,44.33,46.719,42.798,8.68,9.134,1.24,porc)
 bb(b,44.33,46.19,43.422,8.86,9.142,.136,roof)
 for j in range(12):
  bb(b,39.967,42.36+j*.706,42.714,.12,.094,.392,zinc)
 for x in (41.12,47.53):
  for y in (43.18,49.58):
   bb(b,x,y,43.843,.54,.82,.66,cap)
   up(b,uv(x,y),43.55,44.53,.059,iron,9)
 for i in range(10):
  z=2.2+i*3.96
  bb(b,42.8,58.16,z,1.4,.24,1.52,gla)
  bb(b,42.94,58.581,z-1.85,2.64,1.028,.17,cool)
  rail(b,uv(41.62,59.07),uv(44.26,59.07),z-1.79)
  for j in (-1,1):
   for k in (-1,1):bb(b,40.51,54.03+j*.29,z+k*.32,.12,.43,.46,panes[0])
   for k in (-1,1):
    X=41.741+.379*j;Y=57.231+.379*j
    line(b,uv(X-.146,Y-.145),uv(X+.145,Y+.145),z+k*.297,.134,.441,window5[1])
  if i%2==0:bb(b,40.5,53.47,z+1.14,.34,4,.25,teal)
 for x in [45.9,46.52,47.14]:
  bb(b,x,58.36,24,.46,.21,30.54,panes[2])
  for i in range(31):bb(b,x,58.48,9.18+i,.5,.105,.042,gla)
 for i,ch in enumerate('实验楼'):sign(ch,(*uv(44.54,58.48),38.54-i*3.32),1.48,1,axis+pi,iron,'Science',LAB)
 for i in range(3):bb(b,40.51,44.08+.73*i,23,.23,.44,32,panes[1])
 loop(b,[uv(*p) for p in pts],42.48,.27,.75,ivory)
 # Interlocking triangular facets of the rooftop sphere
 cen=uv(44.42,46.38)
 up(b,cen,43.33,44.29,3.36,bg,48)
 for z in [43.51,43.79,44.17]:up(b,cen,z,z+.083,3.45,iron,48)
 import bmesh
 m=bmesh.new();bmesh.ops.create_icosphere(m,subdivisions=3,radius=3.8)
 silver=palette('Dome','969da3 b6b9b7 a3a4a0 aaaba6 acadae',.31,0,.43)
 for f in m.faces:
  vs=[v.co+Vector((*cen,46.71)) for v in f.verts]
  mid=sum(vs,Vector())/3
  mid+=(mid-Vector((*cen,46.71))).normalized()*.16
  for r,t in zip(vs,vs[1:]+vs[:1]):
   b.mesh([tuple(r),tuple(t),tuple(mid)],[(0,1,2)],pick(silver))
   b.rod(r,t,.022,zinc,5)
   b.rod(r,mid,.014,zinc,5)
 m.free();b.done()





























 arcade5()










def gym():
 b=Batch('Gym | three stepped roof spans',GYM)
 block(b,54.1,72.95,.071,36.22,16.26,4,6,9,'swn',flat=False)
 block(b,72.92,80.8,-1.97,31.79,15.67,4,3,7,'sn',flat=False)
 # Dual flanks with raised central barrel-shaped daylight strip.
 bb(b,66.63,16.27,21.47,11.25,32.59,12.01,porc)
 for x in (60.86,72.25):
  for j in range(5):
   y=3.49+j*6.284
   bb(b,x,y,26.93,.27,5.34,1.282,window5[2])
   for i in range(7):bb(b,x+.17,y+(i-3)*.713,26.91,.141,.081,1.35,alm)
   bb(b,x,y,27.65,.63,5.66,.117,alm)
   bb(b,x,y+2.941,26.85,.5,.61,2.56,cap)
 pitched5(b,-4.81,32.25,[(72.19,26.32),(81.95,15.89)],True,shBlue)
 pitched5(b,-.33,32.86,[(52.53,15.56),(61.07,26.23)],True,shBlue)
 for j in range(18):
  a=60.44+j*12.32/18;c=a+12.32/18
  def h(x):return 28.37-.0201*(x-66.6)**2
  quad(b,[xyz(a,-.22,h(a)),xyz(c,-.22,h(c)),xyz(c,32.99,h(c)),xyz(a,32.99,h(a))],blue if j%5 else cyan)
  for k in range(18):
   y=-.22+k*1.95
   pipe(b,(a,y,h(a)+.027),(c,y,h(c)+.027),.042,ice if not k%4 else teal,6)
 for k in (-1,1):bb(b,66.59+k*6.25,16.29,27.67,.228,33.21,.3,alm)
 for j in range(7):
  x=54.27+j*.38
  bb(b,x,33.69,16.46,.25,2.97,.14,grey)
 for i in range(8):
  bb(b,59.94+i*3.07,34.72,15.87,2.98,2.24,.14,ice)
  bb(b,59.94+i*3.07,34.72,15.967,.079,2.26,.11,iron)
 for i in range(6):
  rooftop5(b,60.07+i*2.489,36.14,16.32)
 b.done()











 b=Batch('Gym | concave entrance and seven louvred bays',GYM)
 def C(a,r=28.9):
  t=radians(a);return 65+cos(t)*r,-9+sin(t)*r
 def arc(b,a,c,z,w,h,m,r=28.9,steps=60):
  for j in range(steps):line(b,C(a+(c-a)*j/steps,r),C(a+(c-a)*(j+1)/steps,r),z,w,h,m)
 pts=[C(-156+j*65/40) for j in range(41)]+[uv(100.79,1.47),uv(78.71,1.47),uv(78.71,32.13)]
 wallbox(b,pts,.01,13.09,offwall,roof)

 # Flat service deck between the pitch and the curved parapet
 for j in range(23):
  a=-156+j*65/22
  x,y=C(a,29.58)
  s=((x-O[0])*cos(axis)+(y-O[1])*sin(axis));t=-(x-O[0])*sin(axis)+(y-O[1])*cos(axis)
  if s>79:line(b,uv(79,t),uv(s,t),13.132,.042,.026,zinc)
 for cy in (5.48,17.21,27.11):
  bb(b,85.26,cy,13.33,1.48,.84,.44,grey)
  bb(b,85.26,cy,13.56,1.38,.76,.05,con)
 for x in (94.03,95.31,96.64,97.95,99.21,100.52):
  bb(b,x,1.15,13.69,.104,3.12,.125,pearl)
  bb(b,x,-.27,12.45,.14,.14,2.51,pearl)
 for y in (-.35,.71,1.74,2.71):bb(b,97.27,y,13.69,6.69,.095,.137,pearl)
 for j in range(3):
  bb(b,95.44,1.32,3.31+3*j,10.73,.53,.18,bluetint)
  bb(b,95.44,1.13,3.26+3*j,10.78,.093,.16,teal)
 # Side landing and returns at the stair aperture
 for t in [-164.7,-155.98]:
  p,q=C(t,29.18),C(t,34.89)
  line(b,p,q,5.94,.32,11.77,offwall)
  for z in [2.44,6.57,10.68]:line(b,p,q,z,.34,.17,grey)
 for t in [-164.13,-161.43,-158.73]:
  pt,bx,aa,l=basis(C(t+1.35,34.58),C(t-1.35,34.58))
  bx(b,l/2,0,5.77,l+.04,.24,10.91,porc)
  bx(b,l*.5,-.17,3.65,1.11,.156,3.71,panes[0])
  bx(b,l*.5,-.23,3.69,.056,.1,3.63,pearl)
 wallbox(b,[C(a,r) for a,r in [(-164.2,30.29),(-156.1,30.29),(-156.1,34.73),(-164.2,34.73)]],.09,1.98,grey)
 arc(b,-165.5,-155.6,11.39,1.67,.18,bluetint,28.21,16)
 arc(b,-165.5,-155.6,11.27,.086,.21,teal,27.39,16)
 # Short side return under the open end of the beam
 block(b,95.63,101.7,-.52,2.76,11.08,3,n=2,d=1,side='e',m=offwall)
 for z in [3.28,7.12,10.92]:
  bb(b,101.81,1.14,z,.96,3.67,.21,teal)
  bb(b,101.77,1.14,z+.12,1.09,3.71,.095,bluetint)
 for j in range(5):
  bb(b,102.36+j*.39,1.22,.82-.16*j,.42,3.33,1.46-.32*j,gstone)
 # Recessed side wing and turquoise rail beneath the open beam
 for z in (2.22,5.34,8.53):
  bb(b,97.94,1.58,z,5.01,.13,1.59,panes[1])
  for i in range(7):bb(b,95.51+i*.806,1.43,z,.09,.11,1.62,ivory)
  bb(b,97.97,1.22,z-1.14,5.67,1.35,.24,teal)
 bb(b,101.03,2.14,6.61,.71,1.56,12.95,offwall)
 # Border in grass between bent facade and running track.
 for i in range(50):
  t=-156+1.3*i
  wallbox(b,[C(t,26.76),C(t,28.23),C(t+1.3,28.23),C(t+1.3,26.76)],.042,.094,turf)
 arc(b,-156,-91,4.28,2.12,.098,clearlink,27.89)
 arc(b,-156,-91,4.17,.117,.228,champagne,26.86)
 railarc=lambda a,c,r,z:rail(b,C(a,r),C(c,r),z,1.03,champagne,5)
 for j in range(5):railarc(-134+8.28*j,-134+8.28*(j+1),27.59,.14)
 for j in range(13):
  t=-156+j*65/12
  line(b,C(t,26.83),C(t,28.8),4.23,.05,.12,champagne)

 for i in range(7):
  a=-156+i*65/7;c=a+65/7
  pt,bx,th,l=basis(C(c),C(a))
  bx(b,l/2,-.21,2.154,2.91,.44,1.92,panes[1])
  if i in (4,5):
   bx(b,l/2,-.266,1.65,1.68,.424,3.03,ox)
   for dx in (-.42,.42):bx(b,l/2+dx,-.504,1.75,.67,.085,2.57,panes[1])
  for j in range(5):bx(b,l/2+(j-2)*.68,-.463,2.05,.069,.067,2.48,grey)
  bx(b,l/2,-.29,8.31,3.27,.5,6.86,panes[0])
  for dx in [-1.11,-.58,0,.58,1.11]:bx(b,l/2+dx,-.55,8.19,.061,.053,6.65,ox)
  for zz in (5.75,7.62,9.46):bx(b,l/2,-.58,zz,3.28,.11,.06,pearl)
  for j in range(32):
   if (i in [0,2,5] and 0<=j<=4) or (i==5 and 18<=j<=20) or (i==6 and j==13):continue
   bx(b,l/2,-.616,5.018+j*.207,3.22,.178,.172,ivory)
  bx(b,.065,-.967,7.19,.36,.143,.51,rim)
  bx(b,.064,-1.065,7.23,.28,.06,.31,white)
  for u in (0,l):bx(b,u,-.39,8.21,.672,.93,7.74,offwall)
  for h in (1.02,3.51,4.67,11.78):bx(b,l/2,-.53,h,l,.27,.2,grey)
  p,q=C(a,27.07),C(a,28.84);b.rod((*p,4.16),(*q,5.52),.044,iron,7)
 # Sweeping open extension. Both the gallery at right and outer pier leave the floor open.
 b.done()
 b=Batch('Gym | open beam with stone courses',ART)
 arc(b,-166,-65,13.01,1.47,2.52,offwall)
 for z in [12.23,12.31,13.79,13.86]:arc(b,-166,-65,z,.093,.052,grey,28.14,64)
 arc(b,-166,-65,14.34,1.55,.19,cap)
 arc(b,-166,-65,11.81,1.58,.24,grey)
 arc(b,-91,-65,11.65,.76,.17,teal,28.62,22)
 for a in [-164.88,-67.86]:
  x,y=C(a)
  b.box(x,y,5.98,2.82 if a>-90 else 1.54,1.53,11.97,offwall,radians(a)+pi/2)
  b.box(x,y,.13,2.94 if a>-90 else 1.68,1.66,.26,grey,radians(a)+pi/2)
 for j in range(11):
  p,q=C(-163.72,26.86+j*.333),C(-156,26.86+j*.333)
  line(b,p,q,.137+j*.089,.356,.211+j*.178,gstone)
  line(b,C(-163.72,26.72+j*.333),C(-156,26.72+j*.333),.25+j*.178,.052,.031,cap)
 for j,m in enumerate([teal,railing,grey]):
  x,y=C(-153.35+j*1.5,27.71);b.box(x,y,.57,.58,.54,.93,m,radians(-153.35+j*1.5))
  b.box(x,y,1.05,.61,.56,.09,iron,radians(-153.35+j*1.5))
 for i,ch in enumerate('体育馆'):
  a=-102.78-i*11.56
  sign(ch,(*C(a,28.02),13.03),1.89,1,radians(a)-pi/2,red,'Sports',GYM)
 paints=[mat('Jade sports','118363'),mat('Blue sports','157d9c'),mat('Vermilion sports','bb4341')]
 for i,a in enumerate([-153,-144,-132,-96,-90,-83]):
  pt,bx,theta,l=basis(C(a+3,28.05),C(a-3,28.05))
  def V(u,h):return (*pt(l*.5+u*(1 if i%2 else -1),0),13.03+h+u*.19*sin(i*2))
  m=paints[[1,0,2,2,1,0][i]]
  if i in (0,3,5):
   # swimming, diving and ball silhouettes
   if i==0:stroke=[(-.99,.02),(-.67,.25),(-.22,.05),(.35,.09),(.84,.3),(1.15,.11)]
   if i==3:stroke=[(-.99,.14),(-.33,.19),(.3,.08),(.54,.38),(.77,.16)]
   if i==5:stroke=[(-.88,-.59),(-.4,-.23),(-.29,.07),(.19,.42),(.5,.05),(.79,.08)]
   for f,g in zip(stroke,stroke[1:]):b.rod(V(*f),V(*g),.12,m,8)
   globe(b,V(*[(.49,.25),(0,0),(0,0),(.22,.32),(0,0),(.32,.68)][i]),.18,m)
   if i==5:b.rod(V(-.32,-.14),V(.01,-.74),.109,m,7)
   if i==3:
    for j in range(7):b.rod(V(-.96+j*.28,-.25),V(-.81+j*.28,-.08),.069,paints[1],7)
   continue
  b.rod(V(.17,.49),V(.17,.79),.177,m,12)
  for p,q in [((.18,.42),(-.22,-.18)),((-.22,-.18),(.37,-.23)),((.37,-.23),(.64,-.71)),((-.22,-.18),(-.76,-.66)),((.1,.29),(-.52,.48)),((.04,.25),(.58,.12)),((.58,.12),(.89,.49))]:
   b.rod(V(*p),V(*q),.113,m,7)
  if i in [1,4]:b.rod(V(.99,.66),V(.99,.72),.186,m,12)
 b.done()


def fan():
 b=Batch('Fan | radial glazing and skylights',FAN)
 cx,cy=11.1,70.35
 def pt(a,r,z=None):
  p=uv(cx+r*cos(radians(a)),cy+r*sin(radians(a)))
  return p if z==None else (*p,z)
 def band(a,c,r,R,z,h,m,k=24):
  for i in range(k):
   l=a+(c-a)*i/k;q=a+(c-a)*(i+1)/k
   quad(b,[pt(l,r,z),pt(l,R,h),pt(q,R,h),pt(q,r,z)],m)
 wallbox(b,[uv(cx,cy)]+[pt(i,30.87) for i in range(91)],.02,14.91,ivory)
 band(0,90,5.44,28.86,20.09,16.58,shBlue,90)
 wallbox(b,[uv(cx,cy)]+[pt(j*3,5.46) for j in range(31)],14.86,19.96,porc,roof)
 band(0,90,28.86,32.21,16.46,15.93,shBlue,90)
 for i in range(91):
  b.rod(pt(i,5.46,20.13),pt(i,32.21,16.05),.034,cyan,5)
 for r,z,m,w in [(5.43,20.19,iron,.18),(28.86,16.56,iron,.107),(32.17,15.89,teal,.089),(30.9,14.92,grey,.12),(31.35,5.6,teal,.34)]:
  for i in range(90):b.rod(pt(i,r,z),pt(i+1,r,z),w,m,6)
 for a in (0,90):
  b.mesh([pt(a,5,14.81),pt(a,31,14.81),pt(a,31,16.09),pt(a,5,20.17)],[(0,1,2,3)],ivory)
 for i in range(6):
  a=9.7+14.5*i
  for l in [a-4,a-1.33,a+1.33,a+4]:
   b.rod(pt(l,19,18.27),pt(l,23.62,17.58),.119,iron,6)
  for t in range(2):
   r=19+t*2.31
   z=18.24-t*.345
   band(a-4,a+4,r,r+2.31,z,z-.345,gla,3)
  for j in range(3):
   r=19+j*2.31;z=18.28-j*.345
   b.rod(pt(a-4,r,z),pt(a+4,r,z),.095,iron,6)

 # Library: recessed upper gallery, single principal band of windows, low podium.
 for i in range(10):
  a=i*9;c=(i+1)*9
  p,q=pt(a,30.99),pt(c,30.99)
  f,bx,ang,w=basis(p,q)
  for z,h,cols in [(2.25,2.76,5),(11.68,2.56,5)]:
   bx(b,w/2,-.12,z,w-.54,.313,h,ox)
   for j in range(cols):
    u=.29+(j+.5)*(w-.58)/cols
    bx(b,u,-.285,z,(w-.58)/cols-.04,.053,h-.086,pick(window5))
    bx(b,u-(w-.58)/(2*cols),-.355,z,.071,.123,h+.062,alm)
   for j in [1,4]:bx(b,.31+(w-.62)*j/5,-.39,z,.127,.186,h+.061,alm)
   for y in (z+.288*h,z+.5*h,z-.5*h):bx(b,w/2,-.35,y,w-.48,.176,.109,alm)
  bx(b,0,-.167,7.44,.593,.52,14.87,offwall)
  bx(b,w*.5,-.192,7.51,w-.48,.47,4.68,offwall)
  for h in (5.55,9.81,13.38):bx(b,w/2,-.351,h,w+.08,.28,.15,porc)
  bx(b,w/2,-.27,14.551,w-.39,.157,1.69,seal)
  for k in range(5):bx(b,w/2,-.672,13.75+k*.18,w-.178,.072,.048,champagne)
  for k in range(5):bx(b,k*w/5,-.682,14.021,.05,.06,1.121,champagne)
  for off in (.079,w-.079):bx(b,off,-.531,14.492,.242,.429,2.21,rim)
  for k in range(6):bx(b,w/2,-.451,6.35+k*.548,w-.144,.048,.036,grey)
 b.done()
 b=Batch('Fan | segmented shade fins',STEPS)
 for a,c,r in [(1,19,32.71),(19.2,29.6,33.44),(29.71,44.1,32.77),(44.2,59.8,33.45),(59.9,88,32.55)]:
  for rad in [r-1,r-.5,r]:band(a,c,rad-.49,rad,9.39,9.23,bluetint,18)
  for j in range(13):
   t=a+(c-a)*j/12
   b.rod(pt(t,30.87,9.59),pt(t,r,9.14),.039,teal,7)
   if j<12:b.rod(pt(t,r,9.14),pt(t+(c-a)/12,r,9.14),.054,teal,7)
 band(4,87,30.75,32.04,6.05,5.88,bluetint,60)
 for i,ch in enumerate('图书馆'):
  a=27.7+i*4.51
  sign(ch,pt(a,31.44,7.687),1.284,1,axis+radians(a+90),bronze,'Library',STEPS)
 






















 b.done()
 b=Batch('Fan | opposing curved flights descending to centre',STEPS)
 # The two flights meet a common ground-level forecourt at the centre.
 for side in (-1,1):
  def stair(t,inner=False,z=None):
   a=37.6+side*(1.82+13.58*(1.22*t-.22*t*t))
   r=30.75+1.81*math.cos(t*pi*.5)+(0 if inner else 1.99-.82*t)
   return pt(a,r,z)
  for j in range(26):
   a=j/26;c=(j+1)/26;z=(j+1)*.172
   wallbox(b,[stair(a,1),stair(a),stair(c),stair(c,1)],.03,z,gstone,cap)
   line(b,stair(a,True),stair(a),z,.075,.064,cool)
   for inner in [0,1]:
    up(b,stair(a,inner),z,z+1.08,.031,champagne,8)
    for h in [.33,.67,1.07]:b.rod(stair(a,inner,z+h),stair(c,inner,z+h+.172),.033,champagne,8)
  a=37.6+side*15.4;c=37.6+side*21.81
  wallbox(b,[pt(a,30.78),pt(a,31.84),pt(c,31.84),pt(c,30.78)],.02,4.48,porc,cap)
  rail(b,pt(a,33.48),pt(c,33.48),4.49,1.02,champagne,4)
 for j in range(30):
  p,q=pt(22.6+j,31),pt(23.6+j,31)
  line(b,p,q,2.26,.87,4.47,offwall)
  line(b,p,q,4.51,.69,.19,cap)
 for z,w,h,m in [(2.71,1.33,.88,bronze),(2.72,1.13,.69,wood)]:
  x,y=pt(37.6,31.51+(z-2.71)*10);b.box(x,y,z,w,.11,h,m,axis+radians(127.6))
 b.done()
 # Limit this scale to fan facade and stairs; the bridge is separate
 for group in (FAN,STEPS):
  for o in groups[group].objects:
   if o.type=='MESH':o.data.transform(Matrix.Diagonal((1,1,.91,1)))
 b=Batch('Fan | glazed skybridge with supported elbow',LINK)
 # Entrance remains open at ground level
 bridge(b,[(44.62,57.85),(44.62,74.61),(41.19,74.61)],5.57,3.47)
 for u in (43.28,45.96):
  for v in (58.77,72.42):
   bb(b,u,v,2.69,.473,.47,5.38,marble)
   bb(b,u,v,.52,.714,.715,1.04,gstone)
 for v in [59.42,62.37,65.22,68.15,71.12,74.15]:
  for u in (42.79,46.46):
   bb(b,u,v,7.11,.139,.094,2.92,pearl)
   pipe(b,(u,v,8.54),(44.62,v,9.65),.084,pearl)
 b.done()

def streetWings():
 street5()




















 # recessed, open loggias to the right of the gate
 b=Batch('Gate east | balcony recesses and return',WINGS,.015)
 block(b,2.27,11.94,47.45,54.01,22.05,5,side='',m=porc)
 for v in (47.39,49.76,53.63):
  bb(b,1.12,v,10.99,2.45,.32,21.88,porc)
 for i in range(5):
  z=.12+4.36*i
  bb(b,1.14,50.66,z,2.56,6.34,.27,porc)
  bb(b,2.2,51.78,z+1.61,.19,2.67,3.06,ox)
  for j in range(3):bb(b,2.06,50.98+j*.85,z+1.63,.088,.78,2.95,pick(panes))
  for k in range(3):bb(b,2.056,51.86,z+2.46+k*.16,.12,2.71,.037,champagne)
  rail(b,uv(-.1,49.91),uv(-.1,53.44),z+.13,1.02,champagne,3)
  bb(b,.69,50.8,z+.586,.52,1.01,.82,cool)
  bb(b,.4,50.8,z+.58,.056,.83,.61,grey)
  up(b,uv(.858,50.09),z+.12,z+4.25,.049,iron)
  bb(b,1.76,48.56,z+2.13,.122,1.93,4.14,gla)
  for k in range(10):bb(b,1.64,48.56,z+.31+.401*k,.09,1.98,.042,cool)
  for k in range(6):bb(b,1.64,47.67+.357*k,z+2.13,.09,.045,4.14,cool)
 bb(b,.44,50.44,22.1,4.31,8.69,.34,champagne)
 bb(b,.44,50.44,22.31,4.27,8.65,.088,roof)
 for x in [1.51,4.78,7.71,10.7]:
  for z in [2.44,6.71,11.04,15.46,19.77]:
   bb(b,x+1.4,54.05,z,2.13,.19,1.84,panes[0])
   for j in range(3):bb(b,x+.92+j*.58,54.19,z,.076,.081,1.87,champagne)
 b.done()
 b=Batch('Gate west | step-back street facade',WINGS)
 block(b,.08,11.17,70.21,101.3,18.54,4,side='e',m=porc)
 bb(b,5.5,75.61,19.79,10.52,10.32,3.34,porc)
 for k in range(6):
  y=82.98+3.12*k
  for z in [8.69,13.48]:
   bb(b,-.01,y,z,.24,2.15,1.89,ox)
   for j in range(3):
    bb(b,-.18,y+.592*(j-1),z,.135,.52,1.8,gla)
    bb(b,-.29,y+.61*(j-1)-.25,z,.49,.115,1.99,rim)
   bb(b,-.32,y,z+1.05,.64,2.51,.17,cool)
   bb(b,-.24,y,z-.989,.57,2.31,.11,cool)
  bb(b,.03,y,2.03,.18,3.,3.86,panes[1])
  for j in range(-2,3):bb(b,-.094,y+.64*j,2.03,.076,.08,3.89,champagne)
 for z in [4.57,12.25,18.91]:
  bb(b,-.84,75.41,z,2.05,10.65,.158,bluetint)
  if z!=12.25:bb(b,-1.07,91.29,z+(.8 if z<5 else -2.17),2.5,21.18,.144,bluetint)
  bb(b,-1.865,75.41,z,.051,10.65,.162,teal)
  for j in range(4):
   y=71.03+j*2.46
   bb(b,-.87,y,z-.12,1.97,.047,.09,champagne)
   if z>15:pipe(b,(-.09,y,z+1.2),(-1.64,y,z+.035),.024,champagne)
  bb(b,4.91,70.16,z,12.9,1.96,.18,bluetint)
 for y in (70.64,79.43,81.04):bb(b,-.24,y,9.3,.89,1.23,18.48,porc)
 bb(b,-.14,76.19,11.46,.47,6.71,15.87,panes[0])
 for j in range(16):bb(b,-.39,73.01+j*.413,11.48,.095,.05,15.89,ox)
 for j in range(33):bb(b,-.391,76.13,3.94+j*.47,.09,6.56,.056,ox)
 weathered=tilemat('Gate | patched stone','948f87','b9b6ab','726f69',1.318,2.441,.0092)
 nt=weathered.node_tree;mul=next(n for n in nt.nodes if n.type=='MIX_RGB')
 mul.inputs[0].default_value=1.
 ramp=next(n for n in nt.nodes if n.type=='VALTORGB').color_ramp
 ramp.elements[0].position=.543;ramp.elements[0].color=(.672,.684,.684,1)
 ramp.elements[1].position=.601;ramp.elements[1].color=(1.389,1.392,1.4,1)
 bco=next(n for n in nt.nodes if n.type=='TEX_NOISE')
 bco.inputs['Scale'].default_value=2.15
 bb(b,-.51,76.14,11.41,.57,3.78,15.54,weathered)
 for k in range(6):bb(b,-.781,76.14,4.83+k*2.44,.057,3.83,.051,grey)
 for k in range(4):
  bb(b,2.69-k*.15,69.42+k*.23,.15+k*.133,5.57-k*.29,1.49-k*.24,.19,cap)
  bb(b,-.41-k*.18,73.6,.576-k*.133,1.05+k*.29,8.84+k*.14,.17,cap)
 apex=xyz(5.63,75.78,25.68)
 corners=[xyz(x,y,21.41) for x,y in [(.04,70.22),(11.26,70.22),(11.26,81.31),(.04,81.31)]]
 for k,p in enumerate(corners):
  q=corners[(k+1)%4];b.mesh([p,q,apex],[(0,1,2)],shBlue)
  b.rod(p,apex,.076,champagne,7)
  for i in range(1,24):b.rod(Vector(p).lerp(Vector(q),i/24),apex,.018,paleBlue,5)
 b.done()
 b=Batch('Fan street | gallery facing the open court',WINGS)
 block(b,11.05,40.88,68.96,70.42,17.79,4,n=8,side='',m=porc,flat=False)
 frame(b,uv(11.06,68.94),uv(40.85,68.94),9,3,13.26)
 for z in [13.44,17.72]:bb(b,25.81,68.08,z,30.46,2.13,.25,cool)
 for i in range(12):bb(b,11.46+i*2.63,67.32,15.6,.13,.13,4.19,white)
 rail(b,uv(11.16,67.11),uv(40.95,67.11),13.58,1.04,champagne)
 bb(b,25.78,68.82,15.62,29.67,.24,3.84,panes[0])
 for i in range(8):
  bb(b,5.61,80.87+i*2.18,19.91,10.94,.5,.77,rim)
  bb(b,10.64+i*3.16,69.51,19.91,.59,5.19,.74,rim)
 for x in (.49,10.85):bb(b,x,87.83,19.91,.58,20.94,.79,rim)
 for y in (67.11,71.78):bb(b,22.83,y,19.91,24.58,.54,.78,rim)
 for x in [11.56,34.44]:
  bb(b,x,67.31,10.13,.55,.52,20.04,rim)
 block(b,1.12,10.28,92.91,100.33,20.75,4,side='',m=porc)
 block(b,34.45,40.24,66.99,72.09,20.93,4,side='',m=porc)
 for z in [5.36,11.23,16.76]:bb(b,37.29,66.93,z,5.94,.152,.39,grey)
 b.done()

def gate():
 streetWings();mainGate()
 v=Batch('Turret | octagon',GATE)
 c=uv(1.71,1.73)
 for z,h,r,m,r2 in [(0,20.96,4.38,ivory,None),(20.95,21.95,4.79,blue,3.57),(21.95,25.88,3.54,rim,None),(25.88,26.48,3.76,grey,None),(26.48,27.32,3.66,cap,None),(27.32,33.67,3.67,blue,.39),(33.67,34.72,.43,zinc,.16)]:
  v.rod((*c,z),(*c,h),r,m,8,r2)
 for i in range(8):
  a=pi*(i+.5)/4
  for z,h,r,w in [(12.32,15.64,4.12,1.36),(23.92,2.71,3.31,1.38)]:
   for dx in [-.36,.36]:v.box(c[0]+r*cos(a)-dx*sin(a),c[1]+r*sin(a)+dx*cos(a),z,w*.43,.13,h,panes[0],a+pi/2)
 v.done()

def xinhua():
 pt,b,a,n=basis((-42.94,34.32),(2.28,53.02))
 g=Batch('Xinhua | east return and classroom range',Q)
 outline=[pt(x,y) for x,y in [(0,0),(49,0),(49,-4.2),(69.4,-4.2),(69.4,26.57),(48.3,26.57),(48.3,18.76),(-2.03,18.76),(-2.03,6.28),(0,6.28)]]
 H=20.17
 wallbox(g,outline,.05,H,rim,roof)
 for z,w,h,m in [(.57,.62,1.13,grey),(4.1,.49,.41,cap),(15.93,.68,.54,rim),(16.31,.74,.14,cap),(20.04,.79,.32,cool),(20.41,.27,.64,rim)]:loop(g,outline,z,w,h,m)
 def arch(bx,u,z,w,base,depth=0):
  bx(g,u,depth-.25,z,w,.17,1.47,base)
  bx(g,u,depth-.34,z+.42,w,.075,.083,cool)
  for j in (-.27,0,.27):bx(g,u+j*w,depth-.36,z,.056,.05,1.43,rim)
  for j in range(12):
   h=.3*math.sin(pi*(j+.5)/12)
   bx(g,u+w*((j+.5)/12-.5),depth-.25,z+.735+h*.5,w/12+.01,.17,h,base)
   bx(g,u+w*((j+.5)/12-.5),depth-.28,z+.76+h,w/12+.012,.23,.108,cool)
 def wing(p,q,ct,end=False):
  pt1,bx,th,l=basis(p,q)
  w=l/ct
  if end:w=3.513
  for i in range(ct):
   u=(i+.5)*w+(l-8*w)*.5 if end else (i+.5)*w
   if end and i in [0,ct-1]:
    bx(g,2.56 if i==0 else l-2.56,-.133,9.97,5.156,.36,11.47,red)
    bx(g,1.58 if i==0 else l-1.58,-.36,9.97,.107,.118,11.47,cap)
    continue
   bx(g,u-w/2,-.13,9.97,w*.273,.41,11.53,red)
   for j in (-1,1):bx(g,u-w/2+j*w*.14,-.36,9.97,.085,.12,11.53,cool)
   for j in range(4):
    z=2.06+j*3.935;ww=w*.615
    bx(g,u,-.2,z,ww+.213,.31,2.18,cool)
    bx(g,u,-.38,z,ww,.092,1.95,pick(panes))
    for dx in (-1,0,1):bx(g,u+dx*ww*.25,-.45,z,.069,.07,1.98,cool)
    bx(g,u,-.45,z+.47,ww,.07,.077,cool)
    bx(g,u,-.44,z-1.02,ww+.21,.21,.13,grey)
    if end and ((i==3 and j==3) or (i==5 and j in (3,1))):
     for k in (-.24,.24):bx(g,u+k*ww,-.411,z,.422*ww,.065,1.831,cyan)
    if end and j in (1,2) and i<6:bx(g,u,-.568,z+1.131,ww+.418,.844,.134,rim)
    if j and (i+j)%3:
     bx(g,u+.53,-.58,z-1.52,.78,.54,.59,cool)
     bx(g,u+.53,-.862,z-1.52,.59,.046,.41,grey)
   arch(bx,u,18.08,.661*w,panes[2])
  if end:
   for j in range(5):
    u=l/2+2.265+(j-2)*3.327
    bx(g,u,-.299,2.156,3.06,.119,3.772,panes[2])
    for k in [-1,0,1]:bx(g,u+k*.734,-.411,2.156,.084,.17,3.772,rim)
    bx(g,u,-.406,2.903,3.11,.171,.097,rim)
   for i in range(3):
    u=l/2-4.12+i*2.061
    bx(g,u,-1.249,5.036,.873,.561,.821,cap)
    bx(g,u,-1.573,5.036,.647,.091,.634,grey)
   bx(g,l/2+2.265,-1.83,4.28,17.1,3.72,.49,cap)
   bx(g,l/2+2.265,-1.83,4.57,17.27,3.76,.169,roof)
   for i in range(6):
    v=pt1(l/2+2.265+(i-2.5)*3.29,-3.32)
    up(g,v,.15,4.11,.224,rim,16);up(g,v,.12,.68,.33,grey)
   for j in range(3):bx(g,l/2+2.265,-2,.08+j*.137,17.59-j*.18,4.16-j*.19,.162,cap)
 for i,n in [(0,14),(1,1),(2,6),(3,8),(4,6),(5,2),(6,14),(9,2)]:
  wing(outline[i],outline[(i+1)%len(outline)],n,i==3)
 for x,y,w,d,h in [(22,11,6.69,6.23,2.74),(51.23,7.63,6.16,7.04,3.32)]:
  b(g,x,y,H+h/2,w,d,h,cool);b(g,x,y,H+h,w+.53,d+.51,.18,roof)
  for i in range(4):b(g,x+w*.5,y-2.35+i*1.48,H+h*.5,.15,.69,1.07,panes[1])
 # Roof hatch, raised equipment, short parapets and drains on the street end.
 b(g,22.52,14.23,21.22,1.24,.16,2.05,red)
 b(g,39.57,15.35,H+.46,8.5,2.05,.91,cool)
 for j in range(4):b(g,37.21+j*1.437,16.41,H+.49,.98,.086,.54,gla)
 for x in (25.91,36.19,41.98):
  b(g,x,1.975,H+.683,1.194,1.426,1.336,cool)
  up(g,pt(x,1.975),H+1.331,H+1.432,.453,con,18)
 up(g,pt(65.57,23.42),H+.01,H+2.44,.039,teal,8)
 for off in (-.81,.81):g.rod((*pt(65.57,23.42+off),H+.12),(*pt(65.57,23.42),H+1.32),.041,zinc,7)
 for y in (4,7.5,11,14.5,18,21.5):b(g,69.74,y,16.456,.218,.343,.262,grey)
 for i in range(4):b(g,71.13,6.62+i*4.02,4.87,.863,1.066,.696,cap)
 # Flat roof crickets, upstands, central skylight and attached equipment.
 for j in range(26):
  b(g,48.83+j*.801,11.181,H+.025,.027,30.04,.044,iron)
 for x,y,dy in [(61.34,4.72,15.58)]:
  b(g,x,y,H+.29,dy,.254,.566,rim)
  b(g,x,y,H+.601,dy+.177,.304,.103,cap)
 for j in range(4):
  x=53.45+4.36*j
  b(g,x,-3.47,H+.241,.74,.59,.362,cap)
  b(g,x,-3.47,H+.474,.53,.468,.109,grey)
 b(g,58.8,11.16,H+.157,4.71,11.43,.293,grey)
 for i in range(18):
  al=pi*i/18;ar=pi*(i+1)/18
  def L(t,y):return (*pt(58.8+2.1*cos(t),y),H+.33+1.72*sin(t))
  quad(g,[L(al,5.56),L(al,16.76),L(ar,16.76),L(ar,5.56)],ice)
  for j in range(12):g.rod(L(al,5.56+j*1.018),L(ar,5.56+j*1.018),.049,cool,5)
 g.done()
 g=Batch('Xinhua | west drum and lower colonnade',Q)
 centre=pt(-2.01,12.51)
 def P(ang,r):
  return (centre[0]+r*cos(a+ang),centre[1]+r*sin(a+ang))
 up(g,centre,0,21.24,6.34,rim,72)
 up(g,centre,21.24,21.35,6.13,roof,72)
 for z in (4.13,13.58,17.22,20.95,21.53):
  for i in range(72):line(g,P(i*pi/36,6.37),P((i+1)*pi/36,6.37),z,.32,.29,rim)
 for i in range(12):
  p,q=P(i*pi/6,6.55),P((i+1)*pi/6,6.55)
  st,bx,th,w=basis(p,q)
  bx(g,0,-.12,8.85,.68,.45,9.13,red)
  for j in range(3):
   z=5.82+j*3.095
   bx(g,w/2,-.12,z,w-.76,.21,2.37,gla)
   for k in range(5):bx(g,.39+k*(w-.78)/4,-.29,z,.08,.16,2.43,rim)
   bx(g,w/2,-.28,z+.71,w-.74,.11,.095,cool)
  for h in [15.14,18.87]:arch(bx,w/2,h,w-.82,panes[1])
 for i in range(42):
  t=.58*pi+i*1.02*pi/42;u=t+1.02*pi/42
  wallbox(g,[P(t,6.1),P(t,10.14),P(u,10.14),P(u,6.1)],3.76,4.06,rim,roof)
  line(g,P(t,10.14),P(u,10.14),4.2,.186,.32,rim)
  if i%6==0:up(g,P(t,9.68),.04,3.81,.284,rim)
 g.done()













































































def central():
 exterior();porch()
 angle=pi+math.atan2(9.17,33.06);x=-16.37;y=26.72
 tr=Matrix.Translation(Vector((x,y,.029)))@Matrix.Rotation(angle,4,'Z')
 b=Batch('Shenggong | stepped felt and coping',F)
 D=11.75
 for k in (-1,1):
  b.box(k*24.31,D*.5,15.11,.22,D,.41,brickcore)
  b.box(k*24.31,D*.5,15.34,.314,D+.09,.11,zinc)
  b.box(0,D*.5+k*5.81,15.11,48.72,.235,.41,brickcore)
  b.box(0,D*.5+k*5.81,15.34,48.99,.31,.11,zinc)
 b.box(0,8.19,15.381,48.53,7.01,.88,brickcore)
 b.box(0,8.18,15.83,48.45,7.04,.146,sgroof)
 for y in [4.77,11.631]:
  b.box(0,y,16.02,48.75,.192,.37,brickcore)
  b.box(0,y,16.237,48.83,.241,.065,zinc)
 for i in range(36):
  b.box(-23.82+1.34*i,8.16,15.91,.051,6.78,.027,iron)
  b.box(-23.82+1.34*i,2.33,14.984,.043,4.636,.027,con)
 for z in [4.11,8.38,12.71]:
  b.box(-24.45,4.13,z,.18,1.69,1.63,wood)
  for y in [-.38,.38]:b.box(-24.565,4.13+y,z,.082,.71,1.448,glass[3])
  b.box(-24.61,4.13,z+.37,.065,1.51,.079,wood)
  b.box(-24.61,4.13,z-.86,.35,1.82,.083,cap)
 for y in [2.41,8.9]:b.rod((-24.61,y,.12),(-24.61,y,15.29),.047,flash,12)
 for x in (-23.21,-22.04,-20.87,-19.7):
  b.box(x,3.16,15.53,1.018,1.21,1.08,cap)
  b.box(x,3.16,16.11,1.021,1.24,.054,iron)
  b.rod((x,3.16,16.13),(x,3.16,16.18),.421,grey,24)
  for j in range(9):b.box(x+.104*(j-4),2.52,15.56,.049,.066,1,con)
 for i in range(3):
  b.box(-16+i*13.76,8.12,16.026,1.31,1.032,.19,zinc)
  b.box(-16+i*13.76,8.12,16.158,1.29,1.019,.104,cap)
 for yy in (1.5,4.36):
  b.rod((-23.76,yy,15.08),(-17.26,yy,15.08),.088,zinc,12)
  for i in range(6):b.rod((-23.76+1.3*i,yy,15.05),(-23.76+1.3*i,yy,16.32),.036,iron,9)
  b.box(-20.5,yy,16.32,6.66,.088,.117,zinc)














 b.done()
 for name in (A,E,F):
  for ob in groups[name].objects:ob.matrix_world=tr@ob.matrix_world
def west_street_bay(b, a, q, index, count, last_return):
 # The bow and its two straight returns share the same sill and spring line.
 pt, box, _, length = basis(a, q)
 pitch = length / count
 u = pitch * (index + .5)
 width = pitch * .62
 radius = width / 2
 spring = 15.32
 rise = .76
 sill = 12.98

 # Return the backing into the masonry and seat the jambs on the sill.
 box(b, u, -.128, 12.895, width + .35, .32, .19, rim)
 box(b, u, -.08, 14.15, width + .22, .20, 2.38, cap)
 box(b, u, -.196, 14.151, width, .046, 2.338, panes[1])
 for sign in (-1, 1):
  box(b, u + sign * (radius + .055), -.173, 14.15, .11, .19, 2.36, rim)

 # Profile the head and its stone surround with a shared elliptical curve.
 steps = 28
 curve = [(cos(pi * k / steps), sin(pi * k / steps)) for k in range(steps + 1)]
 def point(x, depth, z):
  return (*pt(u + x, -depth), z)

 def crown(offset, depth):
  return [point((radius + offset) * x, depth, spring + (rise + offset) * z)
          for x, z in curve]

 ring = steps + 1
 strips = [(k, k + ring, k + 1 + ring, k + 1) for k in range(steps)]
 inner = crown(0, .218)
 b.mesh([point(0, .218, spring)] + inner, [(0, k + 1, k + 2) for k in range(steps)], panes[1])
 # The outer reveal extends behind the wall, closing the side view.
 b.mesh(crown(.11, .27) + crown(.11, -.02), strips, cap)
 b.mesh(inner + crown(0, .27), strips, cap)
 b.mesh(crown(0, .27) + crown(.11, .27), strips, rim)
 box(b, u, -.265, spring + rise + .09, .24, .13, .29, rim)
 box(b, u, -.24, 15.22, width, .065, .069, rim)
 for sign in (-1, 1):
  height = spring + rise * sqrt(1 - .39 ** 2) - sill
  box(b, u + sign * radius * .39, -.24, sill + height / 2, .063, .065, height, cool)

 # One column per bay boundary, including the end of the final return.
 for x in ([index * pitch, length] if index == count - 1 and last_return else [index * pitch]):
  center = pt(x, -.116)
  up(b, center, 12.49, 16.76, .118, rim, 16)
  for z, r, height in ((12.58, .174, .16), (12.71, .143, .1),
                       (16.53, .139, .09), (16.65, .173, .16)):
   up(b, center, z - height / 2, z + height / 2, r, cap, 16)

 # Recessed courses in the panel between the second and third rows.
 panel_width = pitch * .58 + .19
 box(b, u, -.042, 8.034, panel_width, .11, 1.62, cap)
 half, height = panel_width / 2, .81
 for outer, inner in ((0, .09), (.112, .19)):
  lip = inner - outer
  for sign in (-1, 1):
   box(b, u + sign * (half - outer - lip / 2), -.107, 8.034,
       lip, .02, 2 * (height - outer), cool)
   box(b, u, -.107, 8.034 + sign * (height - outer - lip / 2),
       2 * (half - inner), .02, lip, cool)
 box(b, u, -.107, 8.034, panel_width - .424, .02, 1.196, cool)

def west():
 b=Batch('West | short return and straight east range',WEST)
 p=[(x+1.1,y-.77) for x,y in poly(74)];p=p if area(p)>0 else p[::-1]
 wallbox(b,p,.03,17.02,rim,roof)
 for z in (4,12.31,16.93,17.43):loop(b,p,z,.45,.4,cap)
 for side,(a,q) in enumerate(zip(p,p[1:]+p[:1])):
  dist=math.dist(a,q)
  # The five short west facets each take one bay too; do not skip turns <4 m.
  frame(b,a,q,max(1,round(dist/3.4)),4,15.94,kind=1,arched=side<=6)
  pt,bx,ang,l=basis(a,q)
  count=max(1,round(l/3.4))
  for i in range(count):
   bx(b,i*l/count,-.21,8.12,.59,.47,7.84,red)
   if side<=6:
    west_street_bay(b,a,q,i,count,side==6)
    continue
   u=(i+.5)*l/count;w=l/count*.62
   bx(b,u,-.341,14.301,w+.31,.2,2.61,cap)
   bx(b,u,-.464,14.31,w,.128,2.3,panes[1])
   for k in range(13):
    zz=.605*math.sin((k+.5)*pi/13)
    bx(b,u+w*((k+.5)/13-.5),-.472,15.43+zz/2,w/13+.012,.132,zz+.006,panes[1])
    bx(b,u+w*((k+.5)/13-.5),-.512,15.49+zz,w/13+.024,.201,.163,cap)
   for j in (-1,0,1):bx(b,u+j*w*.251,-.563,14.33,.065,.09,2.32,cap)
   bx(b,u,-.577,15.22,w+.096,.129,.086,rim)
 b.box(-65,10.43,18.1,8.14,5.62,2.24,grey,.27)
 b.box(-65,10.43,19.2,8.63,5.91,.28,roof,.27)
 b.done()


def athletics():
 b=Batch('Oval | five lanes and markings',M)
 pt,bx,theta,_=basis((60.14,32.72),(61.1277,32.875))
 def capsule(r):
  return [pt(r*cos(pi*i/80),s*43.24+r*sin(pi*i/80)) for s,lo in [(1,0),(-1,80)] for i in range(lo,lo+81)]
 wallbox(b,capsule(27.37),-.012,.042,clay)
 wallbox(b,capsule(20.19),.043,.076,field)
 for i in range(6):loop(b,capsule(20.27+i*1.15),.087,.069,.016,white)
 loop(b,capsule(20.02),.086,.251,.013,roof)
 bx(b,-26.99,4,.063,3.41,98,.081,clay)
 for i in range(6):bx(b,-23.13-i*.17,42-i*.19,.113,6.72,.068,.017,white)
 for k in [-1,1]:
  for y in range(-38,43,20):
   up(b,pt(27.7*k,y),0,7.6,.115,cool)
   bx(b,27.65*k,y,7.78,.51,.46,.4,cool)
 # perimeter fence facing the main quad
 for j in range(34):
  y=-42+2.8*j;bx(b,-28.97,y,1.15,.113,.108,2.27,railing)
  if j%10 in [4,5] or j==33:continue
  for i in range(7):bx(b,-28.97,y+1.4,.21+i*.315,.033,2.8,.037,railing)
  for i in range(1,10):bx(b,-28.97,y+i*.28,1.13,.027,.024,2.01,railing)
 b.done()
 b=Batch('Grandstand | six tiers and central green awning',M)
 for i in range(6):
  x=28.43+i*.856;h=.39+i*.352
  bx(b,x,0,h/2,.866,84,h,seats)
  bx(b,x,0,h,.87,84,.08,cool)
  for y in (-31,-11,11,31):
   bx(b,x+.16,y,h+.113,.36,18,.19,seats)
 for z in [2.68,3.16]:bx(b,33.11,0,z,.08,84,.065,railing)
 for i in range(43):bx(b,33.11,i*2-42,2.58,.081,.084,1.24,railing)
 for y in (-15,-7.5,0,7.5,15):
  for x in (28.35,32.94):bx(b,x,y,2.14,.114,.132,4.29,railing)
  bx(b,30.53,y,4.18,6.35,.136,.19,railing)
 bx(b,30.53,0,4.37,6.37,30.44,.135,mat('Emerald canopy','118065',.27,.2))
 bx(b,27.41,0,4.58,.15,30.6,.79,bg)
 for i in range(30):bx(b,30.77,i-14.5,4.48,5.99,.07,.06,railing)
 for i in range(3):bx(b,28.55+i*.64,0,.66+i*.37,.44,30.15,.17,cool)
 rail(b,pt(28.09,-15),pt(28.09,15),.49,1.02,railing)
 b.done()
 b=Batch('Pitch | 4 basketball courts and striped football turf',M)
 for t in range(63,68):
  ps=poly(t);cen=Vector((sum(e[0] for e in ps)/4,sum(e[1] for e in ps)/4))
  pt,box,a,w=basis(ps[0],ps[1]);d=math.dist(ps[0],ps[-1])
  box(b,w/2,-d/2,.101,w,d,.04,turf if t==63 else ball)
  if t==63:
   for i in range(5):box(b,w/2,-d*(i+.25)/5,.125,w,d/10,.009,turf2)
  L0=w*.5-.84;Y=d*.5-.81
  for k in (-1,1):
   box(b,w*.5+k*L0,-d*.5,.148,.093,Y*2,.015,white)
   box(b,w*.5,-d*.5+k*Y,.148,L0*2,.094,.015,white)
  box(b,w*.5,-d*.5,.148,L0*2,.109,.015,white)
  if t!=63:up(b,pt(w*.5,-d*.5),.132,.143,1.59,redball,42)
  ring(b,*pt(w*.5,-d*.5),.157,4.03 if t==63 else 1.59,.112,white)
  for k in (-1,1):
   yc=-d*.5+k*Y
   if t==63:
    for j in (-1,1):box(b,w/2+j*8.2,yc-k*3.22,.147,.11,6.44,.018,white)
    box(b,w/2,yc-k*6.44,.147,16.4,.115,.018,white)
    for j in (-1,1):box(b,w/2+j*2.55,yc,1.09,.12,.12,2,white)
    box(b,w/2,yc,2.15,5.23,.122,.11,white)
   else:
    box(b,w/2,yc-k*2.61,.133,4.28,5.09,.016,redball)
    for j in (-1,1):box(b,w/2+j*2.15,yc-k*2.63,.154,.101,5.26,.016,white)
    box(b,w/2,yc-k*5.26,.154,4.3,.102,.016,white)
    ring(b,*pt(w/2,yc-k*5.26),.154,1.67,.087,white)
    ring(b,*pt(w/2,yc-k*1.16),.154,6.19,.09,white,a+(pi if k==1 else 0),a+(2*pi if k==1 else pi),34)
    box(b,w/2,yc+k*.69,.57,1.25,1.51,.91,teal)
    box(b,w/2,yc+k*.69,1.12,1.18,1.26,.21,panes[0])
    for side in [-1,1]:
     def pole(dx,dy,z):return (*pt(w/2+side*dx,yc+k*dy),z)
     for x,y in [(.12,1.13),(1.36,1.13),(-1.03,3.53)]:b.rod(pole(.44,x,y),pole(.36,1,3.48),.059,cool,6)
     b.rod(pole(.41,.25,1.42),pole(.4,-1.03,3.52),.057,cool,6)
    box(b,w/2,yc-k*1.02,3.49,1.79,.076,.97,cool)
    box(b,w/2,yc-k*1.02,3.49,1.59,.085,.81,gla)
    for j in (-1,1):
     box(b,w/2+.31*j,yc-k*1.081,3.41,.053,.052,.49,white)
     box(b,w/2,yc-k*1.081,3.41+.22*j,.62,.052,.061,white)
    ring(b,*pt(w/2,yc-k*1.35),3.151,.254,.057,red,k=24)
    for j in range(12):
     a0=j*pi/6
     def net(r,z,A):return (*pt(w/2+r*cos(A),yc-k*1.35+r*sin(A)),z)
     for s in (-1,1):b.rod(net(.252,3.15,a0),net(.162,2.82,a0+s*pi/6),.009,cool,4)
 b.done()

def plant():
 import bmesh
 m=bmesh.new();bmesh.ops.create_icosphere(m,subdivisions=2,radius=1)
 m.verts.index_update();verts=[v.co.copy() for v in m.verts];faces=[tuple(v.index for v in f.verts) for f in m.faces];m.free()
 trees=Batch('Tree study',T)
 def tree(x,y,r):
  h=rn(1.48,2.09)*r
  trees.rod((x,y,0),(x,y,h),r*.088,stem,7,r*.051)
  for i in range(11):
   angle=2*pi*i/10;xx=x+cos(angle)*r*.52;yy=y+sin(angle)*r*.52
   center=Vector((xx,yy,h+r*rn(.01,.53))) if i<10 else Vector((x,y,h+.75*r))
   trees.rod((x,y,h*.52),center,r*.032,stem,5,r*.014)
   trees.mesh([tuple(center+Vector((v.x,v.y,v.z*1.24))*rn(.42,.59)*r) for v in verts],faces,pick(bush))
   if i%2==0:
    for j in range(9):
     ang=j*2.4
     p=center+Vector((cos(ang),sin(ang),rn(-.84,1.23)))*r*.49
     trees.mesh([tuple(p+v*rn(.11,.38)*r) for v in verts],faces,pick(bush))

 # No trees in the bleacher strip or beyond the NE bend
 for x,y,dx,dy,n,sz in [(-48,65,5.25,2.48,16,3.1),(-88,21,3.6,4.21,8,2.63),(-34,5.85,4.86,1.35,4,3.31),(-68,22,5.17,1.27,4,2.38),(29.6,20,-1,6.54,5,2.47),(21,86,-5.41,-2.32,3,2.39),(-81.8,-9,3.13,-4.41,5,1.66)]:
  for i in range(n):
   if rn(0,1)>.1:tree(x+i*dx+rn(-.34,.34),y+i*dy+rn(-.34,.34),rn(sz*.72,sz*1.14))
 trees.done()
def refine():
 innerCourt5()




















 # Shallow portico on the north side, roof service boxes and seams.
 b=Batch('Xinhua | entrance steps and roof details',Q)
 pt,bx,a,l=basis((-42.94,34.32),(2.28,53.02))
 bx(b,21.8,19.21,3.38,14.22,1.33,6.74,grey)
 for i in range(8):bx(b,17.06+i*1.36,19.94,3.32,1.24,.2,5.04,panes[0])
 for j in range(6):bx(b,21.8,21.97,.09+j*.161,15.72-j*.39,5.52-j*.45,.184,cap)
 for x in [15.3,17,26.6,28.3]:bx(b,x,22.74,3.88,.72,.81,6.01,cool)
 bx(b,21.8,21.46,6.94,14.66,5.66,.48,rim)
 bx(b,21.8,21.46,7.23,14.69,5.7,.17,roof)
 sign('新华楼',(*pt(21.8,24.38),6.82),.99,1.83,a+pi,bronze,'Xinhua',Q)
 for x,y in [(7,2.39),(11,15.81),(41.18,3.76),(56.1,22.4),(30.9,3.74)]:
  for j in range(2):
   bx(b,x+1.59*j,y,20.77,1.35,1.25,1.13,cap)
   up(b,pt(x+1.59*j,y),21.34,21.45,.47,iron,16)
 for k in range(29):bx(b,k*1.61,9.4,20.213,.018,18.58,.024,grey)
 for i in range(4):bx(b,50.48+i*5.82,11.22,20.211,.051,29.94,.053,zinc)
 b.done()
 # Soft blue gradient at the camera horizon with the original daylight for lighting.
 nt=S.world.node_tree;ns=nt.nodes;lk=nt.links.new
 bgd=ns.new('ShaderNodeBackground');bgd.inputs[0].default_value=(.58,.72,.84,1);bgd.inputs[1].default_value=1.6
 mix=ns.new('ShaderNodeMixShader');lightpath=ns.new('ShaderNodeLightPath')
 lk(lightpath.outputs['Is Camera Ray'],mix.inputs[0]);lk(ns.get('Background').outputs[0],mix.inputs[1]);lk(bgd.outputs[0],mix.inputs[2]);lk(mix.outputs[0],ns.get('World Output').inputs[0])


def additions():
 b=Batch('Gym | street-side lattice and curb',ART)
 for j in range(26):
  x=85.24+j*1.92
  # Curb facing the blue-roofed wing
  bb(b,x,-13.92,.56,.085,.093,1.14,railing)
  if j<25:
   for h in [.16,.92,1.08]:bb(b,x+.96,-13.92,h,1.93,.059,.059,railing)
   for k in range(1,10):bb(b,x+k*.192,-13.92,.54,.024,.023,.78,railing)
 for x in (104,110.85,117.38,123.7):
  bb(b,x,-11.47,.09,3.14,3.1,.19,turf)
  up(b,uv(x,-11.48),.08,3.8,.112,stem)
  for j in range(14):
   p=Vector(xyz(x,-11.48,4.1))+Vector((cos(2.4*j),sin(2.4*j),.73*sin(.4*j)))*.97
   globe(b,p,.455,bush[(j+1)%6])
   rr=random.Random(j+int(x))
   for k in range(91):
    a0=rr.uniform(0,2*pi);size=rr.uniform(.07,.28)
    c=p+Vector((rr.uniform(-.71,.71),rr.uniform(-.71,.71),rr.uniform(-.86,.96)))
    u=Vector((cos(a0)*size,sin(a0)*size,rr.uniform(-.18,.18)))
    w=Vector((-sin(a0)*size*.64,cos(a0)*size*.64,.118))
    b.mesh([tuple(c-u),tuple(c-w),tuple(c+u),tuple(c+w)],[(0,1,2,3)],rr.choice(bush))
 b.done()
 b=Batch('Court | stone border, drains and plantings',GROUND)
 for u in (45.84,50.02):
  line(b,uv(u,54.01 if u<46 else 70.39),uv(u,70.35 if u<46 else 97.52),.066,.13,.054,gstone)
 # Hatch and narrow paving at the skybridge
 for x in (49.18,54.86):line(b,uv(x,60.92),uv(x,64.41),.04,.094,.024,gold)
 for y in (60.92,64.41):line(b,uv(49.18,y),uv(54.86,y),.04,.094,.024,gold)
 for k in range(-5,9):
  for sign0 in [-1,1]:
   y=61+k*.75
   x=max(0,min((60.92-y)*sign0,(64.41-y)*sign0));X=min(5.65,max((60.92-y)*sign0,(64.41-y)*sign0))
   if X-x>.01:line(b,uv(49.19+x,y+sign0*x),uv(49.19+X,y+sign0*X),.039,.038,.012,gold)
 for i in range(8):
  u=57.14+i*4.13
  line(b,uv(u,58.52),uv(u,63.15),.032,.074,.015,cool)
  line(b,uv(u-.34,63.15),uv(u+.34,63.15),.032,.074,.015,cool)
 b.done()
 # Shallow kiosks and recessed plinths flanking the entry
 b=Batch('Entry | windows, sills and door hardware',WINGS,.009)
 for v in (73.88,75.92,77.96):
  bb(b,-.115,v,2.11,.14,1.88,2.09,panes[0])
  for i in (-1,1):bb(b,-.206,v+i*.85,2.13,.141,.081,2.22,champagne)
  bb(b,-.189,v,2.53,.13,1.84,.071,champagne)
  bb(b,-.211,v,1.03,.34,2,.1,grey)
 for v in (54.13,69.93):
  for i in range(6):
   x=1.56+i*2.17
   bb(b,x,v,1.94,2.12,.16,3.61,panes[2])
   for j in (-1,1):bb(b,x+1*j,v,1.88,.061,.24,3.73,ox)
   bb(b,x,v,2.91,2.11,.28,.09,ox)
 for v in (54.44,69.56):
  bb(b,6.27,v,3.86,12.81,.95,.21,wood if v<62 else teal)
 for k in range(2):
  bb(b,19.94+k*4.29,54.98,.46,.91,.61,.81,cap)
  globe(b,xyz(19.94+k*4.29,54.98,1.16),.516,bush[k])


 b.done()
 # Round balconies visible above the gate behind the east classroom wing
 b=Batch('Lab | round return balconies',LAB)
 for z in [26.35,30.31,34.27]:
  bb(b,40.46,50.41,z+1.21,.23,1.85,2.47,panes[1])
  cc=uv(40.55,50.47)
  up(b,cc,z-.24,z,1.43,cool,40)
  def r(i):return uv(40.55-1.38*sin(pi*i/16),50.47+1.38*cos(pi*i/16))
  for i in range(17):
   up(b,r(i),z,z+1.08,.022,champagne,6)
   if i:line(b,r(i-1),r(i),z+1.08,.057,.051,pearl)
 for i in range(3):
  for j in range(3):bb(b,40.49,53.16+i*.71,39+j*.69,.23,.4,.44,con)
 b.done()
 # Tree in front of the fan-side wing; branches and individual leaf sprays
 b=Batch('Street plane tree | branches and leaf sprays',T)
 rng=random.Random(117);r=rng.uniform
 o=Vector(xyz(-8.08,82.53,0))
 b.rod(o,o+Vector((.18,.34,4.42)),.304,stem,14,.18)
 for i in range(16):
  t=i*2.4;v=Vector((cos(t),sin(t),0));low=o+Vector((.12,.21,r(2.1,4.26)))
  mid=low+v*r(.68,1.95)+Vector((0,0,r(1.1,2.16)))
  b.rod(low,mid,r(.066,.147),stem,8,.059)
  for j in range(7):
   p=mid+v*r(.49,1.47)+Vector((r(-1.49,1.49),r(-1.49,1.49),r(.12,2.32)))
   b.rod(mid,p,.049,stem,6,.014)
   for h in range(13):
    e=p+Vector((r(-1,1),r(-1,1),r(-1.08,1.3)))
    if h%3==0:b.rod(p,e,.017,stem,5,.004)
    mi=rng.choice(bush)
    for k in range(12):
     w=e+Vector((r(-.51,.51),r(-.51,.51),r(-.52,.54)))
     t=r(0,2*pi);l=r(.128,.337)
     xx=Vector((cos(t)*l,sin(t)*l,r(-.14,.16)));yy=Vector((-sin(t)*l*.51,cos(t)*l*.51,r(-.13,.13)))
     b.mesh([tuple(w-xx),tuple(w+yy),tuple(w+xx),tuple(w-yy),tuple(w+Vector((0,0,.07)))],[(1,0,4),(2,1,4),(3,2,4),(0,3,4)],mi)
 b.done()

def metric_uvs():
 import numpy as np
 for o in S.objects:
  if o.type!='MESH' or o.name=='Plinth':continue
  me=o.data
  n=len(me.vertices);nf=len(me.polygons);nn=len(me.loops)
  if nn==0:continue
  pos=np.empty(n*3,dtype='f');me.vertices.foreach_get('co',pos);pos=pos.reshape((-1,3))
  normal=np.empty(nf*3,dtype='f');me.polygons.foreach_get('normal',normal)
  count=np.empty(nf,dtype=np.int32);me.polygons.foreach_get('loop_total',count)
  idx=np.empty(nn,dtype=np.int32);me.loops.foreach_get('vertex_index',idx)
  loc=pos[idx,:];rot=axis if any(g.name[:2] in ['21','22','23','24','42','43','44','45','30','31','32','33','34','35'] for g in o.users_collection) else 0
  x=loc[:,0]*cos(rot)+loc[:,1]*sin(rot);y=loc[:,1]*cos(rot)-loc[:,0]*sin(rot)
  no=normal.reshape((-1,3)).repeat(count,axis=0)
  nx=no[:,0]*cos(rot)+no[:,1]*sin(rot);ny=no[:,1]*cos(rot)-no[:,0]*sin(rot)
  top=np.abs(no[:,2])>.68
  u=np.where(top,x,np.where(abs(nx)>abs(ny),y*np.sign(nx),-x*np.sign(ny)))
  v=np.where(top,y,loc[:,2])
  buf=np.stack((u,v),axis=1).astype('f').flatten()
  uv_layer=me.uv_layers.new(name='Surface_metres',do_init=False);uv_layer.data.foreach_set('uv',buf)
  if any(g.name[:2] in ['30','31','32','33','34','35','36','21','22','23','24','42','43','44','45'] for g in o.users_collection):
   # Preserve geometry and place the origin on each individual component.
   offset=Vector(((pos.min(axis=0)+pos.max(axis=0))*.5).tolist())
   me.transform(Matrix.Translation(-offset));o.matrix_world=o.matrix_world@Matrix.Translation(offset)
  me.update()
 B.context.view_layer.update()


ENV='40 校外参照  |  近似街区，可隐藏'
SMALL='41 场景细节  |  示意车辆与季节植物'
def local_resize(ob,fx,fy,fz,xx,yy,zz):
 ref=Matrix.Translation(Vector((*O,0)))@Matrix.Rotation(axis,4,'Z')
 ob.data.transform(ref@Matrix.Translation(Vector((xx,yy,zz)))@Matrix.Diagonal((fx,fy,fz,1))@ref.inverted())
def detail4():
 # Align the right loggia to its projecting roof, including the front return
 local_resize(B.data.objects['Gate east | balcony recesses and return'],1.048,1.18,.902,-1.65,-9.72,0)
 local_resize(B.data.objects['Street plane tree | branches and leaf sprays'],2.01,1.94,1.13,5.12,-78.61,-.07)
 b=Batch('Entry | projecting loggia, fascia and side reveal',WINGS)
 for i in range(5):
  z=.11+3.935*i
  bb(b,-1.94,51.12,z,2.39,5.56,.21,porc)
  rail(b,uv(-2.66,49.3),uv(-2.66,53.72),z+.11,.91,champagne,4)
  bb(b,-2.04,49.92,z+.487,.73,1.32,.79,grey)
  bb(b,-2.45,49.92,z+.489,.093,1.15,.59,cool)
  bb(b,-2.51,49.92,z+.489,.071,.9,.47,gstone)
 for y in (49.17,53.63):
  bb(b,-2.06,y,9.89,2.36,.56,19.82,porc)
 bb(b,-1,49.73,19.92,4.66,10.11,.23,roof)
 for i in range(4):
  bb(b,2.21,48.7+i*1.77,20.57,1.17,1.36,.92,cap)
  bb(b,1.59,48.7+i*1.77,20.54,.127,1.17,.57,grey)
 for j in range(4):
  z=6.24+3.94*j
  bb(b,1.53,47.02,z,.5,2.52,3.57,panes[0])
  for i in range(11):bb(b,1.21,47.02,z+(i-5)*.31,.12,2.62,.047,cool)
  for i in range(8):bb(b,1.21,47.02+(i-3.5)*.32,z,.12,.046,3.51,cool)
 # Mechanical ledge on the experimental building facing the running track
 bb(b,92.83,53.33,4.24,2.46,9.09,.28,cap)
 rail(b,uv(93.99,49.12),uv(93.99,57.69),4.37,.89,champagne)
 for i in range(4):
  bb(b,92.64,51.27+1.58*i,4.91,.91,1.26,1.12,cool)
  bb(b,93.11,51.27+1.58*i,4.93,.075,1.08,.85,grey)
 for j in range(4):
  bb(b,92.96+j*.29,54.23,.51-j*.127,.36,5.92,.98-j*.254,gstone)
 bb(b,91.79,54.4,1.9,.19,5.99,3.65,panes[1])
 for k in range(9):bb(b,91.99,51.79+k*.65,1.9,.12,.073,3.65,ox)
 # recessed bays and broad light wall between them
 for k in range(6):
  y=82.98+3.12*k
  for z in (8.69,13.48):
   bb(b,-.48,y,z,1.2,2.1,2.37,panes[1])
   for q in (-1.5,-.5,.5,1.5):
    bb(b,-1.27,y+q*.55,z,.45,.146,2.34,rim)
   for q in (-1,0,1):
    bb(b,-1.141,y+q*.55,z,.13,.42,2.28,gla)
   for j in (-1,1):bb(b,-.69,y+j*1.24,z,1.38,.85,4.8,porc)
   for j in (-1,1):bb(b,-.69,y,z+j*1.78,1.38,2.18,1.36,porc)
   bb(b,-1.57,y,z+1.16,.4,2.26,.149,cool)
 for z in (6.19,15.98):bb(b,-.7,91.31,z,1.46,20.32,.77,marble)
 bb(b,-3.3,49.73,19.88,.196,10.15,.46,pearl)
 bb(b,.28,54.11,12.32,6.68,1.09,.155,bluetint)
 for z in (5.36,16.72):
  bb(b,-1.02,91.11,z,2.39,20.73,.171,gla)
  for j in range(16):pipe(b,(-.2,81.39+j*1.29,z+.78),(-2.08,81.39+j*1.29,z+.05),.023,champagne)
 for j in range(6):
  bb(b,.06,82.9+3.12*j,17.6,.41,2.77,1.29,panes[0])
  for k in [-1,0,1]:bb(b,-.22,82.9+3.12*j+k*.79,17.63,.14,.08,1.31,ox)
 for j in range(7):
  bb(b,-1.4,81.42+j*3.12,10.91,.12,.079,10.62,cap)
 # Thin roof edge, vertical strip and folding sign stands
 for i in range(5):
  bb(b,-.41,72.34+i*.37,2.54,.96,.18,3.2,cap)
 for v in (56.36,67.9):
  for t in range(3):
   c=v+(.76 if v>61 else -.76)*t
   for x in (-.79,-.3):bb(b,x,c,.62,.084,.91,1.18,champagne)
   bb(b,-.849,c,.67,.046,.84,.87,teal if v<61 else red)
   bb(b,-.899,c,.87,.032,.65,.13,white)
 b.done()
 # Pavement beyond the modelled kerb and the one-storey edge of the entrance.
 b=Batch('Entrance | sidewalk and side pavilion',GROUND)
 bb(b,-9.14,66.1,-.022,6.64,47.51,.061,limetile)
 for i in (-1,1):
  for k in range(-2,11):
   x1=-12.4;x2=-5.84;y=V0+3.62*k
   line(b,uv(x1,y+i*x1),uv(x2,y+i*x2),.025,.086,.029,gstone)
 bb(b,-10.11,52.55,1.56,2.89,3.64,3.12,marble)
 bb(b,-10.12,52.56,3.18,3.31,3.98,.17,cool)
 bb(b,-11.57,52.13,1.68,.08,2.31,1.75,panes[1])
 for i in range(4):bb(b,-11.63,51.01+i*.76,1.68,.088,.089,1.8,pearl)
 bb(b,-11.63,53.85,1.05,.16,.74,1.68,red)
 for i in range(6):bb(b,-11.73,53.85,1.52-i*.19,.06,.58,.071,pearl)
 bb(b,-9.51,53.71,4.78,.14,.132,3.15,zinc)
 bb(b,-9.51,54.11,6.39,.54,1.07,.22,grey)
 bb(b,-11.78,46.4,1.1,1.87,8.6,2.2,porc)
 bb(b,-11.74,46.4,2.29,2.41,9.11,.19,pearl)
 for j in range(7):
  bb(b,-12.74,42.65+1.2*j,1.39,.081,1.1,1.27,panes[1])
  bb(b,-12.83,42.65+1.2*j,1.63,.14,1.13,.056,pearl)
 bb(b,-1.25,71.62,2.33,.29,2.08,1.76,panes[0])
 bb(b,-1.42,71.62,1.4,.55,2.28,.11,cap)











 bb(b,-.32,75.94,20.04,.82,7.19,1.89,panes[1])
 for j in range(13):bb(b,-.81,72.46+j*.574,20.02,.13,.079,1.86,ox)
 bb(b,-.82,75.94,20.38,.14,7.21,.086,ox)
 b.done()
 # Slender parapet courses, rooftop fans and a small utility block.
 b=Batch('West roof | plant and courses',WEST)
 a=(-43.99,5.54);q=(-71.47,-1.51)
 pt,bx,theta,w=basis(a,q)
 for i in range(7):
  bx(b,1+i*3.88,.04,17.66,.71,.36,.59,cap)
 for j in range(8):bx(b,13,-1-j*1.43,17.103,25,.041,.049,iron)
 for j in range(4):
  bx(b,3.51+1.25*j,-2.27,17.61,.96,.91,1.1,grey)
  up(b,pt(3.51+1.25*j,-2.27),18.17,18.24,.34,iron,16)
 b.done()
def setting4():
 asphalt=mat('Asphalt','525761',.87,0,6)
 pavement=mat('Sidewalk','a28a7c',.8,0,11)
 stone=mat('Distant stone','92897f')
 tileRoof=mat('Brick roofs','8b5041')
 urban=palette('Surroundings','637480 475a6c 697780 536677 4e606c',.41,0,.24)
 light=mat('Office strips','8b99a1',.48)
 b=Batch('Context | street and footways',ENV)
 bb(b,40,0,-.72,620,800,.39,pavement)
 bb(b,-22.21,63.64,-.28,20.5,260,.47,asphalt)
 bb(b,85,-26.58,-.26,240,17.56,.464,asphalt)
 for j in range(-8,31):
  for dy in (-1,1):
   bb(b,-22.21+dy*3.71,7.26*j,-.01,.134,2.76,.045,white)
   bb(b,7.26*j,-26.58+dy*3.63,-.008,2.76,.11,.05,white)
 for i in [-1,1]:
  bb(b,-22.21+i*.158,60,-.01,.095,240,.055,cap)
  bb(b,77.98,-26.58+i*.148,-.01,220,.095,.054,cap)
 bb(b,103,-14.66,-.11,66.87,5.97,.16,pavement)
 for j in range(8):bb(b,139,-32.87+j*1.67,.004,4.26,.69,.033,cap)
 b.done()
 b=Batch('Context | massing beyond the frame',ENV)
 # Vary height in the distant skyline. Only a scale and light reference.
 for i,(x,y,w,d,h) in enumerate([(254,110,21,30,76),(258,74,24,33,110),(243,37,31,26,129),(307,17,42,42,114),(223,122,15,12,46),(255,151,26,22,85),(287,205,34,28,65),(215,70,21,42,12),(194,15,23,21,30),(148,-55,25,21,34),(110,-48,39,25,31),(73,-50,29,25,33),(37,-47,29,19,21),(-78,48,28,27,12),(-72,83,22,25,10),(-69,118,24,27,15),(-71,156,27,29,14)]):
  bb(b,x,y,h*.5,w,d,h,urban[i%5] if h>35 else stone)
  bb(b,x,y,h,w+.53,d+.49,.61,cap)
  if x<0:
   ridge(b,x-w/2,x+w/2,y-d/2,y+d/2,h+.37,3.12,True)
   frame(b,uv(x+w/2,y-d/2),uv(x+w/2,y+d/2),8,max(2,round(h/3.55)),h)
  if x>=0:
   for z in range(2,int(h),4):
    bb(b,x,y,z,w+.32,d+.32,.39,light if h>35 else cool)
    if h<=35:bb(b,x,y,z+1.72,w+.15,d+.12,2.16,urban[(i+1)%5])
   for j in range(round(d/2)):
    bb(b,x-w*.5-.22,y-d/2+2*j,h*.51,.36,.16,h*.98,light)
   for j in range(round(w/2)):
    bb(b,x-w*.5+2*j,y+d*.5+.18,h*.5,.22,.36,h,cap if h<43 else light)
   if y<0:
    for j in range(round(w/5)):
     bb(b,x-w*.5+5*j,y+d/2+.32,h*.5,.58,.57,h,cap)
    bb(b,x,y+d*.5+.37,4.8,w,1.76,.52,grey)
    bb(b,x,y+d*.5+.32,3,w,.71,3.47,panes[0])
    bb(b,x,y+d/2+.81,4.18,w,.48,.74,tileRoof)
    for k in range(int(w//4)):
     bb(b,x-w/2+2.45+k*4,y+d/2+.77,2.1,.27,1.24,4.2,stone)
    for k in range(4):
     bb(b,x,y+d/2+2.4-k*.35,.12+k*.21,w,2.33-k*.34,.25+k*.21,cap)
    for k in range(int(h//4)):
     bb(b,x,y+d/2+.83,5.97+k*4,w,.89,.18,stone)
     for j in range(int(w//4)):
      bb(b,x-w/2+2+j*4,y+d/2+.37,4+k*4,.164,.48,3.94,cap)
 b.done()
 # Cars are individual shape studies providing scale, no plates or people.
 b=Batch('Setting | parked vehicles',SMALL,.047)
 def car(x,y,a,m):
  c,s=cos(a),sin(a)
  def q(u,v,z):return xyz(x+u*c-v*s,y+u*s+v*c,z)
  def vol(u,v,z,l,w,h,m):b.box(*q(u,v,z),l,w,h,m,axis+a)
  vol(0,0,.61,4.39,1.86,.73,m);vol(.15,0,.34,3.82,1.72,.22,iron)
  vs=[q(u,v,z) for z,dx,dy in [(.94,1.59,.884),(1.51,.99,.719)] for u,v in [(-dx+.13,-dy),(dx+.13,-dy),(dx+.13,dy),(-dx+.13,dy)]]
  for i in range(4):quad(b,[vs[i],vs[(i+1)%4],vs[(i+1)%4+4],vs[i+4]],panes[0]);b.rod(vs[i],vs[i+4],.05,m,6)
  vol(.13,0,1.525,2.07,1.49,.091,m)
  for k in [-1,1]:
   b.rod(q(.14,k*.88,.95),q(.14,k*.73,1.54),.056,iron,6)
   vol(-2.216,.65*k,.69,.062,.43,.194,cool);vol(2.218,.64*k,.7,.072,.42,.22,red)
   for xx in (-1.36,1.39):
    b.rod(q(xx,k*.81,.352),q(xx,k*.98,.352),.321,seal,16)
    b.rod(q(xx,k*.99,.352),q(xx,k*1.01,.352),.199,zinc,16)
 for j,m in enumerate([white,iron,panes[2],cool,grey,white,iron,cap]):car(55.1+4.14*j,60.92,pi/2,m)
 for j,m in enumerate([cool,white,red,iron,white,light]):car(79+8.2*j,-20.31,0,m)
 for j in range(9):car(8.2+j*5.5,-31.14,.016,[white,iron,grey,cap,teal,white,red][j%7])
 for j in range(8):car(-54.6+2.7*j,-47.76,-pi*.47,[iron,white,grey,cap,teal,white,red][j%7])
 for j in range(6):car(-39.13-j*3.35,-40.38,-pi*.55,[white,grey,red,iron,panes[2]][j%5])
 for j in range(5):car(-15.52,-46.17-j*8.17,pi/2,[iron,white,red,cap,iron][j])
 for j in range(4):car(-15.43,103+j*6.6,pi/2,[white,iron,grey][j%3])
 for j in range(7):
  x,y=(-42.94+(1.63+2.56*j)*.924-24.24*.382,34.32+(1.63+2.56*j)*.382+24.24*.924)
  car((x-O[0])*cos(axis)+(y-O[1])*sin(axis),-(x-O[0])*sin(axis)+(y-O[1])*cos(axis),.392+pi*.5-axis,[white,iron,grey,teal,cool,white,roof][j])
 b.done()
 b=Batch('Seasonal detail | clipped trees at court edge',SMALL)
 rng=random.Random(327)
 for x,y in [(6,16),(1,14)]:
  stem0=Vector((x,y,0));c=stem0+Vector((0,.2,4.34))
  b.rod(stem0,c,.283,stem,13,.194)
  for j in range(5):
   a=j*2.43;w=c+Vector((1.15*cos(a),1.15*sin(a),rng.uniform(1.56,3.91)))
   b.rod(c,w,.139,stem,11,.073)
   for i in range(4):
    q=w+Vector((rng.uniform(-.75,.75),rng.uniform(-.75,.75),rng.uniform(.37,1.5)))
    b.rod(w,q,.062,stem,7,.022)
 b.done()

def all_site():
 S.name='新华中学 | 实拍机位天井与屋面复原 v5'
 S['地图来源']=src['attribution'];S['说明']='三段视频及实景图校正的室外概念模型。单体高度、楼间距、遮挡部位为目估。'
 site();athletics();gym();laboratory();fan();gate();xinhua();central();west();plant()
 lightsetup();refine();additions();detail4();setting4(); supplement5()
 B.data.objects['September'].rotation_euler=Vector((-.72,.37,-1.23)).to_track_quat('-Z','Y').to_euler()
 for f in list(B.data.fonts):
  if f.filepath and not any(o.type=='FONT' and o.data.font==f for o in S.objects):B.data.fonts.remove(f,do_unlink=True)
 baseplane=Batch('Plinth','14  展示底板')
 baseplane.box(0,0,-1.69,2800,2800,1.25,sur)
 baseplane.done()
 cam=camera('01 西南侧总览',(-166,-304,352),(0,0,7.55),44)
 cam.data.type='ORTHO';cam.data.ortho_scale=279
 top=camera('02 总平面 北向上',(0,0,360),(0,0,0),38);top.data.type='ORTHO';top.data.ortho_scale=256
 ne=camera('03 操场望向实验楼',(90,151,70),(10,10,11.25),31)
 ge=camera('04 体育馆',(62.15,7.87,29.17),(47.1,-29,9.84),19.73)
 ent=camera('05 校门斜俯视',xyz(-34,56.5,25.5),xyz(4,68.4,7.77),26.96)
 fa=camera('06 扇形楼与玻璃连廊',xyz(64,120,56.78),xyz(26.8,87,8.61),27.7)
 ax=camera('08 校门中轴',xyz(-34,V0,9.3),xyz(4,V0,8.31),34.6)
 high=camera('09 上方看通道',xyz(-29,V0,25.19),xyz(33,V0+1.34,20.22),33)
 rev=camera('10 广场看向校门',xyz(137,73.8,40.8),xyz(54,68.4,9.5),33)
 eye=camera('11 门下平视',xyz(-5,V0,1.72),xyz(47,V0,3.69),24)
 strip=camera('12 两栋楼之间',xyz(24,61.5,158),xyz(24,61.5,0),43)
 strip.rotation_euler=(0,0,axis-pi/2);strip.data.type='ORTHO';strip.data.ortho_scale=88
 ble=camera('07 东侧看台',(72,16,6.1),(89,33,1.87),25)
 titles={13:'天井与教学楼',14:'图书馆与架空入口',15:'实验楼正立面',16:'教学楼街面',17:'转角塔与三组屋顶',18:'观测球与分离屋脊',19:'全景复查',20:'新华楼东端',21:'圣功楼校内侧',22:'校门正上方',23:'新华楼西端圆厅',32:'新华楼与圣功楼院落'}
 for i,title in titles.items():camera('%02d '%i+title,xyz(42,66,33),xyz(26,22,8),29)
 turn=camera('24 由门内右转看架空层',xyz(29.03,61.31,1.68),xyz(32.73,45.08,4.1),20)
 under=camera('25 架空层内看天井',xyz(32.2,43.6,1.66),xyz(26.65,14.42,5.52),20)
 yard=camera('26 天井中看教学楼',xyz(27.21,37.88,1.68),xyz(26.7,13.92,8.16),17)
 back=camera('27 从天井向校门方向',xyz(24.37,18.8,1.71),xyz(30.71,43.71,6.1),21)
 openTop=camera('28 天井正上方',xyz(28,31.5,130),xyz(28,31.5,0),28)
 openTop.rotation_euler=(0,0,axis-pi/2);openTop.data.type='ORTHO';openTop.data.ortho_scale=91.5
 def sgcam(n,p,q,l):
  tr=Matrix.Translation(Vector((-16.37,26.72,.029)))@Matrix.Rotation(pi+math.atan2(9.17,33.06),4,'Z')
  return camera(n,tr@Vector(p),tr@Vector(q),l)
 brickeye=sgcam('29 圣功楼砖墙近看',(2.46,-4.995,3.1),(.98,0,3.89),39.1)
 sgface=sgcam('30 圣功楼室外庭院',(28.83,-13.66,3.05),(10.1,0,7.48),20.36)
 from cal5 import calibrated
 controls=json.loads((lab/'v5.json').read_text())
 cams={n:calibrated(S,n,d) for n,d in controls.items()}
 metric_uvs()
 setup_view(cams['Atrium'])
 S.render.resolution_x=1920;S.render.resolution_y=780
 S.view_settings.exposure=.18
 sun=B.data.objects['September']
 sun.data.energy=3.65;sun.data.angle=.19
 sun.rotation_euler=Vector((.54,.45,-1.2)).to_track_quat('-Z','Y').to_euler()
 if not preview:
  B.ops.wm.save_as_mainfile(filepath=str(out/'XinhuaCampus.blend'),compress=True)
  # Export the standalone building after recentering in detail_v5.py
  writefbx([M,Q,G,T,A,E,F,LAB,GYM,FAN,GATE,WEST,ENTRY,LIGHT,WINGS,GROUND,LINK,STEPS,ART,SMALL,ENV,YARD,ARCADE,STREET,ROOFS],'Campus.fbx')
 if '--model-only' in sys.argv:return
 for n,d in controls.items():
  if selected and n not in selected:continue
  if n in ('Entry','High'):
   sun.data.energy=6.1;sun.data.angle=.041
   sun.rotation_euler=Vector((.41,.97,-.84)).to_track_quat('-Z','Y').to_euler()
  elif n=='Reverse':
   sun.data.energy=6.4;sun.data.angle=.028
   sun.rotation_euler=Vector((.93,1.37,-1.43)).to_track_quat('-Z','Y').to_euler()
  else:
   sun.data.energy=3.65;sun.data.angle=.19
   sun.rotation_euler=Vector((.54,.45,-1.2)).to_track_quat('-Z','Y').to_euler()
  if n=='Atrium':sun.data.energy=1.59;sun.data.angle=.64;sun.rotation_euler=Vector((.67,1.2,-.65)).to_track_quat('-Z','Y').to_euler()
  if preview:shot(cams[n],lab/('v5p-'+n+'.png'),d['w'],d['h'],3)
  else:
   k=1.5 if n=='Reverse' else 2
   shot(cams[n],out/(n+'.png'),int(d['w']*k),int(d['h']*k),13)
 if True:
  groups[ENV].hide_render=True
  groups[SMALL].hide_render=True
  sun.data.energy=2.88;sun.data.angle=.328;sun.rotation_euler=Vector((-.72,.37,-1.23)).to_track_quat('-Z','Y').to_euler()
  for c,n,w,h in [(turn,'Turn',1600,942),(under,'Under',1600,942),(yard,'Yard',1600,1050),(back,'Back',1600,968),(openTop,'Open',1500,1360),(brickeye,'Brick',1500,990),(sgface,'SgFront',1600,1080),(cam,'Campus',1600,1300),(strip,'Court',1180,970),(eye,'Inside',1440,810),(top,'Plan',1320,1390)]:
   if selected and n not in selected:continue
   if preview:shot(c,lab/('v5p-'+n+'.png'),w//2,h//2,3)
   else:shot(c,out/(n+'.png'),w,h,16)
all_site()
