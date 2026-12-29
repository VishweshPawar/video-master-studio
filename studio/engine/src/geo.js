import * as THREE from 'three';
import {mat} from './mat.js';
const _c=new THREE.Color();
export const lin=(c)=>{_c.set(c);return [_c.r,_c.g,_c.b]}; // three converts sRGB hex -> linear working space
// ---- primitive shapes: {p,n,u,i}
export function chamferBox(w,h,d,b=.05,uvS=1,segY=1){
  const x=w/2,y=h/2,z=d/2; b=Math.min(b,x*.49,y*.49,z*.49); const P=[],N=[],U=[],I=[];
  const faces=[[0,1,2,1],[0,1,2,-1],[1,2,0,1],[1,2,0,-1],[2,0,1,1],[2,0,1,-1]]; const half=[x,y,z];
  const vid={};
  for(const [a,bb,c,s] of faces){ // face plane axis c, sign s; tangent axes a,bb
    const seg=(axis)=>axis===1?segY:1; const na=seg(a),nb=seg(bb); const base=P.length/3;
    for(let j=0;j<=nb;j++)for(let i=0;i<=na;i++){ const v=[0,0,0]; v[a]=(half[a]-b)*(2*i/na-1); v[bb]=(half[bb]-b)*(2*j/nb-1); v[c]=half[c]*s; const n=[0,0,0]; n[c]=s; P.push(...v);N.push(...n);
      let uu,vv; if(c===0){uu=v[2]*-s;vv=v[1]}else if(c===1){uu=v[0];vv=-v[2]*s}else{uu=v[0]*s;vv=v[1]} U.push(uu/uvS+.5*0,vv/uvS);
      const key=(ii,jj)=>`${c}${s}:${v[0]>0?1:0}${v[1]>0?1:0}${v[2]>0?1:0}`; }
    const W=na+1; for(let j=0;j<nb;j++)for(let i=0;i<na;i++){ const q=base+j*W+i; if(s>0)I.push(q,q+1,q+W+1,q,q+W+1,q+W); else I.push(q,q+W+1,q+1,q,q+W,q+W+1); }
    vid[c+'_'+s]={base,na,nb,a,bb};
  }
  // bevel strips: share the face vertices (smooth normals across the bevel)
  const at=(c,s,sa,sb,ka)=>{ const f=vid[c+'_'+s]; const i=sa>0?f.na:0,j=sb>0?f.nb:0; return f.base+j*(f.na+1)+i; };
  const vert=(c,s,coord)=>{ const f=vid[c+'_'+s]; const i=coord[f.a],j=coord[f.bb]; return f.base+j*(f.na+1)+i; };
  const tri=(A,B,C)=>{ // orient outward
    const g=k=>[P[k*3],P[k*3+1],P[k*3+2]]; const a=g(A),b2=g(B),c2=g(C); const e1=[b2[0]-a[0],b2[1]-a[1],b2[2]-a[2]],e2=[c2[0]-a[0],c2[1]-a[1],c2[2]-a[2]];
    const nx=e1[1]*e2[2]-e1[2]*e2[1],ny=e1[2]*e2[0]-e1[0]*e2[2],nz=e1[0]*e2[1]-e1[1]*e2[0]; if(nx*(a[0]+b2[0]+c2[0])+ny*(a[1]+b2[1]+c2[1])+nz*(a[2]+b2[2]+c2[2])>=0) I.push(A,B,C); else I.push(A,C,B); };
  for(let c1=0;c1<3;c1++)for(let c2=c1+1;c2<3;c2++){ const c3=3-c1-c2; const n3=c3===1?segY:1; for(const s1 of [-1,1])for(const s2 of [-1,1])for(let k=0;k<n3;k++){
      const f1=vid[c1+'_'+s1],f2=vid[c2+'_'+s2]; const mk=(f,cc,ss,k3)=>{const co=[0,0,0]; co[c3]=k3; const other=cc===c1?c2:c1; const os=cc===c1?s2:s1; const nO=other===1?segY:1; co[other]=os>0?nO:0; return vert(cc,ss,co)};
      const a=mk(f1,c1,s1,k),b1=mk(f1,c1,s1,k+1),c=mk(f2,c2,s2,k),d1=mk(f2,c2,s2,k+1); tri(a,b1,c); tri(b1,d1,c); } }
  for(const sx of [-1,1])for(const sy of [-1,1])for(const sz of [-1,1]){ const co=[sx>0?1:0,sy>0?segY:0,sz>0?1:0]; tri(vert(0,sx,co),vert(1,sy,co),vert(2,sz,co)); }
  return {p:P,n:N,u:U,i:I};
}
export function fromThree(g){ g=g.index?g:g; const i=g.index?Array.from(g.index.array):Array.from({length:g.attributes.position.count},(_,k)=>k); return {p:Array.from(g.attributes.position.array),n:Array.from(g.attributes.normal.array),u:Array.from(g.attributes.uv.array),i}; }
const memo=new Map(); const M=(k,f)=>{if(!memo.has(k))memo.set(k,f());return memo.get(k)};
export const cyl=(rt,rb,h,seg=16,open=false)=>M(`c${rt},${rb},${h},${seg},${open}`,()=>fromThree(new THREE.CylinderGeometry(rt,rb,h,seg,1,open)));
export const sph=(r,a=16,b=12,p0,p1,t0,t1)=>M(`s${[r,a,b,p0,p1,t0,t1]}`,()=>fromThree(new THREE.SphereGeometry(r,a,b,p0,p1,t0,t1)));
export const lathe=(pts,seg=20)=>{ let ar=0; for(let i=0;i<pts.length;i++){const a=pts[i],b=pts[(i+1)%pts.length];ar+=a[0]*b[1]-b[0]*a[1]} if(ar<0)pts=pts.slice().reverse(); // outside always faces out
  return fromThree(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(p[0],p[1])),seg)); };
