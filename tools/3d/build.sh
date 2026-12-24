#!/bin/bash
# Rebuild 3d/index.html and 3d/show.js from tools/3d/src and the live game's index.html.  Usage: tools/3d/build.sh [build number]
cd "$(dirname "$0")/src" && cat a-core.js b-stage.js b2-people.js b3-marley.js b4-play.js b5-pics.js b6-host.js b7-party.js b8-rest.js c-play.js c2-duel.js c3-shot.js d-show.js > ../../../3d/show.js && cat reveal/gift-a.js reveal/gift-b.js reveal/gift-c.js > ../../../3d/gift.js && cp people.js dog.js ../../../3d/ && python3 build_page.py "$1"
