#!/bin/bash
# Make the site's pages in 3d/ from the sources in tools/3d/src.
#   tools/3d/build.sh 20261224-17                  Linkee
#   tools/3d/build.sh - 20261224-10                the side games
#   tools/3d/build.sh 20261224-17 20261224-10      both
# Every build needs a new number, higher than the last, so open screens fetch it. publish.sh works the numbers out by itself.
set -e; cd "$(dirname "$0")/src"; D=../../../3d
if [ -n "$1" ] && [ "$1" != - ]; then
  cat a-core.js b-stage.js b2-people.js b3-marley.js b4-play.js b5-pics.js b6-host.js b7-party.js b8-rest.js b9-idle.js b10-odd.js c-play.js c2-duel.js c3-shot.js d-show.js > $D/show.js
  cat reveal/gift-a.js reveal/gift-b.js reveal/gift-c.js > $D/gift.js; cp people.js dog.js $D/
  for f in show gift people dog; do node --input-type=module --check < $D/$f.js; done
  python3 build_page.py "$1"
fi
if [ -n "$2" ] && [ "$2" != - ]; then for f in games/*.js; do node --input-type=module --check < $f || { echo "a mistake in $f"; exit 1; }; done; python3 games/build_games.py "$2"; fi
