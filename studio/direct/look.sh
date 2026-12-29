#!/bin/bash
# direct/look.sh <tag> S01,S02,... : 3 stills per shot at 0.4 size -> stills/<tag>_*.jpg contact sheets (24 stills each)
cd "$(dirname "$0")"; T=$1; IDS=${2:-$(node -e "console.log(JSON.parse(require('fs').readFileSync('../episodes/${EP:-shorter}/shots.json')).shots.map(s=>s.id).join())")}
rm -rf stills/$T; mkdir -p stills/$T; (cd ../engine; flock ${LOCK:-/tmp/render.lock} nice -n 10 node render.mjs --ep ../episodes/${EP:-shorter} --shot $IDS ${TIMINGS:+--timings $TIMINGS} --scale ${SC:-0.4} --out ../direct/stills/$T 2>&1 | grep -vE "tris|404" | cut -c1-900)
python3 - $T <<'P'
import sys,glob,subprocess
t=sys.argv[1]; ids=sorted({f.split('/')[-1][:3] for f in glob.glob(f'stills/{t}/S*.jpg')})
for i in range(0,len(ids),8): subprocess.run(['python3','sheet.py',f'stills/{t}',f'stills/{t}_{i//8+1}.jpg','8']+[x+'_*.jpg' for x in ids[i:i+8]])
P
