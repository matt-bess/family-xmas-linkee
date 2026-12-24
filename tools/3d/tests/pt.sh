#!/bin/bash
# look at the piano. pt.sh out "js" [w h]
cp /home/claude/v3/src/games/*.js /home/claude/v3/games/; cd /home/claude/rig; sed 's#court-test.html#piano-test.html#' ct.mjs > pt.mjs; timeout 170 node pt.mjs "$@"
