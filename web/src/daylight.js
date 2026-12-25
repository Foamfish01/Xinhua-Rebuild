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

const attributes=/* glsl */`
 varying vec3 surfacePos;
 varying vec2 atlas;
 varying float finish;
`;
const functions=/* glsl */`
 uniform highp sampler3D xhDisplay;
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

const shade=/* glsl */`
 vec3 P=surfacePos;
 vec3 N=inverseTransformDirection(normal,viewMatrix);
 vec3 V=normalize(cameraPosition-P);
 vec3 albedo=diffuseColor.rgb;
 vec3 lighting=outgoingLight;
 // Cycles floor sampling plane is 256 metres wide; Y in Blender points to -Z.
 vec2 groundUV=.5+vec2(P.x,-P.z)/256.;
 if(P.y<.153 && N.y>.55 && all(lessThan(abs(groundUV-.5),vec2(.5)))){
   vec3 irradiance=texture2D(xhGround,groundUV).rgb;
   lighting=albedo*max(4.*irradiance*irradiance,vec3(.045,.059,.078));
 }else if(atlas.x>0.){
   // Filter inside the padded chart only. Deeper mips would sample other faces.
   vec3 irradiance=texture2D(xhWalls,atlas).rgb;
   vec3 bounce=4.*irradiance*irradiance;
   lighting=albedo*max(bounce,vec3(.095,.121,.153));
 }
 int kind=int(finish+.5);
 vec2 plane=vec2(dot(P.xz,normalize(vec2(-N.z,N.x)+vec2(.0001))),P.y);
 if(abs(N.y)>.71)plane=vec2(.796*P.x-.605*P.z,-.605*P.x-.796*P.z);
 if(kind==3){
   // Sample in world space so leaf gaps stay fixed when turning the camera.
   vec2 canopy=P.xy+P.z*vec2(.54,-.67);
   float spray=surfaceNoise(canopy*4.6);
   float leaf=surfaceNoise((P.zy+P.x*vec2(.36,.82))*24.);
   float edge=surfaceNoise(canopy*39.);
   float grain=leaf+.68*edge;
   if(.78*spray+grain<-.045)discard;
   vec3 foliage=lighting*.44+albedo*vec3(.31,.36,.42);
   foliage=mix(foliage,vec3(dot(foliage,vec3(.24,.63,.13))),.16);
   lighting=foliage*(.83+.64*spray+.93*grain);
 }else{
   float broad=surfaceNoise(plane*.82)+.55*surfaceNoise(plane*3.7);
   float grain=surfaceNoise(plane*25.)+.56*surfaceNoise(plane*97.);
   float mortar=0.;
   if(kind==2){
    mortar=.32*joints(plane/vec2(.194,.048),vec2(.009,.031));
   }else if(kind==5){
    mortar=.29*joints(plane/.4525,vec2(.006));
   }else if(kind==4){
    grain*=1.7;
   }else if(kind==6){
    grain*=2.5;
   }
   lighting*=1.+.075*broad+.139*grain-mortar;
 }
 vec3 result=xhGrade(lighting);
 if(kind==1){
   // A local Cycles panorama supplies the reflected sky and opposite facade.
   vec3 ray=reflect(-V,N);
   ray.y+=.009*surfaceNoise(floor(plane*.4));
   vec3 env=textureLod(xhEnv,xhUV(normalize(ray)),1.65).rgb;
   float fresnel=pow(1.-clamp(dot(V,N),0.,1.),4.);
   result=mix(result,env*vec3(.76,.92,.99),.33+.42*fresnel);
 }
 float haze=1.-exp(-pow(length(P-cameraPosition)*.00255,2.));
 gl_FragColor=vec4(mix(result,vec3(.795,.857,.913),haze),1.);
`;

export async function daylight(key){
 const loader=new T.TextureLoader().setPath('world/');
 const [floor,walls,sky,look]=await Promise.all([
  loader.loadAsync('floor.webp'+key),loader.loadAsync('walls.webp'+key),
  loader.loadAsync('daylight.webp'+key),loadLook(key)
 ]);
 floor.anisotropy=4;
 walls.generateMipmaps=false;walls.minFilter=T.LinearFilter;
 sky.wrapS=T.RepeatWrapping;
 const reflection={value:sky};
 const material=new T.MeshPhongMaterial({flatShading:true,vertexColors:true,side:T.DoubleSide,
  shininess:19,specular:0x080d11});
 material.shadowSide=T.DoubleSide;
 material.onBeforeCompile=(shader)=>{
  Object.assign(shader.uniforms,{
   xhDisplay:{value:look},xhEnv:reflection,xhGround:{value:floor},xhWalls:{value:walls},xhNoise:{value:noiseTexture()}
  });
  shader.vertexShader=attributes+'attribute vec2 lightCoord; attribute float surfaceType;\n'+shader.vertexShader.replace(
    '#include <begin_vertex>','#include <begin_vertex>\nsurfacePos=position;\n#ifdef USE_INSTANCING\nsurfacePos=(instanceMatrix*vec4(position,1.)).xyz;\n#endif\natlas=lightCoord;finish=surfaceType;');
  shader.fragmentShader=attributes+sphereUV+functions+shader.fragmentShader
   .replace('#include <opaque_fragment>',shade)
   .replace('#include <colorspace_fragment>','');
 };
 const dome=new T.Mesh(new T.SphereGeometry(850,48,24),new T.ShaderMaterial({
  uniforms:{sky:{value:sky}},side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 ray;void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:sphereUV+'uniform sampler2D sky;varying vec3 ray;void main(){gl_FragColor=texture2D(sky,xhUV(normalize(ray)));}'
 }));
 dome.frustumCulled=false;
 dome.onBeforeRender=(_r,_s,c)=>{dome.position.copy(c.position);dome.updateMatrixWorld()};
 function reflect(im){
  const sample=document.createElement('canvas');sample.width=1024;sample.height=512;
  sample.getContext('2d').drawImage(im,0,0,1024,512);
  if(reflection.value!==sky)reflection.value.dispose();
  const tex=new T.CanvasTexture(sample);tex.wrapS=T.RepeatWrapping;reflection.value=tex;
 }
 return {material,dome,reflect};
}
