#!/usr/bin/env python3
"""Shot list of "Nine Mountains". python3 build_shots.py  -> studio/episodes/nine/shots.json
Rules: home is +z (behind the camera), the plain is -z, the wind always comes from the right of the picture (+x).
Every time hangs on a spoken word: "L05.w2" = third word of line 5, "L05.e" = its end."""
import json, math, os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'../../studio/episodes/nine/shots.json')
S=[]; D=math.pi/180
import sys; sys.path.insert(0,os.path.join(HERE,'../../studio/sound'))
from timeline import Episode
EPI=Episode(os.path.join(HERE,'../../studio/episodes/nine'),shots='none.json')
def land(track,at,foot='L',scale=1.0):
    """walk phase that makes this foot of a mountain touch the ground exactly at the anchor (numbers of engine/src/mountain.js: step 11, duty .62)"""
    (t0,p0,e),(t1,p1,_)=track; t0,t1,t=[EPI.at(q) for q in (t0,t1,at)]; u=min(1,max(0,(t-t0)/(t1-t0))); u=u*u*(3-2*u) if e=='inout' else u
    d=math.hypot(p1[0]-p0[0],p1[2]-p0[2])*u/scale/(11/.62); return round((-d+(0 if foot=='L' else .5))%1,4)
def fr(t,H,fov=36,az=0,y=None,sx=.5,sy=.42):
    """camera that shows point t at screen (sx,sy), H studs high in the frame; az 0 = from the home side, + = from the right"""
    d=H/(2*math.tan(fov*D/2)); y=t[1] if y is None else y; dy=y-t[1]; fl=math.sqrt(max(.01,d*d-dy*dy)); a=az*D
    pos=[t[0]+math.sin(a)*fl,y,t[2]+math.cos(a)*fl]; f=[t[i]-pos[i] for i in range(3)]; n=math.sqrt(sum(v*v for v in f)); f=[v/n for v in f]
    r=[-f[2],0,f[0]]; rn=math.hypot(r[0],r[2]); r=[r[0]/rn,0,r[2]/rn]; u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]]
    ox=(.5-sx)*H*9/16; oy=(sy-.5)*H; look=[t[i]+r[i]*ox+u[i]*oy for i in range(3)]
    return dict(pos=[round(v,3) for v in pos],look=[round(v,3) for v in look],fov=fov)
def cam(pos,look,fov): return dict(pos=pos,look=look,fov=fov)
def shot(at,size,why,c,light='snowgold',set='alp',**k):
    s=dict(id=f'S{len(S)+1:02d}',at=at,set=set,light=light,size=size,why=why,cam=c); s.update(k); S.append(s); return s
def move(c,type,why,to,from_t,dur,ease='inout'): c=dict(c); c['move']=dict(type=type,to=to,from_t=from_t,dur=dur,ease=ease,why=why); return c
def A(id,pos,yaw,*acts,**k): d=dict(id=id,pos=pos,yaw=yaw,acts=[dict(a) for a in acts]); d.update(k); return d
def a(at,pose,face,look=None,**k): d=dict(at=at,pose=pose,face=face,look=look); d.update(k); return d
def M(id,pos,**k): d=dict(id=id,pos=pos); d.update(k); return d
def P(type,pos=(0,0,0),**k): d=dict(type=type,pos=list(pos),id=k.pop('id',type)); d.update(k); return d
def x(at,cue,gain=None,**k): d=dict(at=at,cue=cue); d.update({} if gain is None else dict(gain=gain)); d.update(k); return d
def go(t0,p0,t1,p1,e='linear'): return [[t0,p0,e],[t1,p1,e]]
OPEN=P('gate',params=dict(open=1)); SHUT=P('gate',params=dict(open=0,bolt=1))
def BOARD(n=9,small=0,ghost=0): return P('board',(-19.5,4.9,1.16),params=dict(n=n,small=small,ghost=ghost))
NOCAPE=dict(cape=False); BARE=dict(cape=False,watch=False)
POST_CROOK=P('crook',(-13.8,3.4,2.3),id='lean',rot=[-9,0,5])

# ---------------------------------------------------------------- hook
shot(0,'WS','The impossible picture: a mountain comes home through a gate like a cow',cam([-2.5,3.2,66],[-1.2,22.5,0],60),
  mountains=[M(1,go(0,[0,0,-21],'L01.w8',[0,0,0]),look='crumb',smile=.55,phase=.12),M(9,go(0,[-25.5,0,-40],'L01.w8',[-23.5,0,-26]),smile=.5,look='crumb'),M(2,go(0,[31,0,-62],'L01.w8',[30,0,-46]),look='crumb'),M(8,go(0,[-37,0,-128],'L01.w8',[-36,0,-114]))],
  actors=[A('crumb',[-8.4,0,31],30,a(0,'crookstand','happy','m1'),hold='crook')],props=[OPEN,BOARD(7)],wind=.12,plume=.5,noBlink=True,
  sfx=[x(.05,'bell_herd',.9)])
shot('L01.w4-0.1','MS','She is no higher than its toe, and pats it',fr([.5,4.0,16],11.5,38,-14,2.6,sx=.5,sy=.5),
  mountains=[M(1,[14.6,0,6],look='crumb',feet=dict(R=[['L01.w4-0.1',[0,5.5,-7,-8]],['L01.w5+0.05',[0,0,0,0],'in']]))],
  actors=[A('crumb',[-.6,0,15.5],12,a('L01.w4-0.1','crookstand','happy',[8,2,14]),a('L01.w5+0.12','patside','happy','cam'),hold='crook')],props=[OPEN],wind=.12,dust=[dict(at='L01.w5+0.05',pos=[8,0,15],k=.8)],
  sfx=[x('L01.w5+0.05','giant_step',.9),x('L01.w6+0.1','pat'),x('L01.w7+0.1','pat')])
shot('L02-0.12','MS','The count: the picture shows nine, her chalk makes ten. A red shoulder at the edge',fr([-17.95,3.9,2],15,36,-13,4.6,sx=.5,sy=.42),
  actors=[A('crumb',[-15.7,0,2.75],-8,a('L02-0.12','chalkside','neutral',[-19.2,5,1]),a('L02.w2-0.32','chalkside','smug',[-12.6,3.6,4])),A('etta',[-14.5,0,5.6],72,a('L02-0.12','arms_crossed','deadpan',[-6,4,14]))],props=[OPEN,P('board',(-19.5,4.9,1.16),params=dict(n=[['L02',7.0],['L02.w0+0.22',8],['L02.w1',8],['L02.w1+0.22',9]],small=[['L02.w2-0.05',0],['L02.w2+0.1',1]]))],wind=.12,
  sfx=[x('L02','chalk_long'),x('L02.w1','chalk_long'),x('L02.w2-0.05','chalk_short')])
shot('L02.w4','MCU','She calls somebody by the wrong name',fr([-16.3,3.9,3.4],5.6,34,-12,4.0,sx=.5,sy=.44),
  actors=[A('crumb',[-16.4,0,3.2],10,a('L02.w4','crookstand','happy',[-11,4,8]),a('L02.w6-0.1','crookstand','smug',[-11,3.6,8]),hold='crook')],props=[OPEN,BOARD(9,1)],wind=.12)
