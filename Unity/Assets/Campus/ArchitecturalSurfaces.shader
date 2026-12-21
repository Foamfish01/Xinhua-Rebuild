Shader "Xinhua/Architectural surfaces" {
 Properties {
  _Color("Albedo",Color)=(.7,.7,.7,1)
  _MainTex("Surface UV",2D)="white"{}
  _Glossiness("Smoothness",Range(0,1))=.15
  _Metallic("Metallic",Range(0,1))=0
  _Grain("Wear",Range(0,.6))=.12
  _Tile("Tile width, height, joint, intensity",Vector)=(1,1,.01,0)
  _Glass("Reflected sky",Range(0,1))=0
  _Sky("Ambient fill",Range(0,.8))=.12
 }
 SubShader {
  Tags {"RenderType"="Opaque"}
  LOD 250
  CGPROGRAM
  #pragma surface surf Standard fullforwardshadows addshadow
  #pragma target 3.0
  sampler2D _MainTex;
  fixed4 _Color;
  float4 _Tile;
  half _Glossiness, _Metallic, _Grain, _Glass, _Sky;
  struct Input { float2 uv_MainTex; float3 worldPos; float3 worldRefl; };
  float rand2(float2 x) {
   float3 u=frac(float3(x.xyx)*float3(.1031,.1030,.0973));
   u+=dot(u,u.yzx+33.33);
   return frac((u.x+u.y)*u.z);
  }
  float grit(float2 p) {
   float2 z=floor(p),a=frac(p);
   a=a*a*(3-2*a);
   return lerp(lerp(rand2(z),rand2(z+float2(1,0)),a.x),lerp(rand2(z+float2(0,1)),rand2(z+float2(1,1)),a.x),a.y);
  }
  void surf(Input IN,inout SurfaceOutputStandard o) {
   float2 uv=IN.uv_MainTex;
   float2 fw=max(fwidth(uv),float2(.0005,.0005));
   float2 t=uv/_Tile.xy;
   float2 d=(.5-abs(frac(t)-.5))*_Tile.xy;
   float2 g=1-smoothstep(max(float2(0,0),_Tile.zz*.5-fw*.52),_Tile.zz*.54+fw*.52,d);
   float m=max(g.x*saturate(_Tile.z/fw.x),g.y*saturate(_Tile.z/fw.y));
   float3 v=_Color.rgb;
   float rough=grit(uv*1.13)*.47+grit(uv*6.4)*.36+grit(uv*26.)*.17;
   v*=1.+(rough-.5)*_Grain;
   v*=1.-m*_Tile.w+(rand2(floor(t))-.5)*.105*_Tile.w;
   float viewY=normalize(IN.worldRefl).y;
   float sk=smoothstep(-.37,.75,viewY);
   float edge=pow(saturate(1.-abs(viewY)),4.);
   float3 reflected=lerp(float3(.07,.124,.135),float3(.56,.68,.737),sk)+edge*.047;
   o.Albedo=v;
   o.Smoothness=_Glossiness;
   o.Metallic=_Metallic;
   o.Occlusion=1.-.25*m*_Tile.w;
   o.Emission=v*_Sky*.76+_Glass*reflected*.245;
   o.Alpha=1;
  }
  ENDCG
 }
 Fallback "Standard"
}