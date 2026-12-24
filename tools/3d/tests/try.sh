#!/bin/bash
# try.sh golf: a copy of the side games with a switched-off game put in, somewhere else, so the pages in 3d/ stay as they'll be published.
# Then:  LKROOT=/home/claude/try3d node g.mjs gs-golf.js
set -e; cd "$(dirname "$0")/../../.."; R=$PWD; D=${2:-/home/claude/try3d}; mkdir -p "$D"
for f in "$R"/3d/*; do b=$(basename "$f"); case $b in games|games.html|games-demo.html|demo-games.js) ;; *) ln -sfn "$f" "$D/$b";; esac; done
for f in tools/3d/src/games/*.js; do node --input-type=module --check < $f || { echo "a mistake in $f"; exit 1; }; done
TRY=$1 python3 tools/3d/src/games/build_games.py 20261224-99 "$D"