shot('L03-0.1','MCU','The hero introduces herself: offended',fr([-9.9,3.7,4.6],5.4,34,-8,3.5,sx=.5,sy=.45),
  actors=[A('etta',[-9.8,0,4.6],-6,a('L03-0.1','hips','angry','cam'),a('L03.w3-0.05','hips','smug','cam'))],mountains=[M(2,[-10,0,-46],look='etta',smile=.5)],props=[SHUT],wind=.14,captionY=.775)
shot('L03.w5-0.1','MS','She is treated like the dog: pat and bone',fr([-11.3,3.2,4.6],9.4,36,2,3.5,sx=.5,sy=.44),
  actors=[A('crumb',[-13.0,0,4.2],58,a('L03.w5-0.1','pat','happy','etta')),A('etta',[-9.9,0,4.8],-14,a('L03.w5-0.1','letterhold','deadpan','crumb'),a('L03.w7','letterhold','deadpan','cam'),hold='bone')],mountains=[M(2,[-10,0,-46],look='etta',smile=.5)],props=[SHUT],wind=.14,
  sfx=[x('L03.w5+0.05','pat'),x('L03.w7+0.05','pat')])
# ---------------------------------------------------------------- the danger and its clock
FAR=cam([4,4.2,27],[-6.4,8.6,-13],46)
shot('L04-0.1','WS','The clock of the story: the last slice of sun',FAR,light='snowlast',actors=[A('etta',[1.4,0,9.5],196,a('L04-0.1','hips','neutral',[-20,6,-80]))],props=[SHUT],wind=.12,plume=.3,mountains=[])
shot('L04.w4-0.12','WS','Same frame, sun gone: the wind arrives from the right',FAR,light='storm',actors=[A('etta',[1.4,0,9.5],120,a('L04.w4-0.12','brace','scared',[20,5,10]))],props=[P('gate',params=dict(open=0,bolt=1,rattle=1))],wind=[['L04.w4-0.12',.25],['L04.w4+0.18',1]],
  sfx=[x('L04.w4-0.05','gust',1),x('L04.w5+0.1','gate_rattle')])
shot('L04.w7-0.12','INSERT','The joke: where the barn landed',fr([0,2.6,.45],11.4,34,0,2.7,sx=.5,sy=.44),set='postcard',light='snowgold',expK=.6,fogK=0,actors=[],sfx=[x('L04.w7-0.1','postcard')])
# ---------------------------------------------------------------- always on her left
def WALK(at,t1,dur,face='happy',look='m1',frost=None,step=None):
    # he walks at her side, between her and the wind; far enough back that all of him fits the upright picture
    return dict(mountains=[M(1,go(at,[15,0,-126],t1,[15,0,-120]),look='crumb',smile=.5,phase=land(go(at,[15,0,-126],t1,[15,0,-120]),step or at,'R'),frost=frost),M(2,go(at,[-6,0,-205],t1,[-6,0,-200]),frost=frost),M(8,go(at,[-14,0,-270],t1,[-14,0,-265]),frost=frost)],
     actors=[A('crumb',[-1.7,0,-35],0,a(at,'crookwalk',face,look,to=[-1.7,0,-31.4],dur=dur),hold='crook')])
WCAM=cam([-.5,2.2,-19.5],[10.0,25,-124],60)
CALM=lambda x1=29.5,y=62,z=(-330,20),k=1,soft=1.6: dict(x=[-160,x1],z=list(z),y=y,soft=soft,k=k)
shot('L05-0.12','WS','The walk: the row of giants always on the same side of her',WCAM,light='snowgold',wind=.5,plume=1.1,lee=CALM(),lampI=0,sfx=[x('L05+0.35','giant_step',.7)],**WALK('L05-0.12','L05.w5',4.2,step='L05+0.4'))
shot('L05.w5-0.12','WS','He shows his profile like a film star',cam([-10,4,-10],[10.3,17,-55.7],52),light='snowgold',wind=.4,plume=.9,
  mountains=[M(1,[16,0,-62],turn=[['L05.w5-0.12',-24],['L05.w8',26]],pitch=[['L05.w5-0.12',4],['L05.w8',-7]],lid=[['L05.w5-0.12',.1],['L05.w8',.45]],smile=[['L05.w5-0.12',.5],['L05.w8',.95]],brow=[['L05.w5-0.12',0],['L05.w8',.7]],gaze=[['L05.w5-0.12',[-.4,-.3]],['L05.w8+0.1',[-.9,-.35]]])],
  actors=[A('crumb',[-4.3,0,-30],52,a('L05.w5-0.12','crookstand','laugh','m1'),hold='crook')],sfx=[x('L05.w8-0.1','creak_giant')])
SNOWT=[['L06-0.1',False],['L06+0.5',True],['L06.e-0.12',False]]
shot('L06-0.1','WS','One step, rest, one step, while Etta runs a whole lap, comes back white and shakes it off',cam([-.4,1.7,4],[1.6,8.6,-30],48),light='snowgold',wind=.7,lee=CALM(30,62,(-120,10)),
  mountains=[M(1,go('L06-0.1',[14.6,0,-36],'L06.e+0.2',[14.6,0,-31.5]),look='crumb',phase=land(go('L06-0.1',[0,0,-36],'L06.e+0.2',[0,0,-31.5]),'L06+0.70','R'))],
  actors=[A('crumb',[-2.6,0,-24],0,a('L06-0.1','crookwalk','neutral',None,to=[-2.6,0,-21.6],dur=2.0),hold='crook'),
   A('etta',[-4.2,0,-19],150,a('L06-0.1','run','grin',None,to=[4.0,0,-52],dur=.40),a('L06+0.3','run','grin',None,to=[17,0,-54],dur=.08),a('L06+0.38','run','grin',None,to=[7.5,0,-15],dur=.06),a('L06+0.44','run','yell',None,to=[1.4,0,-13.4],dur=.34),a('L06+0.78','stand','deadpan','cam',yaw=4),a('L06+1.02','stand','deadpan','cam',yaw=50),a('L06+1.15','stand','deadpan','cam',yaw=-46),a('L06+1.28','stand','grin','cam',yaw=6),wear=dict(snow=[['L06-0.1',False],['L06+0.38',True],['L06+1.18',False]]))],
  dust=[dict(at='L06+0.76',pos=[2.6,0,-13.6],k=.22),dict(at='L06+1.08',pos=[1.4,3.6,-15.2],k=.36)],
  sfx=[x('L06-0.05','footsteps_run',.8),x('L06+0.75','whip_snow',.8)])
# ---------------------------------------------------------------- her speed
C13=fr([-31,2.7,-18],8.6,36,38,2.4,sx=.5,sy=.5); d13=48
shot('L07-0.1','MLS','Speed: she outruns the camera',move(C13,'follow','the camera has to run to keep her',dict(pos=[C13['pos'][0]+d13,C13['pos'][1],C13['pos'][2]],look=[C13['look'][0]+d13+1.2,C13['look'][1],C13['look'][2]]),'L07-0.1',1.9,'linear'),light='snowday',wind=.1,
  actors=[A('etta',[-31,0,-18],90,a('L07-0.1','run','smug',None,to=[17,0,-18],dur=1.9))],mountains=[M(4,[-78,0,-92],look='etta'),M(6,[-40,0,-104],look='etta'),M(2,[-112,0,-96],look='etta')],
  dust=[dict(at=f'L07{o:+.2f}',pos=[round(-31+25.3*(o+.1)-1.5,2),0,-18],k=.6) for o in [.1,.3,.5,.7,.9,1.1,1.3,1.5,1.7]],sfx=[x('L07-0.05','footsteps_run',1)])
