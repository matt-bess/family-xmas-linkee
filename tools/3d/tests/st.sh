#!/bin/bash
# the pub on its own page.  usage: st.sh out "js" [w h]
cd "$(dirname "$0")" && mkdir -p out && cp ../src/games/*.js ../../../3d/games/ && timeout ${LIM:-170} node st.mjs "$@"
