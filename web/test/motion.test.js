import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {PerspectiveCamera,Vector3,MeshBasicMaterial} from 'three';
import {moveEye,campusSurfaces} from '../src/motion.js';
import {walkRatio,motionBudget} from '../src/walk-quality.js';
import {decodeCampus} from '../src/world.js';

const stick={x:0,y:0};
function displacement(cam,...keys){
 const eye=[0,0,0];
 moveEye(eye,cam.quaternion,new Set(keys),stick,1,()=>true);
 return new Vector3(eye[0],eye[2],-eye[1]);
}
test('W and S follow the reticle. A and D stay on the camera right axis.',()=>{
 const cam=new PerspectiveCamera();
 for(const yaw of [-3,-1.21,0,Math.PI/2,2.12])for(const pitch of [-1.555,-.6,0,.84,1.555]){
  cam.rotation.set(pitch,-yaw,0,'YXZ');
  const forward=cam.getWorldDirection(new Vector3());
  const right=new Vector3().setFromMatrixColumn(cam.matrixWorld,0);
  for(const [key,axis,sign] of [['w',forward,1],['s',forward,-1],['a',right,-1],['d',right,1]]){
   const delta=displacement(cam,key);
   assert.ok(delta.distanceTo(axis.clone().multiplyScalar(3.65*sign))<1e-9);
  }
  assert.ok(Math.abs(displacement(cam,'w','d','shift').length()-6.5)<1e-9);
  assert.ok(displacement(cam,'w','s','a','d').length()<1e-9);
  assert.equal(displacement(cam,'arrowup','r','q','e','shift').length(),0);
 }
});
test('A low wall blocks travel only at its actual height',()=>{
 const {add,canEnter}=campusSurfaces();
 add([-2,0,0, 2,0,0, 2,2,0, -2,2,0],[0,1,2,0,2,3],[0,0,0,0]);
 const rotation=new PerspectiveCamera().quaternion;
 for(const z of [1.68,3]){
  const eye=[0,-1,z];
  moveEye(eye,rotation,new Set(['w','shift']),stick,.4,canEnter);
  assert.ok(z<2?eye[1]<0:eye[1]>1);
 }
 assert.equal(canEnter(1,1,0),false);
});
test('Arc loads shared vegetation, paired views and clear starting positions',async t=>{
 const data=gunzipSync(readFileSync(new URL('../world/campus.xh',import.meta.url)));
 const {group,passable}=decodeCampus(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),new MeshBasicMaterial());
 const places=JSON.parse(readFileSync(new URL('../places.json',import.meta.url),'utf8'));
 const batch=group.children.filter(mesh=>mesh.isInstancedMesh);
 const families=new Set();
 let cards=0,charted=0;
 for(const g of new Set(group.children.map(m=>m.geometry))){
  const {surfaceType,lightCoord,normal,position}=g.attributes;
  assert.equal(normal.count,position.count);
  assert.ok(normal.normalized&&lightCoord.normalized);
  for(let i=0;i<surfaceType.count;i++){
   const code=surfaceType.getX(i),family=(code>>3)&7;
   const u=lightCoord.getX(i),v=lightCoord.getY(i);
   if(family)families.add(family);
   if(code===7){
    assert.ok((u===0||u===1)&&(v===0||v===1));
    cards++;
   }else if(u>0){
    assert.ok(u<1&&v>0&&v<1);
    charted++;
   }
  }
 }
 assert.ok(charted>100000,'expected a baked wall atlas');
 assert.ok(cards>1000&&cards%4===0,'expected complete leaf clusters');
 assert.deepEqual(families,new Set([1,2,3,4,5,6]));
 assert.ok(batch.length>0,'Arc vegetation must be present');
 for(const mesh of batch){
  assert.ok(mesh.count>0 && Number.isFinite(mesh.boundingSphere.radius));
  assert.ok(mesh.instanceMatrix.array.every(Number.isFinite));
 }
 assert.equal(new Set(places.map(p=>p.id)).size,places.length);
 for(const id of ['roadbend','sidegate','court','xinhua']){
  assert.ok(places.some(p=>p.id===id),id);
 }
 for(const p of places){
  for(const dir of ['world','art']){
   const file=readFileSync(new URL('../'+dir+'/'+p.id+'.jpg',import.meta.url));
   assert.equal(file.readUInt16BE(0),0xffd8,p.id);
   assert.equal(file.readUInt16BE(file.length-2),0xffd9,p.id);
  }
  const [x,y]=p.walk||p.eye;
  assert.ok(passable(x,y,1.68),p.id);
 }
 await t.test('The heritage house has web materials, a reachable sidewalk and solid exterior walls',()=>{
  const angle=-161*Math.PI/180;
  const c=Math.cos(angle),s=Math.sin(angle);
  const site=(x,y)=>[64.787+c*(x-3.2)-s*(y-3.3),115.309+s*(x-3.2)+c*(y-3.3)];
  for(let x=-1;x<=5;x+=.15)assert.ok(passable(...site(x,-5.2),1.68),'front sidewalk');
  assert.ok(passable(55,115,1.68),'former building footprint');
  const [ax,ay]=site(.7,-5.2),[bx,by]=site(.7,-1);
  assert.ok(ay>120,'uses the extended northern walk area');
  assert.ok(!passable(...site(.7,-3.35),1.68),'front wall');
  const cam=new PerspectiveCamera();
  cam.position.set(ax,1.68,-ay);
  cam.lookAt(bx,1.68,-by);
  const eye=[ax,ay,1.68];
  moveEye(eye,cam.quaternion,new Set(['w']),stick,1.3,passable);
  const advance=-s*(eye[0]-ax)+c*(eye[1]-ay);
  assert.ok(advance>1.2&&advance<1.85,`blocked before entering the house: ${advance} m`);
  const actualFamilies=new Set();
  for(const mesh of group.children){
   if(mesh.isInstancedMesh)continue;
   const {position,surfaceType}=mesh.geometry.attributes;
   for(let i=0;i<position.count;i++){
    if(position.getX(i)<57||position.getX(i)>73||position.getZ(i)>-108||position.getZ(i)<-125)continue;
    const code=surfaceType.getX(i),family=(code>>3)&7;
    if(position.getY(i)>6.5&&(code&7)===4&&family===6)actualFamilies.add(6);
    if(position.getY(i)>1&&position.getY(i)<5&&(family===2||family===3))actualFamilies.add(family);
   }
  }
  assert.deepEqual(actualFamilies,new Set([2,3,6]));
 });
});

