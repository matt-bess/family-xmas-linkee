#!/bin/bash
# Rebuild 3d/index.html and 3d/show.js from tools/3d/src and the live game's index.html.  Usage: tools/3d/build.sh [build number]
cd "$(dirname "$0")/src" && cat a-core.js b-stage.js b2-people.js b3-marley.js c-play.js c2-duel.js d-show.js > ../../../3d/show.js && cp people.js dog.js ../../../3d/ && python3 build_page.py "$1"
