#!/bin/bash
# play the side games with pretend phones.  usage: g.sh gs-singles.js (LIM=seconds)
cd "$(dirname "$0")" && python3 ../src/games/build_games.py test-$(date +%s) > /dev/null && timeout ${LIM:-280} node g.mjs "$@"
