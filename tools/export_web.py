"""Export compressed quantized draw batches. Run with Blender 5.3 in background."""
import bpy as B, numpy as np
import gzip,struct,math,io,json,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
hd='--arc03' in sys.argv
arc='--arc' in sys.argv or hd
src=root/'Blender'/('Arc/XinhuaCampus-Arc.blend' if arc else 'XinhuaCampus.blend')
if hd:src=root/'Blender'/'Arc03'/'XinhuaCampus-Arc03.blend'
B.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=B.context.scene
dst=root/'web'/'world';dst.mkdir(exist_ok=True,parents=True)
folder=root/'build'/('walk-hd' if hd else 'light')
light=np.load(folder/'mapping.npz')
if hd:
 dst=folder
 # Decode physical textures from the actual packed Blender images.
 (folder/'maps').mkdir(exist_ok=True)
 families=('ceramic','stucco','stone','metal','asphalt','roof')
 for family in families:
  for slot in ('N','R'):
   im=B.data.images['Arc03_'+family+'_'+slot]
   assert im.packed_file
   (folder/'maps'/(family+'_'+slot+'.png')).write_bytes(im.packed_file.data)
 used={}
 def finish(m,kind,card):
  if card and '树皮' not in m.name:return 7
  if kind==3:return 3
  if m.name.startswith('03 · 五人制') or '草坪倒伏' in m.name:kind=6
  if '玻璃' in m.name or 'glazing' in m.name.lower():kind=1
  if m.name.startswith(('03 · 院前','03 · 沿街地坪')):kind=5
  if m.name in used:family,rough=used[m.name]
  else:
   family=0
   if m.node_tree:
    for node in m.node_tree.nodes:
     if node.type=='TEX_IMAGE' and node.image and node.image.name.startswith('Arc03_'):
      family=1+families.index(node.image.name.split('_')[1]);break
   rough=max(0,min(3,round((m.roughness-.2)/.205)))
   used[m.name]=(family,rough)
  return kind+family*8+rough*64

batches=[];triangles=0
if arc:
 sys.path.insert(0,str(root/'tools'))
 import arc_foliage
 plants={}
 for o in s.objects:
  if o.type=='MESH' and not o.hide_render and arc_foliage.plant(o.data):
   plants.setdefault(o.data.name,[]).append(o)
# 20 cm horizontal cells. This coarse wall mask is for camera control only.
mask=np.zeros((1290,1290),np.uint8)
def walls(xyz,faces):
 delta=xyz[faces,2]
 ids=np.where((delta.min(1)<1.9)&(delta.max(1)>.38))[0]
 if not len(ids):return
 p=xyz[faces[ids]]
 for z in [.46,1.52]:
  edges=[]
  for i,j in [(0,1),(1,2),(2,0)]:
   a,b=p[:,i],p[:,j]
   active=(a[:,2]<z)!=(b[:,2]<z)
   t=(z-a[:,2])/np.where(active,b[:,2]-a[:,2],1)
   edges.append(np.where(active[:,None],a[:,:2]+t[:,None]*(b[:,:2]-a[:,:2]),np.nan))
  q=np.array(edges).transpose(1,0,2);q=q[np.isfinite(q)].reshape(-1,2,2)
  if not len(q):continue
  q=q*5+645
  for a,b in q:
   n=int(np.max(abs(b-a)))+1
   if n>2700:continue
   xy=(a+(b-a)*np.linspace(0,1,n+1)[:,None]).astype(np.int32)
   xy=xy[((xy>=0)&(xy<1290)).all(axis=1)]
   mask[xy[:,1],xy[:,0]]=1
