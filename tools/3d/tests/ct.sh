#!/bin/bash
# the court on its own page.  usage: ct.sh <args>
cd "$(dirname "$0")" && cp ../src/games/*.js ../../../3d/games/ && timeout 170 node ct.mjs "$@"
