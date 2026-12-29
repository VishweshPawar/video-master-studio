#!/bin/bash
# direct/motion.sh <tag> S01:8 S23:8 ... : N evenly spaced stills over each shot (or T0-T1:N seconds) -> stills/<tag>.jpg, 8 per row
cd "$(dirname "$0")"; T=$1; shift; rm -rf stills/$T; mkdir -p stills/$T
TS=$(node lint_shots.mjs ${EP:-shorter} --json 2>/dev/null | tail -1 | node -e "const r=JSON.parse(require('fs').readFileSync(0)).rows,o=[];for(const a of process.argv.slice(1)){const [i,n]=a.split(':');const s=r.find(x=>x.id===i);let a0,a1;if(s){a0=+s.t;a1=a0+ +s.len}else[a0,a1]=i.split('-').map(Number);const N=+n||8;for(let k=0;k<N;k++)o.push((a0+(a1-a0)*(k+.3)/N).toFixed(3))}console.log(o.join())" -- "$@")
(cd ../engine; flock ${LOCK:-/tmp/render.lock} nice -n 10 node render.mjs --ep ../episodes/${EP:-shorter} --stills $TS --scale ${SC:-0.4} --out ../direct/stills/$T 2>&1 | grep -iE "error|unknown" | cut -c1-300)
python3 sheet.py stills/$T stills/$T.jpg 8 '*.jpg'
