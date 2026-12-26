import * as T from 'three';

const sphereUV = /* glsl */`
 vec2 xhUV(vec3 d){
   return vec2(.5+atan(d.x,-d.z)/6.283185307, .5+asin(clamp(d.y,-1.,1.))/3.141592654);
 }
`;

async function loadLook(key){
 const r=await fetch('world/agx.rgb'+key);
 if(!r.ok)throw Error('Display LUT '+r.status);
 const rgb=new Uint8Array(await r.arrayBuffer());
 const n=48;
 if(rgb.length!==n*n*n*3)throw Error('Invalid display table');
 const rgba=new Uint8Array(n*n*n*4);
 for(let i=0,j=0;i<rgb.length;i+=3,j+=4){
  rgba[j]=rgb[i];rgba[j+1]=rgb[i+1];rgba[j+2]=rgb[i+2];rgba[j+3]=255;
 }
 const tex=new T.Data3DTexture(rgba,n,n,n);
 tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
 return tex;
}
function noiseTexture(){
 let seed=2199;
 const bytes=new Uint8Array(256*256);
 for(let i=0;i<bytes.length;i++){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;bytes[i]=seed>>>24;
 }
 const tex=new T.DataTexture(bytes,256,256,T.RedFormat);
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.generateMipmaps=true;
 tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;
 tex.needsUpdate=true;return tex;
}

// Array layers keep the normal/roughness pairs independent at all mip levels.
// RGB is signed normal X/Y about 128, roughness relative to 128.
// Layer 6 stores leaf coverage, brightness and orientation.
async function loadDetail(key){
 const image=await new T.ImageLoader().setPath('world/').loadAsync('detail.png'+key);
 const {width,height}=image;
 if(width!==512||height!==width*7)throw Error('Invalid campus material array');
 const canvas=document.createElement('canvas');
 canvas.width=width;canvas.height=height;
 const ctx=canvas.getContext('2d',{willReadFrequently:true});
 ctx.drawImage(image,0,0);
 const rgba=ctx.getImageData(0,0,width,height).data;
 canvas.width=canvas.height=1;
 const array=new T.DataArrayTexture(new Uint8Array(rgba.buffer),width,width,7);
 array.generateMipmaps=true;
 array.wrapS=array.wrapT=T.RepeatWrapping;
 array.minFilter=T.LinearMipmapLinearFilter;array.magFilter=T.LinearFilter;
 array.needsUpdate=true;
 return array;
}

const attributes=/* glsl */`
 varying vec3 surfacePos;
 varying vec2 atlas;
 varying float finish;
`;
const functions=/* glsl */`
 uniform highp sampler3D xhDisplay;
 uniform highp sampler2DArray xhDetail;
 uniform sampler2D xhGround, xhWalls, xhEnv, xhNoise;
 vec3 xhGrade(vec3 linearColor){
   vec3 uv=clamp(log2(1.+64.*max(linearColor,vec3(0.)))*.1,0.,1.);
   return texture(xhDisplay,(uv*47.+.5)/48.).rgb;
 }
 float surfaceNoise(vec2 p){
   return texture2D(xhNoise,p/256.).r-.5;
 }
 // Analytic anti-aliasing on the joints of tiles and stone courses.
 float joints(vec2 uv,vec2 width){
   vec2 a=abs(fract(uv+.5)-.5), w=max(fwidth(uv),vec2(.0001));
   vec2 lines=(1.-smoothstep(width-w*.5,width+w*.5,a))*clamp(2.*width/w,0.,1.);
   return max(lines.x,lines.y);
 }
`;