shot('L07.w7-0.12','MS','He is still licking the stamp, she is back with the answer',fr([-.45,3.4,.4],10.4,36,-4,3.6,sx=.5,sy=.44),set='letterbox',light='day',wind=0,
  actors=[A('man',[1.25,0,0],-24,a('L07.w7-0.12','lick','blank',None),a('L07.w8+0.15','lick','shocked','etta')),A('etta',[-9,0,1.3],90,a('L07.w7-0.12','run','grin','man',to=[-2.3,0,1.2],dur=.34),a('L07.w8','giveL','smug','man',yaw=30),a('L07.w11','giveL','grin','cam',yaw=14),hold=dict(L='letter'))],
  dust=[dict(at='L07.w7+0.12',pos=[-3.4,0,.4],k=.35)],sfx=[x('L07.w7+0.1','snow_slide',.7),x('L07.w11+0.05','watch_click')])
# ---------------------------------------------------------------- the plan
TOECR=P('crook',(3.0,3.2,-33.4),id='toe',rot=[-10,0,-14])
shot('L08-0.1','MS','Stopwatch, crook, idea',fr([.55,3.6,-30],11.4,36,-2,3.0,sx=.5,sy=.45),light='snowday',wind=.12,
  mountains=[M(1,[14.4,0,-45],look='etta')],props=[TOECR],
  actors=[A('etta',[-.9,0,-29.6],16,a('L08-0.1','watchlook','deadpan',None),a('L08.w3-0.1','timid','grin',[5,6.5,-23]))],sfx=[x('L08.w3-0.05','watch_click',.8)])
shot('L08.w5-0.12','MS','What she really wants: somebody bowing to her name',fr([-.9,3.2,-29.5],7.4,36,-18,2.7,sx=.5,sy=.47),light='snowday',wind=.12,
  mountains=[M(1,[14.4,0,-45],look='etta')],actors=[A('etta',[-1.1,0,-29.4],14,a('L08.w5-0.12','bow','happy','cam')),A('crumb',[-6.4,0,-46],64,a('L08.w5-0.12','tieboot','neutral',None))],props=[TOECR],captionY=.775)
# ---------------------------------------------------------------- the run
def J(id,x0,z0,z1,at,t1,**k): return M(id,go(at,[x0,0,z0],t1,[x0,0,z1]),jog=1,browA=-.7,smile=-.6,lid=0,**k)
shot('L09-0.3','WS','Mountains can run, and do not want to',cam([-2.6,2.0,-6],[5.4,14.6,-56],56),light='snowday',wind=.12,footDust=.9,
  mountains=[J(1,13,-92,-62,'L09-0.3','L09.e+0.1',turn=22,gaze=[1,.1],phase=.0),J(9,-6,-66,-38,'L09-0.3','L09.e+0.1',turn=18,gaze=[1,.3],phase=.3),J(8,-14,-150,-118,'L09-0.3','L09.e+0.1',turn=30,gaze=[1,.1]),J(2,-32,-210,-178,'L09-0.3','L09.e+0.1',turn=30,gaze=[1,.1])],
  actors=[A('etta',[-.4,0,-46],0,a('L09-0.3','run','yell',[6,14,-40],to=[-1.0,0,-18],dur=1.75),hold='crook')],sfx=[x('L09-0.28','footsteps_run',.8),x('L09-0.02','giant_step',.7),x('L09+0.38','giant_step',.8),x('L09+0.78','giant_step',.7),x('L09-0.2','bell_herd',1)])
shot('L09.e+0.05','MLS','What it costs: a foot catches her cape',cam([-5.4,2.4,-10],[1.6,4.2,-29],44),light='snowday',wind=.12,
  mountains=[M(1,[11.6,0,-38],feet=dict(R=[['L09.e+0.1',[0,9,-9,-10]],['L09.e+0.28',[0,0,0,0],'in']],L=[0,0,-10]))],dust=[dict(at='L09.e+0.28',pos=[4.5,0,-31],k=1.1)],
  actors=[A('etta',[1.0,0,-28],-8,a('L09.e+0.1','run','yell',None,to=[-.2,0,-24.6],dur=.22),a('L09.e+0.32','blown','shocked','cam',yaw=-8),a('L09.e+0.55','run','shocked',None,to=[-4.6,0,-13],dur=.4),wear=dict(cape=[['L09.e+0.1',True],['L09.e+0.36',False]]))],
  props=[P('capefly',id='cf',on=['L09.e+0.36','L09.e+0.85'],path=[['L09.e+0.36',[1.4,2.8,-26.0],0],['L09.e+0.6',[2.4,2.6,-26.0],40],['L09.e+0.85',[3.0,1.0,-26.2],70]],params=dict(dir=[.6,.1,-.4]))],
  sfx=[x('L09.e+0.28','giant_step',1.1),x('L09.e+0.36','cloth_rip',1)])
shot('L09.e+0.7','WS','The herd is gone, and she is left behind alone with the cape',cam([-1.0,3.0,-156.5],[.5,4.5,-138],48),light='snowday',wind=.1,
  mountains=[J(1,9,-18,-2,'L09.e+0.7','L10'),J(8,-27,-6,10,'L09.e+0.7','L10'),J(9,-17,-62,-46,'L09.e+0.7','L10')],
  actors=[A('crumb',[5.4,0,-137.6],-96,a('L09.e+0.7','walk','neutral',[-3,14,-40],to=[2.3,0,-138.6],dur=.75),a('L09.e+1.35','lean_in','worried',[-1.5,0,-141.5])),A('etta',[-5.6,0,-112],0,a('L09.e+0.7','run','yell',None,to=[-6.4,0,-86],dur=1.1),wear=NOCAPE,hold='crook')],props=[P('capelying',(-1.7,0,-142.2),yaw=20)],sfx=[x('L09.e+1.2','snow_step',1)])
# ---------------------------------------------------------------- the gate shut at nine
shot('L10-0.4','MS','The record: nine strokes, one stopwatch',fr([-17.4,3.8,4],13.4,36,4,3.6,sx=.5,sy=.45),light='snowday',wind=.1,
  actors=[A('etta',[-7,0,1.6],-80,a('L10-0.4','run','grin',None,to=[-15.4,0,3.3],dur=.34),a('L10-0.06','watchup','laugh','cam',yaw=2),wear=BARE,hold='stopwatch')],props=[OPEN,BOARD(9),POST_CROOK],mountains=[M(3,[-38,0,-44],look='etta',browA=-.5)],dust=[dict(at='L10-0.05',pos=[-13.6,0,3.4],k=.4)],
  sfx=[x('L10-0.38','snow_slide',.9),x('L10-0.02','watch_click',1)])
LOOKOUT=[210,20,-150]
shot('L11-0.1','WS','A mountain says no: his foot fills the gate, his eyes are out on the plain',cam([-5.5,2.8,48],[.5,18.5,-6],54),light='snowday',wind=.12,
  mountains=[M(1,[0,0,-8],turn=[['L11-0.1',4],['L11.w3',34]],gaze=[['L11-0.1',[0,-.3]],['L11.w3',[1,.1]]],browA=-.75,brow=.4,smile=-.5,lid=0)],actors=[A('etta',[-4.4,0,17],150,a('L11-0.1','both_up','angry','m1'),a('L11.w3','hips','angry','m1'),wear=NOCAPE)],props=[OPEN],sfx=[x('L11.w2','creak_giant',1)])
