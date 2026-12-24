#!/bin/bash
# the piano on its own page
cd "$(dirname "$0")" && cp ../src/games/*.js ../../../3d/games/ && sed 's#court-test.html#piano-test.html#' ct.mjs > pt.mjs && timeout 170 node pt.mjs "$@"
