import * as THREE from 'three';
import {lerp,clamp,D,rng,hashStr} from './util.js';
import {mat} from './mat.js';
import {spike,Build,TR,chamferBox,cyl,sph,torus,lathe,geomOf,lin,box,tube} from './geo.js';
import {tex,canvas,texOf} from './textures.js';
import {Face} from './face.js';
import {wear} from './wear.js';
import {Cape,Braid,watchG} from './nine.js';
const hairTex=()=>{ if(hairTex.t)return hairTex.t; const [c,x]=canvas(256); x.fillStyle='#e8e8e8';x.fillRect(0,0,256,256);const r=rng(6);for(let i=0;i<260;i++){const X=r()*256;x.strokeStyle=`rgba(${r()<.55?'40,30,30':'255,250,240'},${.05+r()*.11})`;x.lineWidth=1+r()*3;for(const o of [0,-256,256]){x.beginPath();x.moveTo(X+o,0);x.bezierCurveTo(X+o+8,80,X+o-8,170,X+o,256);x.stroke()}} return hairTex.t=texOf(c); };
// ---- head: rounded barrel-box. planar face uv on the front
const HW=1.30,HH=1.20,HD=1.22;
export function headGeo(){ const nT=48,nV=18,p=[],n=[],u=[],i=[],w=[]; const ex=2/3.1; const sgn=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e);
  const ring=v=>{ const r=.20,y=v*HH/2; const d=Math.max(0,(Math.abs(y)-(HH/2-r))/r); return 1-(1-Math.sqrt(Math.max(0,1-d*d)))*(r/(HW/2)); };
  const vs=[];for(let j=0;j<=nV;j++){const k=j/nV*2-1;vs.push(Math.sign(k)*(1-Math.pow(1-Math.abs(k),1.7)))}
  for(let j=0;j<=nV;j++)for(let a=0;a<=nT;a++){const th=a/nT*2*Math.PI;const R=ring(vs[j]);const X=sgn(Math.sin(th),ex)*HW/2*R,Zz=sgn(Math.cos(th),ex)*HD/2*R,Y=vs[j]*HH/2;p.push(X,Y,Zz);u.push(X/HW+.5,vs[j]*.5+.5);n.push(0,0,0);w.push(clamp((Zz-HD*.12)/.12))}
  for(let j=0;j<nV;j++)for(let a=0;a<nT;a++){const q=j*(nT+1)+a;i.push(q,q+1,q+nT+2,q,q+nT+2,q+nT+1)}
  const cap=(j,s)=>{const c=p.length/3;p.push(0,s*HH/2,0);n.push(0,s,0);u.push(.5,s*.5+.5);w.push(0);for(let a=0;a<nT;a++){const q=j*(nT+1)+a;s>0?i.push(q,q+1,c):i.push(q+1,q,c)}}; cap(0,-1);cap(nV,1);
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(i);g.computeVertexNormals();const N=g.attributes.normal.array;for(let j=0;j<=nV;j++){const a=j*(nT+1),b=a+nT;for(let k=0;k<3;k++){const m=(N[a*3+k]+N[b*3+k]);N[a*3+k]=N[b*3+k]=m}} for(let k=0;k<N.length;k+=3){const l=Math.hypot(N[k],N[k+1],N[k+2])||1;N[k]/=l;N[k+1]/=l;N[k+2]/=l}
  return {p,n:Array.from(N),u,i,w}; }
let HG=null;
const shellGeo=(sc,y0,front,drop=0)=>{ // hair cap following the head: keep verts above y0 or behind `front`
  HG=HG||headGeo(); const g={p:[],n:[],u:[],i:[]}; for(let k=0;k<HG.p.length;k+=3){const x=HG.p[k]*sc,y=HG.p[k+1]*sc,z=HG.p[k+2]*sc;g.p.push(x,y,z);g.n.push(HG.n[k],HG.n[k+1],HG.n[k+2]);g.u.push(Math.atan2(x,z)*1.2,y)}
  const lim=[],up=[];for(let q=0;q<g.p.length;q+=3){const l=y0(g.p[q],g.p[q+2]);lim.push(l);up.push(g.p[q+1]>l)} for(let k=0;k<HG.i.length;k+=3){const a=[0,1,2].map(q=>HG.i[k+q]);if(a.some(q=>up[q]))g.i.push(...a)} for(let q=0;q<lim.length;q++)if(!up[q]&&lim[q]<HH*.5*sc)g.p[q*3+1]=lim[q]; return g; };
