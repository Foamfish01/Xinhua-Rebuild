import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {PerspectiveCamera,Vector3,MeshBasicMaterial} from 'three';
import {moveEye,campusSurfaces} from '../src/motion.js';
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
test('Every tour stop starts clear of the actual campus surfaces',()=>{
 const data=gunzipSync(readFileSync(new URL('../world/campus.xh',import.meta.url)));
 const {passable}=decodeCampus(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),new MeshBasicMaterial());
 const places=JSON.parse(readFileSync(new URL('../places.json',import.meta.url),'utf8'));
 for(const p of places){
  const [x,y]=p.walk||p.eye;
  assert.ok(passable(x,y,1.68),p.id);
 }
});