PX0=-3.3; PUSHP=lambda q:[round(PX0+q,2),0,round(-7.8-q*.27,2)]
PUSHZ=[['L12-0.1',PUSHP(0)],['L12+0.35',PUSHP(.5)],['L12+0.5',PUSHP(0)],['L12+0.95',PUSHP(.6)],['L12+1.1',PUSHP(.1)],['L12.e',PUSHP(.6)]]
MP=dict(yaw=75,look=LOOKOUT,browA=-.7,smile=-.5)
shot('L12-0.1','MS','She is sure of her number, so she pushes',fr([-1.7,3.3,-8],11.5,36,-10,2.6,sx=.5,sy=.48),light='snowday',wind=.12,
  mountains=[M(1,[8,0,-20.5],**MP)],actors=[A('etta',PUSHP(0),75,a('L12-0.1','push','angry','cam',to=PUSHP(.5),dur=.4,glide=True,yaw=75),a('L12+0.45','push','angry','cam',to=PUSHP(0),dur=.12,glide=True,yaw=75),a('L12+0.6','push','angry','cam',to=PUSHP(.6),dur=.4,glide=True,yaw=75),a('L12.w3-0.1','push','yell','cam',to=PUSHP(.9),dur=.5,glide=True,yaw=75),wear=NOCAPE)],props=[OPEN],sfx=[x('L12+0.05','snow_slide',.6),x('L12+0.65','snow_slide',.6)])
shot('L13-0.08','WS','He gives in, and she lands on her nose',fr([-2.6,4.2,-8],15.5,38,-8,3.4,sx=.5,sy=.46),light='snowday',wind=.12,
  mountains=[M(1,go('L13-0.08',[8,0,-20.5],'L13.w3',[17,0,-17.5]),phase=.42,**MP)],actors=[A('etta',[-3.0,0,-7.9],75,a('L13-0.08','push','shocked',None),a('L13+0.12','fall','shocked',None,to=[-1.2,0,-7.4],dur=.4),wear=NOCAPE)],props=[OPEN],sfx=[x('L13.w2+0.1','giant_step',1),x('L13+0.5','tumble',.8)])
shot('L13.w3-0.12','MCU','The gate is shut at nine',fr([-2.5,3.3,1.6],7.4,34,10,3.4,sx=.5,sy=.46),light='snowday',wind=.12,
  actors=[A('etta',[-3.3,0,2.6],50,a('L13.w3-0.12','slam','smug',[1.5,3.2,8]),a('L13.w5+0.18','hips','smug','cam'),wear=NOCAPE)],props=[P('gate',params=dict(open=[['L13.w3-0.4',.6],['L13.w4+0.02',0]],bolt=[['L13.w5-0.02',0],['L13.w5+0.1',1]]))],sfx=[x('L13.w5+0.06','bolt',1)])
# ---------------------------------------------------------------- group photo
G9=[(3,-42,20,20),(6,-20,20,20),(8,6,20,20),(1,35,20,20),(7,-34,0,52),(2,-8.5,0,52),(4,17,0,52),(5,38,0,50),(9,4,0,82)]
def group(dz=0,**each):
    r=[]
    for i,gx,gy,gz in G9: q=M(i,[gx,gy,gz+dz]); q.update(each.get('all',{})); q.update(each.get(f"m{i}",{})); r.append(q)
    return r
shot('L14-0.1','EWS','The secret of the fence: it reaches their ankles',cam([-4,13,186],[-4,29,40],54),light='snowday',fogK=.45,wind=.12,plume=.3,mountains=group(all=dict(look='cam',smile=.45)),captionY=.80,props=[P('nearfence',(0,0,96))],actors=[A('etta',[-11,0,136],0,a('L14-0.1','hips','neutral','cam'),wear=NOCAPE)],sfx=[x('L14','bell_herd',.5)])
shot('L14.w6-0.12','MS','We do not mention it: guilty eyes and a chewing goat',fr([25.6,19.5,79],31,34,-6,17,sx=.5,sy=.45),light='snowday',wind=.12,mountains=[M(7,[24,0,70],gaze=[['L14.w6-0.12',[0,.1]],['L14.w8',[0,.1]],['L14.w8+0.2',[-.95,.35]]],smile=.7,brow=.6),M(8,[-2,0,24],look='cam'),M(6,[46,0,20],look='cam')],props=[SHUT],actors=[],sfx=[x('L14.w9','goat',.8)])
# ---------------------------------------------------------------- now she waits
C15=fr([-14.1,3.9,5.3],9.4,36,14,3.9,sx=.46,sy=.45)
def SIT(at,face,look,pose='sit',**k): return A('etta',[-14.9,1.25,5.6],44,a(at,pose,face,look),wear=NOCAPE,**k)
shot('L15-0.1','MS','One frame, three times of day: she waits for praise',C15,light='snowday',wind=.12,actors=[SIT('L15-0.1','grin',[0,5,18])],props=[SHUT])
shot('L15.w6-0.1','MS','Same frame, the sun goes, and her smile with it',C15,light='snowlast',wind=.14,actors=[SIT('L15.w6-0.1','neutral',[4,4,16])],props=[SHUT],sfx=[x('L15.w6-0.05','bell_mid',.4)])
shot('L15.w9-0.1','MS','Same frame, blue: the gate begins to rattle',C15,light='snowblue',wind=[['L15.w9-0.1',.15],['L15.e+0.5',.5]],actors=[SIT('L15.w9-0.1','worried',[4,4,12])],props=[P('gate',params=dict(open=0,bolt=1,rattle=[['L15.w12',0],['L15.e+0.1',1]]))],sfx=[x('L15.w13','gust',.5),x('L15.e+0.05','gate_rattle',.8)])
LAMP=lambda x0=15.4,y=7.8,z=-90,sc=1.8: P('lantern',(x0,y,z),id='far',scale=sc)
shot('L16-0.12','WS','One yellow dot in the black',move(cam([-6.8,4.4,14.5],[2.6,8.2,-30],42),'push','her eyes find the lamp',dict(pos=[-6.0,4.7,11.4],look=[2.4,7.6,-30]),'L16-0.12',2.3),light='storm',wind=.8,actors=[A('etta',[-5.7,0,2.6],172,a('L16-0.12','stand','scared',[15,6,-90]),wear=NOCAPE)],props=[P('gate',params=dict(open=0,bolt=1,rattle=.8)),LAMP()],lampGlow=3.4,lampK=2.4,sfx=[x('L16-0.1','heartbeat',.6)])
shot('L16.w4-0.12','MS','Hers: the crook she took still leans where she put it',fr([-12.2,5.6,2.6],13.6,36,8,3.6,sx=.5,sy=.44),light='storm',wind=.7,
  actors=[A('etta',[-10.9,0,3.3],-72,a('L16.w4-0.12','timid','shocked',[-13.8,7.0,2.3]),a('L16.w4+0.35','timid','sad',[-13.8,5.6,2.3]),wear=NOCAPE)],props=[P('gate',params=dict(open=0,bolt=1,rattle=.8)),P('lantern',(-17.4,8.4,8.5),id='lt',scale=.8),POST_CROOK],lampI=2.6,lampR=22,sfx=[x('L16.w4+0.05','heartbeat',.5)])