export const torus=(R,r,a=8,b=20,arc)=>M(`t${[R,r,a,b,arc]}`,()=>fromThree(new THREE.TorusGeometry(R,r,a,b,arc)));
export function flatBox(w,h,d,s=1){ const p=[],n=[],u=[],i=[];for(const [a,b,c,g] of [[0,1,2,1],[0,1,2,-1],[1,2,0,1],[1,2,0,-1],[2,0,1,1],[2,0,1,-1]]){const H=[w/2,h/2,d/2];const q=p.length/3;for(const [i2,j] of [[-1,-1],[1,-1],[1,1],[-1,1]]){const v=[0,0,0];v[a]=H[a]*i2;v[b]=H[b]*j;v[c]=H[c]*g;const nn=[0,0,0];nn[c]=g;p.push(...v);n.push(...nn);u.push((c===0?v[2]*-g:v[0])/s,(c===1?-v[2]*g:v[1])/s)}g>0?i.push(q,q+1,q+2,q,q+2,q+3):i.push(q,q+2,q+1,q,q+3,q+2)}return {p,n,u,i}; }
export const box=(w,h,d,b=.05,s=1)=>M(`b${[w,h,d,b,s]}`,()=>b?chamferBox(w,h,d,b,s):flatBox(w,h,d,s));
export function tube(pts,r,seg=20,rs=8){ return fromThree(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p))),seg,r,rs)); }
export function quad(w,h,s=0){ const u=s?[0,0,w/s,0,w/s,h/s,0,h/s]:[0,0,1,0,1,1,0,1]; return {p:[-w/2,-h/2,0,w/2,-h/2,0,w/2,h/2,0,-w/2,h/2,0],n:[0,0,1,0,0,1,0,0,1,0,0,1],u,i:[0,1,2,0,2,3]}; }
export function poly(verts,uvS=1){ // flat convex polygon(s): list of [x,y,z]; normal from first three
  const a=verts[0],b=verts[1],c=verts[2]; const e1=b.map((v,i)=>v-a[i]),e2=c.map((v,i)=>v-a[i]); let n=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]]; const l=Math.hypot(...n); n=n.map(v=>v/l);
  const l1=Math.hypot(...e1),t=e1.map(v=>v/l1),bt=[n[1]*t[2]-n[2]*t[1],n[2]*t[0]-n[0]*t[2],n[0]*t[1]-n[1]*t[0]];
  const p=[],nn=[],u=[],i=[]; for(const v of verts){p.push(...v);nn.push(...n);const d=v.map((q,k)=>q-a[k]);u.push((d[0]*t[0]+d[1]*t[1]+d[2]*t[2])/uvS,(d[0]*bt[0]+d[1]*bt[1]+d[2]*bt[2])/uvS)} for(let k=1;k<verts.length-1;k++)i.push(0,k,k+1); return {p,n:nn,u,i}; }
