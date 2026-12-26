import * as T from 'three';

import {campusSurfaces} from './motion.js';
import {daylight} from './daylight.js';

// The binary stores positions relative to each mesh, plus a colour per vertex.
export async function loadWorld(progress,shadowSize=4096){
 const revision=new URL(import.meta.url).searchParams.get('light');
 const key=revision?'?v='+encodeURIComponent(revision):'';
 const [resp,{material,dome,reflect}]=await Promise.all([fetch('world/campus.xh'+key),daylight(key)]);
 if(!resp.ok)throw new Error('World HTTP '+resp.status);
 const length=Number(resp.headers.get('content-length'))||20000000;
 let got=0,last=-1;
 const stream=resp.body.pipeThrough(new TransformStream({transform(b,c){
  got+=b.length;
  const n=Math.min(99,Math.floor(100*got/length));
  if(n!==last){progress(n);last=n}
  c.enqueue(b);
 }})).pipeThrough(new DecompressionStream('gzip'));
 const data=await new Response(stream).arrayBuffer();
 const {group,passable}=decodeCampus(data,material);
 const world=new T.Scene();
 // Supplemental shading for unmapped foliage, glazing bars and distant geometry.
 const hemi=new T.HemisphereLight(0xdbeafa,0xe6c9ae,1.43);
 // Same world-space sunlight as September in the car-free Blender project.
 const sun=new T.DirectionalLight();
 sun.color.setRGB(1,.908,.799);sun.intensity=3.52;sun.castShadow=true;
 sun.position.set(-.657691,.742361,-.127842).multiplyScalar(255);
 const c=sun.shadow.camera;c.left=c.bottom=-139;c.right=c.top=139;c.near=2;c.far=480;c.updateProjectionMatrix();
 sun.shadow.mapSize.setScalar(shadowSize);sun.shadow.normalBias=.045;sun.shadow.bias=-.00015;
 world.add(group,hemi,sun,dome);
 return {world,passable,reflect};
}


export function decodeCampus(data,material){
 const [magic,count,side]=new Uint32Array(data,0,4);
 const arc=magic===0x37484358;
 if((!arc&&magic!==0x36484358)||!count||count>500||side>4096)throw Error('Invalid model');
 const surfaces=campusSurfaces();
 // Skip the legacy ground mask. Camera travel now uses the 3D surfaces.
 let off=16+side*side;
 const group=new T.Group();
 for(let k=0;k<count;k++){
  const [nv,tag]=new Uint32Array(data,off,2);off+=8;
  const instanced=arc&&(tag&0x40000000)!==0;
  const mapped=tag>>>31,ni=tag&0x3fffffff;
  const [x,y,z,w,h,d]=new Float32Array(data,off,6);off+=24;
  const q=new Uint16Array(data,off,nv*3);off+=(nv*6+3)&~3;
  const colors=new Uint8Array(data,off,nv*4);off+=nv*4;
  const light=mapped?new Uint16Array(data,off,nv*2):new Uint16Array(nv*2);
  if(mapped)off+=nv*4;
  const ix=nv<65536?new Uint16Array(data,off,ni):new Uint32Array(data,off,ni);off+=(ix.byteLength+3)&~3;
  let matrices=null;
  if(instanced){
   const total=new Uint32Array(data,off,1)[0];off+=4;
   if(!total||total>4096||mapped)throw Error('Invalid instance batch');
   matrices=new Float32Array(data,off,total*16);off+=matrices.byteLength;
  }
  const pos=new Float32Array(nv*3),col=new Uint8Array(nv*3),shin=new Uint8Array(nv);
  let cardVertex=0;
  for(let i=0;i<nv;i++){
   pos[i*3]=x+w*q[i]/65535;pos[i*3+1]=z+d*q[i+nv*2]/65535;pos[i*3+2]=-y-h*q[i+nv]/65535;
   for(let j=0;j<3;j++)col[3*i+j]=colors[4*i+j];
   shin[i]=colors[4*i+3];
   // Reuse the otherwise empty light UVs on instanced leaf clusters.
   if(instanced&&shin[i]===7){
    const corner=cardVertex++%4;
    light[2*i]=corner===1||corner===2?65535:0;
    light[2*i+1]=corner>1?65535:0;
   }
  }
  if(cardVertex%4)throw Error("Incomplete leaf card");
  // Plant coordinates are local to a reusable, non-blocking decoration.
  if(!matrices)surfaces.add(pos,ix,shin);
  const geom=new T.BufferGeometry();
  geom.setAttribute('position',new T.BufferAttribute(pos,3));
  geom.setAttribute('color',new T.BufferAttribute(col,3,true));
  geom.setAttribute('surfaceType',new T.BufferAttribute(shin,1));
  geom.setAttribute('lightCoord',new T.BufferAttribute(light,2,true));
  geom.setIndex(new T.BufferAttribute(ix,1));geom.computeBoundingSphere();
  // A flat-shaded fragment still needs finite normals for the shadow offset.
  geom.computeVertexNormals();
  const normals=geom.attributes.normal.array,packed=new Int8Array(normals.length);
  for(let j=0;j<packed.length;j++)packed[j]=Math.round(normals[j]*127);
  geom.setAttribute('normal',new T.BufferAttribute(packed,3,true));
  const add=mesh=>{
   mesh.castShadow=w<250&&h<250;
   mesh.receiveShadow=true;
   if(cardVertex)mesh.customDepthMaterial=material.userData.leafDepth;
   group.add(mesh);
  };
  if(!matrices){add(new T.Mesh(geom,material));continue}
  // Share geometry but cull distant rows of plants by area on a narrow screen.
  const tiles=new Map();
  for(let i=0;i<matrices.length;i+=16){
   const id=matrices.length<80*16?'all':Math.floor(matrices[i+12]/48)+','+Math.floor(matrices[i+14]/48);
   if(!tiles.has(id))tiles.set(id,[]);
   tiles.get(id).push(i);
  }
  for(const offsets of tiles.values()){
   const mesh=new T.InstancedMesh(geom,material,offsets.length);
   offsets.forEach((o,j)=>mesh.instanceMatrix.array.set(matrices.subarray(o,o+16),16*j));
   mesh.instanceMatrix.needsUpdate=true;
   mesh.computeBoundingSphere();
   add(mesh);
  }
 }
 if(off!==data.byteLength)throw Error('Incomplete model');
 return {group,passable:surfaces.canEnter};
}