// The low three bits are the surface class, the next three select an
// Arc 03 physical map and the last two encode the roughness range.
const detail=/* glsl */`
 int code=int(finish+.5);
 int kind=code&7;
 int family=(code>>3)&7;
 vec3 P=surfacePos;
 vec3 faceN=inverseTransformDirection(normal,viewMatrix);
 vec3 V=normalize(cameraPosition-P);
 vec3 tangent=normalize(cross(abs(faceN.y)>.78?vec3(0.,0.,-1.):vec3(0.,1.,0.),faceN));
 vec3 across=cross(faceN,tangent);
 vec2 plane=vec2(dot(P,tangent),dot(P,across));
 if(abs(faceN.y)>.94){
   tangent=vec3(.7963,0.,-.605);
   tangent=normalize(tangent-faceN*dot(tangent,faceN));
   across=cross(faceN,tangent);
   plane=vec2(dot(P,tangent),dot(P,across));
 }
 diffuseColor.rgb=pow(max(diffuseColor.rgb,vec3(.001)),vec3(2.2));
 vec2 ddx=dFdx(plane),ddy=dFdy(plane);
 float distanceToEye=length(P-cameraPosition);
 float nearFade=1.-smoothstep(6.,32.,distanceToEye);
 float baseRough=.20+.205*float(code>>6);
 roughnessFactor=family==0?.73:baseRough;
 metalnessFactor=family==4?.36:0.;
 if(kind==1){
   roughnessFactor=.21;
   metalnessFactor=.14;
 }else if(kind==7){
   vec3 sprig=texture(xhDetail,vec3(atlas,6.)).rgb;
   if(sprig.r<.48)discard;
   diffuseColor.rgb*=.46+.89*sprig.g+.18*(sprig.b-.5);
   roughnessFactor=.86;
 }else if(family>0&&nearFade>0.){
   vec3 texel=textureGrad(xhDetail,vec3(plane,float(family-1)),ddx,ddy).rgb*255.;
   vec2 bump=(texel.rg-128.)/640.*nearFade;
   vec3 micro=normalize(faceN+(tangent*bump.x+across*bump.y)*(family==4?.95:1.32));
   normal=normalize(mat3(viewMatrix)*micro);
   roughnessFactor=clamp(baseRough*mix(1.,texel.b/128.,nearFade),.12,.98);
 }
`;

const shade=/* glsl */`
 vec3 N=inverseTransformDirection(normal,viewMatrix);
 vec3 albedo=diffuseColor.rgb;
 vec3 lighting=outgoingLight;
 // Both lightmaps contain direct + bounced irradiance baked on white
 // diffuse probes. Replace only diffuse light, not the GGX highlight.
 vec2 groundUV=.5+vec2(P.x,-P.z)/256.;
 bool ground=P.y<.153&&P.y>-.25&&faceN.y>.56&&all(lessThan(abs(groundUV-.5),vec2(.5)));
 if(kind!=7&&kind!=3&&(ground||atlas.x>0.)){
   vec3 sampleRGB=ground?texture2D(xhGround,groundUV).rgb:texture2D(xhWalls,atlas).rgb;
   vec3 bounce=4.*sampleRGB*sampleRGB;
   float directShare=max(0.,dot(N-faceN,vec3(-.65769,.74236,-.12784)));
   vec3 indirect=albedo*max(bounce,vec3(.078,.088,.11))*(1.-.62*metalnessFactor);
   float amount=ground?.95:.88;
   // A chart buried in a wall is not a valid receiver on the reverse side.
   if(!ground&&!gl_FrontFacing)amount=.32;
   lighting=mix(totalDiffuse,indirect,amount)+totalSpecular+
       albedo*directShare*.47*smoothstep(.28,1.1,bounce.g);
 }
 if(kind==7||kind==3){
   float top=.5+.5*faceN.y;
   vec2 canopy=P.xy+P.z*vec2(.54,-.67);
   float shadeVariation=surfaceNoise(canopy*1.8);
   if(kind==3&&surfaceNoise(canopy*12.)+.72*surfaceNoise(P.zy*37.)<-.38)discard;
   vec3 leaves=lighting*vec3(.48,.50,.53)+albedo*vec3(.29,.36,.46)*(.61+.53*top);
   // Skylight in the crown breaks up dark, flat clumps of identical leaves.
   leaves+=vec3(.007,.013,.014)*(1.-.60*top)*smoothstep(1.,4.,P.y);
   lighting=leaves*(.91+.43*shadeVariation+.24*surfaceNoise(plane*21.));
 }else{
   float broad=surfaceNoise(plane*.72)+.51*surfaceNoise(plane*3.54);
   float grain=surfaceNoise(plane*27.)+.51*surfaceNoise(plane*99.);
   float mortar=0.;
   if(kind==2)mortar=.23*joints(plane/vec2(.194,.048),vec2(.009,.031));
   if(kind==5)mortar=.30*joints(plane/.4525,vec2(.006));
   if(kind==4)grain*=1.66;
   if(kind==6)grain*=2.05;
   if(kind==1){broad*=.06;grain*=.12;}
   lighting*=max(.49,1.+.091*broad+.14*grain-mortar);
 }
 vec3 result=xhGrade(lighting);
 if(kind==1||family==4){
   vec3 ray=reflect(-V,N);
   ray.y+=.005*surfaceNoise(floor(plane*.41));
   vec3 env=textureLod(xhEnv,xhUV(normalize(ray)),.72+roughnessFactor*3.6).rgb;
   float fresnel=pow(1.-clamp(dot(V,N),0.,1.),4.);
   float reflection=kind==1?.34+.46*fresnel:.13+.21*fresnel;
   result=mix(result,env*(kind==1?vec3(.73,.89,.96):vec3(.88,.91,.95)),reflection);
 }
 float haze=1.-exp(-pow(distanceToEye*.00245,2.));
 gl_FragColor=vec4(mix(result,vec3(.795,.857,.913),haze),1.);
`;