shot('L16.w5-0.1','WS','The same dot in the same place. It does not move',cam([-6.8,5.0,14.5],[2.2,7.0,-30],30),light='storm',wind=.8,actors=[A('etta',[-5.3,0,2.9],172,a('L16.w5-0.1','timid','scared',[15,6,-90]),wear=NOCAPE)],props=[P('gate',params=dict(open=0,bolt=1,rattle=.8)),LAMP()],lampGlow=3.4,lampK=2.4,captionY=.735,sfx=[x('L16.w5','heartbeat',.7)])
# ---------------------------------------------------------------- speed makes it worse
PZ=-15; POLE=lambda x0=1.6,w=1: P('pole',(x0,0,PZ),params=dict(wind=w))
def FOL(c,dx,at,dur,why='stays with her sprint'): return move(c,'follow',why,dict(pos=[c['pos'][0]+dx,c['pos'][1],c['pos'][2]],look=[c['look'][0]+dx,c['look'][1],c['look'][2]]),at,dur,'linear')
shot('L17-0.12','MLS','She does the one thing she can do',FOL(fr([-9.6,2.8,PZ],8.4,36,36,2.6,sx=.46,sy=.5),12.5,'L17-0.12',.95),light='storm',wind=1,actors=[A('etta',[-10,0,PZ],90,a('L17-0.12','run','yell',None,to=[3,0,PZ],dur=.95),wear=NOCAPE)],props=[P('pole',(-12,0,PZ-7),params=dict(wind=1))],sfx=[x('L17-0.1','footsteps_run',.9)])
shot('L17.w3-0.1','WS','The wind throws her back',fr([-2.5,3.9,PZ],19,38,14,3.2,sx=.5,sy=.50),light='storm',wind=1,actors=[A('etta',[.5,0,PZ],90,a('L17.w3-0.1','brace','scared',None),a('L17.w4+0.02','blown','shocked',None,to=[-3.4,0,PZ+.5],dur=.62,glide=True,yaw=90),wear=NOCAPE)],props=[P('drift',(-6.6,0,PZ-.6))],dust=[dict(at='L17.w4+0.6',pos=[-5.2,0,PZ+1],k=.5)],sfx=[x('L17.w4','whip_snow',1),x('L17.w4+0.58','tumble',1)])
shot('L17.w8-0.1','MCU','Faster, the only answer she knows',FOL(fr([-4.6,3.6,PZ],6.0,34,42,3.0,sx=.47,sy=.46),12.6,'L17.w8-0.1',1.575),light='storm',wind=1,actors=[A('etta',[-4.6,0,PZ],90,a('L17.w8-0.1','run','angry',None,to=[8.3,0,PZ],dur=1.575),wear=NOCAPE)],props=[],captionY=.76,sfx=[x('L17.w8-0.08','footsteps_run',1)])
shot('L17.w11-0.1','MS','The wind takes the thing she trusts most',fr([-1.1,4.3,PZ],12.2,36,34,3.4,sx=.5,sy=.48),light='storm',wind=1,actors=[A('etta',[.3,0,PZ],60,a('L17.w11-0.1','brace','angry',None),a('L17.w12+0.18','reach','shocked',[-8,8.5,PZ+9],yaw=-10),wear=dict(cape=False,watch=[['L17.w11-0.1',True],['L17.w12',False]]))],
  props=[P('stopwatch',id='sw',on=['L17.w12','L18'],scale=1.25,path=[['L17.w12',[.9,3.4,PZ+1.3],0],['L17.w12+0.7',[-2.6,7.4,PZ+3.2],0,'out'],['L17.w12+1.25',[-9,11,PZ+3],0,'in']],rot=[['L17.w12',[0,0,0]],['L17.w12+1.25',[30,50,620],'linear']])],sfx=[x('L17.w12','watch_snap',1),x('L17.w12+0.1','whip_snow',.8)])
shot('L18-0.2','MCU','Her voice does not reach either',fr([-.9,3.6,PZ],7.2,34,36,3.1,sx=.5,sy=.46),light='storm',wind=1,actors=[A('etta',[-1.35,0,PZ+.15],80,a('L18-0.2','cling','yell',[40,5,0]),wear=BARE)],props=[POLE(.35)])
shot('L18.e+0.04','WS','The lamp stays where it is',cam([0,3.8,0],[-1.4,6.6,-30],48),light='storm',wind=1,actors=[A('etta',[-2.6,0,PZ],120,a('L18.e+0.04','cling','scared',[15,6,-90]),wear=BARE)],props=[POLE(-1.2),LAMP()],lampGlow=3.4,lampK=2.4)
# ---------------------------------------------------------------- the wind stops
LEE=lambda k,x1=3.0,z=(-40,16),y=12: dict(x=[-60,x1],z=list(z),y=y,soft=2.0,k=k)
STEP=[['L19-0.15',14],['L19.w2',10],['L19.w5+0.1',-2,'out'],['L19.e+0.5',-3,'out']]
shot('L19-0.15','WS','One huge foot goes over the ankle-high fence, without a sound',move(cam([-14,8.2,36],[3.2,11.5,-11],56),'shake','his foot lands',None,'L19.w5+0.18',.35),light='lee',wind=1,lee=LEE([['L19.w6',0],['L19.w6+0.3',.55]]),
  mountains=[M(1,[[q[0],[13.2,0,q[1]],*q[2:]] for q in STEP],yaw=180,mv=0,look='etta',lift=[['L19-0.15',1],['L19.w3',5],['L19.w5',4],['L19.w5+0.22',0]],
    feet=dict(L=[['L19-0.15',[0,0,2,0]],['L19.w2-0.12',[0,0,-3,0]],['L19.w3',[0,7.5,4,-10]],['L19.w5-0.1',[0,8.0,9,6]],['L19.w5+0.18',[0,0,11,0],'in'],['L19.e+0.5',[0,0,10,0]]],R=[['L19-0.15',[0,0,4]],['L19.w2',[0,0,0]],['L19.w5+0.1',[0,0,-12],'out'],['L19.e+0.5',[0,0,-13],'out']]))],
  actors=[A('etta',[-5.6,0,PZ],80,a('L19-0.15','cling','scared',[40,5,-40]),a('L19.w2','cling','shocked',[8,12,-4]),wear=BARE)],props=[P('pole',(-3.9,0,PZ),params=dict(wind=[['L19.w6',1],['L19.w6+0.4',.4]])),SHUT],dust=[dict(at='L19.w5+0.30',pos=[9.5,-.6,-9],k=.35)],sfx=[x('L19.w5+0.18','giant_step_soft',1)])
shot('L19.w7-0.12','MCU','Her braid drops, flakes fall straight down',fr([-5.3,3.6,PZ],6.4,34,34,3.3,sx=.5,sy=.45),light='lee',wind=1,lee=LEE([['L19.w7-0.12',.35],['L19.w9+0.12',1]]),
  mountains=[],actors=[A('etta',[-5.6,0,PZ],78,a('L19.w7-0.12','cling','scared',None),a('L19.w9+0.05','timid','shocked',[-1,9,-6],yaw=48),gust=[['L19.w7-0.12',.95],['L19.w9-0.05',.8],['L19.w9+0.28',0]],wear=BARE)],props=[P('pole',(-3.9,0,PZ),params=dict(wind=[['L19.w9-0.05',.8],['L19.w9+0.3',0]]))],sfx=[x('L19.w9+0.1','gust_stop',1)])
shot('L19.e+0.62','WS','Who it is: he looks down at her while the storm races over his head',noBlink=True,c=cam([-34,2,-3],[2.0,14.2,-19.5],58),light='lee',wind=1,lee=LEE(1,3,(-40,14),20),
  mountains=[M(1,[13.2,0,-17],yaw=180,turn=84,pitch=9,look='etta',lid=.18,smile=.3,brow=.35)],actors=[A('etta',[-7.6,0,PZ],70,a('L19.e+0.62','look_up','shocked','m1'),wear=BARE)],props=[],sfx=[x('L19.e+0.7','breath_giant',.6)])
