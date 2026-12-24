"""Party tunes and Marley's getaway music (24 Dec). Everything here is either out of copyright or made up for this game, and arranged from
scratch. Played by FluidR3 (Frank Wen, MIT) through fluidsynth. Each party tune lasts about 29 seconds and comes to its own end; "chase" goes
round and round without a join. usage: tunes.py [name ...]"""
import sys, subprocess, random, numpy as np, soundfile as sf, mido, os
import pyloudnorm as pyln
SR = 44100; SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; TMP = '/tmp/tunes/'; os.makedirs(TMP, exist_ok=True); OUT = '/home/claude/v3/sfx/'
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def P(n):
    k = PC[n[0]]; i = 1
    while n[i] in '#b': k += 1 if n[i] == '#' else -1; i += 1
    return 12 * (int(n[i:]) + 1) + k
Q = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), '9': (0, 4, 10, 14), 'm9': (0, 3, 10, 14), '6': (0, 4, 7, 9), 'dim': (0, 3, 6, 9), 'sus': (0, 5, 7)}
def C(c):
    r = PC[c[0]]; i = 1
    if len(c) > 1 and c[1] in '#b': r += 1 if c[1] == '#' else -1; i = 2
    return r % 12, Q[c[i:]]
def voice(c, lo):
    r, iv = c; return sorted({(r + x - lo) % 12 + lo for x in iv})
KICK, SNARE, CLAP, HAT, OHAT, CRASH, RIDE, TAMB, COW, CONGH, CONGL, SHAK, SLEIGH, TOMH, TOMM, TOML, RIM, SPLASH, WHIS, TIMBH, AGOH, AGOL, CUICA, CUICO = 36, 38, 39, 42, 46, 49, 51, 54, 56, 62, 64, 70, 83, 50, 47, 43, 37, 55, 72, 65, 67, 68, 78, 79
class Song:
    def __init__(s, bpm, prog, swing=0): s.B = 60 / bpm; s.ev = []; s.prog = prog; s.sw = swing; s.r = random.Random(bpm)
    def t(s, b):
        f = b % 1; w = s.sw
        return (int(b) + (f + w * (f / .5) if f <= .5 else .5 + w + (f - .5) * (1 - 2 * w) / 1 if w else f)) * s.B if w else b * s.B
    def n(s, ch, b, d, m, v): s.ev.append((s.t(b), max(.03, s.t(b + d) - s.t(b)) if s.sw else d * s.B, ch, m, v * s.r.uniform(.94, 1.04)))
    def drum(s, b, m, v=.7): s.ev.append((s.t(b), .12, 9, m, v * s.r.uniform(.9, 1.05)))
    def pat(s, bar, spec, nb=4, v=1):
        """spec: {drum: 'x...x...' one character for each sixteenth; x hit, X accent, o soft}"""
        for m, p in spec.items():
            for i, c in enumerate(p):
                if c in 'xXo': s.drum(bar * nb + i * nb / len(p), m, {'x': .66, 'X': .86, 'o': .36}[c] * v)
    def line(s, ch, at, notes, v=.75, tr=0, leg=.92):
        """notes: 'C5:1 E5:.5 r:.5 ...'"""
        b = at
        for x in notes.split():
            if x == '|': continue
            n, d = x.split(':'); d = float(d)
            if n != 'r':
                for q in n.split('+'): s.n(ch, b, d * leg, P(q) + tr, v)
            b += d
        return b
    def render(s, name, secs, loop=False, fade=0, lufs=-16, gain=.5):
        mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000)); ms = []
        for c, (p, vol, pan, rev) in s.prog.items():
            ms += [(0, 0, mido.Message('control_change', channel=c, control=0, value=0)), (0, 1, mido.Message('program_change', channel=c, program=p)), (0, 2, mido.Message('control_change', channel=c, control=7, value=vol)), (0, 2, mido.Message('control_change', channel=c, control=10, value=pan)), (0, 2, mido.Message('control_change', channel=c, control=91, value=rev))]
        rep = 3 if loop else 1; L = secs
        for k in range(rep):
            for t, d, c, n, v in s.ev: ms += [(t + k * L + .05, 4, mido.Message('note_on', channel=c, note=int(n), velocity=max(1, min(127, int(v * 127))))), (t + d + k * L + .05, 3, mido.Message('note_off', channel=c, note=int(n), velocity=0))]
        ms.sort(key=lambda x: (x[0], x[1])); last = 0
        for t, _, m in ms: k = int(round(t * 1920)); tr.append(m.copy(time=max(0, k - last))); last = max(last, k)
        f = TMP + name; mf.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', str(SR), '-o', 'synth.reverb.room-size=.45', '-o', 'synth.reverb.level=.45', '-o', 'synth.reverb.width=.9', '-o', 'synth.chorus.active=0', '-F', f + '.wav', SF2, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        y, _ = sf.read(f + '.wav'); i0 = int(.05 * SR)
        if loop: a = int(round((L + .05) * SR)); n = int(round(L * SR)); y = y[a:a + n]
        else:
            y = y[i0:i0 + int(secs * SR)]
            if len(y) < int(secs * SR): y = np.vstack([y, np.zeros((int(secs * SR) - len(y), 2))])
            z = int(.5 * SR); y[-z:] *= np.linspace(1, 0, z)[:, None] ** 1.5
        m = pyln.Meter(SR); y = y * 10 ** ((lufs - m.integrated_loudness(y)) / 20); pk = np.abs(y).max()
        if pk > .84:                                          # a gentle squash, so nothing's clipped on a laptop
            y = np.tanh(y / .84 * 1.05) * .84
        print(f'{name:8s} {len(y)/SR:6.2f}s  {m.integrated_loudness(y):6.1f} LUFS  peak {np.abs(y).max():.2f}'); return y
