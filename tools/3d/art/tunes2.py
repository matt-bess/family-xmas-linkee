"""Music for the big reveal (24 Dec): a music box while everybody scans in (O Tannenbaum, German, 1824), and something that builds while they
shake (the four-note tune from Shchedryk by Mykola Leontovych, 1916). Both out of copyright, arranged from scratch, played by FluidR3. Both loop."""
import sys; A = sys.argv[1:]; sys.argv = ['x', 'none']
src = open('/home/claude/snd/tunes.py').read(); exec(compile(src[:src.rindex("if sys.argv[1:2]")], 'tunes', 'exec'))
def loop(name, s, beats, lufs, br='112k'):
    secs = beats * s.B; y = s.render(name, secs, loop=True, lufs=lufs); print('   loop', round(secs, 4)); save(name, np.vstack([y, y[:int(.6 * SR)]]), br)
def box():
    s = Song(88, {0: (10, 122, 60, 70), 1: (8, 92, 74, 70), 2: (48, 60, 56, 80), 3: (46, 84, 44, 70), 4: (14, 40, 64, 80)})
    A1 = 'F5:.75 F5:.25 F5:1.5 G5:.5 | A5:.75 A5:.25 A5:1.5 A5:.5 | G5:.5 A5:.5 Bb5:1 E5:1 | G5:1 F5:1.5 '
    M = A1 + 'C5:.5 | ' + A1 + 'C6:.5 | C6:.5 A5:.5 D6:1.5 C6:.5 | C6:.5 Bb5:.5 Bb5:1.5 Bb5:.5 | Bb5:.5 G5:.5 C6:1.5 Bb5:.5 | Bb5:.5 A5:.5 A5:1.5 C5:.5 | ' + A1 + 'C5:.5'
    s.line(0, 0, M, .86, 12, leg=1.6); s.line(1, 0, M, .40, 0, leg=1.4)
    ch = ['F', 'F', 'Gm', 'C7'] * 2 + ['F', 'Bb', 'C7', 'F'] + ['F', 'F', 'Gm', 'C7']
    for b, c in enumerate(ch):
        k = C(c); at = b * 3; v = voice(k, 60); r = (k[0] - 41) % 12 + 41
        if b % 4 == 3 and b != 11: k2 = C('F'); s.n(3, at, .9, r, .62); s.n(3, at + 1, 1.8, 41, .62); [s.n(2, at + 1, 2, n, .42) for n in voice(k2, 60)]; [s.n(2, at, 1, n, .42) for n in v]; [s.n(1, at + 1 + i * .5, .6, n + 12, .34) for i, n in enumerate(voice(k2, 60)[:3])]; continue
        s.n(3, at, 2.6, r, .66); [s.n(2, at, 3, n, .42) for n in v]; [s.n(1, at + .5 + i * .5, .6, v[i % 3] + 12, .30) for i in range(5)]; [s.n(3, at + 1 + i, .9, v[(i + 1) % 3], .36) for i in range(2)]
        s.drum(at, SLEIGH, .30); s.drum(at + 2, SLEIGH, .18)
    s.n(4, 0, 5, 65, .45); s.n(4, 24, 5, 65, .4); loop('rvbox', s, 48, -20)
def run():
    s = Song(196, {0: (8, 118, 52, 50), 1: (9, 104, 78, 50), 2: (45, 116, 60, 40), 3: (48, 98, 50, 50), 4: (61, 92, 80, 45), 5: (47, 120, 60, 50), 6: (43, 112, 64, 20), 7: (52, 80, 64, 60), 9: (0, 112, 64, 35)})
    ba = [55, 53, 51, 50, 55, 53, 51, 50, 48, 46, 45, 50, 55, 53, 51, 50]; up = [0] * 8 + [3, 3, 5, 5] + [0] * 4
    chd = ['Gm', 'F', 'Eb', 'D7', 'Gm', 'F', 'Eb', 'D7', 'Cm', 'Bb', 'Cm', 'D7', 'Gm', 'F', 'Eb', 'D7']
    for b in range(16):
        at = b * 3; o = [n for n in ((70, 0, 1), (69, 1, .5), (70, 1.5, .5), (67, 2, 1))]; tr = up[b]; lv = b // 4
        for n, q, d in o: s.n(0, at + q, d * .9, n + 12 + tr, .84); s.n(1, at + q, d * .9, n + 12 + tr, .56 + .08 * lv); s.n(2, at + q, .3, n + tr, .70 + .06 * lv); s.n(3, at + q, d * .8, n + tr, .30 + .16 * lv)
        r = ba[b] - 12; [s.n(6, at + q, .4, r, .86) for q in ((0, 2) if lv < 2 else (0, 1, 2))]; v = voice(C(chd[b]), 55)
        if lv >= 1: [s.n(2, at + q, .25, n, .62) for q in (1, 2) for n in v]
        if lv >= 2: [s.n(4, at + q, .28 if q else .7, n, .70 + .08 * (lv - 2)) for q in (0, 1.5) for n in v]; [s.n(7, at, 2.9, n + 12, .62) for n in v]
        s.pat(b, {SLEIGH: 'xoxoxo' if lv else 'x.x.x.', TAMB: '..x.x.' if lv else '......', KICK: 'X.....' if lv < 2 else 'X..x..'}, nb=3)
        if lv >= 1: s.pat(b, {SNARE: '....x.xo.x.x' if lv < 3 else 'x.xxx.xxxxxx'}, nb=3, v=.62 + .1 * lv)
        if lv >= 2 or b % 4 == 3: [s.n(5, at + i * .25, .22, 43 if b % 4 != 3 else 38, .34 + .045 * i + .1 * lv) for i in range(12)]
        elif b % 2 == 0: s.n(5, at, 1, 43, .8)
        if b in (8, 12): s.drum(at, CRASH, .75)
    loop('rvrun', s, 48, -16)
for n in (A or ['box', 'run']): dict(box=box, run=run)[n]()
