export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x;
export const lerp=(a,b,k)=>a+(b-a)*k;
export const smooth=(x)=>{x=clamp(x);return x*x*(3-2*x)};
export const smoother=(x)=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10)};
export const outCubic=x=>1-Math.pow(1-clamp(x),3);
export const inCubic=x=>Math.pow(clamp(x),3);
export const outBack=(x,s=1.7)=>{x=clamp(x)-1;return x*x*((s+1)*x+s)+1};
// damped spring step response: 0 -> 1 with overshoot, settles ~ at 1
export const spring=(t,f=3.2,z=0.42)=>{if(t<=0)return 0;const w=2*Math.PI*f,wd=w*Math.sqrt(1-z*z);
  return 1-Math.exp(-z*w*t)*(Math.cos(wd*t)+z*w/wd*Math.sin(wd*t))};
export const D=Math.PI/180;
export function rng(seed){let a=(typeof seed==='string'?hashStr(seed):seed)>>>0;return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export function hashStr(s){let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return h>>>0}
export const hash1=(n)=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
// smooth 1D noise -1..1
export const noise1=(x,seed=0)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return(lerp(hash1(i+seed*57.3),hash1(i+1+seed*57.3),u)*2-1)};
export const angDiff=(a,b)=>{let d=(b-a)%360;if(d>180)d-=360;if(d<-180)d+=360;return d};
