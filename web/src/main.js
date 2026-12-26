import * as T from 'three';
import places from '../places.json';
import {moveEye} from './motion.js';
import {walkRatio,motionBudget} from './walk-quality.js';
import {loadWorld} from './world.js';
const $=s=>document.getElementById(s);
const glyph={
 pano:'<path d="M2.5 5.5Q12 9 21.5 5.5v13Q12 15 2.5 18.5Z"/><path d="M3 15l6-5 4 3 3-2 5 4"/><circle cx="16.5" cy="9" r=".65"/>',
 walk:'<circle cx="14" cy="3.7" r="1.65"/><path d="M8 21l3-6 1-6m-6 3 2-4 5-1 3 4 3 1m-8 1 4 3 1.5 5"/>',
 full:'<path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5"/>',
 exit:'<path d="M9 4v5H4m16 0h-5V4M9 20v-5H4m16 0h-5v5"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.2"/>',
 play:'<path fill="currentColor" d="M6 4 20 12 6 20Z"/>',
 tiles:'<rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/>',
 plus:'<path d="M5 12h14M12 5v14"/>',minus:'<path d="M5 12h14"/>',
 target:'<path d="M2 12h4m12 0h4M12 2v4m0 12v4"/><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="1.5"/>',
 close:'<path d="M6 6l12 12M6 18 18 6"/>',
 drag:'<path d="M8 10V5a1.5 1.5 0 1 1 3 0v5-7a1.5 1.5 0 1 1 3 0v7-5a1.5 1.5 0 1 1 3 0v6-3a1.5 1.5 0 1 1 3 0v6c0 5-3 8-7 8-3 0-5-1-7-4l-3-5q0-3 3-1l2 2Z"/>'
};
const svg=name=>'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.75">'+glyph[name]+'</svg>';
document.querySelectorAll('[data-icon]').forEach(b=>b.insertAdjacentHTML('afterbegin',svg(b.dataset.icon)));
const clamp=T.MathUtils.clamp,rad=Math.PI/180,canvas=$('scene');
const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0&&innerWidth<930;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let renderer=null;
try{const gl=canvas.getContext('webgl2',{antialias:true,alpha:false});
 if(gl)renderer=new T.WebGLRenderer({canvas,context:gl,antialias:true});
}catch{}
if(renderer){renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;}
else{$('free').disabled=true;$('free').title='设备未启用 WebGL 2，可继续浏览全景';}
const panoScene=new T.Scene(),cam=new T.PerspectiveCamera(64,1,.115,1300);
const sphere=new T.Mesh(new T.SphereGeometry(20,64,32),new T.ShaderMaterial({
 side:T.BackSide,uniforms:{photo:{value:null}},
 vertexShader:'varying vec3 ray;void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'uniform sampler2D photo;varying vec3 ray;void main(){vec3 p=normalize(ray);vec2 uv=vec2(.5+atan(p.x,-p.z)/6.283185307,.5+asin(clamp(p.y,-1.,1.))/3.141592654);gl_FragColor=texture2D(photo,uv);}'
}));panoScene.add(sphere);
let selected=0,yaw=0,pitch=0,fov=65,walk=false,world=null,eye=[0,0,0],photo=null,texture=null;
let loadSerial=0,dirty=true,busy=false,toastTimer,raf=0,previous=0,resizeTimer;
const pressed=new Set(),fingers=new Map(),joy={x:0,y:0};
const revision=new URL(import.meta.url).searchParams.get('views');
const picture=(directory,id)=>directory+'/'+id+'.jpg'+(revision?'?v='+encodeURIComponent(revision):'');
const dataById=new Map(places.map((v,i)=>[v.id,i]));
const spotButtons=places.map((pt,i)=>{
 const el=document.createElement('button');el.type='button';el.innerHTML='<img alt="" draggable="false" src="'+picture('art',pt.id)+'"><span>'+pt.name+'</span>';
 el.onclick=()=>go(i);$('spots').append(el);return el;
});
function alertUser(msg,ms=2600){clearTimeout(toastTimer);$('toast').textContent=msg;$('toast').hidden=false;
 if(ms)toastTimer=setTimeout(()=>{$('toast').hidden=true},ms);}
