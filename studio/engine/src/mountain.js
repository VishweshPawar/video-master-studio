import * as THREE from 'three';
import {clamp,lerp,smooth,rng,D,spring,noise1} from './util.js';
import {mat} from './mat.js';
import {Build,TR,box,cyl,sph,torus,lathe,quad,tube,lin,chamferBox} from './geo.js';
import {tex,canvas,texOf,paint} from './textures.js';
// Walking mountains. Local space: feet at y 0, face towards +z, Number One is about 60 studs tall at scale 1.
const once={}; const rock=()=>once.r||(once.r=(()=>{const n=512,[c,x]=canvas(n);const r=rng(41);x.fillStyle='#d9dbe0';x.fillRect(0,0,n,n);let y=0;while(y<n){const h=34+r()*46;let X=-r()*90;while(X<n){const w=60+r()*120;const v=(.80+r()*.24);const g=k=>Math.min(255,(k*v)|0);x.fillStyle=`rgb(${g(222)},${g(226)},${g(235)})`;x.fillRect(X,y,w,h);x.fillStyle='rgba(255,255,255,.20)';x.fillRect(X,y,w,4);x.fillStyle='rgba(18,26,46,.30)';x.fillRect(X,y+h-5,w,5);x.fillRect(X+w-3,y,3,h);for(let q=0;q<4;q++){x.fillStyle=r()<.5?'rgba(20,28,48,.10)':'rgba(255,255,255,.10)';x.fillRect(X+r()*w*.8,y+r()*h*.8,8+r()*26,4+r()*12)}X+=w}y+=h}return texOf(c)})());
const snowT=()=>once.s||(once.s=(()=>{const n=256,[c,x]=canvas(n);const r=rng(8);x.fillStyle='#f4f7fb';x.fillRect(0,0,n,n);for(let i=0;i<900;i++){x.fillStyle=r()<.5?'rgba(150,175,215,.10)':'rgba(255,255,255,.5)';const s=3+r()*14;x.beginPath();x.ellipse(r()*n,r()*n,s,s*.6,r()*3,0,7);x.fill()}return texOf(c)})());
export const ROCK=()=>({gloss:.10,uv:15,bevel:.35,mat:{map:rock()}}), SNOW=()=>({gloss:.12,uv:9,bevel:.32,mat:{map:snowT()}});
const WHITE='#f3f7ff';
const shade=(hex,k)=>lin(hex).map(v=>v*k);
// tiers: [w,h,d,ox,oz] from the bottom; the first one carries the face. s = size, legs = leg length
export const HERD={
 1:{s:1.0,c:'#7189ad',tiers:[[31,23,24,0,0],[25,9,20,-1,-1],[18,8,15,1,-1.5],[11.5,7,10,-.5,-2],[6,6,6,.5,-2]],snow:3,pines:3},
 2:{s:.80,c:'#827fa3',tiers:[[34,21,25,0,0],[31,6,22,.5,-.5],[27,4,19,-1,-1]],snow:2,pines:5},
 3:{s:.84,c:'#64809f',tiers:[[24,24,20,0,0],[18,12,15,.5,-1],[12,12,10,-.6,-1.5],[7,11,6.5,.4,-1.5],[3.4,8,3.4,0,-1.5]],snow:3,pines:1},
 4:{s:.74,c:'#8996ad',tiers:[[31,21,23,0,0],[27,5,19,0,-1],[11,10,11,-7.5,-1.5],[6,7,6,-7.5,-1.5],[10,7,10,7.5,-1.5],[5,5,5,7.5,-1.5]],snow:2,pines:2},
 5:{s:.58,c:'#6d95a5',tiers:[[30,22,25,0,0],[26,7,21,0,-.5],[19,5,15,0,-1],[10,3,8,0,-1]],snow:2,pines:0},
 6:{s:.88,c:'#7685a8',tiers:[[27,23,22,0,0],[22,9,18,2,-1],[16,9,14,5,-1.5],[10,8,9,8,-2],[5,6,5,10.5,-2]],snow:3,pines:2},
 7:{s:.70,c:'#7f9a9c',tiers:[[31,21,24,0,0],[27,6,19,0,-1.5],[15,8,13,-4,-2],[8,6,7,-4,-2]],snow:2,pines:7,goat:true},
 8:{s:.93,c:'#93a4c2',tiers:[[31,22,24,0,0],[26,10,20,0,-1],[21,9,16,0,-1.5],[14,8,11,0,-2],[8,6,7,0,-2]],snow:4,pines:1},
 9:{s:.40,c:'#9fb4d4',tiers:[[29,25,25,0,0],[21,7,18,0,-1],[11,6,10,0,-1]],snow:2,pines:0,baby:true},
};
const LEG=9.5, FOOT=6.0; // leg pillar up to the body, foot block height
const pineG=(b,x,y,z,s,r)=>{b.box(x,y+.7*s,z,.5*s,1.5*s,.5*s,'#5a4638',{gloss:.05,bevel:.05});for(let k=0;k<3;k++){const w=(2.5-k*.7)*s;b.box(x,y+(1.8+k*1.05)*s,z,w,1.0*s,w,k===2?'#dfe9f2':'#3f6f5c',{gloss:.05,bevel:.12,ry:r+k*.3})}};
export function goatG(b,head=true){ const w='#f1ece2',o={gloss:.12,bevel:.08}; b.box(0,1.55,0,1.0,1.0,1.9,w,o);for(const s of [-1,1])for(const z of [-.65,.65])b.box(s*.3,.55,z,.28,1.1,.28,'#d8cfbe',o);b.box(0,2.25,1.05,.5,.9,.5,w,o);if(head)for(const s of [-1,1]){b.box(s*.2,3.55,.95,.14,.6,.16,'#6a5a48',{...o,rx:-.4});b.box(s*.5,3.0,1.1,.36,.14,.22,'#d8cfbe',o)}b.box(0,1.95,-1.05,.2,.4,.2,w,o)}
export class Mountain{
  constructor(n){ const d=this.d=HERD[n]; this.n=n; const R=rng(n*97+5); this.root=new THREE.Group(); const body=this.body=new THREE.Group(); this.root.add(body); const [W0,H0,D0]=d.tiers[0]; this.W=W0;this.Dp=D0; const y0=LEG; this.baseY=y0; const RK=ROCK(),SN=SNOW();
    const B=new Build(); let y=y0; const top=d.tiers.length; let main=[];
    d.tiers.forEach((T,i)=>{ const [w,h,dp,ox,oz]=T; const twin=d.s===.74&&i>=2; const yy=twin&&(i===4)?main.tw:y; if(twin&&i===2)main.tw=y; const c=shade(d.c,.92+.06*i); const white=i>=top-1&&top>2||(d.snow>=4&&i>=top-2);
      B.box(ox,yy+h/2,oz,w,h,dp,white?WHITE:c,white?SN:RK);
      // craggy slabs on the faces, never in front of the face
      if(!white){const k=Math.round(5+w*.28);for(let q=0;q<k;q++){const side=(R()*4)|0,sw=2.5+R()*w*.26,sh=2+R()*h*.42,yy2=yy+sh/2+R()*(h-sh),t=1.0+R()*1.6;const v=.80+R()*.32;const cc=shade(d.c,v);if(side===0){if(i===0)continue;B.box(ox+(R()-.5)*(w-sw),yy2,oz+dp/2,sw,sh,t,cc,RK)}else if(side===1)B.box(ox+(R()-.5)*(w-sw),yy2,oz-dp/2,sw,sh,t,cc,RK);else B.box(ox+(side===2?1:-1)*w/2,yy2,oz+(R()-.5)*(dp-sw),t,sh,sw,cc,RK)}}
      // snow on the step: a lid with hanging lumps
      const nx=d.tiers[i+1]; const lid=.9+.25*i; B.box(ox,yy+h+lid*.30,oz,w+.9,lid,dp+.9,WHITE,SN); const lumps=Math.round(w/3.4);for(let q=0;q<lumps;q++){const lw=1.6+R()*2.6,lh=1.0+R()*(1.4+.7*i);const X=ox-w/2+(q+.5)*w/lumps;if(i===0&&Math.abs(X)<12&&d.tiers.length)B.box(X,yy+h-lh*.22,oz+dp/2+.35,lw,lh*.6,.9,WHITE,SN);else B.box(X,yy+h-lh*.38,oz+dp/2+.35,lw,lh,.9,WHITE,SN);const Z=oz-dp/2+(q+.5)*dp/lumps;for(const s of [-1,1])B.box(ox+s*(w/2+.35),yy+h-lh*.38,Z,.9,lh,lw*.9,WHITE,SN)}
      if(twin){ if(i===2)main.tw2=yy+h; if(i===2)y=yy+h; else if(i===4)y=yy+h; } else y+=h; });
    this.H=y; const p0=y0+H0; for(let i=0;i<(d.pines||0);i++){const s=R()<.5?-1:1;const X=s*(W0*.36+R()*W0*.10),Z=(R()-.2)*D0*.30+3;pineG(B,X,p0+.5,Z,.9+R()*.6,R()*3)}
    // under-belly, dark
    B.box(0,y0+.5,0,W0*.9,1.6,D0*.9,shade(d.c,.55),RK);
    // --- face, on the plane z = D0/2
    const F=D0/2, ey=y0+H0*.60, ex=this.ex=W0*.225, ew=this.ew=d.baby?7.6:6.6, eh=this.eh=d.baby?8.4:7.0; this.ey=ey; this.F=F; const frame=shade(d.c,1.02),dark='#0d1424';
    for(const s of [-1,1]){ const X=s*ex; B.box(X,ey,F-.2,ew,eh,1.0,dark,{gloss:0,bevel:.5}); // cave
      B.box(X,ey+eh/2+.9,F+.55,ew+2.6,1.9,2.4,frame,RK); B.box(X,ey-eh/2-.7,F+.35,ew+1.6,1.4,2.0,frame,RK); B.box(X+s*(ew/2+.7),ey,F+.25,1.5,eh+1.2,1.7,frame,RK); B.box(X-s*(ew/2+.55),ey,F+.2,1.2,eh+1.0,1.5,frame,RK); }
    B.box(0,ey-3.6,F+1.3,4.6,6.4,3.6,shade(d.c,1.08),RK); B.box(0,ey-5.9,F+1.6,6.0,2.2,4.0,shade(d.c,1.0),RK); // nose
    B.box(0,ey+.4,F+1.1,3.2,1.0,3.0,WHITE,SN);
    body.add(B.mesh());
    // eyes
    const eyeM=(f)=>{const b=new Build();f(b);return b.mesh()}; this.eyes=[]; for(const s of [-1,1]){ const g=new THREE.Group(); g.position.set(s*ex,ey,F+.42); const ball=eyeM(b=>b.add(sph(1,24,16),TR(0,0,0,0,0,0,ew*.41,eh*.43,.62),'#e9f1ff',{gloss:1.0,em:.10})); const pu=new THREE.Group(); const pr=d.baby?2.05:1.62; const pm=eyeM(b=>{b.add(cyl(pr,pr,.16,28),TR(0,0,0,1.571,0,0),'#0b1020',{gloss:1.4});b.add(cyl(pr*.62,pr*.62,.05,24),TR(0,-pr*.20,.10,1.571,0,0),'#2c4a86',{gloss:1.2,em:.25});b.add(cyl(pr*.40,pr*.40,.05,20),TR(0,0,.13,1.571,0,0),'#060a14',{gloss:1});b.add(sph(1,14,10),TR(-pr*.36,pr*.42,.16,0,0,0,pr*.32,pr*.34,.08),'#ffffff',{em:1.1});b.add(sph(1,10,8),TR(pr*.40,-pr*.42,.16,0,0,0,pr*.15,pr*.15,.05),'#ffffff',{em:.7})}); pu.add(pm); pu.position.z=.55; g.add(ball,pu);
      const lid=new THREE.Group(); lid.add(eyeM(b=>b.box(0,0,0,ew*1.02,eh*1.05,.9,shade(d.c,.88),RK))); const low=new THREE.Group(); low.add(eyeM(b=>b.box(0,0,0,ew*1.02,eh*.6,.9,shade(d.c,.92),RK))); g.add(lid,low); body.add(g);
      const br=new THREE.Group(); br.add(eyeM(b=>{b.box(0,0,0,ew+2.4,2.1,2.6,WHITE,SN);b.box(s*(ew*.42),-.7,.2,2.2,1.7,2.3,WHITE,SN);b.box(-s*(ew*.3),.6,.1,3.0,1.6,2.4,WHITE,SN)})); body.add(br); this.eyes.push({g,pu,lid,low,br,s}); }
    // mouth: one wide slot plus two corner steps (smile) and a round one for the only word he says
    this.my=y0+H0*.17; const mk=(w,h)=>eyeM(b=>b.box(0,0,0,w,h,.7,'#141b2e',{gloss:0,bevel:.18})); this.mouth=new THREE.Group(); this.mouth.position.set(0,this.my,F+.15); this.mL=new THREE.Group(); this.mL.add(mk(8,1.0)); this.mC=[-1,1].map(s=>{const g=new THREE.Group();g.add(mk(1.6,1.6));g.position.set(s*4.6,.7,0);return g}); this.mO=new THREE.Group(); this.mO.add(eyeM(b=>{b.add(cyl(1,1,.6,24),TR(0,0,0,1.571,0,0),'#141b2e',{gloss:0});b.add(torus(1.12,.30,8,24),TR(0,0,.15),shade(d.c,1.05),{gloss:.1})})); this.mouth.add(this.mL,...this.mC,this.mO); body.add(this.mouth);
    // strap and bell
    { const b=new Build(); const Y=y0+1.4; const l={gloss:.35,bevel:.12,mat:{map:tex.fabric()}},c='#8d4a35'; b.box(0,Y,F+.35,W0+1.2,1.7,.9,c,l);b.box(0,Y,-F-.35,W0+1.2,1.7,.9,c,l);for(const s of [-1,1])b.box(s*(W0/2+.35),Y,0,.9,1.7,D0+1.4,c,l);for(let i=0;i<7;i++)b.box(-W0*.42+i*W0*.14,Y,F+.85,.55,.55,.2,'#e9c46a',{gloss:1.2,bevel:.06}); body.add(b.mesh());
      const bl=this.bell=new THREE.Group(); bl.position.set(0,Y-.3,F+2.3); const q=new Build(); const br='#e0a63a',go={gloss:1.5}; const R0=3.3; q.add(lathe([[0,-.9],[1.1,-1.0],[1.7,-1.7],[2.0,-3.4],[2.5,-4.8],[R0,-5.9],[R0+.1,-6.3],[R0-.5,-6.3],[2.0,-4.8],[0,-4.8]],28),TR(),br,go); q.add(torus(2.12,.14,8,28),TR(0,-3.7,0,1.571,0,0),'#f6cf6c',go);q.add(torus(R0-.02,.18,8,28),TR(0,-6.05,0,1.571,0,0),'#f6cf6c',go);q.add(torus(.7,.24,8,16),TR(0,-.5,0),'#8d6a2a',go);q.box(0,-.1,-1.0,2.2,1.4,2.4,c,l); const num=paint(128,128,(x,w)=>{x.clearRect(0,0,w,w);x.fillStyle='#5a3510';x.font='900 118px Nunito';x.textAlign='center';x.textBaseline='middle';x.fillText(String(n),w/2,w/2+6)});q.add(quad(2.3,2.3),TR(0,-3.0,2.02,-.18,0,0),'#ffffff',{gloss:.5,mat:{map:num,alpha:true}}); bl.add(q.mesh()); const cl=this.clap=new THREE.Group();const k=new Build();k.add(cyl(.2,.2,3,8),TR(0,-1.5,0),'#8d6a2a',go);k.sph(0,-3.2,0,.85,'#b98528',go);cl.position.y=-3.6;cl.add(k.mesh());bl.add(cl);body.add(bl); }
    if(d.goat){ const g=this.goat=new THREE.Group();const b=new Build();goatG(b);g.add(b.mesh());const h=this.goatH=new THREE.Group();const k=new Build();k.box(0,.05,.3,.72,.62,1.0,'#f1ece2',{gloss:.12,bevel:.08});k.box(0,-.30,.72,.46,.3,.4,'#e3b9a6',{gloss:.1,bevel:.06});for(const s of [-1,1])k.box(s*.37,.18,.42,.06,.2,.2,'#1a1620',{gloss:.8,bevel:.02});h.position.set(0,2.85,1.1);h.add(k.mesh());g.add(h);g.position.set(10,p0+.6,6.5);g.rotation.y=.5;g.scale.setScalar(2.3);body.add(g); }
    // the side that always gets the wind: his left (+x), thick with driven snow
    { const f=new Build(),Rr=rng(n*31+2); const sx=W0/2; for(let i=0;i<34;i++){const h=2.2+Rr()*4.6,w=2.5+Rr()*5.5,Y=y0+1+Rr()*(H0-3),Z=(Rr()-.5)*(D0-1);f.box(sx+.5+Rr()*.5,Y,Z,1.6+Rr()*1.6,h,w,WHITE,SN)} for(let i=0;i<9;i++){const X=sx-1-Rr()*6,h=2+Rr()*4;if(X<W0*.40&&i>5)continue;f.box(sx-1-Rr()*2.2,y0+3+Rr()*(H0-5),F+.4,2.4+Rr()*1.6,h,1.6,WHITE,SN)} let yy=y0+H0; for(let k=1;k<d.tiers.length;k++){const T=d.tiers[k];if(d.s===.74&&k>1)break;for(let i=0;i<9;i++)f.box(T[3]+T[0]/2+.6,yy+1+Rr()*(T[1]-1.5),T[4]+(Rr()-.5)*(T[2]-1),1.6+Rr(),1.8+Rr()*2.8,2+Rr()*3.5,WHITE,SN);yy+=T[1]} for(let i=0;i<8;i++){const L=1.2+Rr()*2.4;f.add(cyl(.42,.04,L,7),TR(sx+.7,y0+.4-L/2,(i-3.5)*D0/8.5),'#cfe4ff',{gloss:1.4})} this.frost=new THREE.Group(); this.frost.add(f.mesh()); body.add(this.frost); this.frost.visible=false; }
    // legs: L is his left (+x)
    this.leg={}; for(const s of [1,-1]){ const up=new THREE.Group(),ft=new THREE.Group(); const b=new Build(); const lw=W0*.33,ld=D0*.44; b.box(0,-LEG*.5+1.5,0,lw,LEG+3,ld,shade(d.c,.80),RK); b.box(s*lw*.42,-LEG*.35,ld*.2,lw*.3,LEG*.5,ld*.7,shade(d.c,.9),RK); up.add(b.mesh()); const f=new Build(); const fw=W0*.375,fd=D0*.62; f.box(0,FOOT*.5,0,fw,FOOT,fd,shade(d.c,.92),RK); for(let i=0;i<3;i++){const X=(i-1)*fw*.325;f.box(X,FOOT*.42,fd*.5+1.0,fw*.30,FOOT*(i===1?.88:.80),3.6,shade(d.c,1.02),RK);f.box(X,FOOT*(i===1?.88:.80)+.0,fd*.5+1.0,fw*.31,.55,3.7,WHITE,SN)} f.box(0,FOOT+.1,-.5,fw*.96,.8,fd*.9,WHITE,SN); ft.add(f.mesh()); this.root.add(up,ft); this.leg[s>0?'L':'R']={up,ft,s,x:s*W0*.215}; this.fd=fd; }
    this.root.traverse(m=>{m.frustumCulled=false}); }
  // st: {pos,yaw,s,dist,v,look:[x,y,z]|null,turn(body yaw vs legs),pitch,roll,crouch,lid,low,brow,browA,smile,o(mouth round 0..1),jog,feet:{L:[x,y,z],R:..},swing}
  apply(st,t){ const s=st.s, r=this.root; r.visible=true; this.frost.visible=!!st.frost; r.position.set(...st.pos); r.rotation.set(0,st.yaw*D,0); r.scale.setScalar(s); const jog=st.jog||0; const S=lerp(11,17,jog),duty=lerp(.62,.46,jog); const cyc=S/duty; const mv=clamp(st.v/(2*s)); const ph=st.dist/s/cyc+(st.phase??this.n*.29); const u=((ph%1)+1)%1; const br=Math.sin(t*.9+this.n*1.7);
    const foot=(q)=>{ let z,y=0,p=0; if(q<duty){z=S*(.5-q/duty)}else{const k=(q-duty)/(1-duty);const e=k*k*(3-2*k);z=S*(e-.5);y=lerp(3.4,6.5,jog)*Math.sin(Math.PI*k);p=-14*Math.sin(Math.PI*2*k)*(1-k*.3)} return [z*mv,y*mv,p*mv]; };
    const fL=foot(u),fR=foot((u+.5)%1); const bob=(lerp(.5,1.6,jog)*Math.abs(Math.sin(u*2*Math.PI)))*mv; const sway=Math.cos((u-.1)*2*Math.PI)*mv; const cr=st.crouch||0; const wl=[];
    for(const k of ['L','R']){ const L=this.leg[k]; let f=k==='L'?fL:fR; let x=L.x*lerp(1,.86,mv),z=f[0],y=f[1],pt=f[2]; const o=st.feet&&st.feet[k]; if(o){x=L.x+o[0];y=o[1];z=o[2];pt=o[3]||0} L.ft.position.set(x,y,z); L.ft.rotation.set(pt*D,0,0); wl.push([x,y,z]); }
    const bx=st.shift?st.shift[0]:0, bz=st.shift?st.shift[2]:0; const by=bob-cr*5+br*.14+(st.lift||0); const b=this.body; b.position.set(bx-sway*.9,by,bz); b.rotation.set(((st.pitch||0)+(jog*5+br*.25)*1)*D,(st.turn||0)*D,((st.roll||0)+sway*lerp(2.6,3.4,jog))*D,'YXZ');
    // body turns around its base
    for(const [i,k] of ['L','R'].entries()){ const L=this.leg[k],[x,y,z]=wl[i]; const hip=new THREE.Vector3(L.x+bx-sway*.9,LEG+1.2+by,bz*.8); const a=new THREE.Vector3(x,y+FOOT*.6,z); const dir=hip.clone().sub(a); const len=dir.length(); L.up.position.copy(hip); L.up.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir.normalize()); L.up.scale.set(1,Math.max(.35,len/(LEG+1.2-FOOT*.6)),1); }
    this.landed=[]; if(mv>.3&&st.v>1)for(const [k,q] of [['L',u],['R',(u+.5)%1]]){const tau=q*cyc*s/st.v;if(tau<1.4){const back=q*cyc*s,l=this.leg[k].x*.86*s,c2=Math.cos(st.yaw*D),s2=Math.sin(st.yaw*D),z=S*.5*s-back+back;const Z=S*.5*s-back;this.landed.push({t:tau,p:[st.pos[0]+l*c2+Z*s2,st.pos[1]+.2,st.pos[2]-l*s2+Z*c2]})}}
    // eyes: gaze in body space
    r.updateMatrixWorld(true); let gx=0,gy=0; if(st.look){ const v=new THREE.Vector3(...st.look); b.worldToLocal(v); const dz=v.z-this.F,dx=v.x,dy=v.y-this.ey; const L=Math.hypot(dx,dz); gx=clamp(Math.atan2(dx,Math.max(.01,dz))/.75,-1,1); if(dz<0)gx=Math.sign(dx)||1; gy=clamp(Math.atan2(dy,Math.max(2,L))/.55,-1,1); } gx+=noise1(t*.5+this.n*7,3)*.05; if(st.gaze){gx=st.gaze[0];gy=st.gaze[1]}
    const c=3.4+this.n*.23,i=Math.floor(t/c+this.n*.31),tb=(t/c+this.n*.31-i)*c-1.1,b0=t-tb,cut=st.cut||[-1e9,1e9]; let bl=st.noblink||b0<cut[0]+.4||b0+.26>cut[1]-.2?0:(tb>0&&tb<.26?Math.sin(tb/.26*Math.PI):0); const lidv=clamp(Math.max(st.lid??.12,bl)),low=clamp(st.low??0);
    for(const e of this.eyes){ const eh=this.eh,ew=this.ew; e.pu.position.x=gx*ew*.19; e.pu.position.y=gy*eh*.17; e.lid.position.set(0,eh*.52+eh*.5-eh*1.02*lidv,1.25); e.lid.rotation.z=-e.s*(st.lidA||0)*.25; e.lid.visible=lidv>.02; e.low.position.set(0,-eh*.52-eh*.30+eh*.5*low,1.25); e.low.visible=low>.02; const ba=(st.browA||0)*e.s; e.br.position.set(e.s*this.ex,this.ey+eh/2+1.7+(st.brow||0)*2.0,this.F+1.5); e.br.rotation.z=-ba*.32; }
    const sm=st.smile??.35,o=st.o||0; this.mL.visible=o<.05; this.mL.scale.set(lerp(.7,1,Math.abs(sm)),1,1); this.mC.forEach((g,j)=>{g.visible=o<.05&&Math.abs(sm)>.15;g.position.set((j?1:-1)*4.4*lerp(.7,1,Math.abs(sm)),sm>0?.95:-.95,0)}); this.mO.visible=o>=.05; this.mO.scale.set(1.0+.9*o,.8+1.3*o,1);
    const sw=(st.swing??1); const a=(Math.sin(u*2*Math.PI-.7)*lerp(9,17,jog)*mv+Math.sin(t*1.3+this.n)*1.2)*sw+(st.ring||0); this.bell.rotation.set((Math.cos(u*4*Math.PI)*lerp(4,9,jog)*mv+(st.pitch||0)*-1+(st.windBell||0))*D,0,a*D); this.clap.rotation.z=-a*1.5*D;
    if(this.goatH)this.goatH.rotation.set(.12*Math.sin(t*9),0,.05*Math.sin(t*4.5)); if(this.goat)this.goat.position.y=this.baseY+this.d.tiers[0][1]+.6+(jog*mv?2.2*Math.abs(Math.sin(u*2*Math.PI+.8)):0);
    r.updateMatrixWorld(true); }
  facePos(){ const v=new THREE.Vector3(0,this.ey,this.F+2); return this.body.localToWorld(v).toArray(); }
  topPos(){ const T=this.d.tiers[this.d.tiers.length-1]; return this.body.localToWorld(new THREE.Vector3(T[3],this.H,T[4])).toArray(); }
}