const HB={gloss:.55,mat:{}};
export function hair(B,h,seed=1,hatted=null){ const c=h.color||'#4a2c1a',c2=h.color2||c; const o={gloss:.28,mat:{map:hairTex(),char:1}}; const r=rng(seed); const sh=(sc,f)=>B.add(shellGeo(sc,f),TR(),c,o);
  const lock=(x,y,z,l,w,rx,ry,rz,col=c)=>B.add(sph(1,10,8),TR(x,y,z,rx,ry,rz,w,l,w*.62),col,o); const wedge=(x,y,z,w,hh,d,rx,ry,rz,col=c)=>B.add(box(+w.toFixed(2),+hh.toFixed(2),+d.toFixed(2),Math.min(w,hh,d)*.32),TR(x,y,z,rx,ry,rz),col,o);
  const cap=(line,back)=>sh(1.075,(x,z)=>z>.20?line:lerp(line,back,clamp((.20-z)/.45)));
  const sp=(p0,p1,p2,w,col=c,th=.5,tip=.10)=>B.add(spike(p0,p1,p2,w,th,tip),TR(),col,o); const pick=()=>r()<.32?c2:c;
  if(hatted&&h.style!=='bob'&&h.style!=='long'&&h.style!=='none'){ sh(1.06,(x,z)=>z>.24?.34:lerp(.34,-.46,clamp((.24-z)/.4))); for(const s of [-1,1]){lock(s*.655,.14,.26,.26,.11,0,0,s*.05);lock(s*.66,.08,.0,.30,.13,0,0,s*.03)} if(h.style!=='balding'&&hatted==='cap')for(let i=0;i<4;i++)lock(-.36+i*.22+(r()-.5)*.05,.33,.60,.13,.12,-.1,0,(i-1.2)*.22,i%2?c2:c); return; }
  if(hatted){ cap(.36,-.62); const l=h.style==='long'?1.9:1.0; for(const s of [-1,1])wedge(s*.66,.36-l*.42,.02,.22,l*.8,.9,0,0,s*.05); wedge(0,.30-l*.5,-.62,1.36,l,.24,0,0,0); return; }
  switch(h.style){
    case 'messy': cap(.44,-.50); sh(1.13,(x,z)=>z>.1?.52:lerp(.52,-.1,clamp((.1-z)/.5)));
      for(let i=0;i<7;i++){const X=-.56+i*.187,j=(r()-.5)*.06,sw=(i<3?-.16:.17)+j;sp([X*.75,.66,.30],[X+sw*.2,.70+r()*.05,.66],[X+sw,.36+Math.abs(i-3)*-.025+r()*.05,.72],.155,i%2?c2:c,.42)}
      for(let i=0;i<9;i++){const X=-.5+i*.125,s1=X<.02?-1:1;sp([X*.7,.62,.05],[X,.92+r()*.1,.22+r()*.2],[X+s1*(.12+r()*.12),.80+r()*.18,.56+r()*.12],.15,pick(),.5)}
      for(let i=0;i<14;i++){const a=i/14*6.283+r()*.3,R=.34;const dx=Math.sin(a),dz=Math.cos(a);if(dz>.75)continue;sp([dx*R*.5,.62,dz*R*.5-.05],[dx*.55,.92+r()*.12,dz*.5-.08],[dx*(.76+r()*.12),.62+r()*.26,dz*.72-.10],.17,pick(),.5)}
      for(const s2 of [-1,1])for(let i=0;i<4;i++)sp([s2*.60,.44,.34-i*.22],[s2*.74,.26,.36-i*.23],[s2*.71,-.04-r()*.10,.38-i*.24],.135,pick(),.42);
      for(let i=0;i<7;i++)sp([-.5+i*.167,.30,-.60],[-.54+i*.18,-.05,-.76],[-.56+i*.187,-.46-r()*.1,-.70],.14,pick(),.45); sp([.05,.7,-.1],[.10,1.08,-.02],[.26,1.12,.16],.13,c2,.5); break;
    case 'short': cap(.46,-.42); sh(1.14,(x,z)=>z>.1?.52:lerp(.52,.1,clamp((.1-z)/.5))); for(let i=0;i<7;i++){const X=-.52+i*.17;sp([X*.8+.1,.62,.22],[X+.03,.80,.60],[X-.10,.47+(i%2)*.04,.70],.15,i%2?c2:c,.45)} for(let i=0;i<8;i++){const X=-.45+i*.13;sp([X*.8,.60,-.2],[X,.84+r()*.06,0],[X+(r()-.5)*.2,.80,.34],.16,pick(),.5)} break;
    case 'side': cap(.46,-.42); sh(1.13,(x,z)=>z>.1?.50:lerp(.50,.0,clamp((.1-z)/.5))); for(let i=0;i<8;i++){const X=.44-i*.13;sp([.42,.64,.30-i*.02],[X+.1,.86,.52],[X-.16,.44+i*.012,.70],.15,i%2?c2:c,.42)} for(let i=0;i<6;i++)sp([.34,.66,.2-i*.13],[.0,.90,.16-i*.13],[-.50,.66,.12-i*.13],.17,pick(),.45); for(const s2 of [-1,1])wedge(s2*.67,.16,.10,.10,.42,.4,0,0,0); break;
    case 'balding': sh(1.05,(x,z)=>z>.15?.90:lerp(.60,-.42,clamp((.15-z)/.28))); for(const s of [-1,1])wedge(s*.68,.08,-.10,.12,.46,.62,0,0,0); for(let i=0;i<4;i++)lock(-.3+i*.18,.63,.02+i*.02,.05,.26,0,1.2,1.4); break;
    case 'pigtails': cap(.45,-.52); for(let i=0;i<8;i++){const X=-.56+i*.16;sp([X*.86,.64,.34],[X,.70,.64],[X*1.04,.335+Math.abs(i-3.5)*-.018,.70],.135,i%3==1?c2:c,.40,.42)} for(const s2 of [-1,1])for(let i=0;i<3;i++)sp([s2*.56,.60,.20-i*.2],[s2*.74,.60,.02-i*.12],[s2*.70,.42,-.20-i*.06],.16,pick(),.4); sp([0,.66,.40],[0,.72,.0],[0,.60,-.5],.05,'#1a100d',.3); break;
    case 'bob': cap(.36,-.62); for(const s of [-1,1]){wedge(s*.66,-.06,.06,.22,1.02,.98,0,0,s*.05);wedge(s*.62,-.50,.10,.28,.24,.9,0,0,s*.1)} wedge(0,-.16,-.62,1.36,1.0,.24,0,0,0); wedge(-.24,.44,.62,.66,.24,.18,-.1,0,.24); wedge(.34,.47,.61,.52,.2,.18,-.1,0,-.24); break;
    case 'long': cap(.36,-.62); for(const s of [-1,1])wedge(s*.67,-.30,-.02,.20,1.5,.86,0,0,s*.04); wedge(0,-.62,-.62,1.38,1.9,.26,.03,0,0); wedge(-.26,.45,.62,.64,.24,.18,-.1,0,.22); wedge(.32,.47,.61,.56,.2,.18,-.1,0,-.26); break;
    case 'bun': cap(.40,-.55); B.add(sph(1,16,12),TR(0,.78,-.26,0,0,0,.40,.36,.40),c,o); B.add(torus(.30,.07,8,20),TR(0,.62,-.22,1.4,0,0),c2,o); for(const s of [-1,1])lock(s*.40,.50,.56,.36,.17,-.2,0,s*1.1); for(const s of [-1,1])lock(s*.66,.18,.2,.3,.12,0,0,0); break;
    case 'curly': cap(.34,-.5); for(let i=0;i<46;i++){const a=r()*6.28,e=r()*1.25;const X=Math.sin(a)*Math.cos(e)*.68,Y=.18+Math.sin(e)*.56,Zz=Math.cos(a)*Math.cos(e)*.64;if(Zz>.25&&Y<.42)continue;const q=.17+r()*.08;B.add(sph(1,9,7),TR(X,Y,Zz,0,0,0,q),r()<.35?c2:c,o)} break;
    case 'braid': cap(.44,-.52); for(let i=0;i<7;i++){const X=-.52+i*.173,s1=X<.05?-1:1;sp([X*.8,.66,.30],[X,.74,.62],[X+s1*.10,.40+Math.abs(i-2.6)*-.02,.71],.15,i%2?c2:c,.42,.3)} for(const s2 of [-1,1])for(let i=0;i<4;i++)sp([s2*.58,.52,.30-i*.22],[s2*.74,.34,.20-i*.22],[s2*.62,.04,-.10-i*.16],.15,pick(),.44); for(const s2 of [-1,1])sp([s2*.60,.40,.52],[s2*.74,.14,.60],[s2*.68,-.20,.52],.075,c,.4); for(let i=0;i<5;i++)sp([-.36+i*.18,.44,-.60],[-.24+i*.12,.40,-.78],[-.06+i*.03,.36,-.74],.17,pick(),.5); break;
    case 'none': break; default: cap(.38,-.45);
  } }
