from pathlib import Path
import json,re,math
p=Path(__file__).resolve().parent
cams=json.loads((p/'cams5.json').read_text(encoding='utf8'))
frames=json.loads((p/'v5.json').read_text(encoding='utf8'))
guide=[["Atrium","t40","天井俯看",13,14,"Y","先看弧形门头的朝向，再对照左侧带格栅的雨廊。","柱子从玻璃幕墙前方升到檐梁。雨廊分格、门头两翼长度和台阶弧度仍有偏差。正下方的地面细节见漫游画面。"],["Library","t54","架空入口",14,15,"I","沿右侧扇形屋顶的左边缘，看教学楼的玻璃体量和底层开口。","右转入口已挑空，玻璃幕墙留在楼上。连廊、楼顶机房和实验楼在这个角度的遮挡仍与原片不同。"],["Street","t70","教学楼街面",16,17,"O","先看三排十字窗，再看上方的竖格、深色平台和白色机房。","三排十字窗各九组，侧翼增加窄竖窗和通高玻璃。角塔露出范围、楼顶雨棚和街道路口仍有偏差。"],["Corner","t43","转角塔",17,18,"K","比较角塔的锥顶、侧翼坡面和另一侧的平屋面。","锥顶下分设八角窗和水平檐线。长坡屋面、实验楼背面与机房的前后遮挡是这一组最明显的误差。"],["Science","t38.5","实验楼",15,16,"U","从竖排楼名向左，检查上层四扇窗、双柱及层间窗。","檐下有独立栏杆和窄挑檐，左右端墙开窗分开处理。柱距与两侧墙厚仍是近似值。"],["Dome","t48.5","天文球",18,19,"L","看球体三角拼缝、分层基座、露台和球后方两条屋脊。","两片坡面中间留有高侧窗和凹槽。平台设备按可见轮廓建模，球体尺寸和远端屋脊有误差。"],["Red","t8","两楼之间",21,23,"B","检查实验楼端墙的斜顶玻璃、楼梯阳台、右后方的圣功楼。","这一角度同时看到体育馆的高侧窗和圣功楼屋顶。树冠与设备位置为示意，天文球露出的范围和坡面高度有差异。"],["North","t27","新华楼",20,21,"N","沿屋面采光带检查矮墙，再看端墙拱窗和下层门廊。","端墙保留三排常规窗，拱窗在最上层。遮棚深度、邻楼间距和前方绿化仍需进一步核实。"],["Fan","t14","扇形楼",6,9,"9","横向扫过六组天窗，再看弧形檐口和两侧楼梯。","每组天窗按三列两排分格，弧面上层设窗带和格栅。左檐、连廊转角、楼梯落点以及右下邻楼遮挡仍有偏差。"],["Gym","t29","体育馆",4,8,"8","沿弧梁看独立端柱、七组百叶和右侧台阶，再看坡顶前的平屋面。","增建了中部采光顶和两侧斜坡。坡顶高度、台阶宽度和运动图案仍按画面近似。"],["Wide","t75","全校远景",19,20,"M","对照跑道转弯、实验楼、圣功楼和新华楼的先后关系。","这一组适合看楼群相对位置。右侧两楼的间距、开阔地尺度和植被仍有偏差，远处城市只作体量参照。"],["Gate","t63","校门斜视",5,5,"5","沿玻璃顶两条斜棱看檐角、柱脚和左右墙面。","左翼增加窄窗、挑檐、竖向玻璃及斑驳饰面。树冠、右侧阳台进深与远处连廊仍和原片有差异。"],["Vestibule","t3","门顶俯视",22,22,"V","从正上方看玻璃顶的格数和校名牌后方的铺地。","门下仍能看到菱形铺地。顶角高度、玻璃透光、右侧屋面色泽与左侧塔身比例仍是估计。"],["Entry","m14.4","正门平视",8,10,"0","对照门楣、两根立柱和远处连廊的可见高度。","正门向内有通向广场的连续开口。门卫小房、牌匾字形和柱脚饰面做了简化。"],["High","m3.1","越过门顶",9,13,"T","对照塔楼尖顶、右侧玻璃机房、圆阳台和门后视线。","可见圆阳台及楼顶格窗。屋面高差、操场露出范围和楼间遮挡仍有不同，未复原画面上的活动字幕。"],["Reverse","reverse","广场回望",10,12,"R","以近处玻璃连廊为准，观察门顶、弧形楼和广场空地。","门梁在这一视角仍然偏高，连廊转角与右侧扇形楼存在偏移。未复原活动人群和临时设施。"],["Drum","t18","西端圆厅",23,31,"F4","检查两层拱窗和弧形柱廊，再看右侧圣功楼的屋面高差。","圆厅顶高于后面平屋面，屋顶装饰、侧面空调和砖楼外阶落点仍有误差。"],["BrickCourt","t23","圣功楼外院",32,32,"F5","看右侧圣功楼的长墙、独立外阶和左侧圆厅之间的空地。","外阶沿墙的位置用两个航拍角度估算。近处西侧楼遮挡较多，窗框、砖缝和相邻楼间距为近似值。"]]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):
 return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
src=(p.parent/'Unity'/'Assets'/'CampusView.cs').read_text(encoding='utf8')
lines={int(line.split('case ')[1].split(':')[0]):line for line in src.splitlines() if 'case ' in line}
checks=[];params=[]
A=math.atan2(.605,.796)
c,s=math.cos(A),math.sin(A)
for n,f,title,cam,id,key,tip,note in guide:
 d=frames[n];C=cams[str(cam)]
 elements=re.findall('P\\(([^)]+)\\)',lines[id])
 assert len(elements)==3
 pos,F,up=([float(q.strip('f')) for q in el.split(',')] for el in elements)
 hf=float(lines[id].split('hf=')[1].split('f')[0])
 params.extend([math.dist(pos,C['pos']),math.dist(F,C['fwd']),math.dist(up,C['up']),abs(hf-C['hf'])])
 r=cross(F,up)
 for (_,xyz,mark,weight),proj in zip(d['points'],d['proj']):
  x,y,z=xyz;pos0=(x*c-y*s-14.93,x*s+y*c-102,z)
  rel=[q-j for q,j in zip(pos0,pos)]
  dist=dot(rel,F)
  assert dist>0,(n,xyz)
  scale=d['w']*.5/math.tan(math.radians(hf*.5))/dist
  xy=[d['w']*.5+scale*dot(rel,r),d['h']*.5-scale*dot(rel,up)]
  checks.append(math.dist(xy,proj))
assert len(checks)==326 and max(checks)<.005 and max(params)<.0001
print('Camera serialization and reprojection check',len(guide),'cameras',len(checks),'points')
print('Maximum C# vs Blender control reprojection error (pixel)',round(max(checks),6))
print('This checks camera transcription, not agreement with footage.')