shot('L20.w2-0.1','WS','The same walk again, and now we see what was flying over her',WCAM,light='snowlast',wind=1,bright=4.6,puff=.12,plume=1.2,fogK=.3,lee=CALM(30,57),gale=dict(wall=31.5,top=58,x=[-70,75],y=[0,96],z=[-138,-104],n=520,k=1),sfx=[x('L20-0.1','gust',.7)],**WALK('L20.w2-0.1','L20.w8',4.6,frost=1,step='L20.w4'))
shot('L20.w7-0.05','WS','His other side: white, and nobody ever saw it',cam([62,8,34],[17,18.5,-14],44),light='storm',wind=1,puff=.18,fogK=.3,expK=1.12,mountains=[M(1,[14,0,-14],frost=1,turn=6,browA=-.3,lid=[['L20.w7-0.05',.35],['L20.w9',.62]],look=[0,2,-10],smile=.1)],actors=[],sfx=[x('L20.w7-0.05','gust',.9)])
shot('L20.w11-0.12','MS','She understands',fr([-.6,3.6,-14.4],8.0,36,30,3.2,sx=.5,sy=.46),light='lee',wind=1,lee=LEE(1,6),mountains=[M(1,[14.6,0,-20],look='etta')],actors=[A('etta',[-1.0,0,-14.2],66,a('L20.w11-0.12','timid','sad',[8,14,-8]),wear=BARE)])
# ---------------------------------------------------------------- you cannot run behind a mountain
WALL=[M(2,[-20,0,-74],yaw=90),M(8,[22,0,-84],yaw=90),M(6,[60,0,-80],yaw=90)]
BEHIND=dict(x=[-60,60],z=[-52,30],y=44,soft=2.5,k=1)
shot('L21-0.1','MS','The fastest girl runs, and the slowest heel in the world is in her way',fr([6.2,4.2,-11],14.4,38,-6,3.6,sx=.5,sy=.52),light='lee',wind=1,lee=BEHIND,
  mountains=[M(1,[18,0,-19],yaw=90,feet=dict(R=[0,0,-1.5]))]+WALL,actors=[A('etta',[2.9,0,-11],90,a('L21-0.1','stand','angry',[30,6,-11]),a('L21.w1-0.05','run','yell',None,to=[7.6,0,-11],dur=.36),a('L21.w3+0.02','blown','shocked',None,to=[6.7,0,-11],dur=.26,glide=True,yaw=90),a('L21.w6','stand','deadpan',None),a('L21.w6+0.25','stand','deadpan','cam',yaw=38),wear=dict(cape=False,watch=False,snow=[['L21-0.1',False],['L21.w5',True]]))],dust=[dict(at='L21.w3',pos=[8.6,0,-11],k=.3),dict(at='L21.w5',pos=[6.4,0,-10.8],k=.3)],
  sfx=[x('L21.w1','footsteps_run',.7),x('L21.w3','tumble',1),x('L21.w5','whip_snow',.7)])
shot('L21.w7-0.12','WS','One step. Wait. The fastest girl walks',fr([8.7,8.9,-11],24,42,-8,3.4,sx=.5,sy=.52),light='lee',wind=1,lee=BEHIND,
  mountains=[M(1,[['L21.w7-0.12',[18,0,-19]],['L21.w8',[18,0,-19]],['L21.w10',[21.4,0,-19],'inout']],yaw=90,mv=0,look=[60,5,-40],feet=dict(R=[['L21.w7-0.12',[0,0,-1.5]],['L21.w8-0.05',[0,0,-1.5]],['L21.w9',[0,3.6,-1.5,-9]],['L21.w10-0.02',[0,0,-1.5,0],'in']]))]+WALL,actors=[A('etta',[4.2,0,-11],80,a('L21.w7-0.12','stand','neutral','m1',yaw=80),a('L21.w10+0.05','walk','neutral','m1',to=[7.6,0,-11],dur=.55),a('L21.w12+0.12','stand','neutral','m1',yaw=70),a('L21.w13+0.1','stand','relieved','m1',yaw=48),wear=BARE)],dust=[dict(at='L21.w10-0.02',pos=[19,0,-7],k=1.0)],
  sfx=[x('L21.w10-0.02','giant_step',.9),x('L21.w10+0.2','snow_step',.7),x('L21.w12','snow_step',.7)])
