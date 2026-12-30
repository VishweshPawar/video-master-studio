import * as THREE from 'three';
// One lighting model for everything: sun + 2 shadow maps, sky/ground ambient, camera fill, 8 point lights, rim, haze.
export const MAXL=8;
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const G={ // shared uniforms
  uSunDir:{value:V(0,1,0)},uSunCol:{value:V(1,1,1)},uSky:{value:V()},uGnd:{value:V()},uFill:{value:V()},uFillDir:{value:V(0,0,1)},
  uRim:{value:V()},uFogCol:{value:V()},uFogSun:{value:V()},uFogD:{value:0.004},uFogH:{value:0.02},uFogStart:{value:20},
  uSM0:{value:null},uSM1:{value:null},uSMR:{value:null},uSMat0:{value:new THREE.Matrix4()},uSMat1:{value:new THREE.Matrix4()},uSB:{value:new THREE.Vector2(.0006,.0012)},uSoft:{value:new THREE.Vector2(1,1)},
  uPL:{value:Array.from({length:MAXL},()=>new THREE.Vector4())},uPC:{value:Array.from({length:MAXL},()=>new THREE.Vector4())},uNL:{value:0},
  uTime:{value:0},uLamp:{value:0},uWin:{value:0},uNoise:{value:null},uShadowAmt:{value:1},uGLit:{value:0},uIndoor:{value:0},uAct:{value:Array.from({length:4},()=>new THREE.Vector4())},
};
const VERT=`
attribute vec3 color; attribute vec4 aux; // aux: gloss, emissive, sway, kind(0 normal,1 lamp-emissive,2 window-emissive)
uniform float uTime; varying vec3 vC; varying vec4 vA; varying vec2 vUv; varying vec3 vN; varying vec3 vW; invariant gl_Position;
void main(){
  vC=color; vA=aux; vUv=uv; vec3 p=position; vec3 n=normal;
  #ifdef USE_INSTANCING
    mat4 im=instanceMatrix; p=(im*vec4(p,1.)).xyz; n=mat3(im)*n;
  #endif
  #ifdef USE_INSTANCING_COLOR
    vC*=instanceColor;
  #endif
  vec4 w=modelMatrix*vec4(p,1.);
  if(aux.z>0.){ float s=sin(uTime*1.7+w.x*.45+w.z*.37)*.6+sin(uTime*3.1+w.x*1.3+w.z*.9)*.4; w.x+=s*aux.z; w.z+=s*aux.z*.6; }
  vN=normalize(mat3(modelMatrix)*n); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG=`
precision highp float; precision highp sampler2DShadow;
varying vec3 vC; varying vec4 vA; varying vec2 vUv; varying vec3 vN; varying vec3 vW;
uniform sampler2D map; uniform sampler2D uNoise; uniform float uRough; uniform float uChar; uniform vec3 uTint; uniform float uGlow; uniform float uOpacity;
uniform vec3 uSunDir,uSunCol,uSky,uGnd,uFill,uFillDir,uRim,uFogCol,uFogSun; uniform float uFogD,uFogH,uFogStart,uLamp,uWin,uShadowAmt,uIndoor,uTime;
uniform float uGLit; uniform sampler2DShadow uSM0,uSM1; uniform mat4 uSMat0,uSMat1; uniform vec2 uSB,uSoft; uniform vec4 uPL[${MAXL}]; uniform vec4 uPC[${MAXL}]; uniform int uNL;
#ifdef V1
float sh0(vec3 p,float b){return texture(uSM0,vec3(p.xy,p.z-b));}
#elif defined(V2)
uniform highp sampler2D uSMR; float sh0(vec3 p,float b){return step(p.z-b,textureLod(uSMR,p.xy,0.).r);}
#elif defined(V3)
uniform highp sampler2D uSMR; float sh0(vec3 p,float b){return step(p.z-b,texelFetch(uSMR,ivec2(p.xy*1280.),0).r);}
#elif defined(V4)
float sh0(vec3 p,float b){return 1.;}
#else
float sh0(vec3 p,float b){ vec2 r=uSoft.x/vec2(1280.); float z=p.z-b; // 3 taps decide; 3 more only inside the penumbra
  float a=texture(uSM0,vec3(p.xy+vec2(0.,1.3)*r,z)),c=texture(uSM0,vec3(p.xy+vec2(1.13,-.65)*r,z)),d=texture(uSM0,vec3(p.xy+vec2(-1.13,-.65)*r,z)); float s=a+c+d;
  if(s<.001) return 0.; if(s>2.999) return 1.;
  s+=texture(uSM0,vec3(p.xy+vec2(0.,-1.0)*r,z))+texture(uSM0,vec3(p.xy+vec2(.87,.5)*r,z))+texture(uSM0,vec3(p.xy+vec2(-.87,.5)*r,z)); return s/6.; }
