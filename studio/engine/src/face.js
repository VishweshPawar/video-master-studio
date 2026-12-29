import {lerp,clamp} from './util.js';
import {canvas,texOf} from './textures.js';
// Parametric drawn face. eo eye open, pu pupil size, bY brow height, bA brow angle (+ = angry), bC arch, bS brow asymmetry, lid = upper lid slant (+ angry, - sad), lo lower-lid push,
// w mouth width, sm smile(+)/frown(-), op base open, rd roundness, te teeth, sk skew, wv wobble, bl blush, tr tears, sw sweat, sh small shake
const F=(o)=>({eo:1,pu:1,ew:1,bY:0,bA:0,bC:.5,bS:0,lid:0,lo:0,w:.30,sm:.25,op:0,rd:0,te:0,sk:0,wv:0,bl:0,tr:0,sw:0,sh:0,cl:0,y:0,wk:0,...o});
export const FACES={
  neutral:F({sm:.12,w:.24}), happy:F({sm:.85,w:.34,bY:.25,bC:.8,lo:.18,bl:.35,op:.10,te:.5}), grin:F({sm:.95,w:.40,op:.34,te:1,bY:.2,lo:.28,bl:.2,bC:.7}),
  smug:F({eo:.62,sm:.55,w:.29,sk:.55,bS:.75,bY:.05,lid:.12,lo:.12,bC:.6}), worried:F({bA:-.75,bY:.25,sm:-.38,w:.23,pu:.88,eo:1.04,lid:-.18,wv:.15}),
  nervous:F({bA:-.55,bY:.3,sm:.1,w:.36,op:.20,te:1,wv:.6,pu:.70,eo:1.08,sw:.9,sh:.3}), scared:F({bA:-.85,bY:.65,sm:-.55,w:.32,op:.42,te:.4,pu:.46,eo:1.24,ew:1.08,wv:.35,sw:.5,sh:.7}),
  shocked:F({bY:1,bC:1,sm:0,w:.17,op:.85,rd:1,pu:.44,eo:1.30,ew:1.1}), angry:F({bA:1,bY:-.32,sm:-.6,w:.30,op:.20,te:1,eo:.78,lid:.55,pu:.82,bC:.05}),
  yell:F({bA:.8,bY:-.05,sm:-.12,w:.34,op:1.0,te:.7,eo:.86,lid:.35,pu:.72,bC:.1,sh:.25}), sad:F({bA:-.9,bY:.12,sm:-.7,w:.25,eo:.82,lid:-.45,pu:1.12,tr:.25,bC:.3}),
  crying:F({bA:-1,bY:.2,sm:-.75,w:.35,op:.46,te:.35,eo:.42,lid:-.5,lo:.45,tr:1,wv:.4,sh:.4,bl:.5}), suspicious:F({eo:.48,lid:.25,lo:.32,bA:.45,bY:-.2,bS:.55,sm:-.15,w:.21,sk:-.3,pu:.9}),
  deadpan:F({eo:.56,sm:0,w:.22,bY:-.12,bC:0,lid:0,pu:1}), sleepy:F({eo:.28,sm:-.05,w:.18,op:.12,rd:.7,bY:.25,bC:.4,lid:-.12}),
  laugh:F({cl:1,sm:1,w:.40,op:.86,te:.8,bY:.5,bC:.9,bl:.5,sh:.35}), relieved:F({cl:.0,eo:.70,sm:.6,w:.30,bA:-.45,bY:.35,op:.12,te:.4,bl:.35,lid:-.2,lo:.15}), whisper:F({eo:.86,sm:.05,w:.15,op:.16,rd:.8,bY:.35,bA:-.2,sk:.2}),
  asleep:F({eo:0,sm:.12,w:.18,bY:.10,bA:-.1,bC:.4}), soft:F({eo:1.05,sm:.35,w:.22,bA:-.35,bY:.2,pu:1.12}), calm:F({eo:.74,sm:.30,w:.26,bY:.08,lid:-.05}), hum:F({eo:.92,sm:.05,w:.12,op:.10,rd:.9,bY:.3,bA:-.25}),
  oneeye:F({wk:1,eo:1.0,pu:.7,bA:-.6,bY:.4,bS:-.5,sm:-.4,w:.28,wv:.35,sw:.4}),
  chew:F({eo:1.05,bA:-.6,bY:.4,sm:.45,w:.30,wv:.35,pu:.7,te:0,op:0,bl:.2,sw:.35}), blank:F({eo:1.1,pu:.6,sm:0,w:.14})
};
export function mixFace(a,b,k){const o={};for(const q in b)o[q]=lerp(a[q],b[q],k);return o}
const INK='#23181a';
export class Face{
  constructor(o){ this.o={skin:'#f0c39a',brow:'#4a2c18',iris:'#5b3a20',size:768,lash:false,eyeR:1};for(const k in o)if(o[k]!==undefined)this.o[k]=o[k]; const [c,x]=canvas(this.o.size); this.c=c;this.x=x; this.tex=texOf(c,{clamp:true,premul:true,aniso:4}); this.key=''; }
  // f face params, look [-1..1,-1..1], blink 0..1 closed, talk openness 0..1, t time
  draw(f,look,blink,talk,t,mess){
    const q=v=>Math.round(v*60)/60; const wob=f.sh||f.wv||f.tr?Math.floor(t*12):0; const key=[...Object.values(f).map(q),q(look[0]),q(look[1]),q(blink),q(talk),wob,f.tr||f.sw?q(t):0,mess?1:0].join(); if(key===this.key)return; this.key=key;
    const x=this.x,S=this.o.size,o=this.o; x.setTransform(1,0,0,1,0,0); x.clearRect(0,0,S,S); x.setTransform(S,0,0,S,0,0); x.lineCap='round';x.lineJoin='round';
    const jx=f.sh*.004*Math.sin(wob*2.4),jy=f.sh*.004*Math.cos(wob*3.7); x.translate(jx,jy);
    const eyY=.497-f.y, ex=.205, ew=.098*f.ew*o.eyeR, eh0=.124*o.eyeR; const mY=.765;
    if(f.bl>.02)for(const s of [-1,1]){const g=x.createRadialGradient(.5+s*.30,.63,0,.5+s*.30,.63,.09);g.addColorStop(0,`rgba(240,96,80,${.42*f.bl})`);g.addColorStop(1,'rgba(240,96,80,0)');x.fillStyle=g;x.fillRect(.5+s*.30-.1,.52,.2,.22)}
    for(const s of [-1,1]){ const cx=.5+s*ex; let open=clamp(f.eo*(1-blink)*(s<0?1-f.wk:1),0,1.4); const closed=f.cl>.5||open<.12;
      if(closed){ x.strokeStyle=INK;x.lineWidth=.026;x.beginPath(); const up=f.cl>.5?1:-.45; x.moveTo(cx-ew*1.02,eyY+.02*up);x.quadraticCurveTo(cx,eyY-.085*up,cx+ew*1.02,eyY+.02*up);x.stroke(); }
      else{ const eh=eh0*Math.max(1,open); x.save(); x.beginPath();x.ellipse(cx,eyY,ew,eh,0,0,7);x.fillStyle='#fdfdfb';x.fill();x.clip();
        const g=x.createLinearGradient(0,eyY-eh,0,eyY+eh);g.addColorStop(0,'rgba(70,60,90,.42)');g.addColorStop(.4,'rgba(70,60,90,0)');x.fillStyle=g;x.fillRect(cx-ew,eyY-eh,ew*2,eh*2);
        const pr=.066*f.pu*o.eyeR, px=cx+look[0]*(ew-pr*.55)*.95-s*.008, py=eyY+look[1]*(eh-pr*.8)*.8; x.fillStyle=INK;x.beginPath();x.ellipse(px,py,pr,pr*1.18,0,0,7);x.fill();
        const ig=x.createRadialGradient(px,py+pr*.45,0,px,py+pr*.3,pr*.95);ig.addColorStop(0,o.iris);ig.addColorStop(1,'rgba(35,24,26,0)');x.fillStyle=ig;x.beginPath();x.ellipse(px,py,pr*.86,pr*1.02,0,0,7);x.fill();
        x.fillStyle=INK;x.beginPath();x.ellipse(px,py,pr*.46,pr*.55,0,0,7);x.fill();
        x.fillStyle='#fff';x.beginPath();x.ellipse(px-pr*.34,py-pr*.44,pr*.32,pr*.36,0,0,7);x.fill();x.globalAlpha=.8;x.beginPath();x.ellipse(px+pr*.38,py+pr*.5,pr*.15,pr*.17,0,0,7);x.fill();x.globalAlpha=1;
        const top=eyY-eh+2*eh*clamp(1-open,0,1)*.92; const sl=f.lid*.07; x.fillStyle=o.skin; if(open<.99||Math.abs(f.lid)>.02){x.beginPath();x.moveTo(cx-ew*1.3,eyY-eh*1.4);x.lineTo(cx+ew*1.3,eyY-eh*1.4);x.lineTo(cx+ew*1.3,top-s*sl);x.lineTo(cx-ew*1.3,top+s*sl);x.closePath();x.fill();}
        if(f.lo>.02){const b=eyY+eh-eh*1.1*f.lo;x.beginPath();x.moveTo(cx-ew*1.3,eyY+eh*1.3);x.lineTo(cx-ew*1.3,b+.02);x.quadraticCurveTo(cx,b-.035,cx+ew*1.3,b+.02);x.lineTo(cx+ew*1.3,eyY+eh*1.3);x.fill();x.strokeStyle='rgba(60,25,20,.5)';x.lineWidth=.01;x.beginPath();x.moveTo(cx-ew*1.3,b+.02);x.quadraticCurveTo(cx,b-.035,cx+ew*1.3,b+.02);x.stroke();}
        x.restore();
        x.strokeStyle='rgba(35,24,26,.85)';x.lineWidth=.010;x.save();x.beginPath();x.rect(cx-ew*2,top-Math.abs(sl)*.4,ew*4,1);x.clip();x.beginPath();x.ellipse(cx,eyY,ew,eh,0,0,7);x.stroke();x.restore();
        x.save();x.beginPath();x.ellipse(cx,eyY,ew*1.07,eh*1.06,0,0,7);x.clip();x.strokeStyle=INK;x.lineWidth=.026;x.beginPath(); if(open<.97||Math.abs(f.lid)>.05){x.moveTo(cx-ew*1.2,top+s*sl);x.lineTo(cx+ew*1.2,top-s*sl);}else{x.ellipse(cx,eyY,ew,eh,0,Math.PI*1.08,Math.PI*1.92)} x.stroke();x.restore();
        if(o.lash){x.strokeStyle=INK;x.lineWidth=.014;for(let k=0;k<2;k++){x.beginPath();const a=-.35-k*.42;const ax=cx+s*ew*Math.cos(a),ay=Math.max(eyY+eh*Math.sin(a),top-.01);x.moveTo(ax,ay);x.lineTo(ax+s*.038,ay-.022-k*.012);x.stroke()}}
      }
      const by=eyY-eh0-.056-f.bY*.050-(s===-1?1:-0.25)*f.bS*.055, a=f.bA*.085, L=.108; const x0=cx-s*L*.92,x1=cx+s*L*1.02,y0=by+a,y1=by-a*.75,cyv=by-.052*f.bC; x.fillStyle=o.brow; const th=.021*(o.browT||1);
      x.beginPath();x.moveTo(x0,y0-th);x.quadraticCurveTo(cx,cyv-th*1.2,x1,y1-th*.35);x.quadraticCurveTo(x1+s*.008,y1+.002,x1,y1+th*.35);x.quadraticCurveTo(cx,cyv+th*1.1,x0,y0+th);x.quadraticCurveTo(x0-s*.012,y0,x0,y0-th);x.fill();
    }
    const tk=clamp(talk); const opn=clamp(Math.max(f.op*(tk>.02?.55:1),0)+tk*.72,0,1.12), rd=clamp(f.rd+(tk>0?.25*Math.sin(t*9.1)*tk:0),0,1); const w=f.w*(1-rd*.22)*(1+tk*.10)*.92; const cx=.5+f.sk*.035; const lift=f.sm*.062; const yL=mY-lift*(1-f.sk*.7), yR=mY-lift*(1+f.sk*.7);
    const xL=cx-w/2,xR=cx+w/2; const mid=mY+f.sm*.034; const wv=(k)=>f.wv*.014*Math.sin(k*9+wob*1.7);
    if(opn<.055){ x.strokeStyle=INK;x.lineWidth=.024;x.beginPath();x.moveTo(xL,yL); if(f.wv>.2){for(let i=1;i<=12;i++){const k=i/12;const bx=lerp(xL,xR,k),b=(1-k)*(1-k)*yL+2*k*(1-k)*(mid+f.sm*.03)+k*k*yR;x.lineTo(bx,b+wv(k*1.6)*(i<12?1:0))}} else x.bezierCurveTo(cx-w*.22,mid+f.sm*.03,cx+w*.22,mid+f.sm*.03,xR,yR); x.stroke();
      if(f.sm>.4||f.sk){x.save();x.globalAlpha=.55;x.lineWidth=.008;x.beginPath();x.moveTo(xR+.034,yR-.020);x.quadraticCurveTo(xR+.044,yR+.000,xR+.034,yR+.020);x.stroke();x.restore()} }
    else{ const H=opn*.205; const upY=lerp(mid-.02-f.sm*.012,mid-H*.42,rd), dnY=mid+H*(rd>.5?.85:1.15); const cw=lerp(.30,.52,rd);
      x.beginPath();x.moveTo(xL,yL);x.bezierCurveTo(xL+w*(.5-cw),lerp(upY,upY-.02,rd),xR-w*(.5-cw),lerp(upY,upY-.02,rd),xR,yR);x.bezierCurveTo(xR+(rd-.35)*.03,dnY+.012,cx+w*.28,dnY+.03,cx,dnY+.03);x.bezierCurveTo(cx-w*.28,dnY+.03,xL-(rd-.35)*.03,dnY+.012,xL,yL);x.closePath(); const P=new Path2D();
      P.moveTo(xL,yL);P.bezierCurveTo(xL+w*(.5-cw),lerp(upY,upY-.02,rd),xR-w*(.5-cw),lerp(upY,upY-.02,rd),xR,yR);P.bezierCurveTo(xR+(rd-.35)*.03,dnY+.012,cx+w*.28,dnY+.03,cx,dnY+.03);P.bezierCurveTo(cx-w*.28,dnY+.03,xL-(rd-.35)*.03,dnY+.012,xL,yL);P.closePath();
      x.fillStyle='#4a1218';x.fill(P);x.save();x.clip(P); const te=Math.max(f.te,tk>.05?.55:0); if(te>.05){x.fillStyle='#fffdf6';const th=Math.min(H*.5,.055)*te; if(f.te>.9&&opn<.42){x.fillRect(0,0,1,1);x.strokeStyle='rgba(80,60,60,.55)';x.lineWidth=.007;const my=(Math.min(yL,yR,upY)+dnY)/2+.01;x.beginPath();x.moveTo(xL,my);x.lineTo(xR,my);x.stroke();for(let i=1;i<6;i++){x.beginPath();x.moveTo(lerp(xL,xR,i/6),mY-.12);x.lineTo(lerp(xL,xR,i/6),mY+.16);x.stroke()}} else{x.beginPath();x.moveTo(xL-.02,Math.min(yL,yR)-.08);x.lineTo(xR+.02,Math.min(yL,yR)-.08);x.lineTo(xR,upY+th+.012);x.quadraticCurveTo(cx,upY+th+.026,xL,upY+th+.012);x.fill()}}
      if(opn>.3){x.fillStyle='#d9535c';x.beginPath();x.ellipse(cx,dnY+.035,w*.30,H*.42,0,0,7);x.fill()} x.restore();
      x.strokeStyle=INK;x.lineWidth=.018;x.stroke(P); }
    if(o.moustache){x.fillStyle=o.moustache;const my=mY-.075;x.beginPath();x.moveTo(.5,my-.03);x.bezierCurveTo(.60,my-.075,.72,my-.02,.79,my-.075);x.bezierCurveTo(.79,my+.03,.64,my+.055,.5,my+.012);x.bezierCurveTo(.36,my+.055,.21,my+.03,.21,my-.075);x.bezierCurveTo(.28,my-.02,.40,my-.075,.5,my-.03);x.fill();x.strokeStyle='rgba(0,0,0,.25)';x.lineWidth=.006;x.stroke()}
    if(o.freckles){x.fillStyle='rgba(165,90,50,.5)';for(const [a,b] of [[.26,.665],[.30,.69],[.335,.66],[.74,.665],[.70,.69],[.665,.66]]){x.beginPath();x.arc(a,b,.009,0,7);x.fill()}}
    if(o.wrinkles){x.strokeStyle='rgba(120,70,50,.45)';x.lineWidth=.008;for(const s of [-1,1]){x.beginPath();x.moveTo(.5+s*.13,.60);x.quadraticCurveTo(.5+s*.2,.655,.5+s*.215,.72);x.stroke();x.beginPath();x.moveTo(.5+s*.32,.43);x.lineTo(.5+s*.37,.41);x.moveTo(.5+s*.32,.46);x.lineTo(.5+s*.37,.47);x.stroke()} x.beginPath();x.moveTo(.36,.17);x.quadraticCurveTo(.5,.155,.64,.17);x.stroke()}
    if(o.glasses){x.strokeStyle=o.glasses;x.lineWidth=.017;for(const s of [-1,1]){x.beginPath();x.ellipse(.5+s*ex,eyY+.01,.132,.150,0,0,7);x.stroke()}x.beginPath();x.moveTo(.5-ex+.132,eyY);x.quadraticCurveTo(.5,eyY-.03,.5+ex-.132,eyY);x.stroke()}
    if(f.tr>.05)for(const s of [-1,1]){const tx=.5+s*(ex+.03);if(f.tr>.6){const g=x.createLinearGradient(0,eyY,0,1);g.addColorStop(0,'rgba(120,200,255,.85)');g.addColorStop(1,'rgba(170,225,255,.65)');x.fillStyle=g;x.beginPath();x.moveTo(tx-.03,eyY+.06);x.quadraticCurveTo(tx-.045+.006*Math.sin(wob),.75,tx-.036,1);x.lineTo(tx+.036,1);x.quadraticCurveTo(tx+.045,.75,tx+.03,eyY+.06);x.fill();x.fillStyle='rgba(255,255,255,.7)';x.fillRect(tx-.012,eyY+.09+((t*.9)%1)*.3,.009,.09)}else{const k=(t*.6+(s>0?.4:0))%1;const dy=eyY+.11+k*.28;x.fillStyle='rgba(140,212,255,.92)';x.beginPath();x.moveTo(tx,dy-.045);x.quadraticCurveTo(tx+.034,dy+.004,tx,dy+.026);x.quadraticCurveTo(tx-.034,dy+.004,tx,dy-.045);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(tx-.008,dy+.002,.006,0,7);x.fill()}}
    if(f.sw>.1){for(const [sx,sy,ph] of [[.90,.20,0],[.10,.28,.5]]){const k=(t*.55+ph)%1;const a=Math.sin(Math.PI*k)*f.sw;const dy=sy+k*.2;x.globalAlpha=clamp(a*1.5);x.fillStyle='#bfe9ff';x.strokeStyle='rgba(60,120,170,.8)';x.lineWidth=.008;x.beginPath();x.moveTo(sx,dy-.06);x.bezierCurveTo(sx+.05,dy+.01,sx+.03,dy+.045,sx,dy+.045);x.bezierCurveTo(sx-.03,dy+.045,sx-.05,dy+.01,sx,dy-.06);x.fill();x.stroke();x.globalAlpha=1}}
    if(mess){ const bl=[[.5,.86,.13],[.36,.80,.085],[.64,.81,.09],[.27,.70,.06],[.74,.69,.065],[.43,.62,.035],[.60,.93,.09],[.20,.60,.035],[.82,.80,.04],[.40,.93,.08],[.70,.58,.026]]; x.save();x.beginPath();x.rect(0,0,1,1);const mw=f.w*.62;x.moveTo(cx+mw,mY+.02);x.ellipse(cx,mY+.02,mw,.045+opn*.12,0,0,7,true);x.clip('evenodd');
      x.fillStyle='#4a2614';for(const [a,b,r] of bl){x.beginPath();for(let i=0;i<=14;i++){const an=i/14*6.283;const rr=r*(1+.18*Math.sin(an*3+a*20)+.1*Math.sin(an*5+b*30));x.lineTo(a+Math.cos(an)*rr,b+Math.sin(an)*rr*.85)}x.fill()} x.fillStyle='rgba(150,92,56,.8)';for(const [a,b,r] of bl){x.beginPath();x.ellipse(a-r*.3,b-r*.35,r*.36,r*.18,-.4,0,7);x.fill()} x.fillStyle='#fff4e6';for(const [a,b,r] of [[.31,.73,.028],[.70,.88,.035],[.55,.90,.02]]){x.beginPath();x.arc(a,b,r,0,7);x.fill()} x.restore(); }
    this.tex.needsUpdate=true;
  }
}
