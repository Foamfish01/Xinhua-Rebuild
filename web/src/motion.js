import {Triangle,Vector3} from 'three';

// Camera-local -Z is the centre of the reticle, including the full pitch.
// The site file uses east, north, elevation. Three.js uses east, up, south.
const step=new Vector3();
export function moveEye(eye,rotation,pressed,joy,dt,canEnter){
 const side=Number(pressed.has('d'))-Number(pressed.has('a'))+joy.x;
 const ahead=Number(pressed.has('w'))-Number(pressed.has('s'))+joy.y;
 const strength=Math.hypot(side,ahead);
 if(strength<.06)return false;
 const travel=dt*(pressed.has('shift')?6.5:3.65);
 const parts=Math.max(1,Math.ceil(travel/.09));
 step.set(side,0,-ahead).applyQuaternion(rotation)
     .multiplyScalar(travel/(parts*Math.max(1,strength)));
 const dx=step.x,dy=-step.z,dz=step.y;
 for(let i=0;i<parts;i++){
  const [x,y,z]=eye;
  if(canEnter(x+dx,y+dy,z+dz)){
   eye[0]+=dx;eye[1]+=dy;eye[2]+=dz;
  }else{
   // At a wall or the ground, keep the unobstructed components.
   if(dx&&canEnter(x+dx,y,z))eye[0]+=dx;
   if(dy&&canEnter(eye[0],y+dy,z))eye[1]+=dy;
   if(dz&&canEnter(eye[0],eye[1],z+dz))eye[2]+=dz;
  }
 }
 return true;
}

// A ground-only mask would turn every wall into an infinitely tall barrier.
// Index substantial surfaces in horizontal cells and check their actual height.
export function campusSurfaces(){
 const cells=new Map(),meshes=[];
 const radius=.24;
 // Include the sidewalk on the north side of the track and the heritage house.
 const north=132;
 const tri=new Triangle(),point=new Vector3(),near=new Vector3();
 const cell=x=>Math.floor(x/4);
 const key=(i,j)=>i*128+j;
 function add(positions,indices,types){
  const mesh=meshes.push({positions,indices})-1;
  const {a,b,c}=tri;
  for(let n=0;n<indices.length;n+=3){
   if(types[indices[n]]===3)continue; // leaf sprays
   a.fromArray(positions,indices[n]*3);
   b.fromArray(positions,indices[n+1]*3);
   c.fromArray(positions,indices[n+2]*3);
   const high=Math.max(a.y,b.y,c.y);
   if(high<.1||tri.getArea()<.045)continue;
   const low=Math.min(a.y,b.y,c.y);
   const x0=Math.max(-109,Math.min(a.x,b.x,c.x)-radius);
   const x1=Math.min(105,Math.max(a.x,b.x,c.x)+radius);
   const z0=Math.max(-north,Math.min(a.z,b.z,c.z)-radius);
   const z1=Math.min(122,Math.max(a.z,b.z,c.z)+radius);
   if(x0>x1||z0>z1)continue;
   for(let i=cell(x0);i<=cell(x1);i++)for(let j=cell(z0);j<=cell(z1);j++){
    const id=key(i,j);
    let bucket=cells.get(id);
    if(!bucket)cells.set(id,bucket=[]);
    bucket.push(low-radius,high+radius,mesh,n);
   }
  }
 }
 function canEnter(x,y,height){
  if(x<-109||x>105||y<-122||y>north||height<.40)return false;
  const batch=cells.get(key(cell(x),cell(-y)));
  if(!batch)return true;
  point.set(x,height,-y);
  for(let i=0;i<batch.length;i+=4){
   if(height<batch[i]||height>batch[i+1])continue;
   const {positions,indices}=meshes[batch[i+2]],n=batch[i+3];
   tri.a.fromArray(positions,indices[n]*3);
   tri.b.fromArray(positions,indices[n+1]*3);
   tri.c.fromArray(positions,indices[n+2]*3);
   tri.closestPointToPoint(point,near);
   if(near.distanceToSquared(point)<radius*radius)return false;
  }
  return true;
 }
 return {add,canEnter};
}
