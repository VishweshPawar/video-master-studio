import {lerp,clamp,smooth,noise1} from './util.js';
// Pose = plain numbers in degrees/studs. Arms: f forward raise, o outward raise, c across (inward when raised), t twist inward (turns the elbow bend inwards), b elbow bend.
// Legs: f forward, o outward, b knee bend. tp torso pitch(+forward) ty yaw tr roll; hp head pitch(+down) hy yaw hr roll; y extra height, z shift, rp/rr whole-body pitch/roll, sq squash
const Z=()=>({tp:0,ty:0,tr:0,hp:0,hy:0,hr:0,y:0,x:0,z:0,rp:0,rr:0,sq:0,Li:0,Ri:0,Ls:0,Rs:0,Lf:0,Lo:5,Lc:0,Lt:8,Lb:9,Rf:0,Ro:5,Rc:0,Rt:8,Rb:9,lf:0,lo:2,lb:2,rf:0,ro:2,rb:2});
// arm by direction: u = upper arm, h = forearm, as [outward, up, forward]; i = shoulder pushed forward/in (0..1)
const aim=(k,u,h,i=0)=>{ const n=v=>{const l=Math.hypot(...v);return v.map(q=>q/l)}; u=n(u);h=n(h); const f=Math.asin(clamp(u[2],-1,1)),o=Math.atan2(u[0],-u[1]); const co=Math.cos(o),so=Math.sin(o),x=h[0]*co+h[1]*so,y=-h[0]*so+h[1]*co; const cf=Math.cos(f),sf=Math.sin(f),y2=y*cf-h[2]*sf,z2=y*sf+h[2]*cf; const r={}; r[k+'f']=f*57.2958;r[k+'o']=o*57.2958;r[k+'c']=0;r[k+'t']=Math.atan2(-x,z2)*57.2958;r[k+'b']=Math.acos(clamp(-y2,-1,1))*57.2958;r[k+'i']=i;return r; };
const aim2=(u,h,i)=>({...aim('L',u,h,i),...aim('R',u,h,i)});
const both=(o)=>{const r={};for(const k in o){r['L'+k]=o[k];r['R'+k]=o[k]}return r};
const P=(o)=>Object.assign(Z(),o);
export function idle(p,t,s,a=1){ const br=Math.sin(t*2.1+s*7),sw=noise1(t*.55+s*13,3),s2=noise1(t*.7+s*5,9); p.tp+=br*.9*a; p.y+=br*.012*a; p.Lo+=br*1.1*a;p.Ro+=br*1.1*a; p.tr+=sw*1.2*a; p.hr+=s2*2.0*a; p.hy+=noise1(t*.4+s*3,4)*3*a; p.hp+=noise1(t*.6+s*9,6)*1.8*a; p.Lf+=sw*2.4*a; p.Rf-=s2*2.4*a; return p; }
export const POSES={
  stand:(t,s)=>idle(P({Lf:3,Rf:-3,Lo:6,Ro:7,lf:2,rf:-2,hr:1}),t,s),
  idle_talk:(t,s)=>{const g=.5+.5*noise1(t*2.3+s*4,2),h=.5+.5*noise1(t*1.9+s*8,5);return idle(P({Rf:18+34*g,Ro:14+8*h,Rb:48+30*g,Rt:18,Lf:8+20*h,Lo:12,Lb:30+26*h,Lt:16,tp:2,tr:2*Math.sin(t*2.7),hp:3*Math.sin(t*4.4+s),hr:3*Math.sin(t*2.2+s)}),t,s)},
  point:(t,s)=>idle(P({Rf:88,Ro:4,Rc:-6,Rb:2,Rt:0,...aim('L',[.80,-.60,-.12],[-.72,-.62,.22]),ty:14,tp:5,lf:8,rf:-9,hy:-8}),t,s,.7),
  shrug:(t,s)=>idle(P({...aim2([.42,-.88,.18],[.72,.42,.55]),tp:-3,hr:9,hp:2,y:0,tr:2}),t,s),
  hips:(t,s)=>idle(P({...aim2([.80,-.60,-.12],[-.72,-.62,.22]),tp:-5,tr:2,lf:4,rf:-4,lo:7,ro:7,hr:-3}),t,s,.8),
  arms_crossed:(t,s)=>idle(P({...aim('L',[.04,-.86,.44],[-.99,.02,.06],.95),...aim('R',[.04,-.96,.10],[-.95,.30,.02],.75),Ls:.62,Rs:.50,tp:-5,tr:-1.5,lf:5,rf:-4,lo:5,ro:6,hp:-3}),t,s,.7),
  both_up:(t,s)=>idle(P({...both({f:20,o:148,b:16,t:0}),Lo:152,Ro:145,tp:-6,hp:-8,y:0,tr:2*Math.sin(t*9+s),lo:6,ro:6}),t,s,.8),
  hands_on_head:(t,s)=>idle(P({...aim2([.66,.72,.18],[-.74,.66,.02],0),tp:5+1.5*Math.sin(t*8),hp:9,ty:3*Math.sin(t*3.2+s),lo:5,ro:5}),t,s),
  hands_on_face:(t,s)=>idle(P({...aim2([.02,-.42,.90],[-.50,.84,.06],.45),tp:4,hp:3,hr:3,lo:0,ro:0}),t,s),
  cower:(t,s)=>idle(P({...aim2([.05,.02,1],[-.55,.80,-.06],.35),tp:26,hp:16,lf:38,lb:74,rf:30,rb:70,tr:4+1.2*Math.sin(t*26),ty:12}),t,s,.6),
  reach_down:(t,s)=>idle(P({Rf:98,Ro:4,Rb:8,Rt:0,Lf:30,Lo:22,Lb:40,Lt:20,tp:42,hp:-6,lf:46,lb:78,rf:-6,rb:52,z:.1}),t,s,.7),
  look_up:(t,s)=>idle(P({tp:-7,hp:-20,Lf:-6,Rf:-8,Lo:10,Ro:10}),t,s), look_down:(t,s)=>idle(P({tp:8,hp:24,Lf:8,Rf:8,Lo:6,Ro:6}),t,s),
  wave:(t,s)=>idle(P({Ro:150+16*Math.sin(t*13),Rf:8,Rb:24+12*Math.sin(t*13+1),Rt:-60,Lo:8,tr:-4,hr:5}),t,s),
  hold_forward:(t,s)=>idle(P({...aim2([.02,-.86,.50],[-.10,.10,1],.1),tp:-2}),t,s,.7),
  jump:(t,s,p)=>{const u=clamp(p.lt/(p.dur||.5));const h=4*u*(1-u);return P({...both({f:20,o:60+90*h,b:20,t:0}),y:h*(p.dur||.5)*3.4,lf:30*h,lb:62*h,rf:8*h,rb:46*h,tp:-5,hp:-6,sq:u<=0||u>=1?0:.06*(1-h)})},
  fall:(t,s,p)=>{const u=clamp((p.lt||0)/.42);const k=u*u*(3-2*u);const b=u>=1?Math.exp(-(p.lt-.42)*7)*Math.sin((p.lt-.42)*22)*5:0;return P({rp:-86*k+b,Lo:20+80*k,Ro:20+70*k,Lf:60*k,Rf:52*k,lf:40*k-18*smooth((p.lt-.5)*4),rf:24*k-10*smooth((p.lt-.5)*4),lb:24*k,rb:14*k,hp:10,y:.1*k})},
  sit:(t,s)=>idle(P({lf:88,lb:84,rf:86,rb:84,lo:6,ro:6,Lf:34,Rf:36,Lb:34,Rb:32,Lo:8,Ro:8,tp:2}),t,s,.7),
  kneel:(t,s)=>idle(P({lf:84,lb:92,rf:-8,rb:86,lo:6,ro:4,Lf:38,Lb:30,Rf:22,Rb:20,Lo:9,Ro:9,tp:12,hp:4}),t,s,.7),
  pull_down:(t,s)=>idle(P({...aim2([.06,.02,1],[-.05,-.08,1],.25),tp:58,hp:-44,lf:84,lb:92,rf:-8,rb:86,lo:9,ro:7}),t,s,.5),
  hug:(t,s)=>idle(P({...aim2([.10,-.30,.95],[-.88,-.02,.34],.45),Ls:.35,Rs:.35,tp:11,hp:7,hr:13,ty:5+2*Math.sin(t*2.2),lf:3,rf:-4}),t,s,.8),
  lean_in:(t,s)=>idle(P({tp:27,hp:-14,Lf:20,Rf:14,Lb:26,Rb:20,Lo:14,Ro:10,lf:12,rf:-10,lb:12,rb:4,z:.1}),t,s,.7),
  // --- Forty Jars. lie: on the back, head to local -z, legs a little apart. sitbed: legs straight out on a mattress
  lie:(t,s)=>idle(P({rp:-88,Lf:-4,Rf:-4,Lo:3,Ro:3,Lb:4,Rb:4,lo:2,ro:2,hp:16}),t,s,.2), liehum:(t,s)=>idle(P({rp:-88,Lf:8,Lo:14,Lb:14,...aim('R',[.40,-.30,.85],[.20,.25,.95],.2),lo:3,ro:3,hp:16}),t,s,.2),
  lieopen:(t,s)=>idle(P({rp:-88,Lf:8,Lo:14,Lb:14,...aim('R',[.52,-.62,.58],[.30,-.86,.42],0),lo:3,ro:3,hp:16}),t,s,.2),
  kneelhand:(t,s)=>idle(P({lf:84,lb:92,rf:-8,rb:86,lo:6,ro:4,...aim('L',[.10,.30,1],[.10,1,.25],0),Rf:18,Ro:8,Rb:30,tp:10,hp:10}),t,s,.4),
  sitbed:(t,s)=>idle(P({lf:88,lb:4,rf:86,rb:6,lo:7,ro:7,Lf:18,Rf:20,Lo:16,Ro:16,Lb:26,Rb:24,tp:4,hp:-2}),t,s,.7), sitbedlook:(t,s)=>idle(P({lf:88,lb:4,rf:86,rb:6,lo:7,ro:7,...aim('R',[.10,.02,1],[-.05,.20,1],.2),Lf:18,Lo:16,Lb:26,tp:6,hp:-4}),t,s,.7),
  lift:(t,s)=>{const k=Math.sin(t*19);return idle(P({...both({f:6,o:172,b:4,t:0}),tp:-3+k*.4,hp:-6,lf:8,rf:-6,lo:10,ro:10,tr:k*.5}),t,s,.4)},
  pinch:(t,s)=>idle(P({...aim('R',[.02,-.30,.92],[-.62,.78,.10],.5),...aim('L',[.85,-.30,.30],[.70,.10,.70]),tp:-10,hp:-4,hr:-5,lf:6,rf:-8}),t,s,.7),
  showR:(t,s)=>idle(P({...aim('R',[.20,-.60,.70],[-.28,.52,.82],.2),Lf:4,Lo:8,Lb:18,tp:3,hp:-1,lf:3,rf:-3}),t,s,.6), earR:(t,s)=>idle(P({...aim('R',[.42,-.20,.80],[-.05,.96,.10],.2),...aim('L',[.10,-.55,.75],[-.55,.50,.66],.4),tp:4,hr:-13,hp:4,lf:3,rf:-3}),t,s,.6),
  // cup: both hands together low in front of the chest, something small on them. upR: right hand up next to the cheek
  cup:(t,s)=>idle(P({...aim2([.06,-.90,.44],[-.70,.02,.72],.2),tp:3,hp:5,lf:3,rf:-3}),t,s,.5), upR:(t,s)=>idle(P({...aim('R',[.06,-.42,.90],[-.52,.70,.48],.2),Lf:5,Lo:7,Lb:16,tp:2,hp:0,lf:3,rf:-3}),t,s,.6),
  palmout:(t,s)=>idle(P({...aim('R',[.10,-.22,.96],[.0,.10,1],.15),Lf:3,Lo:6,Lb:10,tp:7,hp:3,lf:4,rf:-4}),t,s,.5), shield:(t,s)=>idle(P({...aim2([.92,.02,-.10],[.96,.05,.10]),tp:-3,hp:-6,lf:4,rf:-6,lo:9,ro:9}),t,s,.5),
  fly:(t,s)=>{const w=Math.sin(t*3+s*5);return P({rp:72+4*w,...both({f:176,o:14,b:4,t:0}),lf:-6+8*w,rf:-6-8*w,lb:10,rb:14,hp:-46,tr:5*w})}, soar:(t,s)=>{const w=Math.sin(t*4+s);return P({rp:34,...both({f:20,o:118,b:10,t:0}),Lo:122+7*w,Ro:114-7*w,lf:-14,rf:22,lb:44,rb:70,hp:-24})},
  drag:(t,s,p)=>{const q=loco(t,s,p,true);Object.assign(q,aim('R',[.05,-.02,1],[.0,.06,1],.35),aim('L',[.80,-.25,-.45],[.7,.2,-.5]));q.tp=-15;q.hp=4;return q}, dragstand:(t,s)=>idle(P({...aim('R',[.05,.0,1],[.0,.06,1],.35),...aim('L',[.80,-.25,-.45],[.7,.2,-.5]),tp:-14,hp:4,lf:34,lb:8,rf:6,rb:14}),t,s,.6),
  tiptoe:(t,s,p)=>{const q=loco(t,s,p,false);Object.assign(q,aim2([.45,-.55,.50],[.10,.55,.80],.1));q.tp=12;q.lb+=22;q.rb+=22;return q}, brushup:(t,s)=>idle(P({...aim('R',[.30,-.30,.80],[-.55,.70,.35],.4),Lf:6,Lo:8,Lb:20,tp:2,hp:-6}),t,s,.6),
  kneelgive:(t,s)=>idle(P({lf:84,lb:92,rf:-8,rb:86,lo:6,ro:4,...aim2([.02,-.10,1],[-.12,-.10,1],.35),tp:16,hp:6}),t,s,.5), nap:(t,s)=>{const w=Math.sin(t*1.5);return P({hp:26+7*w,tp:5+1.5*w,hr:7,Lf:3,Rf:3,Lo:4,Ro:4,lf:1,rf:-1})},
  // --- Nine Mountains
  crookstand:(t,s)=>idle(P({...aim('R',[.30,-.62,.72],[-.10,.55,.80],.1),Lf:6,Lo:9,Lb:16,tp:4,hp:-2,lf:3,rf:-3}),t,s,.7),
  crookwalk:(t,s,p)=>{const q=loco(t,s,p,false);Object.assign(q,aim('R',[.30,-.62,.72],[-.10,.40,.90],.1));q.tp=7;q.Lf*=.6;return q},
  chalk:(t,s)=>idle(P({...aim('R',[.10,.10,1],[-.15,.42,.90],.2),Lf:4,Lo:8,Lb:20,tp:6,hp:-6,lf:8,rf:-6}),t,s,.6),
  chalkside:(t,s)=>{const w=Math.sin(t*19);return idle(P({...aim('R',[.55,.80,-.16],[.42,.90,-.12]),ty:-14,Lf:6,Lo:9,Lb:16,tp:1,tr:-3+w*.4,lf:3,rf:-3}),t,s,.5)},
  pat:(t,s)=>{const w=Math.abs(Math.sin(t*7.5));return idle(P({...aim('L',[.10,.12+.10*w,.98],[-.06,.05+.18*w,1],.15),Rf:4,Ro:8,Rb:14,tp:5,hp:3,lf:4,rf:-4}),t,s,.6)},
  patside:(t,s)=>{const w=Math.abs(Math.sin(t*8));return idle(P({...aim('L',[.92,.02+.22*w,.35],[.90,.10+.20*w,.42]),Rf:4,Ro:8,Rb:14,tr:4,hr:5,lf:4,rf:-4}),t,s,.6)},
  cling:(t,s)=>{const k=Math.sin(t*21),j=Math.sin(t*2.7);return idle(P({...aim2([.04,-.80,.60],[-.22,.05,.97],.3),Ri:.4,tp:-13+j*2,hp:-6,tr:k*1.1,lf:-14,lb:26,rf:-34,rb:34,z:-.35,rp:-7+j*1.5}),t,s,.3)},
  lick:(t,s)=>idle(P({...aim('R',[.02,-.20,.95],[-.45,.88,.10],.5),...aim('L',[.20,-.9,.3],[-.3,-.2,.9],.2),tp:4,hp:6}),t,s,.5),
  giveL:(t,s)=>idle(P({...aim('L',[.42,-.05,.9],[.35,.35,.85],.1),Rf:6,Ro:10,Rb:24,tp:6,hp:-4,lf:8,rf:-8}),t,s,.7),
  reach:(t,s)=>idle(P({...aim('R',[.62,.42,.66],[.55,.72,.42],0),Lf:-14,Lo:26,Lb:20,tp:-4,hp:-14,lf:14,rf:-16,rb:10}),t,s,.7),
  give:(t,s)=>idle(P({...aim('R',[.12,-.10,1],[-.02,.18,1],.2),Lf:6,Lo:10,Lb:24,tp:6,hp:-4,lf:8,rf:-8}),t,s,.7),
  bow:(t,s)=>{const w=.5+.5*Math.sin(t*4.2);return idle(P({...aim('R',[.30,-.55,.80],[-.90,-.05,.40],.3),...aim('L',[.85,.10,-.35],[.9,.25,-.2]),tp:20+30*w,hp:-8+12*w,lf:12,rf:-14,lb:6,rb:16}),t,s,.5)},
  tieboot:(t,s)=>idle(P({...aim2([.02,-.72,.70],[-.25,-.85,.45],.2),tp:62,hp:10,lf:58,lb:74,rf:-12,rb:62,z:-.2}),t,s,.5),
  arm:(t,s,p)=>{const q=loco(t,s,p,false);Object.assign(q,aim('L',[.55,-.75,.35],[-.35,-.05,.92],.1));q.tp=6;return q},
  // walks with a lamp held clear of the coat; armsh also lays the left hand on the shoulder of the one beside her
  lampwalk:(t,s,p)=>{const q=loco(t,s,p,false);Object.assign(q,aim('R',[.62,-.50,.62],[.10,-.02,1],.1));return q},
  armsh:(t,s,p)=>{const q=loco(t,s,p,false);Object.assign(q,aim('L',[.90,.16,.18],[.96,.02,.20],.1),aim('R',[.62,-.50,.62],[.10,-.02,1],.1));q.tp=5;q.ty*=.25;q.tr*=.4;return q},
  armround:(t,s)=>idle(P({...aim('L',[.90,.16,.18],[.96,.02,.20],.1),...aim('R',[-.30,-.62,.72],[-.50,.30,.80],.2),tp:5,tr:-2,lf:3,rf:-3}),t,s,.6),
  armR:(t,s,p)=>{const q=loco(t,s,p,false);Object.assign(q,aim('R',[.55,-.75,.35],[-.35,-.05,.92],.1),aim('L',[.18,-.50,.85],[.02,.0,1],.1));q.tp=6;return q},
  halfup:(t,s)=>idle(P({...aim('R',[.35,-.52,.55],[.02,.98,.14],.1),Lf:6,Lo:5,Lb:12,tp:2,hp:3,hr:4,lo:0,ro:0}),t,s,.8),
  slam:(t,s)=>idle(P({...aim2([.06,-.10,1],[-.02,.02,1],.2),tp:17,hp:-10,lf:26,lb:24,rf:-20,rb:10}),t,s,.6),
  push:(t,s)=>{const k=Math.sin(t*17);return idle(P({...aim2([.02,.16,1],[-.05,.30,.95],.35),tp:34+k*.8,hp:-12,lf:52,lb:48,rf:-34,rb:12,z:.2,tr:k*.6}),t,s,.4)},
  brace:(t,s)=>{const k=Math.sin(t*23),j=Math.sin(t*3.1);return idle(P({...aim('R',[.05,.38,.92],[-.75,.62,.10],.4),...aim('L',[.35,-.70,-.30],[.30,-.75,-.45]),tp:27+j*2,hp:4,lf:44,lb:42,rf:-26,rb:18,tr:k*.9,z:.1}),t,s,.5)},
  blown:(t,s,p)=>{const u=clamp((p.lt||0)/.5),k=smooth(u);return P({rp:-52*k,Lf:70*k,Rf:84*k,Lo:20+44*k,Ro:20+30*k,lf:52*k,rf:26*k,lb:30*k,rb:58*k,hp:14*k,y:.9*Math.sin(Math.PI*u)*(u<1?1:0),tr:9*k})},
  crawl:(t,s)=>{const w=Math.sin(t*5);return idle(P({...both({f:96,o:6,b:10,t:0}),Lf:104+w*16,Rf:88-w*16,tp:52,hp:-34,lf:78+w*8,lb:100,rf:52-w*8,rb:92,lo:6,ro:6}),t,s,.4)},
  lampup:(t,s)=>idle(P({...aim('R',[.22,.55,.90],[.02,.72,.70],.1),Lf:14,Lo:12,Lb:26,tp:3,hp:-8,ty:-8}),t,s,.7),
  lamplow:(t,s)=>idle(P({...aim('R',[.16,-.42,.90],[.02,-.18,1],.1),Lf:12,Lo:10,Lb:22,tp:12,hp:6}),t,s,.7),
  listen:(t,s)=>idle(P({...aim('L',[.62,.30,.60],[-.55,.80,-.10],.2),Rf:10,Ro:12,Rb:18,tp:9,hp:-2,hr:-11,ty:16,lf:14,rf:-12,lb:10}),t,s,.5),
  shhh:(t,s)=>idle(P({...aim('R',[.02,-.30,.95],[-.62,.78,.12],.5),tp:4,hp:4}),t,s,.6),
  capeon:(t,s)=>idle(P({...aim2([.20,-.06,.98],[-.10,.10,1],.2),tp:9,hp:10,lf:4,rf:-4}),t,s,.6),
  watchlook:(t,s)=>idle(P({...aim('R',[.10,-.86,.44],[-.72,.62,.30],.45),Lf:4,Lo:9,Lb:14,tp:5,hp:20,lf:6,rf:-5}),t,s,.7),
  watchup:(t,s)=>idle(P({...aim('R',[.32,.86,.38],[.02,.95,.30],0),Lf:20,Lo:44,Lb:30,tp:-9,hp:-14,lf:8,rf:-8,lo:6,ro:6,y:.06*Math.abs(Math.sin(t*9))}),t,s,.8),
  timid:(t,s)=>idle(P({...aim2([.02,-.90,.42],[-.80,-.10,.58],.5),tp:6,hp:6,hr:5,lo:0,ro:0}),t,s,.7),
  letterhold:(t,s)=>idle(P({...aim('R',[.10,-.60,.80],[-.10,.40,.95],.1),Lf:10,Lo:9,Lb:30,tp:2}),t,s,.7),
  facepalm:(t,s)=>idle(P({...aim('R',[-.05,-.16,.98],[-.62,.80,-.05],.7),...aim('L',[.10,-.95,.2],[-.80,-.1,.55],.4),tp:10,hp:22,hr:-5}),t,s,.7),
  // --- I Trained at Noon. tug: both hands low in front, whole body leaning back; flop: flat on the face; hold1: right hand flat overhead; toss: just thrown; shake: arms and knees give way
  tug:(t,s)=>{const k=Math.sin(t*27);return idle(P({...aim2([-.04,-.34,.94],[-.10,-.22,1],.3),tp:-16+k*.8,hp:12,lf:34,lb:16,rf:22,rb:26,lo:9,ro:9,tr:k*.8,z:-.5}),t,s,.3)},
  heave:(t,s)=>{const k=Math.sin(t*27);return idle(P({...aim2([-.20,-.22,.95],[-.36,-.14,.92],.35),tp:8+k*1.2,hp:-4,lf:30,lb:14,rf:-14,rb:22,lo:9,ro:9,tr:k,z:-.1}),t,s,.3)}, heavetall:(t,s)=>{const k=Math.sin(t*27);return idle(P({...aim2([-.20,-.46,.88],[-.34,-.44,.84],.35),tp:15+k*1.2,hp:-4,lf:30,lb:14,rf:-14,rb:22,lo:9,ro:9,tr:k,z:-.1}),t,s,.3)}, heavelow:(t,s)=>{const k=Math.sin(t*27);return idle(P({...aim2([-.10,-.80,.60],[-.16,-.86,.48],.3),tp:46+k*1.2,hp:-22,lf:84,lb:92,rf:-8,rb:86,lo:16,ro:14,tr:k}),t,s,.3)},   // both hands on a thing that will not move: on a table, on the ground
  flop:(t,s,p)=>{const u=clamp((p.lt||0)/.34),k=u*u;return P({rp:87*k,...both({f:150*k,o:26*k,b:14,t:0}),Lo:44*k,lf:-3,rf:4,lo:9,ro:6,hp:-14*k,hr:26*k,y:.06})},
  hold1:(t,s)=>idle(P({...aim('R',[.10,.99,.05],[.02,1,.08]),Lf:4,Lo:12,Lb:26,Lt:14,tp:-2,hp:-2,lf:4,rf:-4,lo:7,ro:7}),t,s,.6), hips1:(t,s)=>idle(P({...aim('R',[.10,.99,.05],[.02,1,.08]),...aim('L',[.80,-.60,-.12],[-.72,-.62,.22]),tp:-3,lf:4,rf:-4,lo:7,ro:7}),t,s,.6),
  toss:(t,s)=>idle(P({...both({f:112,o:14,b:6,t:0}),tp:24,hp:-14,lf:34,lb:30,rf:-24,rb:12}),t,s,.5), windup:(t,s)=>idle(P({...both({f:18,o:166,b:34,t:0}),tp:-20,hp:-6,lf:18,rf:-22,rb:18}),t,s,.4),
  shake:(t,s)=>{const k=Math.sin(t*31),j=Math.sin(t*23+1);return P({Lf:8+k*3,Rf:8-k*3,Lo:166+j*4,Ro:166-j*4,Lb:26+k*7,Rb:26+j*7,Lt:0,Rt:0,tp:-2+k,hp:-4,lf:30+j*3,lb:52+k*6,rf:-2,rb:44+j*6,lo:14,ro:14,tr:j*1.6})},
  sip:(t,s)=>idle(P({...aim('R',[.30,-.42,.80],[-.62,.62,.30],.4),Lf:16,Lo:8,Lb:40,tp:9,hp:7}),t,s,.4), flickR:(t,s)=>idle(P({...aim('R',[.10,-.30,1],[-.02,.06,1],.1),...aim('L',[.80,-.60,-.12],[-.72,-.62,.22]),tp:7,hp:10}),t,s,.5), whip:(t,s)=>idle(P({...aim('R',[.62,.70,.42],[.30,.90,.40]),...aim('L',[.85,-.1,-.4],[.9,.2,-.2]),tp:-9,ty:-18,lf:24,rf:-26,rb:14}),t,s,.5), liedown:(t,s)=>idle(P({rp:-88,Lf:-4,Rf:-4,Lo:52,Ro:48,Lb:6,Rb:6,lo:9,ro:8,hp:-6}),t,s,.25),
  // locomotion: p.d distance walked (studs, already / body scale), p.v speed
  walk:(t,s,p)=>loco(t,s,p,false), run:(t,s,p)=>loco(t,s,p,true), sneak:(t,s,p)=>{const q=loco(t,s,{...p,S:1.5},false);q.tp=22;q.hp=-10;q.lb+=30;q.rb+=30;q.lf+=14;q.rf+=14;Object.assign(q,both({f:64,o:12,b:86,t:10}));q.hy+=14*Math.sin(t*2.1);return q},
};
function legCycle(u,S,duty,lift){ // u 0..1; stance: foot moves linearly back under the body => no sliding
  let z,b; if(u<duty){const k=u/duty;z=S*(.5-k);b=4+6*Math.sin(Math.PI*k)}else{const k=(u-duty)/(1-duty);const e=k*k*(3-2*k);z=S*(-.5+e);b=lift*Math.sin(Math.PI*Math.min(1,k*1.08))} 
  const f=Math.asin(clamp(z/2,-.92,.92))*57.3+b*.42; return [f,b]; }