test('Walk uses higher detail at rest within GPU limits',()=>{
 for(const [w,h,dpr,touch] of [[1440,810,1,false],[390,844,3,true],[3840,2160,2,false],[844,390,3,true]]){
  const [rest,medium,low]=[0,1,2].map(level=>walkRatio(w,h,dpr,touch,level));
  assert.ok(rest>=1&&rest>medium&&medium>low);
  assert.ok(w*h*rest*rest<=(touch?3400000:8294400)+1);
  assert.ok(walkRatio(w,h,dpr,touch,0,2048)*Math.max(w,h)<=2048);
 }
 assert.ok(walkRatio(1440,810,1,false)>1);
});
test('Sustained slow movement reduces pixel budget and stopping restores it',async()=>{
 let resizes=0;
 const budget=motionBudget(()=>resizes++);
 for(let i=1;i<=40;i++)budget.sample(i*16);
 assert.equal(budget.level,0);
 for(let i=1;i<=8;i++)budget.sample(640+i*48);
 assert.equal(budget.level,0);
 budget.sample(640+9*48);
 assert.equal(budget.level,1);
 for(let i=10;i<=28;i++)budget.sample(640+i*48);
 assert.equal(budget.level,2);
 assert.equal(resizes,2);
 await new Promise(resolve=>setTimeout(resolve,400));
 assert.equal(budget.level,0);
 assert.equal(resizes,3);
 budget.clear();
});