export function hat(B,h){ const o={gloss:.3,mat:{map:tex.fabric(),char:1}}; const c=h.color;
  if(h.t==='cap'){ B.add(shellGeo(1.13,(x,z)=>.30),TR(0,.02,0),c,o); B.add(sph(1,18,10,0,6.29,0,1.571),TR(0,.40,-.0,0,0,0,.745,.44,.70),c,o); B.add(cyl(.78,.78,.07,28),TR(0,.40,.40,.12,0,0,.86,1,.92),h.color2||c,o); B.add(sph(.07,10,8),TR(0,.85,0),h.color2||c,o); if(h.badge){B.add(cyl(.22,.22,.05,20),TR(0,.60,.635,1.32,0,0),'#ffffff',{gloss:.3,mat:{char:1}});B.add(cyl(.13,.13,.06,3),TR(0,.595,.655,1.32,Math.PI,0),h.badge,{gloss:.3,mat:{char:1}})} }
  if(h.t==='top'){ B.add(lathe([[0,1.30],[.66,1.30],[.70,1.26],[.66,.95],[.62,.10],[.63,.02]],32),TR(0,.44,0),c,o); B.add(cyl(.645,.65,.24,32,true),TR(0,.60,0),h.color2||'#e9b53a',o); B.add(lathe([[.60,.06],[.98,.03],[1.02,.07],[.98,.10],[.6,.12]],32),TR(0,.40,0),c,o); }
  if(h.t==='beanie'){ B.add(sph(1,20,12,0,6.29,0,1.65),TR(0,.26,0,0,0,0,.74,.62,.71),c,o); B.add(torus(.67,.12,8,26),TR(0,.30,0,1.571,0,0,1.02,.98,1),h.color2||c,o); B.add(sph(.18,12,10),TR(0,.95,0),h.color2||c,o); }
  if(h.t==='bucket'||h.t==='sun'){ B.add(lathe([[0,.42],[.55,.42],[.68,.0]],28),TR(0,.48,0),c,o); const R=h.t==='sun'?1.25:.95; B.add(lathe([[.66,.05],[R,-.12],[R,-.08],[.66,.1]],28),TR(0,.48,0),c,o); if(h.color2)B.add(cyl(.665,.69,.14,28,true),TR(0,.56,0),h.color2,o); }
}
// ---- cast
const S1='#efbd92',S2='#d99f6e',S3='#b27246',S4='#7a4a2e',S5='#f1c6a0';
export const CAST={
  max:{h:1,head:1.10,skin:S1,hair:{style:'messy',color:'#5a3520',color2:'#74482b'},top:{t:'hoodie',c:'#f2701d',logo:'#ffe08a'},bottom:{t:'jeans',c:'#3d5a8f'},shoes:'#f4f1ea',sole:'#c94a35',brow:'#4a2a17',iris:'#7a4a22',freckles:true,seed:11},
  dot:{h:1,head:1.16,skin:S5,hair:{style:'pigtails',color:'#2f1d18',color2:'#3b2620',tie:'#e8453c'},top:{t:'raincoat',c:'#ffc61a',btn:'#ffffff'},bottom:{t:'skirt',c:'#ffc61a',tights:'#4a6fae'},shoes:'#e23b34',boots:true,sole:'#8f1f1c',brow:'#2f1d18',iris:'#4a3020',lash:true,eyeR:1.08,seed:22},
  mayor:{h:1.28,head:.98,skin:S1,hair:{style:'side',color:'#6d6a6a',color2:'#8a8686'},hat:{t:'top',color:'#4b2170',color2:'#f0b93a'},top:{t:'suit',c:'#6b2fa0',tie:'#d9a227',sash:true},bottom:{t:'trousers',c:'#4b2170'},shoes:'#1d1518',sole:'#120d10',brow:'#5b5656',iris:'#4a5a70',moustache:'#6a6464',seed:33,browT:1.35},
  pizza:{h:1.16,head:1.0,skin:S2,hair:{style:'short',color:'#1f1512'},hat:{t:'cap',color:'#d92b26',color2:'#b01e1b',badge:'#f2a33a'},top:{t:'polo',c:'#dc2f28',badge:'#f2a33a',tag:'PIZZA'},bottom:{t:'jeans',c:'#2b3550',belt:true},shoes:'#f5f5f5',sole:'#333333',brow:'#1f1512',iris:'#3a2415',seed:44},
  dad:{h:1.16,head:1.0,skin:S1,hair:{style:'short',color:'#6b4226',color2:'#5a3520'},top:{t:'plaid',c:'#2f7f8a',c2:'#12383f',c3:'#f0d9a8'},bottom:{t:'jeans',c:'#5a5148',belt:true},shoes:'#5a3a22',sole:'#2c1c10',brow:'#54331d',iris:'#4a6a3a',browT:1.2,seed:55},
  mom:{h:1.16,head:1.0,skin:S5,hair:{style:'bob',color:'#a83a20',color2:'#8e2f1a'},top:{t:'sweater',c:'#3f8f6b',stripes:'#e9e0c8'},bottom:{t:'jeans',c:'#42537a'},shoes:'#e8e0d0',sole:'#9a8f7c',brow:'#7a2c18',iris:'#3a6a50',lash:true,seed:66},
  grandma:{h:1.08,head:1.04,skin:S5,hair:{style:'bun',color:'#cfcac6',color2:'#b9b2ae'},top:{t:'cardigan',c:'#b0588c',shirt:'#fbf3ea'},bottom:{t:'skirt',c:'#6a4a7c',tights:'#d8b9a0'},shoes:'#4a2f3c',sole:'#2a1a20',brow:'#a39c98',iris:'#5a6a80',glasses:'#c89b3c',wrinkles:true,seed:77},
  town1:{h:1.16,skin:S4,hair:{style:'curly',color:'#1d1412',color2:'#2b1d19'},top:{t:'tee',c:'#3aa6a0',logo:'#f6e7c4',star:true},bottom:{t:'jeans',c:'#33486e'},shoes:'#e7e2d8',brow:'#1d1412',iris:'#3a2415',seed:101},
  town2:{h:1.16,skin:S1,hair:{style:'long',color:'#d9a441',color2:'#c08c30'},top:{t:'shirt',c:'#d8687a'},bottom:{t:'skirt',c:'#4a4f78',tights:'#2f3352'},shoes:'#7a3a2c',brow:'#a87a2c',iris:'#3a6a9a',lash:true,seed:102},
  town3:{h:1,head:1.12,skin:S2,hair:{style:'side',color:'#241712'},top:{t:'sweater',c:'#4f7fc4',stripes:'#f1ead8'},bottom:{t:'shorts',c:'#8a6b48'},shoes:'#d94a3a',socksUp:true,brow:'#241712',iris:'#3a2415',glasses:'#2b2b33',seed:103},
  town4:{h:1.16,skin:S2,hair:{style:'balding',color:'#3a2a20'},top:{t:'shirt',c:'#efe7d6'},apron:'#4a7a4c',bottom:{t:'trousers',c:'#4c4038'},shoes:'#2e211a',brow:'#3a2a20',iris:'#3a2415',moustache:'#3a2a20',seed:104},
  town5:{h:1.14,skin:S5,hair:{style:'balding',color:'#dcd8d4'},hat:{t:'bucket',color:'#8a7a5a',color2:'#5a4a34'},top:{t:'cardigan',c:'#7a5a3c',shirt:'#e8e4d8'},bottom:{t:'trousers',c:'#5a5a62'},shoes:'#3a2a20',brow:'#c8c4c0',iris:'#5a7a9a',glasses:'#8a8a90',wrinkles:true,cane:true,seed:105},
  town6:{h:1.16,skin:S3,hair:{style:'bob',color:'#2a1a16',color2:'#38241e'},hat:{t:'sun',color:'#f0ddb0',color2:'#d8553f'},top:{t:'tee',c:'#f0b63a',dots:'#fff6dc'},bottom:{t:'jeans',c:'#567a9e'},shoes:'#d8553f',brow:'#2a1a16',iris:'#3a2415',lash:true,bag:true,seed:106},
  town7:{h:1.16,skin:S1,hair:{style:'messy',color:'#8a8580',color2:'#a09a94'},top:{t:'plaid',c:'#a8322c',c2:'#30100e',c3:'#f0c890'},bottom:{t:'jeans',c:'#3b4f78'},shoes:'#5a3a22',brow:'#6a645e',iris:'#4a5a3a',seed:107},
  town8:{h:1.16,skin:S4,hair:{style:'short',color:'#17100e'},hat:{t:'beanie',color:'#3f6fb0',color2:'#e9e3d2'},top:{t:'hoodie',c:'#59606e'},bottom:{t:'trousers',c:'#2e323c'},shoes:'#e8e8e8',brow:'#17100e',iris:'#2a1a10',seed:108},
};
Object.assign(CAST,{
  etta:{h:.90,head:1.18,skin:'#a4683f',hair:{style:'braid',color:'#1a1113',color2:'#2a1b1d'},top:{t:'sweater',c:'#15616b'},bottom:{t:'trousers',c:'#2a3350'},shoes:'#7a4a2c',boots:true,sole:'#2c1a10',brow:'#1a1113',iris:'#4a2c18',lash:true,eyeR:1.12,seed:201,band:'#e02f27',cape:'#dc2c25',watch:true},
  crumb:{h:.98,head:1.06,skin:'#efc3a2',hair:{style:'bun',color:'#c9c6c6',color2:'#aeabad'},top:{t:'cardigan',c:'#4f6b35',shirt:'#e9dcc0'},bottom:{t:'trousers',c:'#3a3228'},shoes:'#4a3020',boots:true,sole:'#21150d',brow:'#a7a2a0',iris:'#4d6a7c',wrinkles:true,browT:1.2,seed:202,bell:'#587a3a',belt:true},
  man:{h:1.14,head:1.0,skin:'#d99f6e',hair:{style:'balding',color:'#5a3a24'},top:{t:'plaid',c:'#5b7fc0',c2:'#2a3f73',c3:'#e9edf8'},bottom:{t:'trousers',c:'#5b7fc0'},shoes:'#e8b0bb',sole:'#b97a88',brow:'#5a3a24',iris:'#3a5a3a',moustache:'#5a3a24',seed:203},
});
CAST.uncle={...CAST.town7}; CAST.kid1={...CAST.town3}; CAST.kid2={...CAST.town1,h:1,head:1.12,seed:109};
export const castOf=id=>CAST[id]||CAST['town'+(1+hashStr(id)%8)];
export const studsOf=id=>{const c=castOf(id);return 5*c.h};
// ---- limb builder: returns rest arrays that are bent on the CPU each frame
const atlasUV=(ox,oy,w)=>(x,y,z,nx,ny,nz,hw,hd,len,top)=>{ // wrap order front(+z),+x,back,-x
  const ax=Math.abs(nx),az=Math.abs(nz); let u; const W=[hw*2,hd*2,hw*2,hd*2]; let v=clamp((top-y)/len,.004,.996)*2; const e=.004; 
  if(w===6){ if(az>=ax&&Math.abs(ny)<.9||Math.abs(ny)>=.9){u=nz>=0||Math.abs(ny)>=.9?clamp((x+hw)/(2*hw),e,1-e)*2:3+clamp((hw-x)/(2*hw),e,1-e)*2}else u=nx>0?2+clamp((hd-z)/(2*hd),e,1-e):5+clamp((z+hd)/(2*hd),e,1-e)}
  else { if(az>=ax||Math.abs(ny)>=.9){u=nz>=0?clamp((x+hw)/(2*hw),e,1-e):2+clamp((hw-x)/(2*hw),e,1-e)}else u=nx>0?1+clamp((hd-z)/(2*hd),e,1-e):3+clamp((z+hd)/(2*hd),e,1-e)}
  return [(ox+u)/8,1-(oy+v)/4]; };
