import * as T from 'three';

// The binary stores positions relative to each mesh, plus a colour per vertex.
export async function loadWorld(progress){
 const resp=await fetch('world/campus.xh');
 if(!resp.ok)throw new Error('World HTTP '+resp.status);
 const length=Number(resp.headers.get('content-length'))||14743430;
 let got=0;
 const stream=resp.body.pipeThrough(new TransformStream({transform(b,c){
  got+=b.length;progress(Math.min(99,Math.floor(100*got/length)));c.enqueue(b);
 }})).pipeThrough(new DecompressionStream('gzip'));
 const data=await new Response(stream).arrayBuffer();
 const [magic,count,side,factor]=new Uint32Array(data,0,4);
 if(magic!==0x35484358||count>500||side>4096)throw Error('Invalid model');
 const mask=new Uint8Array(data,16,side*side);
 let off=16+side*side;
 const group=new T.Group();
 const material=new T.MeshPhongMaterial({flatShading:true,vertexColors:true,side:T.DoubleSide,
  shininess:13,specular:0x0b1315});
 material.shadowSide=T.DoubleSide;
 material.onBeforeCompile=(shader)=>{
   shader.vertexShader='varying vec3 surfacePos;\nattribute float sheen;\nvarying float reflective;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nsurfacePos=position;reflective=sheen;');
   shader.fragmentShader='varying vec3 surfacePos;\nvarying float reflective;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
   float grain = fract(52.982 * fract(dot(gl_FragCoord.xy, vec2(.06711,.005837))));
   float edge=pow(1.0-abs(dot(normal,normalize(vViewPosition))),3.0);
   vec3 glass=vec3(.20,.37,.47)*(.25+.50*edge+.08*sin(surfacePos.y*1.4));
   outgoingLight=outgoingLight*(.976+.048*grain)+reflective*glass;
   #include <opaque_fragment>`);
 };
 const rgb=new Float32Array(256);
 for(let i=0;i<256;i++)rgb[i]=Math.pow(i/255,2.2);
 for(let k=0;k<count;k++){
  const [nv,ni]=new Uint32Array(data,off,2);off+=8;
  const [x,y,z,w,h,d]=new Float32Array(data,off,6);off+=24;
  const q=new Uint16Array(data,off,nv*3);off+=(nv*6+3)&~3;
  const colors=new Uint8Array(data,off,nv*4);off+=nv*4;
  const ix=nv<65536?new Uint16Array(data,off,ni):new Uint32Array(data,off,ni);off+=(ix.byteLength+3)&~3;
  const pos=new Float32Array(nv*3),col=new Uint8Array(nv*3),shin=new Uint8Array(nv);
  for(let i=0;i<nv;i++){
   pos[i*3]=x+w*q[i]/65535;pos[i*3+1]=z+d*q[i+nv*2]/65535;pos[i*3+2]=-y-h*q[i+nv]/65535;
   for(let j=0;j<3;j++)col[3*i+j]=Math.round(255*rgb[colors[4*i+j]]);
   shin[i]=colors[4*i+3];
  }
  const geom=new T.BufferGeometry();
  geom.setAttribute('position',new T.BufferAttribute(pos,3));
  geom.setAttribute('color',new T.BufferAttribute(col,3,true));
  geom.setAttribute('sheen',new T.BufferAttribute(shin,1));
  geom.setIndex(new T.BufferAttribute(ix,1));geom.computeBoundingSphere();
  const mesh=new T.Mesh(geom,material);
  mesh.castShadow=w<250&&h<250;mesh.receiveShadow=true;group.add(mesh);
 }
 if(off!==data.byteLength)throw Error('Incomplete model');
 const world=new T.Scene();
 world.background=new T.Color(0xa2cde5);world.fog=new T.FogExp2(0xd1e2ea,.00395);
 const hemi=new T.HemisphereLight(0xdaefff,0xe2e2e6,1.96);
 const sun=new T.DirectionalLight(0xfff8ed,2.24);
 sun.position.set(-80,154,104);sun.castShadow=true;
 const c=sun.shadow.camera;c.left=c.bottom=-150;c.right=c.top=150;c.near=2;c.far=465;c.updateProjectionMatrix();
 sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.045;sun.shadow.bias=-.00025;
 world.add(group,hemi,sun);
 const sky=new T.Mesh(new T.SphereGeometry(780,40,20),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec3 dir;void main(){float t=smoothstep(.0,.67,normalize(dir).y);gl_FragColor=vec4(mix(vec3(.87,.92,.94),vec3(.37,.65,.85),t),1.);}'
 }));world.add(sky);
 function passable(x,y){
  if(x<-109||x>105||y<-122||y>120)return false;
  return mask[Math.floor(side*.5+y*factor)*side+Math.floor(side*.5+x*factor)]===0;
 }
 return {world,passable};
}