# ---------------------------------------------------------------- the count
PX,PZ2=-14,-46
PIT=lambda: P('pit',(PX,0,PZ2))
TOES=[M(1,[PX+29,0,PZ2-15],look='crumb',yaw=-20),M(9,[PX-4.3,2.3,PZ2-9.6],look='crumb',yaw=4),M(8,[PX-3,0,PZ2-52],look='crumb')]
QUIET=dict(x=[-120,60],z=[-90,10],y=26,soft=3,k=1); NIGHT=dict(light='lee',wind=1,lee=QUIET)
shot('L22-0.1','MCU','She has to be slow enough to hear it',fr([-1.4,3.7,-30],6.0,34,36,3.5,sx=.5,sy=.45),mountains=[M(1,[17,0,-40],yaw=90)],actors=[A('etta',[-1.4,0,-30],58,a('L22-0.1','listen','neutral',[20,4,-20]),a('L22.w4','listen','shocked',[20,4,-16]),wear=BARE)],**NIGHT)
CR=[PX,0,PZ2]
def CRUMB(*acts,yaw=0,**k): return A('crumb',CR,yaw,*acts,hold=k.pop('hold',dict(R='lantern',L='capehand')),wear=dict(belt=False,snow=True),**k)
EP=[PX+4.8,0,PZ2+1.4]
shot('L22.w6-0.12','WS','There she is: chest-deep, in the light of one lamp',cam([PX-1,8.8,PZ2+25],[PX+1.1,5.0,PZ2],40),mountains=TOES,props=[PIT()],lampI=3.2,actors=[CRUMB(a('L22.w6-0.12','lampup','neutral',[PX-9,4,PZ2+9]),yaw=-14),A('etta',[PX+2.6,0,PZ2+11.8],196,a('L22.w6-0.12','stand','shocked','crumb'),wear=BARE)],**NIGHT)
shot('L23-0.12','MS','She counts toes with the lamp',fr([PX-1.75,4.4,PZ2],11.2,36,-2,5.8,sx=.5,sy=.44),mountains=TOES,props=[PIT()],lampI=2.2,actors=[CRUMB(a('L23-0.12','lampup','neutral',[PX-12,12,PZ2+2],yaw=-20),a('L23.w1-0.1','lampup','neutral',[PX-7,4.6,PZ2+1],yaw=-52))],**NIGHT)
shot('L23.w2-0.1','MS','Nobody here: the same picture as S58 later, only the place beside her is empty',fr([PX+1.55,3.8,PZ2+.5],9.4,36,4,5.8,sx=.5,sy=.49),mountains=TOES,props=[PIT()],lampI=3.0,actors=[CRUMB(a('L23.w2-0.1','lampup','worried',[EP[0],3.7,PZ2+3.4],yaw=30),a('L23.w3+0.15','lampup','sad',[EP[0],2.2,PZ2+3.4],yaw=30),yaw=16)],**NIGHT)
shot('L23.w5-0.12','CU','She starts again. She will not come in at nine',fr([PX,4.1,PZ2],5.0,32,4,5.0,sx=.5,sy=.44),mountains=TOES,props=[PIT()],lampI=2.0,actors=[CRUMB(a('L23.w5-0.12','lampup','sad',[PX-12,4.5,PZ2+8],yaw=-22),a('L23.w6-0.1','lampup','worried',[PX+2,4.5,PZ2+16],yaw=4))],**NIGHT)
WARM=P('lantern',(EP[0]-5.2,8.6,EP[2]+3.0),id='warm',scale=1)
shot('L24-0.12','CU','She hears who is being waited for',fr([EP[0],3.6,EP[2]],4.6,32,-48,3.9,sx=.5,sy=.44),mountains=TOES,props=[PIT(),WARM],lampI=2.0,lampGlow=0,actors=[A('etta',EP,-92,a('L24-0.12','timid','worried',[PX,4.0,PZ2+2]),a('L24.w2','timid','sad',[PX,3,PZ2+2]),wear=BARE)],**NIGHT)
shot('L24.w3-0.15','INSERT','The red cape in the old hand',fr([PX+1.5,2.2,PZ2+.7],4.6,32,16,4.2,sx=.5,sy=.42),props=[PIT()],lampI=1.6,actors=[CRUMB(a('L24.w3-0.15','lampup','neutral',[PX-12,4,PZ2+8],yaw=0))],**NIGHT)
shot('L25-0.35','MS','She answers the register',fr([EP[0],3.4,EP[2]],6.6,34,-42,4.0,sx=.5,sy=.46),mountains=TOES,props=[PIT(),WARM],lampI=2.2,lampGlow=0,actors=[A('etta',EP,-84,a('L25-0.35','timid','worried',[PX,4.0,PZ2+2]),a('L25-0.12','halfup','worried',[PX,4.0,PZ2+2]),wear=BARE)],**NIGHT)
R='L25.e+0.4'
C3=fr([-17.95,3.9,2],15,36,-13,4.6,sx=.5,sy=.42); C3b=fr([-14.75,3.75,5.2],7.2,36,-6,3.9,sx=.56,sy=.45)
shot(R,'MS','The second shot again, but now the look goes on: the tenth was always a girl',move(C3,'follow','from the small stroke to the girl it stands for',dict(pos=C3b['pos'],look=C3b['look'],fov=36),R+'+0.62',.42),light='snowgold',wind=.12,actors=[A('crumb',[-15.7,0,2.75],-8,a(R,'chalkside','neutral',[-19.2,5,1]),a(R+'+0.12','chalkside','smug','etta'),a(R+'+0.95','chalkside','grin','etta')),A('etta',[-14.5,0,5.6],72,a(R,'arms_crossed','deadpan',[-6,4,14]))],props=[OPEN,P('board',(-19.5,4.9,1.16),params=dict(n=9,small=[[R+'+0.14',0],[R+'+0.34',1]]))],noCaption=True,noBlink=True,sfx=[x(R+'+0.14','chalk_short',1)])
TOE_=[EP[0],4.0,EP[2]]
shot('L26-0.35','CU','She lowers the lamp. She knew the name all along',fr([PX+.1,4.1,PZ2],5.0,32,30,4.5,sx=.5,sy=.44),mountains=TOES,props=[PIT()],lampI=2.0,actors=[CRUMB(a('L26-0.35','lampup','shocked',TOE_,yaw=52),a('L26-0.12','lamplow','relieved',TOE_,yaw=60),a('L26.w3','lamplow','happy',TOE_,yaw=60),yaw=40)],**NIGHT)
E2=[PX+3.3,0,PZ2+.6]
GND=P('lantern',(PX-3.0,3.0,PZ2+3.2),id='gnd',scale=1)
shot('L26.w4-0.12','MS','She shakes the lost cape open',fr([PX+1.3,3.9,PZ2+.4],8.4,36,-6,6.8,sx=.5,sy=.46),mountains=TOES,props=[PIT(),GND],lampI=2.4,
  actors=[A('crumb',CR,54,a('L26.w4-0.12','hold_forward','happy','etta'),hold='capeopen',wear=dict(belt=False,snow=True)),A('etta',E2,-50,a('L26.w4-0.12','timid','worried',[PX+1.2,3.4,PZ2+1]),a('L26.w5','timid','shocked',[PX+1.2,3.4,PZ2+1]),wear=BARE)],sfx=[x('L26.w4-0.05','cloth_flap',.9)],**NIGHT)
shot('L26.w7-0.08','MCU','It swings round her and settles where it belongs',fr([PX+1.75,3.7,PZ2+.5],7.7,36,4,5.6,sx=.5,sy=.50),mountains=TOES,props=[PIT(),GND],lampI=2.4,
  actors=[A('crumb',CR,8,a('L26.w7-0.08','armround','smug',[PX+2.2,4.4,PZ2+9]),wear=dict(belt=False,snow=True)),A('etta',E2,-12,a('L26.w7-0.08','timid','worried',[PX+1.2,4.2,PZ2+5]),a('L26.w7+0.28','timid','happy',[PX+1.2,4.2,PZ2+5]),gust=[['L26.w7-0.08',1],['L26.w7+0.06',.95],['L26.e-0.05',0]],wear=dict(watch=False))],sfx=[x('L26.w7','cloth_flap',.6)],**NIGHT)
# ---------------------------------------------------------------- home, slowly
shot('L27-0.1','WS','The walk again, now with two',cam([-.4,1.7,4],[1.6,8.6,-30],48),light='lee',wind=1,lee=dict(x=[-60,3.2],z=[-80,8],y=17,soft=2,k=1),
  mountains=[M(1,go('L27-0.1',[14.6,0,-36],'L27.w4',[14.6,0,-32.5]),look='crumb',phase=land(go('L27-0.1',[0,0,-36],'L27.w4',[0,0,-32.5]),'L27+0.5','R'),frost=1),M(2,go('L27-0.1',[13,0,-86],'L27.w4',[13,0,-83]),look='crumb',frost=1)],
  actors=[A('crumb',[-3.6,0,-19.2],0,a('L27-0.1','armsh','happy','etta',to=[-3.6,0,-17.4],dur=1.6),hold=dict(R='lantern'),wear=dict(belt=False)),A('etta',[-.45,0,-18.6],0,a('L27-0.1','walk','happy',[1.5,5,8],to=[-.45,0,-16.8],dur=1.6),wear=dict(watch=False))],lampI=2.2,sfx=[x('L27+0.55','giant_step',.7)])
shot('L27.w3-0.12','MS','Her worst time, her best face',fr([-1.75,3.4,-17],8.8,36,-2,3.3,sx=.5,sy=.45),light='lee',wind=1,lee=dict(x=[-60,8],z=[-50,8],y=17,soft=2,k=1),mountains=[M(1,go('L27.w3-0.12',[16,0,-34],'L28',[16,0,-30.5]),phase=.1,frost=1)],
  actors=[A('crumb',[-3.6,0,-18],6,a('L27.w3-0.12','armsh','happy',None,to=[-3.6,0,-15.4],dur=2.4),hold=dict(R='lantern'),wear=dict(belt=False)),A('etta',[-.45,0,-17.6],-4,a('L27.w3-0.12','walk','deadpan','cam',to=[-.45,0,-15.0],dur=2.4),a('L27.w5+0.15','walk','grin','cam',to=[-.45,0,-15.0],dur=1.5),wear=dict(watch=False))],lampI=1.6,sfx=[x('L27.w4','snow_step',.7),x('L27.e+0.2','snow_step',.7)])