function addPart(A,g,m,uvf,dims,color=[1,1,1],aux=[.22,0,0,0]){ const _v=new THREE.Vector3(),nm=new THREE.Matrix3().getNormalMatrix(m); const b=A.p.length/3; for(let k=0;k<g.p.length;k+=3){ const nx=g.n[k],ny=g.n[k+1],nz=g.n[k+2]; _v.set(g.p[k],g.p[k+1],g.p[k+2]).applyMatrix4(m); const x=_v.x,y=_v.y,z=_v.z; A.p.push(x,y,z); let uu=uvf?uvf(x-dims.cx,y,z,nx,ny,nz,dims.hw,dims.hd,dims.len,dims.top):[7/8,1-1/4]; A.u.push(...uu); _v.set(nx,ny,nz).applyMatrix3(nm).normalize(); A.n.push(_v.x,_v.y,_v.z); A.c.push(...color); A.a.push(...aux)} for(const i of g.i)A.i.push(i+b); }
const E0=()=>({p:[],n:[],u:[],c:[],a:[],i:[]});
// hinge limb: two straight blocks with a boxy (mitred, slightly cut) corner at the joint. `cl` = squeeze the shoe into the trouser leg (stilts)
const ELB=.045,MIT=1.24;
class Limb{ constructor(A,m,elbow,rad,sign){ this.rest={p:Float32Array.from(A.p),n:Float32Array.from(A.n),u:Float32Array.from(A.u)}; this.g=geomOf(A); this.mesh=new THREE.Mesh(this.g,m); this.mesh.frustumCulled=false; this.e=elbow;this.r=ELB;this.s=sign;this.last=null;this.cl=false;this.st=0; }
  bend(deg,cl=false,st=0){ if(this.last!==null&&Math.abs(deg-this.last)<.05&&cl===this.cl&&Math.abs(st-this.st)<.004)return; this.last=deg; this.cl=cl; this.st=st; const th=deg*D*this.s,at=Math.abs(th),P=this.rest.p,N=this.rest.n,U=this.rest.u,p=this.g.attributes.position.array,n=this.g.attributes.normal.array,u=this.g.attributes.uv.array; const y0=this.e+this.r,L=2*this.r; const R=at>1e-3?L/th:0,sg=Math.sign(th);
    for(let k=0,q2=0;k<P.length;k+=3,q2+=2){ let y=P[k+1],x=P[k],z=P[k+2]; if(cl&&y<-1.35){z=clamp(z,-.44,.44);x=clamp(x,-.44,.44)} const s=y0-y; u[q2+1]=U[q2+1]; if(s<=0||!R){p[k]=x;p[k+1]=y;p[k+2]=z;n[k]=N[k];n[k+1]=N[k+1];n[k+2]=N[k+2];continue}
      const f=Math.min(1,s/L),a=th*f; let na=a; const c=Math.cos(a),q=Math.sin(a); let cy=y0-R*q,cz=R*(1-c); let ex=s-L; if(ex>0){ex+=st*Math.min(1,ex/.45);cy-=ex*c;cz+=ex*q; x*=.988} else if(z*sg<0){ const aa=Math.abs(a),d=Math.min(aa,at-aa); const kk=1/Math.max(.2,Math.cos(d)); const lo=aa<at/2; if(U[q2]<.874||U[q2+1]<.7)u[q2+1]=U[q2+1]+.25*((lo?y0:y0-L)-y+(lo?-1:1)*Math.min(.6,Math.tan(d)*Math.abs(z))); na=kk>MIT?th/2:lo?0:th; z*=Math.min(kk,MIT); }
      p[k]=x; p[k+1]=cy+z*q; p[k+2]=cz+z*c; const ny=N[k+1],nz=N[k+2],nc=Math.cos(na),nq=Math.sin(na); n[k]=N[k]; n[k+1]=ny*nc+nz*nq; n[k+2]=nz*nc-ny*nq; }
    this.g.attributes.position.needsUpdate=true; this.g.attributes.normal.needsUpdate=true; this.g.attributes.uv.needsUpdate=true; }
  tip(deg,y,z,out){ const th=deg*D*this.s,y0=this.e+this.r,L=2*this.r,s=y0-y; if(Math.abs(th)<1e-3)return out.set(0,y,z); const R=L/th,a=th*Math.min(1,s/L),c=Math.cos(a),q=Math.sin(a);let cy=y0-R*q,cz=R*(1-c);let ex=s-L;if(ex>0){ex+=this.st*Math.min(1,ex/.45);cy-=ex*c;cz+=ex*q} return out.set(0,cy+z*q,cz+z*c); } }