#endif
float sh1(vec3 p,float b){ return texture(uSM1,vec3(p.xy,p.z-b)); }
void main(){
  vec3 alb=vC*uTint; float a=uOpacity;
  #ifdef M_MAP
    vec4 tx=texture2D(map,vUv);
    #ifdef M_ALPHA
      if(tx.a<.45) discard;
    #endif
    #ifdef M_BLEND
      a*=tx.a;
    #endif
    #ifdef M_DECAL
      alb=mix(alb, tx.rgb/max(tx.a,.001), tx.a*vA.w);
    #else
      alb*=tx.rgb;
    #endif
  #endif
  #ifdef M_GROUND
    float mac=texture2D(uNoise,vW.xz*.011).r, mac2=texture2D(uNoise,vW.zx*.047+.3).g; alb*=.62+.5*mac+.26*mac2;
  #endif
  alb=min(alb,vec3(.80)); alb*=mix(1.,.84,uChar);
  vec3 N=normalize(vN); vec3 Vd=cameraPosition-vW; float dist=length(Vd); Vd/=dist;
  #ifdef M_TWO
    if(dot(N,Vd)<0.) N=-N;
  #endif
  float ndl=dot(N,uSunDir); 
  #ifdef M_LEAF
    float lit=clamp(ndl*.55+.45,0.,1.); float back=pow(clamp(dot(-Vd,uSunDir),0.,1.),3.)*.9; vec3 alT=alb*vec3(1.15,1.2,.5);
  #else
    float lit=clamp(ndl,0.,1.);
  #endif
  #ifdef M_GROUND
    lit=max(lit,uGLit*smoothstep(.55,.95,N.y)); // low sun: the ground keeps enough light for a clear long shadow
  #endif
  float sh=1.;
  if(uShadowAmt>0. && lit>0.){
    vec3 wp=vW+N*(.035+.11*(1.-clamp(ndl,0.,1.))); vec4 s0=uSMat0*vec4(wp,1.); vec3 q=s0.xyz; vec2 e=abs(q.xy-.5);
    float bk=1.+2.*(1.-clamp(ndl,0.,1.));
    if(max(e.x,e.y)<.475&&q.z<1.) sh=sh0(q,uSB.x*bk);
    else { vec4 s1=uSMat1*vec4(wp+N*(.1+.30*(1.-clamp(ndl,0.,1.))),1.); q=s1.xyz; e=abs(q.xy-.5); if(max(e.x,e.y)<.49&&q.z<1.) sh=sh1(q,uSB.y*bk); else sh=1.; }
    sh=mix(1.,sh,uShadowAmt);
  }
  float up=N.y*.5+.5; vec3 amb=mix(uGnd,uSky,up);
  // soft large-scale occlusion: things get darker close to the ground / under eaves
  float gao=1.-.32*(1.-up)*exp(-max(vW.y,0.)*.9)*(1.-uIndoor*.4);
  vec3 L=amb*gao;
  L+=uSunCol*lit*sh;
  float fl=clamp(dot(N,uFillDir)*.6+.4,0.,1.); L+=uFill*fl*(1.+uChar*.9);
  vec3 spec=vec3(0.); float gl=vA.x*uRough; vec3 H=normalize(uSunDir+Vd); float pw=mix(12.,90.,clamp(gl,0.,1.));
  spec+=uSunCol*sh*step(0.,ndl)*pow(max(dot(N,H),0.),pw)*gl*.45;
  for(int i=0;i<${MAXL};i++){ if(i>=uNL) break; vec3 d=uPL[i].xyz-vW; float r2=dot(d,d); float R=uPL[i].w; if(r2>R*R) continue; float r=sqrt(r2); d/=r;
    float at=1./(1.+r2*uPC[i].w); float win=1.-r2/(R*R); at*=win*win; float nd=clamp(dot(N,d)*.8+.2,0.,1.); L+=uPC[i].rgb*at*nd;
    vec3 h2=normalize(d+Vd); spec+=uPC[i].rgb*at*pow(max(dot(N,h2),0.),pw)*gl*.35*step(0.,dot(N,d)); }
  float fr=pow(1.-clamp(dot(N,Vd),0.,1.),3.);
  #ifdef M_LEAF
    vec3 col=alb*L+alT*uSunCol*back*sh*.8;
  #else
    vec3 col=alb*L+spec; col+=uSky*fr*gl*.5*up;
  #endif
  col+=uRim*uChar*fr*(.35+.65*clamp(dot(N,vec3(-uSunDir.x*.2,.6,-uSunDir.z*.2)-Vd*.5)+.4,0.,1.))*(alb*.6+.25);
  float em=vA.y; if(vA.w>1.5) em*=uWin; else if(vA.w>.5) em*=uLamp;
  #ifndef M_DECAL
    col+=alb*em;
  #endif
  col+=alb*uGlow;
  #ifndef M_NOFOG
    float fd=max(dist-uFogStart,0.); float f=1.-exp(-fd*uFogD-fd*uFogH*exp(-max(vW.y,0.)*.09)*.5);
    float sg=pow(clamp(dot(-Vd,uSunDir)*.5+.5,0.,1.),6.); col=mix(col,mix(uFogCol,uFogSun,sg),clamp(f,0.,1.));
  #endif
  gl_FragColor=vec4(min(col,vec3(9.)),a);
}`;
const cache=new Map();
export const OPT={sm:''};
export function mat(o={}){ // o: map, alpha, leaf, two, ground, blend, decal, rough, char, tint, glow, opacity, nofog, unique
  const key=o.unique?null:JSON.stringify({...o,map:o.map?o.map.uuid:0});
  if(key&&cache.has(key)) return cache.get(key);
  const defines={}; if(OPT.sm)defines[OPT.sm]=1; if(o.map)defines.M_MAP=1; if(o.alpha)defines.M_ALPHA=1; if(o.leaf)defines.M_LEAF=1; if(o.two)defines.M_TWO=1; if(o.ground)defines.M_GROUND=1;
  if(o.blend)defines.M_BLEND=1; if(o.decal)defines.M_DECAL=1; if(o.nofog)defines.M_NOFOG=1;
  const m=new THREE.ShaderMaterial({vertexShader:VERT,fragmentShader:FRAG,defines,uniforms:{...G,map:{value:o.map||null},uRough:{value:o.rough??1},uChar:{value:o.char||0},
    uTint:{value:new THREE.Vector3(...(o.tint||[1,1,1]))},uGlow:{value:o.glow||0},uOpacity:{value:o.opacity??1}},
    side:(o.leaf||o.two)?THREE.DoubleSide:THREE.FrontSide,transparent:!!o.blend||o.opacity!==undefined,depthWrite:!(o.blend||o.opacity!==undefined)});
  if(o.additive){m.blending=THREE.AdditiveBlending}
  m.userData={alpha:!!o.alpha,map:o.map||null}; if(key)cache.set(key,m); return m;
}
// depth-only materials for the shadow maps
const DV=`attribute vec4 aux; uniform float uTime; varying vec2 vUv; invariant gl_Position; void main(){vUv=uv; vec3 p=position;
  #ifdef USE_INSTANCING
   p=(instanceMatrix*vec4(p,1.)).xyz;
  #endif
  vec4 w=modelMatrix*vec4(p,1.); if(aux.z>0.){ float s=sin(uTime*1.7+w.x*.45+w.z*.37)*.6+sin(uTime*3.1+w.x*1.3+w.z*.9)*.4; w.x+=s*aux.z; w.z+=s*aux.z*.6; }
  gl_Position=projectionMatrix*viewMatrix*w;}`;
export const depthMat=new THREE.ShaderMaterial({uniforms:{uTime:G.uTime},vertexShader:DV,fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:THREE.DoubleSide,colorWrite:false});
export const depthFront=depthMat.clone(); depthFront.side=THREE.FrontSide; depthFront.uniforms.uTime=G.uTime;
const dA=new Map();
export function depthAlpha(map){ if(!dA.has(map.uuid)) dA.set(map.uuid,new THREE.ShaderMaterial({uniforms:{uTime:G.uTime,map:{value:map}},vertexShader:DV,
  fragmentShader:'uniform sampler2D map; varying vec2 vUv; void main(){ if(texture2D(map,vUv).a<.45) discard; gl_FragColor=vec4(1.);}',side:THREE.DoubleSide,colorWrite:false})); return dA.get(map.uuid); }