function leafDepth(detailMap){
 const depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
 depth.onBeforeCompile=shader=>{
   shader.uniforms.xhDetail={value:detailMap};
   const varying='varying vec3 leafUV;\n';
   shader.vertexShader=varying+'attribute vec2 lightCoord; attribute float surfaceType;\n'+
     shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nleafUV=vec3(lightCoord,surfaceType);');
   shader.fragmentShader=varying+'uniform highp sampler2DArray xhDetail;\n'+shader.fragmentShader.replace(
     '#include <alphatest_fragment>','if(leafUV.z>6.5&&leafUV.z<7.5&&texture(xhDetail,vec3(leafUV.xy,6.)).r<.48)discard;');
 };
 return depth;
}

export async function daylight(key){
 const loader=new T.TextureLoader().setPath('world/');
 const [floor,walls,sky,look,surface]=await Promise.all([
  loader.loadAsync('floor.webp'+key),loader.loadAsync('walls.webp'+key),
  loader.loadAsync('daylight.webp'+key),loadLook(key),loadDetail(key)
 ]);
 floor.anisotropy=4;
 walls.generateMipmaps=false;walls.minFilter=T.LinearFilter;
 sky.wrapS=T.RepeatWrapping;
 const reflection={value:sky};
 const material=new T.MeshStandardMaterial({flatShading:true,vertexColors:true,side:T.DoubleSide,
  roughness:.71,metalness:0});
 material.shadowSide=T.DoubleSide;
 material.userData.leafDepth=leafDepth(surface);
 material.onBeforeCompile=(shader)=>{
  Object.assign(shader.uniforms,{
   xhDetail:{value:surface},xhDisplay:{value:look},xhEnv:reflection,xhGround:{value:floor},xhWalls:{value:walls},xhNoise:{value:noiseTexture()}
  });
  shader.vertexShader=attributes+'attribute vec2 lightCoord; attribute float surfaceType;\n'+shader.vertexShader.replace(
    '#include <begin_vertex>','#include <begin_vertex>\nsurfacePos=position;\n#ifdef USE_INSTANCING\nsurfacePos=(instanceMatrix*vec4(position,1.)).xyz;\n#endif\natlas=lightCoord;finish=surfaceType;');
  shader.fragmentShader=attributes+sphereUV+functions+shader.fragmentShader
   .replace('#include <normal_fragment_maps>',detail)
   .replace('#include <opaque_fragment>',shade)
   .replace('#include <colorspace_fragment>','');
 };
 const dome=new T.Mesh(new T.SphereGeometry(850,48,24),new T.ShaderMaterial({
  uniforms:{sky:{value:sky}},side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 ray;void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:sphereUV+'uniform sampler2D sky;varying vec3 ray;void main(){gl_FragColor=textureLod(sky,xhUV(normalize(ray)),0.);}'
 }));
 dome.frustumCulled=false;
 dome.onBeforeRender=(_r,_s,c)=>{dome.position.copy(c.position);dome.updateMatrixWorld()};
 function reflect(im){
  const sample=document.createElement('canvas');sample.width=1536;sample.height=768;
  sample.getContext('2d').drawImage(im,0,0,1536,768);
  if(reflection.value!==sky)reflection.value.dispose();
  const tex=new T.CanvasTexture(sample);tex.wrapS=T.RepeatWrapping;reflection.value=tex;
 }
 return {material,dome,reflect};
}