// block whose cross-cuts sit close around the joint (12 rows): local y of row j
const jointBox=(w,h,d,b,yj)=>{ const g=chamferBox(w,h,d,b,1,12),H=h/2-b; const ys=[-H,yj-.10]; for(let i=0;i<=8;i++)ys.push(yj-ELB+i*ELB/4); ys.push(yj+.10,H); const p=g.p.slice(); for(let k=1;k<p.length;k+=3){ if(Math.abs(p[k])>H+1e-6)continue; const j=Math.round((p[k]/H+1)*6); p[k]=ys[j]; } return {p,n:g.n,u:g.u,i:g.i}; };
const hex=c=>lin(c);
export class Char{
  constructor(id,o={}){ const d=this.d={...castOf(id)}; this.id=id; this.H=d.h; const px=o.px||256; const atlas=wear(d,px); const M=mat({map:atlas,char:1,unique:true}); this.M=M; const rough=.22;
    this.root=new THREE.Group(); this.root.matrixAutoUpdate=true; const body=this.body=new THREE.Group(); this.root.add(body); const hips=this.hips=new THREE.Group(); body.add(hips); const torso=this.torso=new THREE.Group(); hips.add(torso);
    const gl=d.top&&d.top.t==='raincoat'?.75:.18;
    // torso
    { const A=E0(); addPart(A,chamferBox(2,2,1,.09,1,4),TR(0,1,0),atlasUV(0,0,6),{cx:0,hw:1,hd:.5,len:2,top:2},[1,1,1],[gl,0,0,0]);
      const tc=d.top.c; const T=(g,m,col,g2=gl)=>addPart(A,g,m,null,null,hex(col),[g2,0,0,0]);
      if(d.top.t==='hoodie'){ T(torus(.52,.17,10,24),TR(0,1.98,-.06,1.45,0,0,1.12,.86,1),tc); T(sph(.6,16,10),TR(0,1.72,-.56,0,0,0,1.05,.72,.42),tc); }
      if(d.top.t==='raincoat'){ T(chamferBox(2.16,.62,1.16,.1,1,1),TR(0,.02,0),tc,.75); T(torus(.50,.13,10,22),TR(0,1.99,-.02,1.52,0,0,1.18,.92,1),tc,.75); T(sph(.6,16,10),TR(0,1.66,-.55,0,0,0,1.0,.8,.36),tc,.75); }
      if(['suit','shirt','plaid','polo'].includes(d.top.t)){ const cc=d.top.t==='suit'?'#f6f4ee':tc; for(const s of [-1,1])T(box(.50,.17,.12,.04),TR(s*.27,1.99,.47,-.35,s*.12,-s*.34),cc,.15); T(box(1.0,.17,.12,.04),TR(0,2.0,-.42,.2,0,0),cc,.15); }
      if(d.top.t==='suit'){ T(chamferBox(2.08,.5,1.08,.08,1,1),TR(0,.0,0),tc); for(const s of [-1,1])T(box(.78,.16,1.10,.07),TR(s*.72,1.98,0,0,0,-s*.10),tc); if(d.top.sash){T(cyl(.24,.24,.09,20),TR(.62,.48,.55,1.571,0,0),'#ffd45c',.9);T(cyl(.13,.13,.12,20),TR(.62,.48,.57,1.571,0,0),'#c22f2f',.6)} }
      if(d.bottom.t==='skirt'&&d.top.t!=='raincoat'){ T(chamferBox(2.14,.95,1.18,.12,1,1),TR(0,-.28,0),d.bottom.c); }
      if(d.top.t==='cardigan'||d.top.t==='sweater')T(torus(.46,.10,8,22),TR(0,2.0,0,1.5,0,0,1.12,.9,1),tc);
      if(d.apron)T(box(1.72,.95,.06,.03),TR(0,-.02,.515,-.02,0,0),d.apron);
      const me=new THREE.Mesh(geomOf(A),M); torso.add(me); me.frustumCulled=false; }
    // arms
    this.arm={}; for(const s of [1,-1]){ const A=E0(); const long=(d.top.sleeve??({tee:.80,polo:.80}[d.top.t]??1.62)); addPart(A,jointBox(.92,2,.96,.09,.05),TR(s*.22,-.55,0),atlasUV(0,2,4),{cx:s*.22,hw:.46,hd:.48,len:2,top:.45},[1,1,1],[gl,0,0,0]);
      const cuffY=.45-long+.07; addPart(A,chamferBox(1.03,.15,1.07,.05,1,1),TR(s*.22,cuffY,0),null,null,hex(d.top.t==='suit'?'#f6f4ee':d.top.c).map(v=>v*.82),[gl,0,0,0]); if(d.gloves)addPart(A,chamferBox(.98,.52,1.02,.08,1,1),TR(s*.22,cuffY-.24,0),null,null,hex(d.gloves),[.1,0,0,0]); if(d.top.t==='raincoat'||d.top.t==='suit')addPart(A,chamferBox(1.05,.22,1.08,.06,1,1),TR(s*.22,cuffY+.10,0),null,null,hex(d.top.c),[gl,0,0,0]);
      addPart(A,chamferBox(.95,.47,.99,.11,1,1),TR(s*.22,-1.335,0),null,null,hex(d.skin),[.26,0,0,0]); for(let i=1;i<4;i++)addPart(A,box(.018,.15,1.0,.004),TR(s*.22-.475+i*.2375,-1.38,0),null,null,hex(d.skin).map((v,k)=>v*[.72,.60,.52][k]),[.1,0,0,0]);
      const L=new Limb(A,M,-.50,.30,1); const piv=new THREE.Group(); piv.position.set(s*1.24,1.5,0); piv.add(L.mesh); torso.add(piv); const hand=new THREE.Group(); piv.add(hand); this.arm[s>0?'L':'R']={piv,L,s,hand}; }
    // legs
    this.leg={}; for(const s of [1,-1]){ const A=E0(); addPart(A,jointBox(.96,1.9,.96,.07,-.05),TR(0,-.95,0),atlasUV(4,2,4),{cx:0,hw:.48,hd:.48,len:2,top:0},[1,1,1],[.18,0,0,0]); const sc=hex(d.shoes||'#eeeeee'),so=hex(d.sole||'#dddddd');
      if(d.boots){addPart(A,chamferBox(1.08,.78,1.10,.12,1,2),TR(0,-1.58,.02),null,null,sc,[.9,0,0,0]);addPart(A,chamferBox(1.14,.14,1.16,.05,1,1),TR(0,-1.22,.02),null,null,sc.map(v=>v*.8),[.9,0,0,0])} else {addPart(A,chamferBox(1.03,.36,1.05,.10,1,1),TR(0,-1.74,.02),null,null,sc,[.35,0,0,0]);addPart(A,chamferBox(.72,.05,.3,.02,1,1),TR(0,-1.555,.40,.25,0,0),null,null,[.9,.9,.88],[.2,0,0,0])}
      addPart(A,chamferBox(1.05,.34,.62,.14,1,1),TR(0,-1.80,.44),null,null,sc,[d.boots?.9:.35,0,0,0]); addPart(A,chamferBox(1.08,.13,1.36,.04,1,1),TR(0,-1.935,.13),null,null,so,[.1,0,0,0]);
      if(d.bottom.t==='jeans')addPart(A,chamferBox(1.03,.16,1.03,.05,1,1),TR(0,-1.50,0),null,null,hex(d.bottom.c).map(v=>v*1.25),[.15,0,0,0]);
      const L=new Limb(A,M,-1.0,.30,-1); const piv=new THREE.Group(); piv.position.set(s*.5,0,0); piv.add(L.mesh); hips.add(piv); this.leg[s>0?'l':'r']={piv,L,s}; }
    // head
    this.neck=new THREE.Group(); this.neck.position.set(0,1.98,0); torso.add(this.neck); const hs=this.hs=d.head||1; this.head=new THREE.Group(); this.head.scale.setScalar(hs); this.neck.add(this.head); this.headC=new THREE.Vector3(0,.61,0);
    HG=HG||headGeo(); const c=hex(d.skin),A={p:HG.p.slice(),n:HG.n,u:HG.u,i:HG.i,c:[],a:[]}; for(let k=0;k<HG.w.length;k++){A.c.push(...c);A.a.push(.28,0,0,HG.w[k])} this.face=new Face({skin:d.skin,brow:d.brow,iris:d.iris,lash:d.lash,eyeR:d.eyeR,moustache:d.moustache,freckles:d.freckles,wrinkles:d.wrinkles,glasses:d.glasses,browT:d.browT,size:o.face||768});
    const hm=new THREE.Mesh(geomOf(A),mat({map:this.face.tex,decal:true,char:1,unique:true})); hm.position.copy(this.headC); hm.frustumCulled=false; this.head.add(hm); this.headMesh=hm;
    const EB=new Build(); for(const s of [-1,1])EB.add(sph(1,10,8),TR(s*.64,-.03,-.02,0,0,0,.09,.16,.13),d.skin,{gloss:.28,mat:{char:1}}); const hb=new Build(); hair(hb,d.hair||{},d.seed||1,o.nohat?null:d.hat&&d.hat.t); const hg=hb.mesh(); hg.add(...EB.mesh().children); hg.position.copy(this.headC); this.head.add(hg); this.hairG=hg;
    if(d.hat){const hb2=new Build();hat(hb2,d.hat);this.hatG=hb2.mesh();this.hatG.position.copy(this.headC);this.head.add(this.hatG);if(d.hair.style==='messy'||d.hat.t==='cap'||d.hat.t==='top')this.hatHair=true}
    if(d.hair.style==='pigtails'){ this.tails=[]; for(const s of [1,-1]){const t=new Build(),o2={gloss:.28,mat:{map:hairTex(),char:1}};t.add(torus(.13,.06,8,14),TR(s*.02,0,0,0,1.571,0),d.hair.tie,{gloss:.4,mat:{char:1}});t.add(sph(1,14,12),TR(s*.24,-.26,0,0,0,s*.5,.21,.40,.21),d.hair.color,o2);t.add(sph(1,12,10),TR(s*.38,-.58,0,0,0,s*.35,.13,.24,.13),d.hair.color2,o2);const g=t.mesh();const p=new THREE.Group();p.position.set(s*.60,1.02,-.30);p.add(g);this.head.add(p);this.tails.push(p)} }
    if(d.band){ const A=E0(),bc=hex(d.band),ex=2/3.1,sg=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e); const N=48,pr=[[1.10,.24],[1.155,.265],[1.155,.415],[1.10,.44]]; for(const [k,y] of pr)for(let a=0;a<=N;a++){const th=a/N*6.28319,X=sg(Math.sin(th),ex)*HW/2*k*(Math.cos(th)<0?(1+(d.bandBack||1))/2:1),Z2=sg(Math.cos(th),ex)*HD/2*k*(Math.cos(th)<0?d.bandBack||1:1);const l=Math.hypot(X,Z2);A.p.push(X,y+.03,Z2);A.n.push(X/l,y<.25?-.6:y>.43?.6:0,Z2/l);A.u.push(7/8,.75);A.c.push(...bc);A.a.push(.25,0,0,0)} for(let j=0;j<3;j++)for(let a=0;a<N;a++){const q=j*(N+1)+a;A.i.push(q,q+1,q+N+2,q,q+N+2,q+N+1)} const bm=new THREE.Mesh(geomOf(A),mat({char:1,two:true})); hg.add(bm); }
    if(d.hair.style==='braid'){ this.braid=new Braid(d.hair.color,d.band||'#e02f27',{map:hairTex(),char:1}); this.braid.g.position.copy(this.headC); this.head.add(this.braid.g); }
    if(d.cape){ this.cape=new Cape(d.cape); torso.add(this.cape.mesh); const B=new Build(),o={gloss:.2,bevel:.04,mat:{map:tex.fabric(),char:1}}; B.add(torus(.56,.13,8,26),TR(0,1.96,-.02,1.5,0,0,1.42,.98,1),d.cape,o); for(const s of [-1,1])B.box(s*.80,1.98,-.18,.62,.16,.80,d.cape,{...o,rz:-s*.16}); B.sph(.0,1.84,.60,.12,'#e9c46a',{gloss:1.2,mat:{char:1}}); this.capeTop=new THREE.Group(); this.capeTop.add(B.mesh()); torso.add(this.capeTop); }
    if(d.watch){ this.watch=new THREE.Group(); const B=new Build(); for(const s of [-1,1])B.add(tube([[s*.46,1.92,.42],[s*.30,1.55,.56],[s*.04,1.22,.58]],.025,8,6),TR(),'#f1e3b5',{gloss:.2,mat:{char:1}}); B.at(TR(0,.80,.60,-.04,0,0,.74),b=>watchG(b,1)); this.watch.add(B.mesh()); torso.add(this.watch); }
    if(d.build)d.build(this);
    if(d.bell){ const o={gloss:.12,mat:{map:tex.fabric(),char:1}},B=new Build(); B.add(lathe([[.0,1.52],[.80,1.50],[1.0,1.30],[1.10,.85],[1.20,.2],[1.40,-.55],[1.66,-1.25],[1.76,-1.52],[1.68,-1.60],[1.2,-1.50],[0,-1.4]],36),TR(0,0,0,0,0,0,.98,1,.78),d.bell,o); B.add(torus(1.72,.10,8,40),TR(0,-1.50,0,1.571,0,0,.98,.78,1),lin(d.bell).map(v=>v*.6),o); for(let i=0;i<13;i++){const a=i/13*6.283;B.box(Math.sin(a)*1.66,-1.30+(i%2)*.05,Math.cos(a)*1.30,.40,.30,.26,['#9aa3b4','#7e889c','#b4bac6'][i%3],{gloss:.3,bevel:.08,ry:a,mat:{char:1}});B.box(Math.sin(a)*1.72,-1.30+(i%2)*.05,Math.cos(a)*1.36,.10,.40,.10,'#e9dcc0',{gloss:.1,bevel:.02,ry:a,mat:{char:1}})} for(let i=0;i<4;i++)B.sph(0,1.05-i*.48,.82+i*.065+(i>2?.08:0),.085,'#c9975a',{gloss:.8,mat:{char:1}}); B.add(torus(.55,.20,10,26),TR(0,1.95,-.02,1.5,0,0,1.24,.98,1),'#c9b78e',o); this.bell=B.mesh(); torso.add(this.bell); this.bell.traverse(m=>m.frustumCulled=false); }
    if(d.belt){ const B=new Build(),c='#3b3f4d',m={gloss:.9,bevel:.03,mat:{char:1}}; B.box(0,0,0,.30,.42,.30,'#e8c987',{gloss:.7,bevel:.05,mat:{char:1}});B.box(0,.27,0,.40,.12,.40,c,m);B.box(0,-.27,0,.40,.12,.40,c,m);B.add(torus(.13,.03,6,14),TR(0,.40,0),c,m); this.beltLamp=new THREE.Group(); this.beltLamp.add(B.mesh()); this.beltLamp.position.set(1.06,-.10,.62); torso.add(this.beltLamp); }
    for(const m of hg.children)m.matrixAutoUpdate=true;
    this.holdG={R:new THREE.Group(),L:new THREE.Group()}; this.arm.R.hand.add(this.holdG.R); this.arm.L.hand.add(this.holdG.L); this.holdT={};
    // long trousers + stilts
    this.root.traverse(m=>{m.frustumCulled=false});
  }
  // wooden stilts: long trouser legs hide only the top; pale poles with rope and foot pads stand clear below the hem
  stilts(){ if(this.st)return this.st; const g=new THREE.Group(); this.st=g; this.stP=[]; const w={gloss:.35,mat:{map:tex.wood()}}; for(const s of [1,-1]){ const B=new Build(); B.box(0,-.5,0,.44,1,.44,'#e2b06a',w); const R=new Build(); for(let i=0;i<4;i++)R.box(0,-i*.085,0,.53,.075,.53,i%2?'#efe3c8':'#d9c8a0',{gloss:.05,bevel:.03,mat:{map:tex.fabric()}});
      const A=E0(); addPart(A,chamferBox(1.05,1,1.05,.03,1,1),TR(0,-.5,0),atlasUV(4,2.6,4),{cx:0,hw:.525,hd:.525,len:1.62,top:0},[1,1,1],[.15,0,0,0]); const T=new THREE.Mesh(geomOf(A),this.M); const H=new Build(); H.box(0,.09,0,1.13,.20,1.13,this.d.bottom.c,{gloss:.12,bevel:.05,mat:{map:tex.fabric(),char:1}}); const F=new Build(); F.box(0,.13,.06,.92,.26,1.10,'#b87a40',w); F.box(0,.32,0,.60,.14,.60,'#c8402f',{gloss:.4}); F.box(0,.02,.06,.96,.05,1.14,'#3a2a22',{gloss:.1,bevel:.01});
      const q=new THREE.Group(),a=B.mesh(),c=F.mesh(),r=R.mesh(),h=H.mesh(); for(const m of [a,c,r,h])m.children.forEach(k=>k.frustumCulled=false); T.frustumCulled=false; q.add(a,T,h,c,r); g.add(q); this.stP.push({q,a,b:T,h,c,r,s}); } this.root.add(g); return g; }
  snowy(){ if(this.snG)return this.snG; const r=rng(5),o={gloss:.1,bevel:.09,mat:{char:1}},w='#f3f7ff'; const h=new Build(); h.box(0,1.36,-.05,1.25,.26,1.18,w,o);for(let i=0;i<9;i++){const a=i*.7;h.box(Math.sin(a)*.52,1.30+r()*.18,Math.cos(a)*.5-.05,.34+r()*.2,.26+r()*.14,.34+r()*.2,w,{...o,ry:a})} for(const s of [-1,1]){h.box(s*.30,1.02,.68,.34,.10,.10,w,o);h.box(s*.68,.95,.30,.14,.4,.34,w,o)} const t=new Build(); for(const s of [-1,1]){t.box(s*.98,2.02,0,1.3,.24,1.06,w,o);t.box(s*1.35,1.80,.1,.62,.30,1.05,w,o);for(let i=0;i<3;i++)t.box(s*(.5+.35*i),2.10,(r()-.5)*.6,.4,.24,.4,w,{...o,ry:r()*2})} for(let i=0;i<5;i++)t.box(-.7+i*.36,1.62-r()*.8,.54,.28,.22,.14,w,o); const A=new THREE.Group(),B=new THREE.Group(); A.add(h.mesh());B.add(t.mesh()); this.head.add(A);this.torso.add(B); for(const g of [A,B])g.traverse(m=>m.frustumCulled=false); return this.snG=[A,B]; }
  dispose(){}
}
import {JCAST} from './jars.js';
Object.assign(CAST,JCAST);
import {NOONCAST} from './noon.js';
Object.assign(CAST,NOONCAST);
