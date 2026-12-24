#!/bin/bash
# shtry.sh [folder]: a copy of the side games with shuffleboard's unfinished games switched on. Then LKROOT=<folder> node g.mjs ...
cd "$(dirname "$0")"; D=${1:-/home/claude/try-sh}; ./try.sh shuffle "$D" | tail -1
python3 - "$D/games.html" <<'E'
import sys,re
p=sys.argv[1];t=open(p,encoding='utf8').read();n=t.count('"id":"shuffle",');assert n==1,n
t=re.sub(r'("id":"shuffle",)("more":\[[^\]]*\],)?',r'\1"more":["star","row","last"],',t);open(p,'w',encoding='utf8').write(t);print('with star, row and last')
E
