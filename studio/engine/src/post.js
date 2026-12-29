import * as THREE from 'three';
const VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post{
  constructor(r,w,h,q={}){ this.r=r; this.w=w; this.h=h; const HF=THREE.HalfFloatType; const mk=(a,b,o={})=>new THREE.WebGLRenderTarget(Math.max(1,Math.round(a)),Math.max(1,Math.round(b)),{type:HF,depthBuffer:false,...o});
    const dt=new THREE.DepthTexture(w,h,THREE.UnsignedIntType); dt.format=THREE.DepthFormat; this.main=new THREE.WebGLRenderTarget(w,h,{type:q.rt==='8'?THREE.UnsignedByteType:q.rt==='11'?THREE.UnsignedInt5999Type:HF,samples:q.msaa??4,depthTexture:dt});
    this.ao=mk(w/2,h/2,{type:THREE.UnsignedByteType}); this.ao2=mk(w/2,h/2,{type:THREE.UnsignedByteType}); this.half=mk(w/2,h/2); this.qA=mk(w/4,h/4); this.qB=mk(w/4,h/4); this.b1=mk(w/4,h/4); this.b2=mk(w/4,h/4); this.e1=mk(w/12,h/12); this.e2=mk(w/12,h/12);
    this.scene=new THREE.Scene(); this.cam=new THREE.Camera(); this.quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)); this.quad.frustumCulled=false; this.scene.add(this.quad);
    const M=(fs,u)=>new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:'precision highp float;varying vec2 vUv;\n'+fs,uniforms:u,depthTest:false,depthWrite:false});
    const px=new THREE.Vector2(1/w,1/h);
    this.mAO=M(`uniform sampler2D tD;uniform vec2 px;uniform float nr,fr,th,asp;uniform float uR;
      float lz(vec2 u){float z=textureLod(tD,u,0.).r;return nr*fr/(fr-z*(fr-nr));}
      vec3 vp(vec2 u){u=(floor(u/px+.001)+.5)*px;float z=lz(u);return vec3((u*2.-1.)*vec2(th*asp,th)*z,-z);}
      void main(){ vec3 p=vp(vUv); if(-p.z>90.){gl_FragColor=vec4(1.);return;} vec2 e=px*1.;
        vec3 r1=vp(vUv+vec2(e.x,0.))-p,l1=p-vp(vUv-vec2(e.x,0.)),u1=vp(vUv+vec2(0.,e.y))-p,d1=p-vp(vUv-vec2(0.,e.y));
        vec3 dx=abs(r1.z)<abs(l1.z)?r1:l1, dy=abs(u1.z)<abs(d1.z)?u1:d1; vec3 n=normalize(cross(dx,dy));
        float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); float a=ign*6.2831; float occ=0.; float R=uR*clamp(-p.z*.10,.12,1.6); float sr=R/(-p.z*th)*.5;
        for(int i=0;i<10;i++){ float k=(float(i)+.5+ign*.5)/10.5; float an=a+float(i)*2.39996; vec2 o=vec2(cos(an)/asp,sin(an))*sr*sqrt(k)*k; vec3 q=vp(vUv+o)-p; float d=dot(q,q); float v=max(dot(q,n)-.012*-p.z*.12,0.)/(sqrt(d)+1e-4); occ+=v*smoothstep(R*R*1.4,0.,d); }
        gl_FragColor=vec4(vec3(clamp(1.-occ/10.*2.6,0.,1.)),clamp(-p.z/90.,0.,1.)); }`,{tD:{value:null},px:{value:px},nr:{value:.1},fr:{value:900},th:{value:1},asp:{value:w/h},uR:{value:1}});
    this.mAOb=M(`uniform sampler2D t;uniform vec2 d;void main(){vec4 c=texture2D(t,vUv);float s=c.r,w=1.;for(int i=-3;i<=3;i++){if(i==0)continue;vec4 q=texture2D(t,vUv+d*float(i));float k=exp(-abs(q.a-c.a)*400./(c.a*8.+.35));s+=q.r*k;w+=k;}gl_FragColor=vec4(vec3(s/w),c.a);}`,{t:{value:null},d:{value:new THREE.Vector2()}});
    // half-res copy; a = blur amount (far field only) so foreground never bleeds into the soft background
    this.mHalf=M(`uniform sampler2D t,tD;uniform float nr,fr,uF0,uF1;void main(){vec3 c=texture2D(t,vUv).rgb;float z=textureLod(tD,vUv,0.).r;z=nr*fr/(fr-z*(fr-nr));float k=smoothstep(uF0,uF1,z);gl_FragColor=vec4(min(c,vec3(6.))*max(k,.002),max(k,.002));}`,{t:{value:null},tD:{value:null},nr:{value:.1},fr:{value:900},uF0:{value:30},uF1:{value:90}});
    this.mBlur=M(`uniform sampler2D t;uniform vec2 d;void main(){vec4 s=texture2D(t,vUv)*.2;s+=(texture2D(t,vUv+d*1.38)+texture2D(t,vUv-d*1.38))*.235;s+=(texture2D(t,vUv+d*3.23)+texture2D(t,vUv-d*3.23))*.12;s+=(texture2D(t,vUv+d*5.1)+texture2D(t,vUv-d*5.1))*.045;gl_FragColor=s;}`,{t:{value:null},d:{value:new THREE.Vector2()}});
    this.mBright=M(`uniform sampler2D t;uniform vec2 px;uniform float uE;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i%2==0?-1.:1.,i<2?-1.:1.)*px*2.;c+=min(texture2D(t,vUv+o).rgb,vec3(6.));}c*=.25*uE;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.9,2.6,l),1.);}`,{t:{value:null},uE:{value:1},px:{value:px}});
    this.mFin=M(`uniform sampler2D t,tAO,tB1,tB2,tF,tD;uniform float exp_,uBloom,uVig,uSat,uCon,nr,fr,uDof,uF0,uF1,uGrain,uSeed,uAO,uFlash,uMono;uniform vec3 uLift,uGain,uTintC;uniform vec2 px;
      vec3 aces(vec3 x){ const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777); const mat3 b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); vec3 v=a*x; v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081); return clamp(b*v,0.,1.); }
      void main(){ vec3 c=texture2D(t,vUv).rgb; float z=textureLod(tD,vUv,0.).r; float lz=nr*fr/(fr-z*(fr-nr));
        float ao=mix(1.,texture2D(tAO,vUv).r,uAO); 
        if(uDof>0.){ vec4 f=texture2D(tF,vUv); float k=smoothstep(uF0,uF1,lz)*uDof; c=mix(c,f.rgb/max(f.a,.002),clamp(k*1.6,0.,1.)); ao=mix(ao,1.,k*.5);} 
        c*=mix(vec3(ao),vec3(1.),vec3(.12,.05,.0)*(1.-ao)); c*=exp_*1.55; c+=texture2D(tB1,vUv).rgb*uBloom*.40+texture2D(tB2,vUv).rgb*uBloom*.45; c=aces(c); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,uSat); c=mix(c,c*c*(3.-2.*c),(uCon-1.)*3.); c=c*uGain+uLift*(1.-c);
        c=mix(c,vec3(l)*uTintC,uMono); vec2 q=vUv-.5; float v=1.-uVig*smoothstep(.28,.86,length(q*vec2(.92,.86))); c*=v; 
        float g=fract(sin(dot(gl_FragCoord.xy+uSeed,vec2(12.9898,78.233)))*43758.5453)-.5; c+=g*uGrain; c=mix(c,vec3(1.),uFlash); gl_FragColor=vec4(clamp(c,0.,1.),1.); }`,
      {t:{value:null},tAO:{value:null},tB1:{value:null},tB2:{value:null},tF:{value:null},tD:{value:null},exp_:{value:1},uBloom:{value:.6},uVig:{value:.32},uSat:{value:1.1},uCon:{value:1.1},nr:{value:.1},fr:{value:900},uDof:{value:0},uF0:{value:30},uF1:{value:90},uGrain:{value:.012},uSeed:{value:0},uAO:{value:.85},uFlash:{value:0},uMono:{value:0},uLift:{value:new THREE.Vector3()},uGain:{value:new THREE.Vector3(1,1,1)},uTintC:{value:new THREE.Vector3(1,1,1)},px:{value:px}});
  }
  pass(m,rt){ this.quad.material=m; this.r.setRenderTarget(rt); this.r.render(this.scene,this.cam); }
  run(cam,P,o){ const u=(m,k,v)=>{m.uniforms[k].value=v}; const t=this.main.texture,D=this.main.depthTexture; const w=this.w,h=this.h;
    for(const m of [this.mAO,this.mHalf,this.mFin]){u(m,'nr',cam.near);u(m,'fr',cam.far);u(m,'tD',D)} 
    if(o.ao>0){ u(this.mAO,'th',Math.tan(cam.fov*Math.PI/360)); u(this.mAO,'uR',o.aoR||1); this.pass(this.mAO,this.ao); u(this.mAOb,'t',this.ao.texture); this.mAOb.uniforms.d.value.set(2/w,0); this.pass(this.mAOb,this.ao2); u(this.mAOb,'t',this.ao2.texture); this.mAOb.uniforms.d.value.set(0,2/h); this.pass(this.mAOb,this.ao); }
    if(o.dof>0){ u(this.mHalf,'t',t); u(this.mHalf,'uF0',o.f0); u(this.mHalf,'uF1',o.f1); this.pass(this.mHalf,this.half); const R=o.dofR||1; const a=this.qA,b=this.qB; u(this.mBlur,'t',this.half.texture); this.mBlur.uniforms.d.value.set(R*2.2/w,0); this.pass(this.mBlur,a); u(this.mBlur,'t',a.texture); this.mBlur.uniforms.d.value.set(0,R*2.2/h); this.pass(this.mBlur,b); }
    u(this.mBright,'t',t);u(this.mBright,'uE',P.exp*(o.expMul||1)*1.55); this.pass(this.mBright,this.b1); u(this.mBlur,'t',this.b1.texture); this.mBlur.uniforms.d.value.set(5/w,0); this.pass(this.mBlur,this.b2); u(this.mBlur,'t',this.b2.texture); this.mBlur.uniforms.d.value.set(0,5/h); this.pass(this.mBlur,this.b1);
    u(this.mBlur,'t',this.b1.texture); this.mBlur.uniforms.d.value.set(18/w,0); this.pass(this.mBlur,this.e1); u(this.mBlur,'t',this.e1.texture); this.mBlur.uniforms.d.value.set(0,18/h); this.pass(this.mBlur,this.e2); u(this.mBlur,'t',this.e2.texture); this.mBlur.uniforms.d.value.set(30/w,0); this.pass(this.mBlur,this.e1); u(this.mBlur,'t',this.e1.texture); this.mBlur.uniforms.d.value.set(0,30/h); this.pass(this.mBlur,this.e2);
    const f=this.mFin; u(f,'t',t);u(f,'tAO',this.ao.texture);u(f,'tB1',this.b1.texture);u(f,'tB2',this.e2.texture);u(f,'tF',this.qB.texture);u(f,'exp_',P.exp*(o.expMul||1));u(f,'uBloom',P.bloom*(o.bloomMul??1));u(f,'uSat',P.grade.sat);u(f,'uCon',P.grade.con);f.uniforms.uLift.value.set(...P.grade.lift);f.uniforms.uGain.value.set(...P.grade.gain);u(f,'uDof',o.dof||0);u(f,'uF0',o.f0||30);u(f,'uF1',o.f1||90);u(f,'uAO',o.ao);u(f,'uSeed',o.seed||0);u(f,'uFlash',o.flash||0);u(f,'uMono',o.mono||0);u(f,'uVig',o.vig??.32); this.pass(f,null); }
}