# ---------------------------------------------------------------- button
shot('L28-0.15','MS','The pat from the beginning, and this time it is meant kindly',fr([-1.2,3.2,20],9.6,36,2,3.5,sx=.5,sy=.44),light='snownight',wind=.75,lee=dict(x=[-60,30],z=[4,60],y=40,soft=2,k=1),
  mountains=[M(1,[17.4,0,8],look='crumb',frost=1)],actors=[A('crumb',[-2.9,0,19.6],58,a('L28-0.15','pat','happy','etta'),a('L28.w3','pat','smug','etta'),hold='crook'),A('etta',[.25,0,20.2],-14,a('L28-0.15','timid','neutral','crumb'),a('L28.w3-0.05','timid','deadpan','cam'),wear=dict(watch=False))],props=[SHUT],sfx=[x('L28.w1','pat',.8)])
shot('L28.w4-0.12','WS','Behind her back the step from before again, homewards this time',cam([-14,8.2,36],[3.2,11.0,-11],56),light='lee',wind=.9,lee=dict(x=[-60,40],z=[-20,80],y=70,soft=3,k=1),
  mountains=[M(1,[['L28.w4-0.12',[9.4,0,-15]],['L28.w5',[9.4,0,-15]],['L28.e+0.1',[9.4,0,-7],'inout']],look='cam',frost=1,browA=-.2,brow=.9,smile=.2,mv=0,lift=[['L28.w4-0.12',0],['L28.w6',4.6],['L28.w9',4.6],['L28.e+0.1',0]],feet=dict(R=[['L28.w4-0.12',[0,0,1]],['L28.w4+0.25',[0,0,1]],['L28.w6',[0,7.4,6,-10]],['L28.w9',[0,7.6,11,6]],['L28.e+0.1',[0,0,13,0],'in']],L=[['L28.w5',[0,0,1]],['L28.e+0.1',[0,0,-7]]]))],
  actors=[A('crumb',[-9.9,0,15.0],-10,a('L28.w4-0.12','idle_talk','smug','cam'),hold=dict(R='crook')),A('etta',[-6.6,0,13.2],150,a('L28.w4-0.12','stand','deadpan',[3,7,-6]),a('L28.w6','timid','shocked',[3,8,-4]),wear=dict(watch=False))],props=[SHUT],noBlink=True,dust=[dict(at='L28.e+0.1',pos=[2.7,0,10],k=1.1)],sfx=[x('L28.w5','creak_giant',.7),x('L28.e+0.1','giant_step_soft',.8)])
shot('L29-0.35','WS','The first word a mountain ever said',cam([-12,3,52],[6.6,15.4,10],56),light='snownight',wind=.8,lee=dict(x=[-60,24],z=[0,70],y=20,soft=3,k=1),
  mountains=[M(1,[11,0,4],look='etta',frost=1,turn=-14,pitch=[['L29-0.35',4],['L29+0.15',14]],crouch=[['L29-0.35',0],['L29+0.15',.18]],brow=[['L29-0.35',0],['L29',.9]],o=[['L29-0.1',0],['L29+0.1',.8],['L29.e-0.25',.75],['L29.e',0]],lid=.1,smile=.3)],
  actors=[A('etta',[-3.4,0,26],160,a('L29-0.35','stand','shocked','m1'),wear=dict(watch=False))],props=[SHUT],noBlink=True,sfx=[x('L29-0.3','creak_giant',.5)])
INNO=dict(m1=dict(gaze=[-.8,.95]),m8=dict(gaze=[.9,.7]),m6=dict(gaze=[.8,.8]),m3=dict(gaze=[-.7,.9]),m2=dict(gaze=[.9,.6]),m4=dict(gaze=[0,1]),m5=dict(gaze=[.6,.9]),m7=dict(gaze=[-.9,.8]),m9=dict(gaze=[-.5,1]))
STAND=[(3,-31.5,30,26,.78),(6,-14.8,30,24,.80),(8,4,30,22,.78),(1,26.2,30,27,.9),(7,-24,9,52,.58),(2,-8.5,9,50,.62),(4,8.4,9,50,.60),(5,22.6,9,52,.52),(9,1,0,86,.40)]
def ROWS(): return [M(i,[X,y,z],s=s,smile=.8,brow=.8,**INNO[f'm{i}']) for i,X,y,z,s in STAND]
HOMEL=dict(x=[-120,46],z=[16,190],y=22,soft=3,k=1)
shot('L30-0.12','WS','Nine innocent faces and a small one',cam([-3,4.6,172],[-1,14.2,88],54),light='snownight',fogK=.35,puff=.4,wind=.3,captionY=.835,lee=HOMEL,lampI=2.6,
  mountains=ROWS(),actors=[A('crumb',[-5.0,0,146],0,a('L30-0.12','lampwalk','neutral','cam',to=[-5.0,0,152],dur=3.4),hold=dict(R='lantern'),wear=dict(belt=False)),A('etta',[-.8,0,145],-6,a('L30-0.12','hips','neutral',[-4,30,170]),a('L30.w4','hips','smug',[-14,24,170]),wear=dict(watch=False))],props=[P('stands')],sfx=[x('L30.w1','snow_step',.6),x('L30.w4','snow_step',.6)])
shot('L30.w9-0.12','CU','Only we see it: maybe she knows',fr([-5.0,4.0,152],5.2,32,-3,3.7,sx=.5,sy=.44),light='snownight',fogK=.35,puff=.4,wind=.6,lee=HOMEL,lampI=2.0,
  mountains=ROWS(),actors=[A('crumb',[-5.0,0,152],0,a('L30.w9-0.12','lampup','neutral','cam'),a('L30.w12-0.02','lampup','smug','cam'),hold=dict(R='lantern'),wear=dict(belt=False)),A('etta',[-2.0,0,145],-14,a('L30.w9-0.12','hips','smug','cam'),wear=dict(watch=False))],props=[P('stands')],sfx=[x('L30.e+0.5','bell_small',.7)])
# the big moments keep a minimum length in seconds, whatever the voice does: raise the pause of the line if one is SHORT
HOLD={'L02-0.12':1.7,'L09.e+0.7':.95,'L19-0.15':1.8,'L19.e+0.62':1.15,'L20.w2-0.1':1.0,'L20.w7-0.05':1.1,R:1.5,'L26.w4-0.12':.55,'L26.w7-0.08':.9,'L28.w4-0.12':1.8}
for q,n in zip(S,S[1:]):
    d=EPI.at(n['at'])-EPI.at(q['at'])
    if q['at'] in HOLD and d<HOLD[q['at']]-.02: print('SHORT',q['id'],q['at'],round(d,2),'wanted',HOLD[q['at']])
if EPI.at('L02.w4')-EPI.at('L02.w2')<.75: print('SHORT tenth stroke')
doc=dict(heights=dict(etta=4.6,crumb=4.95,man=5.7),captions=dict(keywords=['nine','mountains','ten','etta','biscuit','wind','barn','left','fastest','wait','name','lumps','eleven','number','one','ankles','lamp','moving','stopwatch','stopped','never','behind','counting','waiting','worst','lost','shhh','gate']),shots=S)
json.dump(doc,open(OUT,'w'),indent=1); print(len(S),'shots ->',os.path.normpath(OUT))
