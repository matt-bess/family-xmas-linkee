#!/bin/bash
# publish.sh "what's new, in a line": save this window's work, bring in anybody else's, rebuild, check, and put it on the site.
# More than one Claude window works on this game at once. Sources (tools/3d/src and so on) are merged by git; the pages in 3d/ that are made
# from them are simply made again, so they never need merging by hand. The site updates two to five minutes after this finishes.
set -e; cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; MSG="$1"; [ -n "$MSG" ] || { echo 'Say what is new, in a line: tools/3d/publish.sh "..."'; exit 1; }
git config merge.lkbuilt.driver true; G="git -c user.name=Claude -c user.email=noreply@anthropic.com"
$G add -A 3d tools/3d; if ! git diff --cached --quiet; then $G commit -qm "$MSG"; fi
for try in 1 2 3; do
  git fetch -q origin main; BASE=$(git rev-parse origin/main); $G rebase -q origin/main || { echo "Two windows changed the same lines. Put it right by hand (git status), then git rebase --continue and run this again."; exit 1; }
  # which halves have changed, and what their next build numbers are
  next() { python3 - "$1" "$2" <<'E'
import re,sys,subprocess
f,pat=sys.argv[1:];t=subprocess.run(['git','show','origin/main:'+f],capture_output=True,text=True).stdout;n=[(int(a),int(b)) for a,b in re.findall(pat,t)];a,b=max(n or [(20261224,40)]);print(f'{a}-{b+1}')
E
  }
  CH=$(git diff --name-only $BASE HEAD); L=-; S=""
  if echo "$CH" | grep -q '^tools/3d/src/[^g]\|^tools/3d/src/games/extra.json\|^tools/3d/src/gift'; then L=$(next 3d/index.html 'const BUILD="(\d{8})-(\d+)"'); fi
  if echo "$CH" | grep -q '^tools/3d/src/games/'; then S=$(next 3d/games.html 'GB="(\d{8})-(\d+)"'); fi
  tools/3d/build.sh "$L" "$S"
  # never the original game, never anybody's name
  [ "$(sha256sum index.html | cut -c1-12)" = 964758f440a7 ] || { echo "The original page (index.html) has changed. Put it back: git checkout origin/main -- index.html"; exit 1; }
  if git diff --name-only $BASE | grep -v '^3d/\|^tools/3d/'; then echo "Those files are outside 3d/ and tools/3d/, and mustn't change."; exit 1; fi
  if grep -rIliE "figs\.json|claude/faces|mnt/user-data|elaine|ellery|agatha|amanda|\b(jay|alan)\b" 3d tools/3d --exclude=publish.sh; then echo "Family names mustn't go on the public site."; exit 1; fi
  $G add -A 3d tools/3d; if ! git diff --cached --quiet; then $G commit -qm "Build: Linkee $L, side games ${S:--}"; fi
  if git push -q origin HEAD:main; then echo "Published. Linkee: $L  side games: ${S:--}  ($(git rev-parse --short HEAD))"; exit 0; fi
done
echo "Couldn't push after three tries."; exit 1