def batch(pts,t,mat,palette,lightuv=None,instances=None):
 global triangles
 if not len(t):return
 # Keep a single indexed vertex for each combination of position index and colour.
 key=t.astype(np.int64)*256+mat[:,None]
 refs,index=np.unique(key.ravel(),return_inverse=True)
 verts=pts[refs//256];rgba=palette[refs%256]
 low=verts.min(0);span=np.maximum(verts.max(0)-low,.001)
 xyz=np.rint((verts-low)*(65535/span)).clip(0,65535).astype('<u2')
 indices=index.astype('<u2' if len(refs)<65536 else '<u4')
 def align(buf):return buf+b'\0'*(-len(buf)%4)
 data=struct.pack('<2I6f',len(verts),len(index)+(0x80000000 if lightuv is not None else 0x40000000 if instances else 0),*low,*span)
 data+=align(xyz.T.copy().tobytes())+rgba.tobytes()
 if lightuv is not None:
  data+=np.rint(lightuv[refs//256]*65535.).clip(0,65535).astype('<u2').tobytes()
 data+=align(indices.tobytes())
 if instances:
  data+=struct.pack('<I',len(instances))+arc_foliage.transforms(instances)
  print('Plant',instances[0].data.name,len(t),len(instances),flush=True)
 batches.append(data);triangles+=len(t)*(len(instances) if instances else 1)
for obj in s.objects:
 # Lettering on both gates, the buildings and the motto is stored as curves.
 lettering=arc and obj.type=='CURVE'
 if (obj.type!='MESH' and not lettering) or obj.hide_render or obj.name=='Plinth':continue
 me=obj.to_mesh() if lettering else obj.data
 name=obj.name
 instances=plants.get(me.name) if arc else None
 if instances and obj!=instances[0]:continue
 vs=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',vs)
 mat=np.array(obj.matrix_world)
 pts=(vs.reshape((-1,3))@mat[:3,:3].T+mat[:3,3]).astype('f')
 nt=len(me.loop_triangles);t=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('vertices',t)
 t=t.reshape(-1,3)
 ids=np.empty(nt,np.int32);me.loop_triangles.foreach_get('material_index',ids)
 pal=[]
 for m in me.materials:
  rgb=np.rint(255*np.clip(np.array(m.diffuse_color[:3]),0,1)**(1/2.2))
  fl=1 if any(n in m.name.lower() for n in ['glaz','pane','glass','window_','curtain']) else 0
  if m.name in ('Gate sandstone','Ceramic','Fine cream ceramic','Wall ceramic strips','Gym offwhite tile','Gate | patched stone','Arc stone courses'):
   fl=2
  if m.name.startswith('Trees_'):fl=3
  if m.name.startswith(('RedClay_','Clay_','Brick vertical','Terra cotta','Clay blocks')):fl=4
  if m.name in ('Apricot paving','Courtyard','Sidewalk','Landing quarry tile'):fl=5
  if m.name in ('Turf','Field stripe','Playing field'):fl=6
  if m.name in ('Blue laminated canopy','Link glazing','Platinum glass'):fl=1
  if arc:
   if '玻璃' in m.name:fl=1
   if m.name.startswith(('花瓣','叶片','巷 • 冬青','巷 • 花瓣')):fl=3
   if m.name.startswith(('地砖','弯道 • 人行道')):fl=5
   if m.name.startswith(('航 • 草坪','航 • 硅PU','航 • 颗粒跑道')):fl=6
  if hd:fl=finish(m,fl,instances is not None)
  pal.append([*rgb,fl])
 if not pal:pal=[[150,150,150,0]]
 table=np.array(pal,dtype=np.uint8)
 if instances:
  geom=arc_foliage.simplify(vs.reshape(-1,3),t,ids,[m.name for m in me.materials],cards=hd)
  if hd:
   assert np.count_nonzero(table[geom[2],3]==7)%2==0
  batch(*geom,table,instances=instances)
  continue
 if name.startswith(('Front / fired','East end / solid','Shenggong | rear fired','Entrance vestibule / brick')):
  # Modelled brick faces remain visible, but hidden box faces are expensive on phones.
  v=pts[t[:,1]]-pts[t[:,0]];w=pts[t[:,2]]-pts[t[:,0]]
  norm=np.cross(v,w)
  keep=(np.linalg.norm(norm,axis=1)>.00655)&(np.abs(norm[:,2])<.001)
  t=t[keep];ids=ids[keep]
 if name.startswith(('Tree study','Street plane tree','Court | layered','Context | mixed','Context | northern')):
  # Retain the canopy silhouette, cull some fine leaves and split by spatial extent.
  sel=pts[t[:,0]]
  if name.startswith('Context | mixed'):
   keep=(sel[:,2]<3)|((np.arange(len(sel))//4)%3==0)
   t=t[keep];ids=ids[keep];sel=sel[keep]
  cells=(sel[:,0]//50)*100+sel[:,1]//50
  for cell in np.unique(cells):
   mask0=cells==cell; batch(pts,t[mask0],ids[mask0],table)
  continue
 if not arc and not name.startswith(('Shenggong | rear fired','Front / fired','East end / solid','Seasonal','Setting','Context','Ground','Diamond','Campus base','Pitch','Oval')):
  walls(pts,t)
 if name in light:
  # A mapped loop gets its own UV. Retain indexed sharing everywhere else.
  charts=light[name]
  starts=charts[:,0].astype(np.int32)
  if hd:
   assert starts.min()>=0 and starts.max()+3<len(me.loops)
   assert len(np.unique(starts))==len(starts)
  corners=(starts[:,None]+np.arange(4)).ravel()
  loops=np.empty(len(me.loops),np.int32)
  me.loops.foreach_get('vertex_index',loops)
  newpts=np.concatenate((pts,pts[loops[corners]]))
  uv=np.zeros((len(newpts),2),np.float32)
  uv[len(pts):]=charts[:,1:].reshape(-1,2)/4096.
  loops[corners]=len(pts)+np.arange(len(corners))
  indices=np.empty(nt*3,np.int32)
  me.loop_triangles.foreach_get('loops',indices)
  batch(newpts,loops[indices.reshape(-1,3)],ids,table,uv)
 else:
  batch(pts,t,ids,table)
 if lettering:obj.to_mesh_clear()
# Prevent sliding into the wall on a diagonal. Keep the centre of doorways free.
mask=np.maximum.reduce([np.roll(mask,(u,v),(0,1)) for u,v in [(0,0),(-1,0),(1,0),(0,-1),(0,1)]])
with open(dst/'campus.xh','wb') as f:
 with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,compresslevel=7) as gz:
  gz.write(struct.pack('<4I',0x37484358 if arc else 0x36484358,len(batches),0 if arc else len(mask),5))
  if not arc:gz.write(mask.tobytes())
  for b in batches:gz.write(b)
places=json.loads((root/'web'/'places.json').read_text('utf8'))
for v in ([] if arc else places):
 x,y,z=v.get('walk',v['eye'])
 print(v['id'],int(mask[int(645+5*y),int(645+5*x)]))
if hd:
 (folder/'materials.json').write_text(json.dumps(used,ensure_ascii=False,indent=1),'utf8')
 print('Material classes',len(used),'packed surface maps',sum(v[0]>0 for v in used.values()))
print('tour mesh',len(batches),triangles,(dst/'campus.xh').stat().st_size)
