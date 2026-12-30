import * as THREE from 'three';
import {G} from './mat.js';
// Sky baked once per light preset into an equirect texture (upper hemisphere + a little below), then drawn on a dome.
const FS=`precision highp float; varying vec2 vUv; uniform vec3 zen,mid,hor,cloud,cloudSh,sunGlow,sunDir; uniform float cover,stars;
float h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p=p*2.07+vec3(1.7,9.2,3.1);a*=.5;}return s;}
float dens(vec3 d){ float y=max(d.y,.0)+.16; vec3 q=vec3(d.x/y*1.05,d.y*2.6,d.z/y*1.05); vec3 w=vec3(fbm(q*.8+3.),0.,fbm(q*.8+8.)); return fbm(q*1.05+w*.9); }
void main(){ float ph=(vUv.x-.5)*6.2831853, y=vUv.y*1.15-.15; float el=y*1.5707963; vec3 d=vec3(sin(ph)*cos(el),sin(el),cos(ph)*cos(el));
  float e=max(d.y,0.); vec3 c=mix(hor,mid,smoothstep(0.,.22,e)); c=mix(c,zen,smoothstep(.14,.8,e));
  float s=max(dot(d,sunDir),0.); c+=sunGlow*(pow(s,6.)*.22+pow(s,40.)*.35);
  if(stars>0.){ vec3 g=floor(d*170.); float r=h(g+.5); vec3 f=fract(d*170.)-.5; c+=stars*step(.9945,r)*smoothstep(.42,.05,length(f))*vec3(.8,.9,1.2)*(.25+fract(r*913.)*1.0)*smoothstep(.02,.2,e); vec3 md=normalize(vec3(-.42,.50,-.76)); float m=dot(d,md); c+=stars*(smoothstep(.99885,.9990,m)*vec3(1.9,1.95,2.0)*(.75+.25*n(d*60.))+pow(max(m,0.),260.)*vec3(.16,.22,.38)+pow(max(m,0.),30.)*vec3(.04,.07,.14)); }
  else c+=sunGlow*smoothstep(.9994,.9997,dot(d,sunDir))*3.;
  float k=dens(d); float cv=smoothstep(1.-cover,1.-cover+.20,k)*smoothstep(-.01,.10,d.y);
  float k2=dens(normalize(d+sunDir*.07)); float lit=clamp(.62+(k-k2)*4.2,0.,1.); vec3 cc=mix(cloudSh,cloud,lit*(1.-.35*smoothstep(.5,.9,k)));
  cc+=sunGlow*pow(s,10.)*.35*(1.-cv*.6); cc=mix(cc,hor,.45*(1.-smoothstep(0.,.3,e))); c=mix(c,cc,cv*.94);
  gl_FragColor=vec4(min(c,vec3(8.)),1.); }`;
export class Sky{ constructor(renderer){ this.r=renderer; this.cache={}; const g=new THREE.SphereGeometry(900,48,24,0,Math.PI*2,0,Math.PI*.58);
    this.mat=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{map:{value:null},map2:{value:null},uMix:{value:0},uDrift:{value:0},uBelow:{value:new THREE.Vector3()}},vertexShader:'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}',
      fragmentShader:'precision highp float;varying vec3 vD;uniform sampler2D map,map2;uniform float uDrift,uMix;uniform vec3 uBelow;void main(){vec3 d=normalize(vD);float u=atan(d.x,d.z)/6.2831853+.5+uDrift;float v=(asin(clamp(d.y,-1.,1.))/1.5707963+.15)/1.15;vec3 c=textureLod(map,vec2(u,clamp(v,.002,.998)),0.).rgb;if(uMix>0.)c=mix(c,textureLod(map2,vec2(u,clamp(v,.002,.998)),0.).rgb,uMix);c=mix(uBelow,c,smoothstep(-.12,.0,d.y));gl_FragColor=vec4(c,1.);}'});
    this.mesh=new THREE.Mesh(g,this.mat); this.mesh.frustumCulled=false; this.mesh.renderOrder=3; this.mesh.userData.noShadow=true; this.mesh.userData.sky=true; }
  use(name,P,sunDir){ if(!this.cache[name]){ const rt=new THREE.WebGLRenderTarget(2048,768,{type:THREE.HalfFloatType,wrapS:THREE.RepeatWrapping,depthBuffer:false}); const V=a=>new THREE.Vector3(...a);
      const m=new THREE.ShaderMaterial({vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:FS,depthTest:false,uniforms:{zen:{value:V(P.zen)},mid:{value:V(P.mid)},hor:{value:V(P.hor)},cloud:{value:V(P.cloud)},cloudSh:{value:V(P.cloudSh)},sunGlow:{value:V(P.sunGlow)},sunDir:{value:sunDir.clone()},cover:{value:P.cover},stars:{value:P.stars}}});
      const s=new THREE.Scene(); const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m); q.frustumCulled=false; s.add(q); this.r.setRenderTarget(rt); this.r.render(s,new THREE.Camera()); this.r.setRenderTarget(null); this.cache[name]=rt.texture; m.dispose(); }
    this.mat.uniforms.map.value=this.cache[name]; this.mat.uniforms.uMix.value=0; this.mat.uniforms.uBelow.value.set(...P.fog); }
  blend(name,P,sunDir,k,fog){ this.use(name,P,sunDir); const b=this.cache[name]; return ()=>{this.mat.uniforms.map2.value=b;this.mat.uniforms.uMix.value=k;this.mat.uniforms.uBelow.value.set(...fog)}; }
}