function loco(t,s,p,run){ const amp=p.v>0?1:0; if(!amp)return idle(P({}),t,s); const S=p.S||(run?2.5:1.75), duty=run?.40:.58; const cyc=S/duty; const ph=(p.d/cyc+s*.37); const u=((ph%1)+1)%1,u2=(u+.5)%1; const L=legCycle(u,S,duty,run?98:46),R=legCycle(u2,S,duty,run?98:46); const sw=Math.cos((u-.02)*2*Math.PI),A=run?54:30;
  const q=P({lf:L[0],lb:L[1],rf:R[0],rb:R[1],Lf:-sw*A+(run?14:0),Rf:sw*A+(run?14:0),Lb:run?84:16+12*Math.max(0,-sw),Rb:run?84:16+12*Math.max(0,sw),Lo:run?12:6,Ro:run?12:6,Lt:run?22:8,Rt:run?22:8,tp:run?15:4,ty:sw*(run?9:5),tr:Math.sin(u*2*Math.PI)*(run?3:2.2),hp:run?-7:-1,hy:-sw*(run?7:3.5)});
  if(run)q.y=.20*Math.abs(Math.sin(u*2*Math.PI)); return q; }
export function mixPose(a,b,kT,kA,kH){ const o={}; for(const q in b){ const k=q[0]==='L'||q[0]==='R'?kA:q[0]==='h'?kH:kT; o[q]=lerp(a[q],b[q],k)} return o; }

export const ARMS_HOLD=aim2([.02,-.86,.50],[-.10,.10,1],.1);
