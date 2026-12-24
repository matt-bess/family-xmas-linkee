"""Put the side games together: 3d/games.html, 3d/games-demo.html and 3d/games/*. usage: build_games.py BUILD [out dir]"""
import sys, re, os, json, shutil, segno
S = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.normpath(os.path.join(S, '../..')); GB = sys.argv[1]
URL = 'https://matt-bess.github.io/family-xmas-linkee/3d/games.html#play'
rd = lambda p: open(os.path.join(S, p), encoding='utf-8').read()
os.makedirs(OUT + '/games', exist_ok=True)
for f in sorted(os.listdir(S)):
    if f.endswith('.js') and not f.startswith('demo'):
        # every module is asked for by build number, so a phone never mixes an old file with a new one
        t = re.sub(r'((?:from|import)\s*\(?\s*")((?:\./|\.\./)[\w./-]+\.js)(")', lambda m: m.group(1) + m.group(2) + '?v=' + GB + m.group(3), rd(f))
        open(f'{OUT}/games/{f}', 'w', encoding='utf-8').write(t)
shutil.copy(S + '/games.css', OUT + '/games/games.css')
fb = re.search(r'window\.FB_CONFIG=(\{.*?\});?', open(os.path.join(S, '../../index.html'), encoding='utf-8').read()).group(1)
q = segno.make(URL, error='m', boost_error=False)
qr = [''.join('1' if c else '0' for c in r) for r in q.matrix]
w = os.path.join(OUT, 'gsfx/ump'); words = sorted(x[:-4] for x in os.listdir(w)) if os.path.isdir(w) else []
p = rd('page.html').replace('@FB@', fb).replace('@QR@', json.dumps(qr, separators=(',', ':'))).replace('@WORDS@', json.dumps(words, separators=(',', ':'))).replace('@GB@', GB)
open(OUT + '/games.html', 'w', encoding='utf-8').write(p)
for f in ('games-demo.html', 'demo-games.js'):
    if os.path.exists(os.path.join(S, f)): open(OUT + '/' + f, 'w', encoding='utf-8').write(rd(f).replace('@GB@', GB))
print('games', GB, len(qr), 'square code,', len(words), 'words')
