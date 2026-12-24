#!/bin/bash
# run several tests one after another.  usage: runq.sh w80 w86 w88 > /tmp/q.log
cd "$(dirname "$0")"; mkdir -p out
for t in "$@"; do echo "== $t $(date +%T)"; (timeout 420 node $t.mjs 2>&1 | tail -30); done; echo "== finished $(date +%T)"