export function extrude(shape,depth,uvS=1){ // shape: [[x,y]..] CCW, extruded along z centred
  const s=new THREE.Shape(shape.map(q=>new THREE.Vector2(...q))); const g=new THREE.ExtrudeGeometry(s,{depth,bevelEnabled:false}); g.translate(0,0,-depth/2); const r=fromThree(g); r.u=r.u.map(v=>v/uvS); return r; }

const _m=new THREE.Matrix4(),_q=new THREE.Quaternion(),_e=new THREE.Euler(),_v=new THREE.Vector3(),_s=new THREE.Vector3(),_n=new THREE.Matrix3();
export const TR=(x=0,y=0,z=0,rx=0,ry=0,rz=0,sx=1,sy,sz)=>new THREE.Matrix4().compose(_v.set(x,y,z).clone(),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy??sx,sz??sx));
// ---- batching builder: buckets keyed by material
export class Build{
  constructor(cell=0){this.cell=cell;this.b=new Map();this.stack=[new THREE.Matrix4()];}
  get M(){return this.stack[this.stack.length-1]}
  push(m){this.stack.push(this.M.clone().multiply(m));return this} pop(){this.stack.pop();return this}
  at(m,f){this.push(m);f(this);this.pop();return this}
  add(g,m,color='#ffffff',o={}){ // o: mat (options for mat()), gloss, em, sway, kind, colorFn(x,y,z)
    const mk=o.mat||{}; let ck=o.chunk||''; if(this.cell){const e=(m?_m.copy(this.M).multiply(m):this.M).elements;ck=Math.floor(e[12]/this.cell)+'_'+Math.floor(e[14]/this.cell)} const key=ck+JSON.stringify({...mk,map:mk.map?mk.map.uuid:0}); let B=this.b.get(key); if(!B){B={p:[],n:[],u:[],c:[],a:[],i:[],mat:mk,noShadow:!!o.noShadow,chunk:o.chunk||''};this.b.set(key,B)}
    const W=m?_m.copy(this.M).multiply(m):_m.copy(this.M); _n.getNormalMatrix(W); const base=B.p.length/3; const c=Array.isArray(color)?color:lin(color); const flip=W.determinant()<0; const us=o.uvScale||1,uo=o.uvOff||[0,0];
    const A=[o.gloss??.25,o.em||0,o.sway||0,o.kind||0];
    for(let k=0;k<g.p.length;k+=3){ _v.set(g.p[k],g.p[k+1],g.p[k+2]); const cc=o.colorFn?o.colorFn(_v,c):c; const sw=o.swayFn?o.swayFn(_v):A[2]; _v.applyMatrix4(W); B.p.push(_v.x,_v.y,_v.z); _v.set(g.n[k],g.n[k+1],g.n[k+2]).applyMatrix3(_n).normalize(); B.n.push(_v.x,_v.y,_v.z); B.c.push(cc[0],cc[1],cc[2]); B.a.push(A[0],A[1],sw,A[3]); }
    for(let k=0;k<g.u.length;k+=2)B.u.push(g.u[k]*us+uo[0],g.u[k+1]*us+uo[1]);
    if(flip)for(let k=0;k<g.i.length;k+=3)B.i.push(g.i[k]+base,g.i[k+2]+base,g.i[k+1]+base); else for(const q of g.i)B.i.push(q+base); return this;
  }
  box(x,y,z,w,h,d,color,o={}){ const s=o.uv||1; return this.add(box(+w.toFixed(3),+h.toFixed(3),+d.toFixed(3),o.bevel??.05,s),TR(x,y,z,o.rx||0,o.ry||0,o.rz||0),color,o)}
  // box standing on y
  sbox(x,y,z,w,h,d,color,o={}){return this.box(x,y+h/2,z,w,h,d,color,o)}
  cyl(x,y,z,rt,rb,h,color,o={}){return this.add(cyl(rt,rb,h,o.seg||14),TR(x,y+h/2,z,o.rx||0,o.ry||0,o.rz||0),color,o)}
  sph(x,y,z,r,color,o={}){return this.add(sph(1,o.seg||16,o.segB||12),TR(x,y,z,o.rx||0,o.ry||0,o.rz||0,r*(o.sx||1),r*(o.sy||1),r*(o.sz||1)),color,o)}
  mesh(){ const grp=new THREE.Group(); for(const B of this.b.values()){ if(!B.p.length)continue; const g=geomOf(B); const me=new THREE.Mesh(g,mat(B.mat)); me.userData.noShadow=B.noShadow; me.userData.chunk=B.chunk; if(B.mat.blend)me.renderOrder=5; me.matrixAutoUpdate=false; grp.add(me);} return grp; }
}
export function geomOf(B){ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(B.p,3)); g.setAttribute('normal',new THREE.Float32BufferAttribute(B.n,3)); g.setAttribute('uv',new THREE.Float32BufferAttribute(B.u,2)); g.setAttribute('color',new THREE.Float32BufferAttribute(B.c,3)); g.setAttribute('aux',new THREE.Float32BufferAttribute(B.a,4)); g.setIndex(B.p.length/3>65535?new THREE.Uint32BufferAttribute(B.i,1):new THREE.Uint16BufferAttribute(B.i,1)); return g; }

