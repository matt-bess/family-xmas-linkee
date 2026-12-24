#!/bin/bash
# build the games, then run something on them. g.sh tag "js" [query] [w h]
python3 /home/claude/v3/src/games/build_games.py test-$(date +%s) > /dev/null && cd /home/claude/rig && timeout ${LIM:-280} node g.mjs "$@"