function clearNotice(){clearTimeout(toastTimer);$('toast').hidden=true}
let requested=false,allowLock=!touch&&typeof canvas.requestPointerLock==='function';
const captured=()=>document.pointerLockElement===canvas;
function release(){
 requested=false;
 if(captured())document.exitPointerLock();
}
function refused(){
 if(!requested)return;
 requested=false;
 if(walk)alertUser('浏览器未锁定鼠标。可拖动转向，或稍后点击画面重试。');
}
function capture(){
 if(!allowLock||requested||captured())return;
 requested=true;
 // The browser requires a user gesture, even when the model has yet to download.
 try{canvas.requestPointerLock()?.catch(refused)}catch{refused()}
}
document.addEventListener('pointerlockerror',refused);
document.addEventListener('pointerlockchange',()=>{
 const pending=requested;
 requested=false;
 if(captured()&&(!pending||(!walk&&!busy))){release();return}
 stop();
 document.body.classList.toggle('locked',captured());
 if(captured())canvas.focus({preventScroll:true});
 if(!busy)hint();
});
document.addEventListener('mousemove',e=>{
 if(!walk||!captured())return;
 yaw+=e.movementX*.0023;
 pitch=clamp(pitch-e.movementY*.0023,-1.555,1.555);
 schedule();
});
function hint(){
 $('status').innerHTML=walk?svg('walk')+(touch?'摇杆移动 · 滑动转向':allowLock?'点击画面锁定鼠标 · WASD 移动':'WASD 移动 · 拖动转向'):svg('drag')+(touch?'拖动环顾 · 双指缩放':'拖动环顾 · 滚轮缩放');
}
function expand(v){
 $('spots').hidden=!v;$('collapse').setAttribute('aria-expanded',String(v));$('collapse').setAttribute('aria-label',v?'收起地点栏':'展开地点栏');
 if(v)scrollToPlace();
}
$('collapse').onclick=()=>expand($('spots').hidden);
function scrollToPlace(){
 const nav=$('spots'),b=spotButtons[selected];
 if(nav.offsetWidth===0)return;
 const box=b.getBoundingClientRect(),root=nav.getBoundingClientRect();
 if(box.left<root.left+4||box.right>root.right-4)nav.scrollTo({left:nav.scrollLeft+box.left+box.width/2-(root.left+root.width/2),behavior:reduced?'instant':'smooth'});
}
function schedule(){dirty=true;if(!raf)raf=requestAnimationFrame(draw)}
const budget=motionBudget(resize);
const pixelLimit=renderer?Math.min(renderer.capabilities.maxTextureSize,renderer.getContext().getParameter(renderer.getContext().MAX_RENDERBUFFER_SIZE)):4096;
function resize(){
 let w=innerWidth,h=innerHeight;
 cam.aspect=w/h;
 if(renderer){
  const ratio=walk?walkRatio(w,h,devicePixelRatio,touch,budget.level,pixelLimit):
   Math.min(devicePixelRatio,1.9,Math.sqrt(4000000/(w*h)));
  if(canvas.width!==Math.floor(w*ratio)||canvas.height!==Math.floor(h*ratio))
   renderer.setDrawingBufferSize(w,h,ratio);
 }
 schedule();
}
function aim(){
 const p=places[selected];let a=walk?(p.walk||p.eye):p.eye;
 eye=[a[0],a[1],walk?1.68:a[2]];
 const x=p.look[0]-eye[0],y=p.look[1]-eye[1],z=p.look[2]-eye[2];
 yaw=Math.atan2(x,y);pitch=Math.atan2(z,Math.hypot(x,y));
 fov=walk?(innerWidth<innerHeight?77:64):(innerWidth<innerHeight?78:61);
 if(walk&&p.id==='gate')pitch=.175;
 if(walk&&p.id==='bird'){yaw=Math.atan2(-.45,-1);pitch=.12}
 schedule();
}
function sticker(){
 $('place').textContent=walk&&places[selected].id==='bird'?'操场':places[selected].name;
 $('free').setAttribute('aria-pressed',String(walk));$('pano').setAttribute('aria-pressed',String(!walk));
 spotButtons.forEach((b,i)=>b.setAttribute('aria-current',String(i===selected)));
 $('stick').hidden=!(touch&&walk);$('anchors').hidden=walk;
 scrollToPlace();hint();refreshAnchor()
}
let link;
function refreshAnchor(){
 const i=(selected+1)%places.length,pt=places[selected];
 const el=document.createElement('button');el.type='button';el.innerHTML='<i></i><span>前往'+places[i].name+'</span>';el.onclick=()=>go(i);
 $('anchors').replaceChildren(el);
 const a=pt.eye,b=pt.look,angle=Math.atan2(b[0]-a[0],b[1]-a[1]);
 // The markers are shortcuts to the next viewpoint, not surveyed locations.
 const [offset,tilt]={
  gate:[0,.012],roadbend:[.25,-.52],sidegate:[.32,.022],arcade:[.125,.012],
  court:[-.36,.184],fan:[.43,-.49],lab:[.3,.29],historic:[-.38,.052],
  xinhua:[.33,.03],gym:[.34,.024],field:[-.29,.025],bird:[.25,-.55]
 }[pt.id]||[0,0];
 link={el,yaw:angle+offset*Math.min(1,innerWidth/innerHeight*.88),tilt};
}
const vec=new T.Vector3();
function moveAnchor(){
 if(walk||!link)return;
 const {el,yaw:y,tilt:t}=link;vec.set(Math.sin(y)*Math.cos(t),Math.sin(t),-Math.cos(y)*Math.cos(t)).project(cam);
 const x=(vec.x+1)*innerWidth/2,y0=(1-vec.y)*innerHeight/2;
 const mobile=innerWidth<790;
 el.hidden=vec.z>1||vec.z<0||x<68||x>innerWidth-85||y0<(mobile?138:93)||y0>innerHeight-($('spots').hidden?108:mobile?193:201);
 el.style.transform='translate(-50%,-13px) translate('+x+'px,'+y0+'px)';
}
const cache=new Map();
async function getPhoto(id){
 if(cache.has(id))return cache.get(id);
 const im=new Image();im.decoding='async';im.src=picture('world',id);await im.decode();
 cache.set(id,im);
 while(cache.size>(touch?2:3))cache.delete(cache.keys().next().value);
 return im;
}
let pixels;
function showPhoto(im){
 if(renderer){
  const next=new T.Texture(im);next.wrapS=T.RepeatWrapping;next.needsUpdate=true;next.minFilter=T.LinearMipmapLinearFilter;
  sphere.material.uniforms.photo.value=next;
  texture?.dispose();texture=next;
 }else{
  const tmp=document.createElement('canvas');tmp.width=3072;tmp.height=1536;
  const cx=tmp.getContext('2d',{willReadFrequently:true});cx.drawImage(im,0,0,tmp.width,tmp.height);
  pixels=new Uint32Array(cx.getImageData(0,0,tmp.width,tmp.height).data.buffer);
 }
 photo=im;
}
// Low-power fallback for browsers without WebGL. Project the spherical photograph on the CPU.
function render2d(){
 const c=canvas.getContext('2d');if(!c||!pixels)return;
 const scale=Math.min(1,(fingers.size?490:1160)/Math.max(innerWidth,innerHeight));
 const w=canvas.width=Math.round(innerWidth*scale),h=canvas.height=Math.round(innerHeight*scale);
 const buf=c.createImageData(w,h),dst=new Uint32Array(buf.data.buffer),step=2*Math.tan(fov*rad/2)/h;
 const cp=Math.cos(pitch),sp=Math.sin(pitch);
 for(let y=0;y<h;y++){
  const v=(h/2-y)*step,depth=cp-v*sp,up=sp+v*cp;
  for(let x=0;x<w;x++){
   const u=(x-w/2)*step;
   const sx=Math.floor(3072*(.5+(yaw+Math.atan2(u,depth))/(Math.PI*2)));
   const sy=clamp(Math.floor(1536*(.5-Math.atan2(up,Math.sqrt(u*u+depth*depth))/Math.PI)),0,1535);
   dst[y*w+x]=pixels[sy*3072+((sx%3072)+3072)%3072];
  }
 }
 c.putImageData(buf,0,0);
}
async function go(index,forcePano=false){
 if(index<0||index>=places.length)return;
 const serial=++loadSerial,pt=places[index];
 stop();clearNotice();budget.clear();
 if(forcePano){release();walk=false}
 canvas.setAttribute('aria-label',walk?'第一人称。W 沿准星方向前进，S 后退，A、D 平移，Shift 加速，Esc 释放鼠标。':'校园全景。拖动转向，滚轮缩放。');
 if(walk){
  getPhoto(pt.id).then(im=>{
   if(serial!==loadSerial||!walk)return;
   world.reflect(im);schedule();
  }).catch(()=>{});
 }
 document.body.classList.toggle('walking',walk);
 if(!walk){
  $('cover').src=picture('art',pt.id);$('cover').alt=pt.name+'三维复原';
  $('anchors').hidden=true;
  if(!photo||forcePano)canvas.classList.remove('live');
  $('status').textContent='正在打开'+pt.name+'…';
  try{const im=await getPhoto(pt.id);if(serial!==loadSerial)return;showPhoto(im);}
  catch{if(serial!==loadSerial)return;photo=null;canvas.classList.remove('live');alertUser('全景载入失败，点地点重试。');}
 }
 selected=index;
 const url=new URL(location.href);url.hash=pt.id;
 if(forcePano&&url.searchParams.get('mode')==='walk')url.searchParams.delete('mode');
 history.replaceState(null,'',url);
 aim();sticker();resize();
 if(walk||photo)canvas.classList.add('live');
 else{$('anchors').hidden=true;$('status').textContent='静态预览'}
}
async function enterWalk(lock){
 if(!renderer||busy)return;
 if(walk){if(lock)capture();return}
 const serial=++loadSerial;busy=true;$('free').disabled=true;if(lock)capture();
 try{
  if(!world){
   alertUser('准备自由行走…',0);
   world=await loadWorld(n=>{if(serial===loadSerial)alertUser('载入三维模型　'+n+'%',0)},Math.min(pixelLimit,touch?2048:4096));
  }
  if(serial!==loadSerial)return;
  renderer.shadowMap.needsUpdate=true;walk=true;expand(false);go(selected);
 }catch(e){release();console.error(e);if(serial===loadSerial){hint();alertUser('模型未能载入，请稍后重试。')}}
 finally{busy=false;$('free').disabled=false}
}
$('free').onclick=()=>enterWalk(true);
$('pano').onclick=()=>{expand(true);go(selected,true)};
function zoom(k){fov=clamp(fov+k,31,94);schedule()}
$('closer').onclick=()=>zoom(-8);$('further').onclick=()=>zoom(8);$('reset').onclick=()=>{stop();aim()};
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(clamp(e.deltaY*.045,-10,10))},{passive:false});
const dist=()=>{let [a,b]=fingers.values();return Math.hypot(a.x-b.x,a.y-b.y)};
canvas.onpointerdown=e=>{
 if(captured()||e.button!==0)return;
 canvas.setPointerCapture(e.pointerId);
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(walk&&e.pointerType==='mouse')capture();
};
canvas.onpointermove=e=>{
 if(captured())return;
 const held=fingers.get(e.pointerId);if(!held)return;
 const old=fingers.size===2?dist():0;
 const x=e.clientX-held.x,y=e.clientY-held.y;
 held.x=e.clientX;held.y=e.clientY;
 if(fingers.size===2){zoom((old-dist())*.16);return}
 const speed=fov*rad/Math.min(850,Math.max(350,innerHeight))*(touch?1.35:1.08);
 yaw+=(walk?1:-1)*x*speed;pitch=clamp(pitch+(walk?-1:1)*y*speed,-1.54,1.54);
 schedule();
};
canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=e=>{fingers.delete(e.pointerId);schedule()};
const stick=$('stick');let stickPointer;
function steer(e){
 const b=stick.getBoundingClientRect(),dx=e.clientX-b.left-b.width/2,dy=e.clientY-b.top-b.height/2,range=b.width*.315;
 const r=Math.max(range,Math.hypot(dx,dy));joy.x=dx/r;joy.y=-dy/r;
 stick.firstElementChild.style.transform='translate('+joy.x*range+'px,'+(-joy.y*range)+'px)';schedule();
}
stick.onpointerdown=e=>{stickPointer=e.pointerId;stick.setPointerCapture(stickPointer);steer(e)};
stick.onpointermove=e=>{if(stickPointer===e.pointerId)steer(e)};
function rest(){stickPointer=null;joy.x=joy.y=0;stick.firstElementChild.style.transform='none'}
stick.onpointercancel=stick.onlostpointercapture=stick.onpointerup=rest;
function stop(){pressed.clear();fingers.clear();rest();previous=0}
function draw(ms){
 raf=0;const dt=previous?Math.min(.06,(ms-previous)/1000):.016;previous=ms;
 cam.rotation.set(pitch,-yaw,0,'YXZ');
 const active=walk&&moveEye(eye,cam.quaternion,pressed,joy,dt,world.passable);
 if(dirty||active){
  cam.position.set(walk?eye[0]:0,walk?eye[2]:0,walk?-eye[1]:0);
  cam.fov=fov;cam.updateProjectionMatrix();cam.updateMatrixWorld();
  if(walk)budget.sample(ms);
  if(renderer&&(walk||photo))renderer.render(walk?world.world:panoScene,cam);
  else if(!renderer)render2d();
  if(photo)moveAnchor();
  dirty=false;
 }
 if(active)schedule();else previous=0;
}
// Physical key codes also work while a Chinese input method is active.
function moveKey(e){
 return ['KeyW','KeyA','KeyS','KeyD'].includes(e.code)?e.code.slice(3).toLowerCase():e.key.toLowerCase();
}
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||document.querySelector('dialog[open]'))return;
 const key=moveKey(e);
 if(captured()&&key==='escape'){release();stop();return}
 if(captured()&&key==='tab'){e.preventDefault();release();return}
 if(!walk&&['arrowleft','arrowright'].includes(key)){e.preventDefault();go((selected+(key==='arrowright'?1:-1)+places.length)%places.length);return}
 if(!walk&&key==='r')$('reset').click();
 if(walk&&['w','a','s','d','shift'].includes(key)){e.preventDefault();pressed.add(key);schedule()}
});
window.addEventListener('keyup',e=>pressed.delete(moveKey(e)));
window.addEventListener('blur',()=>{stop();release()});
window.addEventListener('resize',()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(()=>{resize();refreshAnchor()},66)});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stop();release();$('movie').pause()}else schedule()});
$('info').onclick=()=>{stop();$('guide').showModal()};
$('tour').onclick=()=>{stop();$('film').showModal();$('movie').currentTime=0;$('movie').play().catch(()=>{})};
$('toCourt').onclick=()=>{$('film').close();expand(true);go(dataById.get('court'),true)};
$('film').onclose=()=>$('movie').pause();
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
for(const d of document.querySelectorAll('dialog'))d.onclick=e=>{if(e.target===d&&((e.clientX<d.offsetLeft||e.clientX>d.offsetLeft+d.offsetWidth)||(e.clientY<d.offsetTop||e.clientY>d.offsetTop+d.offsetHeight)))d.close()};
if(!document.fullscreenEnabled)$('full').hidden=true;
$('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await $('viewer').requestFullscreen()}catch{alertUser('当前浏览器未开放全屏。')}};
document.onfullscreenchange=()=>{const f=document.fullscreenElement;$('full').innerHTML=svg(f?'exit':'full');$('full').title=f?'退出全屏':'全屏';$('full').setAttribute('aria-label',$('full').title);resize()};
window.addEventListener('hashchange',()=>go(dataById.get(location.hash.slice(1))??0));
resize();
go(dataById.get(location.hash.slice(1))??0).then(()=>{
 // A direct walk link must not request a pointer lock without a user gesture.
 if(loadSerial===1&&new URLSearchParams(location.search).get('mode')==='walk')enterWalk(false);
});