def save(name, y, br='96k'):
    sf.write(TMP + name + '_f.wav', y, SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', TMP + name + '_f.wav', '-ar', '44100', '-b:a', br, OUT + name + '.mp3'], check=True); print('  ', name, os.path.getsize(OUT + name + '.mp3') // 1024, 'KB')

# ---------- Marley's off with a letter: fast, minor, and no time to breathe. 8 bars at 172, and it joins up with itself
def chase():
    s = Song(172, {0: (48, 96, 58, 40), 1: (45, 92, 72, 40), 2: (34, 108, 60, 10), 3: (61, 96, 78, 45), 4: (13, 127, 84, 40), 5: (81, 58, 64, 30), 6: (47, 110, 50, 50), 7: (59, 100, 70, 35), 9: (0, 118, 64, 25)})
    ch = ['Dm', 'Dm', 'Bb', 'A7', 'Dm', 'Gm', 'Eb', 'A7']
    for b, c in enumerate(ch):
        k = C(c); at = b * 4; v = voice(k, 62); lo = (k[0] - 38) % 12 + 38
        for i in range(8): s.n(2, at + i * .5, .42, lo + (12 if i % 4 == 3 else 0), .92 if i % 2 == 0 else .74)
        for i in range(16): n = [v[0], v[1], v[2], v[1] + (1 if i % 8 == 7 else 0)][i % 4]; s.n(0, at + i * .25, .2, n + (12 if b % 4 >= 2 else 0), .80 if i % 4 == 0 else .58); s.n(1, at + i * .25, .2, n, .5 if i % 2 else .72)
        s.pat(b, {KICK: 'X.....x.X.x...x.', SNARE: '....X..o....X..x' if b % 4 < 3 else '....X..xX.xxXxxx', HAT: 'x.x.x.x.x.x.x.x.', TAMB: '..x...x...x...x.'})
        for q in ((0, 1.5, 3) if b % 2 == 0 else (0, 1, 1.5, 2.5)): [s.n(3, at + q, .28, n, .92 if q == 0 else .72) for n in v]
        if b in (0, 4): s.drum(at, CRASH, .8); s.n(6, at, 1.5, 38, .95)
        if b in (3, 7): [s.n(6, at + 2 + i * .25, .3, 45 - (i % 2) * 0, .55 + i * .05) for i in range(8)]
    # the siren tune on top, up and down in semitones, like something getting away
    s.line(4, 0, 'D6:.5 C#6:.5 D6:.5 A5:.5 F5:.5 A5:.5 D6:1 | D6:.5 C#6:.5 D6:.5 F6:.5 E6:.5 D6:.5 C#6:.5 D6:.5 | Bb5:.5 A5:.5 Bb5:.5 D6:.5 F6:1 D6:1 | E6:.5 C#6:.5 A5:.5 C#6:.5 E6:.5 G6:.5 E6:1 | D6:.5 C#6:.5 D6:.5 A5:.5 F5:.5 A5:.5 D6:1 | G6:.5 F#6:.5 G6:.5 D6:.5 Bb5:.5 D6:.5 G6:1 | Eb6:.5 D6:.5 Eb6:.5 G6:.5 Bb6:1 G6:1 | A6:.25 G6:.25 E6:.25 C#6:.25 A5:.25 C#6:.25 E6:.25 G6:.25 A6:.5 E6:.5 A6:1', .98)
    s.ev += [(t, d, 7, n - 12, v * .9) for t, d, c, n, v in s.ev if c == 4]
    for b in range(8): s.n(5, b * 4, 1.9, 81 if b % 2 == 0 else 77, .50); s.n(5, b * 4 + 2, 1.9, 76 if b % 2 == 0 else 74, .50)
    secs = 32 * s.B; y = s.render('chase', secs, loop=True, lufs=-15); print('   loop', round(secs, 4)); save('chase', np.vstack([y, y[:int(.6 * SR)]]), '128k')   # a bit over, so the page can loop from .2 seconds in and not worry about how the mp3 starts

# ---------- Jingle Bells (James Pierpont, 1857) with a boogie piano, sax and a slap bass
JB = 'E5:1 E5:1 E5:2 | E5:1 E5:1 E5:2 | E5:1 G5:1 C5:1.5 D5:.5 | E5:4 | F5:1 F5:1 F5:1.5 F5:.5 | F5:1 E5:1 E5:1 E5:.5 E5:.5 | '
def jing():
    s = Song(188, {0: (0, 112, 54, 25), 1: (66, 104, 74, 35), 2: (32, 116, 62, 10), 3: (27, 88, 40, 30), 4: (61, 92, 84, 35), 9: (0, 112, 64, 25)}, swing=.13); ch = ['C', 'C', 'C', 'C7', 'F', 'C', 'D7', 'G7', 'C', 'C', 'C', 'C7', 'F', 'C', 'G7', 'C']
    def bar(b, c, lv, fill=False):
        k = C(c); at = b * 4; r = (k[0] - 36) % 12 + 36; v = voice(k, 60); w = [0, 4, 7, 9, 10, 9, 7, 4]
        for i in range(8): s.n(0, at + i * .5, .44, r + w[i], .78 if i % 2 == 0 else .62); s.n(0, at + i * .5, .44, r + 12 + w[i], .5) if lv > 1 else None
        for i in range(4): s.n(2, at + i, .8, r + [0, 4, 7, 4][i] if i else r, .9)
        for q in (1, 3): [s.n(3, at + q, .22, n, .62) for n in v]
        if lv > 1: [s.n(0, at + q, .3, n + 12, .74) for q in (.5, 1.5, 2, 3.5) for n in v]
        if lv > 2: [s.n(4, at + q, .3 if q else .7, n, .8) for q in (0, 2.5) for n in v]
        s.pat(b, {KICK: 'X...x...X...x...', SNARE: '....X.......X...' if not fill else '....X...X.x.X.xx', RIDE: 'x...x.x.x...x.x.', SLEIGH: 'x...x...x...x...'})
    [bar(b, c, 1, b == 1) for b, c in enumerate(['C', 'G7'])]; s.drum(0, CRASH, .8); s.line(1, 4, 'G4:.5 A4:.5 B4:.5 D5:.5 F5:.5 D5:.5 B4:.5 G4:.5', .8)
    [bar(2 + b, c, 2, b % 8 == 7) for b, c in enumerate(ch)]; s.drum(8, CRASH, .85); s.line(1, 8, JB + 'E5:1 D5:1 D5:1 E5:1 | D5:2 G5:2 | ' + JB + 'G5:1 G5:1 F5:1 D5:1 | C5:3 r:1', .92)
    f = ['F', 'C', 'G7', 'C']; [bar(18 + b, c, 3, b == 3) for b, c in enumerate(f)]; s.drum(72, CRASH, .9); s.line(4, 72, 'A5:1 A5:.5 C6:1 A5:.5 F5:1 | G5:1 G5:.5 E5:1 C5:.5 E5:1 | D5:1 F5:1 B5:1 G5:1 | C6:2 G5:.5 A5:.5 B5:.5 G5:.5', .8)
    at = 88
    for q, c in ((0, 'C'), (.5, 'C'), (1.5, 'G7'), (2, 'C')): [s.n(x, at + q, .35 if q < 2 else 2.6, n, .95) for x in (0, 4) for n in voice(C(c), 60)]; s.n(2, at + q, .4 if q < 2 else 2.4, 36 + (C(c)[0] % 12), 1); s.drum(at + q, KICK, .9); s.drum(at + q, SNARE, .8)
    s.drum(at + 2, CRASH, 1); s.n(1, at + 2, 2.6, P('E6'), .8); save('pjing', s.render('pjing', at * s.B + 4.2 * s.B * 1.2, lufs=-15.5))

# ---------- Deck the Halls (Welsh, 16th century) as a disco record
def deck():
    s = Song(130, {0: (48, 112, 64, 45), 1: (38, 100, 62, 10), 2: (4, 92, 44, 30), 3: (61, 100, 80, 35), 4: (28, 92, 86, 20), 5: (81, 45, 58, 35), 6: (11, 122, 74, 45), 9: (0, 124, 64, 20)}); D1 = 'C6:1.5 Bb5:.5 A5:1 G5:1 | F5:1 G5:1 A5:1 F5:1 | G5:.5 A5:.5 Bb5:.5 G5:.5 A5:1.5 G5:.5 | F5:1 E5:1 F5:2 | '; D2 = 'G5:1.5 A5:.5 Bb5:1 G5:1 | A5:1.5 Bb5:.5 C6:1 G5:1 | A5:.5 B5:.5 C6:1 D6:.5 E6:.5 F6:1 | E6:1 D6:1 C6:2 | '; D3 = 'C6:1.5 Bb5:.5 A5:1 G5:1 | F5:1 G5:1 A5:1 F5:1 | D6:.5 D6:.5 D6:.5 D6:.5 C6:1.5 Bb5:.5 | A5:1 G5:1 F5:2 '
    c1 = ['F', 'F', 'C7', 'F']; c2 = ['C', 'F', 'Dm', 'C7']; c3 = ['F', 'F', 'Bb', 'F']
    def bar(b, c, lv, half=None):
        k = C(c); at = b * 4; r = (k[0] - 33) % 12 + 33; v = voice(k, 62)
        for i in range(8): s.n(1, at + i * .5, .36, r + (12 if i % 2 else 0), .9)
        for q in (.5, 1.25, 2.5, 3.25): [s.n(4, at + q, .16, n, .72) for n in v]
        for i in range(16): s.n(4, at + i * .25, .09, v[i % len(v)] + 12, .34 if i % 2 else .22)
        [s.n(2, at + q, .4, n, .6) for q in (0, 1.5, 3) for n in v]
        if lv > 1: [s.n(0, at, 3.9, n + 12, .52) for n in v]
        s.pat(b, {KICK: 'X...X...X...X...', CLAP: '....X.......X...', SNARE: '....o.......o...', HAT: 'x.o.x.o.x.o.x.o.', OHAT: '..X...X...X...X.', TAMB: 'o.x.o.x.o.x.o.x.'})
    bar(0, 'C7', 1)
    s.drum(0, CRASH, .8); [s.n(0, i * .125, .2, 65 + [0, 2, 4, 5, 7, 9, 11, 12][i % 8] + 12 * (i // 8), .4 + i * .012) for i in range(32)]; at = 4
    for i, (c, m, inst) in enumerate(((c1, D1, 0), (c2, D2, 5), (c3, D3, 0))):
        [bar(at // 4 + j, x, 1 if i == 0 else 2) for j, x in enumerate(c)]; s.drum(at, CRASH, .7); s.line(inst, at, m, .92); s.line(6, at, m, .55); 
        for q in (3.5, 7.5, 11.5): [s.n(3, at + q, .3, n + 12, .85) for n in voice(C(c[min(3, int((q + .5) // 4))]), 60)]; 
        if i in (0, 2): s.line(3, at + 14, 'C5+F5+A5:.25 r:.25 C5+F5+A5:.25 r:.25 C5+E5+Bb5:.5 r:.5', .9); s.pat(at // 4 + 3, {TOMH: '........xx......', TOMM: '..........xx....', TOML: '............xxxx'})
        at += 16
    # two bars to finish, up a tone, and a big stop
    s.line(0, at, 'D6:.5 D6:.5 D6:.5 D6:.5 C6:1.5 Bb5:.5 | A5:1 G5:1 F5:.5', .95); s.line(6, at, 'D6:.5 D6:.5 D6:.5 D6:.5 C6:1.5 Bb5:.5 | A5:1 G5:1 F5:.5', .7); bar(at // 4, 'Bb', 2); bar(at // 4 + 1, 'C7', 2); at += 8
    [s.n(x, at, 2.6, n + o, .95) for x, o in ((0, 12), (3, 0), (2, 0), (0, 0)) for n in voice(C('F6'), 62)]; s.n(1, at, 2.6, 41, 1); s.drum(at, CRASH, 1); s.drum(at, KICK, 1); s.n(6, at, 2.5, 89, .7); save('pdeck', s.render('pdeck', at * s.B + 2.3, lufs=-15.5))

# ---------- Joy to the World (Lowell Mason, 1839) gone ska: brass, an organ on the off beats, and a walking bass
def joy():
    s = Song(152, {0: (16, 100, 48, 25), 1: (56, 104, 72, 35), 2: (33, 116, 62, 10), 3: (57, 100, 84, 35), 4: (27, 78, 36, 25), 5: (65, 104, 58, 30), 9: (0, 125, 64, 25)})
    M = 'D6:2 C#6:1.5 B5:.5 | A5:3 G5:1 | F#5:2 E5:2 | D5:3 A5:1 | B5:3 B5:1 | C#6:3 C#6:1 | D6:3 D6:.5 D6:.5 | D6:.5 C#6:.5 B5:.5 A5:.5 A5:.75 G5:.25 F#5:.5 D6:.5 | D6:.5 C#6:.5 B5:.5 A5:.5 A5:.75 G5:.25 F#5:.5 F#5:.5 | F#5:.5 F#5:.5 F#5:.5 F#5:.25 G5:.25 A5:1.5 G5:.25 F#5:.25 | E5:.5 E5:.5 E5:.5 E5:.25 F#5:.25 G5:1.5 F#5:.25 E5:.25 | D5:.5 D6:1 B5:.5 A5:.75 G5:.25 F#5:.5 G5:.5 | F#5:1 E5:1 D5:2 '
    ch = ['D', 'D', 'A7', 'D', 'G', 'A', 'D', 'D', 'D', 'D', 'A7', 'D', 'A7']
    def bar(b, c, lv=1, fill=False, last=None):
        k = C(c); at = b * 4; r = (k[0] - 35) % 12 + 35; v = voice(k, 60); w = [0, 4, 7, 9]
        for i in range(4): s.n(2, at + i, .85, r + w[i], .95)
        for q in (.5, 1.5, 2.5, 3.5): [s.n(4, at + q, .17, n + 0, .86) for n in v]; [s.n(0, at + q, .2, n + 12, .64) for n in v]
        s.pat(b, {KICK: '....X.......X...', SNARE: '....X.......X...' if not fill else '....X.x.X.xxXxXx', HAT: '..x...x...x...x.', RIM: 'o.......o.......'})
    [bar(b, c, 1, b == 3) for b, c in enumerate(['D', 'G', 'A7', 'A7'])]; s.drum(0, CRASH, .8)
    riff = 'D5+F#5+A5:.5 r:.5 D5+F#5+A5:.5 B4+D5+G5:1 r:.5 B4+D5+G5:.5 r:.5 | '; s.line(3, 0, riff + 'B4+D5+G5:.5 r:.5 B4+D5+G5:.5 C#5+E5+A5:1 r:1.5 | C#5+E5+A5:.5 r:.5 C#5+E5+A5:.5 r:.5 E5+G5+C#6:.5 r:.5 E5+G5+C#6:1 | r:4', .86); s.line(5, 12, 'A4:.5 B4:.5 C#5:.5 D5:.5 E5:.5 F#5:.5 G5:.5 A5:.5', .85)
    [bar(4 + b, c, 2, b in (6, 12)) for b, c in enumerate(ch)]; s.drum(16, CRASH, .8); s.line(1, 16, M, .92, leg=.8); s.line(3, 16, M, .62, tr=-12, leg=.8)
    for b in (4, 5, 9, 10): v = voice(C(ch[b]), 62); [s.n(5, 16 + b * 4 + q, .3, n, .7) for q in (3, 3.5) for n in v]
    at = 68; s.line(1, at, 'D5+F#5+D6:.5 r:.5 D5+F#5+D6:.5 r:.5 E5+G5+C#6:.5 D5+F#5+D6:3', .98); s.line(3, at, 'A4+D5:.5 r:.5 A4+D5:.5 r:.5 A4+E5:.5 A4+D5:3', .9); [(s.n(2, at + q, .4 if q < 2.5 else 2.6, 38, 1), s.drum(at + q, KICK, .9), s.drum(at + q, SNARE, .85)) for q in (0, 1, 2.5)]; [s.n(0, at + 2.5, 2.6, n + 12, .7) for n in voice(C('D'), 60)]; s.drum(at + 2.5, CRASH, 1); save('pjoy', s.render('pjoy', (at + 2.5) * s.B + 1.75, lufs=-15.5))

# ---------- We Wish You a Merry Christmas (English, traditional) as a jig for a ceilidh, getting quicker all the way
def wish():
    W1 = 'D5:1 | G5:1 G5:.5 A5:.5 G5:.5 F#5:.5 | E5:1 E5:1 E5:1 | A5:1 A5:.5 B5:.5 A5:.5 G5:.5 | F#5:1 D5:1 D5:1 | B5:1 B5:.5 C6:.5 B5:.5 A5:.5 | G5:1 E5:1 D5:.5 D5:.5 | E5:1 A5:1 F#5:1 | G5:2 '; W2 = 'D5:1 | G5:1 G5:1 G5:1 | F#5:2 F#5:1 | G5:1 F#5:1 E5:1 | D5:2 A5:1 | B5:1 A5:1 G5:1 | D6:1 D5:1 D5:.5 D5:.5 | E5:1 A5:1 F#5:1 | G5:2 '
    c1 = ['G', 'C', 'A7', 'D7', 'B7', 'Em', 'D7', 'G']; c2 = ['G', 'D', 'A7', 'D', 'G', 'D7', 'D7', 'G']; ev = []; T = 0; prog = {0: (21, 104, 52, 35), 1: (40, 126, 76, 40), 2: (32, 116, 62, 10), 3: (105, 100, 40, 25), 4: (72, 96, 84, 40), 5: (25, 96, 58, 25), 9: (0, 126, 64, 25)}
    for i, (m, ch, bpm, who) in enumerate(((W1, c1, 204, (0,)), (W2, c2, 214, (1,)), (W1, c1, 228, (0, 1)), (W1, c1, 252, (0, 1, 4)))):
        s = Song(bpm, prog); s.r = random.Random(i)
        for j, c in enumerate(ch):
            k = C(c); at = 1 + j * 3; r = (k[0] - 36) % 12 + 36; v = voice(k, 59); s.n(2, at, .8, r, .95); s.n(2, at + 1.5, .6, r + 7 if r + 7 < 50 else r - 5, .72)
            for q in (1, 2): [s.n(5, at + q, .4, n, .66) for n in v]; [s.n(0, at + q, .35, n, .40) for n in v]
            for q in range(6): s.n(3, at + q * .5, .3, [v[0], v[1], v[2], v[1], v[2], v[1]][q] + 12, .62 if q % 2 == 0 else .46)
            s.drum(at, KICK, .85); s.drum(at + 1.5, KICK, .6); [s.drum(at + q, TAMB, .55 if q % 1 == 0 else .3) for q in (0, .5, 1, 1.5, 2, 2.5)]; [s.drum(at + q, SNARE, .5 if i < 2 else .66) for q in (1, 2)]
            if i > 1: s.drum(at + 2.5, SNARE, .4); s.drum(at + 1, CLAP, .55); s.drum(at + 2, CLAP, .55)
        for w in who: s.line(w, 0, m, .9 if w != 4 else .7, tr=12 if w == 4 else 0, leg=.86)
        if len(who) > 1: s.line(1, 0, m, .5, tr=-5 if i == 9 else 0)
        s.drum(1, CRASH, .7); L = (24 if i < 3 else 24) * s.B; ev += [(t + T, d, c, n, v) for t, d, c, n, v in s.ev]; T += L
    s = Song(200, prog); e = Song(200, prog); e.line(1, 0, 'D6+B5:.5 G5+B5:.5 B5+D6:.5 G5+D6:.5 G6+B5+D6:3', .95); e.line(0, 0, 'G5:.5 D5:.5 G5:.5 B5:.5 G5+B5+D6:3', .9); [e.n(2, q, .4 if q < 2 else 2.6, 43 if q < 2 else 31, 1) for q in (0, 1, 2)]; [e.drum(q, KICK, .9) for q in (0, 1, 2)]; e.drum(2, CRASH, 1); [e.n(5, 2, 2.6, n, .8) for n in voice(C('G'), 55)]
    T -= .0; s.ev = ev + [(t + T, d, c, n, v) for t, d, c, n, v in e.ev]; save('pwish', s.render('pwish', T + 2 * e.B + 1.9, lufs=-15.5))

# ---------- three of our own: a bit of funk, a carnival and something from about 1985
def funk():
    s = Song(116, {0: (17, 88, 46, 25), 1: (36, 127, 62, 8), 2: (28, 112, 84, 15), 3: (61, 86, 76, 30), 4: (66, 98, 54, 35), 5: (4, 88, 60, 30), 9: (0, 127, 64, 18)}); ch = ['E9', 'E9', 'A9', 'E9']
    def bar(b, c, lv, fill=False):
        k = C(c); at = b * 4; r = (k[0] - 28) % 12 + 28; v = voice(k, 60)
        for q, n, d, g in ((0, 0, .4, 1), (.75, 0, .15, .7), (1, 12, .2, .9), (1.75, 10, .2, .75), (2.25, 0, .2, .85), (2.5, 7, .2, .8), (3, 10, .2, .8), (3.25, 12, .2, .9), (3.75, 11, .2, .7)): s.n(1, at + q, d, r + n, g)
        for i, g in enumerate('x.oxx.ox.oxx.ox.'): 
            if g != '.': [s.n(2, at + i * .25, .11, n + 12, .82 if g == 'x' else .44) for n in v[-3:]]
        [s.n(0, at + q, .5, n, .6) for q in (0, 2.5) for n in v]
        if lv > 1: [s.n(3, at + q, d, n + 12, .95) for q, d in ((.5, .2), (1.5, .2), (1.75, .5)) for n in v[-3:]]
        s.pat(b, {KICK: 'X..x..x...x..x..', SNARE: '....X..o.o..X..o' if not fill else '....X..xX.xxXXxx', HAT: 'xoxoxoxoxoxoxo..', OHAT: '..............x.', COW: 'x...x...x...x...' if lv > 1 else '................', CLAP: '....x.......x...'})
    bar(0, 'E9', 1, True); s.drum(0, CRASH, .8)
    A = 'r:.5 B5:.25 D6:.25 E6:.75 D6:.25 B5:.5 A5:.25 G5:.25 E5:1 | r:.5 E5:.25 G5:.25 A5:.5 Bb5:.25 A5:.25 G5:.5 E5:.25 D5:.25 E5:1 | r:.5 C#6:.25 E6:.25 G6:.75 E6:.25 C#6:.5 A5:.25 G5:.25 A5:1 | r:.25 B5:.25 D6:.25 B5:.25 A5:.25 G5:.25 E5:.5 G5:.25 A5:.25 B5:.5 E6:1 '
    B2 = 'E6:.5 r:.25 E6:.25 G6:.5 E6:.25 D6:.25 E6:1.5 r:.5 | B5:.25 D6:.25 E6:.25 G6:.5 E6:.25 D6:.25 B5:.25 A5:.5 G5:.5 E5:1 | A5:.25 C#6:.25 E6:.25 G6:.25 A6:.5 G6:.25 E6:.25 C#6:.5 A5:.5 G5:1 | B5:.25 D6:.25 E6:.25 G6:.25 A6:.25 G6:.25 E6:.25 D6:.25 E6:2 '
    for i, m in enumerate((A, B2, A)): [bar(1 + i * 4 + j, c, 1 if i == 0 else 2, j == 3) for j, c in enumerate(ch)]; s.drum(4 + i * 16, CRASH, .7); s.line(4, 4 + i * 16, m, .95, leg=.85)
    at = 52; r3 = 'E5+G#5+D6:.25 r:.25 E5+G#5+D6:.25 r:.5 E5+G#5+D6:.25 G5+B5+D6:.25 r:.25 G#5+B5+E6:2'; s.line(3, at, r3, 1); s.line(4, at, 'E6:.25 r:.25 E6:.25 r:.5 E6:.25 G6:.25 r:.25 E6+B5:2', .9); [(s.n(1, at + q, .2 if q < 2 else 2, 28, 1), s.drum(at + q, KICK, 1), s.drum(at + q, SNARE, .8)) for q in (0, .5, 1.25, 2)]; [s.n(0, at + 2, 2, n, .8) for n in voice(C('E9'), 60)]; s.drum(at + 2, CRASH, 1); save('pfunk', s.render('pfunk', at * s.B + 2 * s.B + 1.7, lufs=-15.5))
def samba():
    s = Song(126, {0: (0, 100, 48, 25), 1: (33, 112, 62, 10), 2: (24, 96, 38, 25), 3: (56, 104, 78, 35), 4: (73, 92, 86, 40), 5: (57, 92, 70, 35), 9: (0, 118, 64, 22)}); ch = ['G6', 'E7', 'Am7', 'D9']
    def bar(b, c, lv, fill=False):
        k = C(c); at = b * 4; r = (k[0] - 33) % 12 + 33; v = voice(k, 59)
        for h in (0, 2): s.n(1, at + h, .7, r, .95); s.n(1, at + h + .75, .2, r + 7, .72); s.n(1, at + h + 1, .7, r + 7, .9); s.n(1, at + h + 1.75, .2, r, .72)
        for q in (0, .75, 1.5, 2.5, 3.25): [s.n(2, at + q, .2, n + 5 * 0, .72) for n in v]; [s.n(0, at + q, .22, n + 12, .70) for n in v]
        s.pat(b, {KICK: 'x..xx..xx..xx..x', SHAK: 'XooxXooxXooxXoox', AGOH: 'x..x....x.x.....', AGOL: '......x......x..', CONGH: '..x...x...x...x.', CONGL: '....x......xx..x', SNARE: 'o.ox.oo.o.ox.oox' if not fill else 'X.xxX.xxX.xxXxXx', TAMB: 'x.xxx.xxx.xxx.xx', CUICA: '..x.......x.....' if lv > 1 else '................', CUICO: '....x.......x...' if lv > 1 else '................'})
    for b in range(2): s.pat(b, {SHAK: 'XooxXooxXooxXoox', AGOH: 'x..x....x.x.....', AGOL: '......x......x..', TAMB: 'x.xxx.xxx.xxx.xx', KICK: 'x..xx..xx..xx..x' if b else '................', SNARE: '................' if b == 0 else 'X.xxX.xxX.xxXxXx'})
    [s.drum(q, WHIS, .9) for q in (0, .5, .75, 1, 2, 2.5, 2.75, 3)]
    A = 'D6:.75 B5:.25 r:.5 D6:.5 E6:.5 D6:.25 B5:.25 G5:1 | B5:.5 D6:.25 E6:.5 D6:.25 B5:.5 G#5:.5 B5:.5 E5:1 | C6:.75 A5:.25 r:.5 C6:.5 E6:.5 C6:.25 A5:.25 E5:1 | F#5:.5 A5:.25 C6:.5 A5:.25 E6:.5 D6:.5 C6:.5 A5:1 | '; B2 = 'G6:.5 r:.25 G6:.25 F#6:.5 E6:.5 D6:.5 B5:.25 D6:.25 G5:1 | G#6:.5 r:.25 G#6:.25 F#6:.5 E6:.5 D6:.5 B5:.25 G#5:.25 E5:1 | A6:.5 r:.25 G6:.25 E6:.5 C6:.5 A5:.5 C6:.25 E6:.25 A6:1 | F#6:.5 E6:.25 D6:.5 C6:.25 A5:.5 F#5:.5 A5:.5 D6:1 | '
    for i, (m, w) in enumerate(((A, 3), (B2, 4), (A, 3))): [bar(2 + i * 4 + j, c, 1 + (i > 0), j == 3) for j, c in enumerate(ch)]; s.drum(8 + i * 16, CRASH, .7); s.line(w, 8 + i * 16, m, .94, leg=.85); (s.line(5, 8 + i * 16, m, .7, tr=-12, leg=.85) if i == 2 else None)
    at = 56; s.line(3, at, 'G5+B5+D6:.25 r:.25 G5+B5+D6:.25 r:.25 A5+C6+F#6:.5 r:.25 G5+B5+G6:.25 r:2', 1); [(s.drum(at + q, KICK, 1), s.drum(at + q, SNARE, .9), s.n(1, at + q, .3, 43 if q != 1 else 38, 1), [s.n(0, at + q, .3, n + 12, .9) for n in voice(C('G6' if q != 1 else 'D9'), 59)]) for q in (0, .5, 1, 1.75)]; s.drum(at + 1.75, CRASH, 1); s.drum(at + 1.75, WHIS, 1); save('psamba', s.render('psamba', at * s.B + 1.75 * s.B + 1.8, lufs=-15.5))
def synth():
    s = Song(123, {0: (90, 96, 64, 50), 1: (38, 116, 62, 10), 2: (81, 47, 74, 35), 3: (62, 56, 50, 35), 4: (88, 74, 84, 50), 5: (98, 78, 40, 50), 9: (24, 120, 64, 30)}); ch = ['Am', 'F', 'C', 'G']
    def bar(b, c, lv, fill=False):
        k = C(c); at = b * 4; r = (k[0] - 33) % 12 + 33; v = voice(k, 60)
        for i in range(16): s.n(1, at + i * .25, .2, r + (12 if i % 4 == 2 else 0), .92 if i % 4 == 0 else .72)
        [s.n(0, at, 3.9, n, .5) for n in v]; [s.n(3, at + q, d, n + 12, .88) for q, d in ((0, .5), (.75, .2), (1.5, .4), (2.5, .4), (3, .3)) for n in v] if lv > 1 else None
        for i in range(8): s.n(5, at + i * .5, .3, v[[0, 1, 2, 1, 2, 1, 0, 2][i]] + 24, .5)
        s.pat(b, {KICK: 'X.......X.x.....' if lv == 1 else 'X...X...X...X...', SNARE: '....X.......X...' if not fill else '....X...X.X.XXXX', HAT: 'x.x.x.x.x.x.x.x.', OHAT: '..............x.', CLAP: '....x.......x...'})
        if fill: s.pat(b, {TOMH: '........XX......', TOMM: '..........XX....', TOML: '............XXXX'})
    [bar(b, c, 1, b == 1) for b, c in enumerate(('Am', 'G'))]; s.drum(0, CRASH, .8)
    A = 'E6:.75 D6:.25 C6:.5 D6:.5 E6:.5 G6:.5 E6:1 | C6:.75 A5:.25 F5:.5 A5:.5 C6:.5 E6:.5 D6:1 | E6:.75 G6:.25 C7:.5 B6:.5 G6:.5 E6:.5 D6:1 | B5:.5 D6:.5 G6:.75 F6:.25 E6:.5 D6:.5 B5:1 | '; B2 = 'A6:1 G6:.5 E6:1 C6:.5 D6:.5 E6:.5 | F6:1 E6:.5 C6:1 A5:.5 C6:1 | G6:1 E6:.5 C6:1 E6:.5 G6:1 | D6:.5 E6:.5 G6:.5 A6:.5 B6:1 G6:1 | '
    for i, m in enumerate((A, B2, A)): [bar(2 + i * 4 + j, c, 1 if i == 0 else 2, j == 3) for j, c in enumerate(ch)]; s.drum(8 + i * 16, CRASH, .75); s.line(2, 8 + i * 16, m, .92); (s.line(4, 8 + i * 16, m, .6, tr=-12) if i else None)
    at = 56; [[s.n(x, at + q, d, n + 12, 1) for x in (3, 0) for n in voice(C(c), 60)] for q, d, c in ((0, .4, 'F'), (.75, .4, 'G'), (1.5, 2.4, 'A'))]; [(s.drum(at + q, KICK, 1), s.drum(at + q, SNARE, .95), s.n(1, at + q, .4 if q < 1.5 else 2.2, m, 1)) for q, m in ((0, 41), (.75, 43), (1.5, 33))]; s.n(2, at + 1.5, 2.4, P('C#7'), .8); s.n(2, at + 1.5, 2.4, P('E6'), .8); s.drum(at + 1.5, CRASH, 1); save('psynth', s.render('psynth', at * s.B + 1.5 * s.B + 1.9, lufs=-15.5))
def solo(name):
    keep = Song.render; res = {}
    def f(s, n, secs, loop=False, fade=0, lufs=-16, gain=.5):
        ev = s.ev; m = pyln.Meter(SR)
        for c in s.prog:
            s.ev = [e for e in ev if e[2] == c]
            if not s.ev: continue
            mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000)); p, vol, pan, rev = s.prog[c]; ms = [(0, 1, mido.Message('program_change', channel=c, program=p)), (0, 2, mido.Message('control_change', channel=c, control=7, value=vol))]
            for t, d, ch, nn, v in s.ev: ms += [(t, 4, mido.Message('note_on', channel=ch, note=int(nn), velocity=max(1, min(127, int(v * 127))))), (t + d, 3, mido.Message('note_off', channel=ch, note=int(nn), velocity=0))]
            ms.sort(key=lambda x: (x[0], x[1])); last = 0
            for t, _, mm in ms: k = int(round(t * 1920)); tr.append(mm.copy(time=max(0, k - last))); last = max(last, k)
            g = TMP + 'solo'; mf.save(g + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', str(SR), '-F', g + '.wav', SF2, g + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); y, _ = sf.read(g + '.wav'); res[c] = (p, round(m.integrated_loudness(y), 1))
        s.ev = ev; print(f'{n:7s}', ' '.join(f'{c}[{p}]:{l}' for c, (p, l) in res.items())); return np.zeros((SR * 2, 2))
    Song.render = f; globals()['save'] = lambda *a, **k: None; ALL[name](); Song.render = keep
ALL = dict(chase=chase, jing=jing, deck=deck, joy=joy, wish=wish, funk=funk, samba=samba, synth=synth)
if sys.argv[1:2] == ['solo']: [solo(n) for n in (sys.argv[2:] or ALL)]
else: [ALL[n]() for n in (sys.argv[1:] or ALL)]
