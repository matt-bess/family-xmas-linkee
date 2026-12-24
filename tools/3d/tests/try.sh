#!/bin/bash
# try.sh golf: a copy of Linkee and the side games with a switched-off game put in, somewhere else, so the pages in 3d/ stay as they'll be published.
# Then:  LKROOT=/home/claude/try3d node g.mjs gs-golf.js
set -e; cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; R=$PWD; D=${2:-/home/claude/try3d}; mkdir -p "$D"
for f in "$R"/3d/*; do b=$(basename "$f"); case $b in index.html|games|games.html|games-demo.html|demo-games.js) ;; *) ln -sfn "$f" "$D/$b";; esac; done
for f in tools/3d/src/games/*.js; do node --input-type=module --check < $f || { echo "a mistake in $f"; exit 1; }; done
rm -f "$D/index.html"; (cd tools/3d/src; LKOUT="$D" TRY=$1 python3 build_page.py 20261224-99); TRY=$1 python3 tools/3d/src/games/build_games.py 20261224-99 "$D"
