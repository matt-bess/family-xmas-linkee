#!/bin/bash
# copy the games' sources over and look at the court. ct.sh out "js" [w h]
cp /home/claude/v3/src/games/*.js /home/claude/v3/games/; cd /home/claude/rig; timeout 170 node ct.mjs "$@"