// tapered, slightly flattened curved lock: from p0 via p1 to p2; w half width at the root, th thickness ratio
export function spike(p0,p1,p2,w,th=.55,tip=.12,side=null){ const n=7,m=8,P=[],N=[],U=[],I=[]; const v=a=>new THREE.Vector3(...a); const c=new THREE.QuadraticBezierCurve3(v(p0),v(p1),v(p2)); const up0=side?v(side):v(p0).normalize(); for(let i=0;i<=n;i++){const k=i/n;const q=c.getPoint(k),t=c.getTangent(k);const s=new THREE.Vector3().crossVectors(t,up0).normalize(),u=new THREE.Vector3().crossVectors(s,t).normalize();const r=w*(tip+(1-tip)*Math.pow(1-k,.62))*(k<.15?.88+.8*k:1);for(let j=0;j<=m;j++){const a=j/m*6.2832,ca=Math.cos(a),sa=Math.sin(a);P.push(q.x+(s.x*ca+u.x*sa*th)*r,q.y+(s.y*ca+u.y*sa*th)*r,q.z+(s.z*ca+u.z*sa*th)*r);const nx=new THREE.Vector3().addScaledVector(s,ca*th).addScaledVector(u,sa).normalize();N.push(nx.x,nx.y,nx.z);U.push(j/m*w*3.2,k*.5)}}
  for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=i*(m+1)+j;I.push(a,a+m+1,a+1,a+1,a+m+1,a+m+2)} const e=P.length/3;const q=c.getPoint(1),t=c.getTangent(1);P.push(q.x+t.x*w*tip,q.y+t.y*w*tip,q.z+t.z*w*tip);N.push(t.x,t.y,t.z);U.push(0,.5);for(let j=0;j<m;j++)I.push(n*(m+1)+j,e,n*(m+1)+j+1); 
  // make sure winding is outward
  const A=v(P.slice(0,3)),B=v(P.slice((m+1)*3,(m+1)*3+3)),C=v(P.slice(3,6));const f=B.sub(A.clone()).cross(C.sub(A));if(f.dot(v(N.slice(0,3)))<0)for(let k=0;k<I.length;k+=3){const z=I[k+1];I[k+1]=I[k+2];I[k+2]=z} return {p:P,n:N,u:U,i:I}; }
