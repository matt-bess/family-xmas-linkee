"""Arrange, play and record the carols. A rendered grand piano (Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0) and a small orchestra
(FluidR3 GM by Frank Wen, MIT) play the accompaniment. The tune itself is left out, bar a quiet flute to sing along to, because the players
play it. Also works out what each player has to tap. usage: make_songs.py [song ...]"""
import sys, os, json, math, subprocess, random, numpy as np, soundfile as sf, scipy.signal as sg, pyloudnorm as pyln, mido
sys.path.insert(0, '/home/claude/pno'); from songs import S, ORDER
SR = 44100; SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; OUT = '/home/claude/v3/gsong/'; os.makedirs(OUT, exist_ok=True); TMP = '/home/claude/pno/out/'
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def pitch(n):
    k = PC[n[0]]; i = 1
    while n[i] in '#b': k += 1 if n[i] == '#' else -1; i += 1
    return 12 * (int(n[i:]) + 1) + k
def chord(c):
    r = PC[c[0]]; i = 1
    if len(c) > 1 and c[1] in '#b': r += 1 if c[1] == '#' else -1; i = 2
    q = c[i:]; iv = [0, 3, 7] if q.startswith('m') else [0, 4, 7]
    if q.endswith('7'): iv = iv + [10]
    return r % 12, iv
# ---------- the real piano
_P = {}
def psample(v, m):
    names = {0: 'C', 3: 'D#', 6: 'F#', 9: 'A'}; b = min((n for n in range(21, 109) if n % 12 in names), key=lambda n: (abs(n - m), n)); k = (v, b)
    if k not in _P:
        y, sr = sf.read(f"/home/claude/pno/v{v}/package/audio/{names[b % 12]}{b // 12 - 1}v{v}.ogg"); i = np.where(np.abs(y).max(1) > .004)[0]; y = y[max(0, i[0] - 48):]; _P[k] = (y, sr)
    return _P[k][0], _P[k][1], m - b
_N = {}
def pnote(v, m):
    if (v, m) not in _N:
        y, sr, d = psample(v, m); r = sr / SR * 2 ** (d / 12); n = int(len(y) / r); t = np.arange(n) * r; i = t.astype(int).clip(0, len(y) - 2); f = (t - i)[:, None]; _N[(v, m)] = (y[i] * (1 - f) + y[i + 1] * f).astype(np.float32)
    return _N[(v, m)]
def play_piano(ev, L):
    b = np.zeros((L, 2), np.float32)
    for t, d, m, vel in ev:
        v = 4 if vel < .42 else 8 if vel < .74 else 12; x = pnote(v, m); g = vel * {4: 2.1, 8: 1.25, 12: .92}[v]; i = int(t * SR); n = min(len(x), int((d + .35) * SR), L - i)
        if n <= 0: continue
        e = np.ones(n, np.float32); r = int(.35 * SR); e[-r:] *= np.linspace(1, 0, min(r, n))[-min(r, n):] ** 1.6; b[i:i + n] += x[:n] * (e * g)[:, None]
    return b
# ---------- the orchestra
def play_band(ev, progs, L, bpm, name):
    """ev: (t, dur, channel, note, velocity 0..1)"""
    mf = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000)); ms = []
    for c, (p, vol, pan) in progs.items(): ms += [(0, 0, mido.Message('program_change', channel=c, program=p)), (0, 1, mido.Message('control_change', channel=c, control=7, value=vol)), (0, 1, mido.Message('control_change', channel=c, control=10, value=pan)), (0, 1, mido.Message('control_change', channel=c, control=91, value=62))]
    for t, d, c, n, v in ev: ms += [(t, 3, mido.Message('note_on', channel=c, note=int(n), velocity=max(1, min(127, int(v * 127))))), (t + d, 2, mido.Message('note_off', channel=c, note=int(n), velocity=0))]
    ms.sort(key=lambda x: (x[0], x[1])); last = 0
    for t, _, m in ms: k = int(round(t * 960)); tr.append(m.copy(time=max(0, k - last))); last = max(last, k)
    f = TMP + name; mf.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.55', '-r', str(SR), '-o', 'synth.reverb.room-size=.62', '-o', 'synth.reverb.level=.55', '-o', 'synth.reverb.width=.9', '-o', 'synth.chorus.active=0', '-F', f + '.wav', SF2, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); y, _ = sf.read(f + '.wav'); os.remove(f + '.wav'); y = y.astype(np.float32); return np.vstack([y, np.zeros((max(0, L - len(y)), 2), np.float32)])[:L]
STR, BASS, HORN, CHOIR, GLOCK, TUB, FLUTE, HARP, TIMP, DR, BRASS, CEL = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
PROG = {STR: (48, 74, 64), BASS: (32, 92, 60), HORN: (60, 62, 44), CHOIR: (52, 66, 70), GLOCK: (9, 70, 88), TUB: (14, 78, 40), FLUTE: (73, 58, 72), HARP: (46, 84, 34), TIMP: (47, 88, 52), DR: (40, 88, 64), BRASS: (61, 60, 80), CEL: (8, 96, 78)}
def arrange(k):
    s = S[k]; B = 60 / s['bpm']; nb = s['beats']; st = s['style']; r = random.Random(k); pn, bd = [], []; mels = s['mel'] if isinstance(s['mel'], list) else [s['mel']]; chs = s['ch'] if isinstance(s['ch'], list) else [s['ch']]; parts = s.get('parts') or [0] * len(s['words'])
    M = [[(pitch(x.split(':')[0]), float(x.split(':')[1])) for x in m.split() if x != '|'] for m in mels]; Ch = [[(chord(x.split(':')[0]), float(x.split(':')[1])) for x in c.split() if x != '|'] for c in chs]; secs = s['secs']
    ib = {2: 4, 3: 4, 4: 4 if s['bpm'] > 125 else 2}[nb] * nb; t0 = ib; mel, lines, mood = [], [], []; prev = [None]
    def voice(c, tr, lo=55, hi=69):
        rt, iv = c; pcs = [(rt + tr + i) % 12 for i in iv]; pcs = pcs if len(pcs) == 3 else [pcs[0], pcs[1], pcs[3]] if r.random() < .5 else pcs[1:]; best = None
        for a in range(lo, hi):
            v = [n for n in range(a, a + 12) if n % 12 in pcs][:3]
            if len(v) < 3 or v[0] != a or v[-1] > hi + 3: continue
            c2 = sum(abs(x - y) for x, y in zip(v, prev[0])) if prev[0] else abs(v[1] - 62)
            if best is None or c2 < best[0]: best = (c2, v)
        prev[0] = best[1]; return best[1]
    def bass(c, tr, five=False): n = (c[0] + tr + (7 if five else 0)) % 12; n += 36; return n if n >= 40 else n + 12
    def comp(cs, at, tr, lv, intro=False, last=False):
        """the accompaniment for a run of chords starting at beat `at`"""
        q = {1: .34, 2: .44, 3: .54, 4: .64}[lv]; b = at; tot = sum(d for _, d in cs); bars = int(round(tot / nb)); segs = []
        for c, d in cs: segs.append((b, d, c, voice(c, tr))); b += d
        def ca(x):
            for z in segs:
                if z[0] - 1e-6 <= x < z[0] + z[1] - 1e-6: return z
            return segs[-1]
        P = lambda t, d, n, v: pn.append((t * B, d * B, n, v)); E = lambda t, d, c, n, v: bd.append((t * B + r.uniform(0, .004), d * B, c, n, v))
        OF = 2 / 3 if s.get('tri') else .5; SL = 70 if s.get('sing') else 83   # three to a beat; and sleigh bells are for Christmas
        for bar in range(bars):
            for bt in range(nb):
                x = at + bar * nb + bt; b0, d, c, v = ca(x); new = abs(b0 - x) < 1e-6; strong = bt == 0 or nb == 4 and bt == 2; ba = bass(c, tr); b5 = bass(c, tr, not new and d >= 3)
                if st in ('stride', 'march', 'drive'):
                    if strong: P(x, .95, b5, q + .10); P(x, .95, b5 - 12 if b5 >= 45 else b5 + 12, q); E(x, .9, BASS, b5 - 12 if b5 > 45 else b5, q + .12)
                    elif new: P(x, .9, ba, q)
                    if not strong or st == 'march' or new and bt: [P(x, .42, n, q + (.02 if not strong else -.06)) for n in v]
                    if st == 'drive': [P(x + OF, .26, n, q - .06) for n in v[1:]]
                    if lv >= 3 and st == 'stride' and bt == nb - 1: [P(x + OF, .3, n, q - .04) for n in v[1:]]
                elif st == 'waltz':
                    if bt == 0: P(x, 1.0, ba, q + .12); P(x, 1.0, ba - 12 if ba >= 45 else ba + 12, q); E(x, .95, BASS, ba - 12 if ba > 45 else ba, q + .12)
                    else:
                        if new: P(x, .9, ba, q)
                        [P(x, .5, n, q) for n in v]
                    if lv >= 3 and bt == 2: P(x + OF, .4, v[2] + (12 if lv == 4 else 0), q - .05)
                elif st == 'lullaby':
                    A = [ba, v[0], v[1], v[2], v[1], v[0]]
                    if bt == 0 or new: P(x, d if new else 1.5, ba, q + .10); E(x, 2.8, BASS, ba - 12 if ba > 45 else ba, q)
                    P(x, 1.4, A[bt * 2], q); P(x + OF, 1.2, A[bt * 2 + 1], q - .05)
                else:
                    if new or strong: P(x, min(d, 2) if new else 1.4, ba, q + .10); P(x, min(d, 2) if new else 1.4, ba - 12 if ba >= 45 else ba + 12, q); E(x, min(d, 2), BASS, ba - 12 if ba > 45 else ba, q + .06)
                    [P(x, .92, n, q) for n in v]
                    if lv >= 4: P(x + OF, .5, v[(bt + 1) % 3] + 12, q - .12); 
                # bells, brushes and tambourine
                if not intro or bar >= bars // 2:
                    g = {1: .20, 2: .30, 3: .42, 4: .52}[lv]
                    if st == 'lullaby':
                        if bt == 0 and bar % 2 == 0: E(x, .5, DR, 81, .26 + .05 * lv)
                    elif st == 'hymn':
                        E(x, .3, DR, SL, g * (.55 if bt else .8))
                        if lv >= 4 and bt == nb - 1 and bar % 4 == 3: [E(x + i / 4, .2, DR, 38, .22 + .07 * i) for i in range(4)]
                    else:
                        E(x, .3, DR, SL, g * (1 if strong else .8)); E(x + OF, .3, DR, SL, g * .62)
                        if lv >= 2 and strong: E(x, .3, DR, 36, .42 + .06 * lv)
                        if lv >= 2 and not strong and not (nb == 3 and bt == 1 and lv < 3): E(x, .3, DR, 38, .24 + .07 * lv)
                        if lv >= 3: E(x, .2, DR, 42, .26); E(x + OF, .2, DR, 42, .17)
                        if lv >= 4 and not strong: E(x, .3, DR, 54, .42)
            x = at + bar * nb
            if lv >= 4 and bar % 4 == 0: c = ca(x)[2]; E(x, nb, TUB, (c[0] + tr) % 12 + 60, .50); E(x, 1, TIMP, 36 + (c[0] + tr) % 12 if (c[0] + tr) % 12 >= 4 else 48 + (c[0] + tr) % 12, .55)
            if lv >= 3 and bar % 2 == 1: v = ca(x + nb - 1)[3]; [E(x + nb - 1 + i / 4, .4, GLOCK, n, .30 + .04 * lv) for i, n in enumerate([v[0] + 24, v[1] + 24, v[2] + 24, v[1] + 24][: 4 if st != 'waltz' else 3])]
        for b0, d, c, v in segs:
            g = {1: .22, 2: .34, 3: .46, 4: .56}[lv]
            if lv >= 2 or st in ('lullaby', 'hymn'): [E(b0, d * .97, STR, n, g) for n in v]; E(b0, d * .97, STR, bass(c, tr), g * .9)
            if lv >= 3 and st not in ('lullaby',): [E(b0, d * .92, HORN, n, g * .85) for n in (v[0], v[2])]
            if lv >= 4 or st == 'lullaby' and lv >= 2: [E(b0, d * .97, CHOIR, n, g * .9) for n in v]
            if lv >= 4 and st not in ('lullaby',) and abs((b0 - at) % nb) < 1e-6: [E(b0, min(d, 1.5) * .8, BRASS, n, g * .8) for n in v]
    # the way in: the last line of the tune, with everybody finding their feet
    tr0 = secs[0][1]; m0, c0 = M[parts[secs[0][0]]], Ch[parts[secs[0][0]]]; tc = sum(d for _, d in c0); q = []; b = 0
    for c, d in c0:
        if b >= tc - ib - 1e-6: q.append((c, d))
        b += d
    comp(q, 0, tr0, max(1, secs[0][2] - 1), intro=True); pk0 = s['pick'] if parts[secs[0][0]] == 0 else 0; b = -pk0
    for n, d in m0:
        x = b - (tc - ib)
        if x >= -1e-6 and x + min(d, 1) <= ib - pk0 + 1e-6: bd.append((x * B, min(d, ib - pk0 - x) * B * .95, CEL, n + tr0 + 12, .55)); bd.append((x * B, min(d, ib - pk0 - x) * B * .95, FLUTE, n + tr0, .40))
        b += d
    for i in range(nb): bd.append(((ib - nb + i) * B, .2, DR, 75, .42 if i else .55))
    at = ib
    for si, (w, tr, lv) in enumerate(secs):
        p = parts[w]; pk = s['pick'] if p == 0 else 0; comp(Ch[p], at, tr, lv); mood.append([round(at * B, 3), lv, tr])
        if lv == 4 and si:
            v = voice(Ch[p][0][0], tr); up = sorted(n + 12 * o for o in range(-1, 3) for n in v); [bd.append(((at - 1 + i / len(up)) * B, 1.2 * B, HARP, n, .40 + .02 * i)) for i, n in enumerate(up)]; bd.append((at * B, 2, DR, 49, .46))
        W = s['words'][w].split(); b = at - pk; j = 0; line = []; new = True
        for n, d in M[p]:
            while W[j] == '/':
                j += 1; new = True
            if new and line: lines.append(line); line = []
            new = False; tx = W[j]; j += 1; i = len(mel); mel.append([b * B, d * B, n + tr, si]); line.append([round(b * B, 3), '' if tx == '_' else tx.rstrip('-') if tx != '-' else '', 1 if tx.endswith('-') else 0, round(d * B, 3)]); bd.append((b * B, d * B * .94, FLUTE, n + tr, .30 if lv < 4 else .36)); b += d
        if line: lines.append(line)
        at += sum(d for _, d in Ch[p])
    # the finish
    c, d = Ch[parts[secs[-1][0]]][-1]; tr = secs[-1][1]; v = voice(c, tr); big = secs[-1][2] >= 4; e = at; [pn.append((e * B, 4 * B + 1.4, n, .66 if big else .5)) for n in [bass(c, tr) - 12 if bass(c, tr) >= 45 else bass(c, tr), bass(c, tr)] + v + [v[0] + 12]]; [bd.append((e * B, 4 * B + .6, STR, n, .60)) for n in v + [bass(c, tr)]]; [bd.append((e * B, 4 * B + .5, CHOIR, n, .5)) for n in v]; bd.append((e * B, 4, TUB, (c[0] + tr) % 12 + 60, .7)); bd.append((e * B, 1, TIMP, 40 if c[0] + tr < 0 else 36 + (c[0] + tr) % 12, .8))
    if st not in ('lullaby',): [bd.append((e * B, 4 * B, HORN, n, .5)) for n in v]; [bd.append((e * B, 2.2 * B, BRASS, n, .52)) for n in v]; bd.append((e * B, 2, DR, 49, .6)); [bd.append((e * B + i * .055, .06, TIMP, 36 + (c[0] + tr) % 12, .30 + .012 * i)) for i in range(int(3 * B / .055))]
    [bd.append(((e + i / 4) * B, .6, GLOCK, n, .5)) for i, n in enumerate(sorted(x + 12 * o for o in (1, 2) for x in v))]
    lead = .60; end = at * B + 4 * B + 2.2; L = int((lead + end + .5) * SR); pn = [(t + lead, d, m, v) for t, d, m, v in pn]; bd = [(max(0, t + lead), d, c, n, v) for t, d, c, n, v in bd]
    CT = []; at2 = ib
    for w, tr, lv in secs:
        for c, d in Ch[parts[w]]: CT.append((lead + at2 * B, lead + (at2 + d) * B, {(c[0] + tr + i) % 12 for i in c[1]})); at2 += d
    chat = lambda t: next((x[2] for x in CT if x[0] - .01 <= t < x[1] - .01), CT[-1][2])
    return dict(chat=chat, s=s, B=B, nb=nb, pn=pn, bd=bd, mel=[[t + lead, d, n, i] for t, d, n, i in mel], lines=[[[round(x[0] + lead, 3), *x[1:]] for x in l] for l in lines], mood=[[round(x[0] + lead, 3), *x[1:]] for x in mood], lead=lead, start=lead + ib * B, end=lead + end - 1.6, last=lead + at * B, L=L)
def lanes(ns, n):
    """which lane each note goes in: up the scale goes right, down goes left, the same note stays put"""
    if not ns: return []
    ps = [x[2] for x in ns]; C = [[0] * n for _ in ns]; bk = [[0] * n for _ in ns]
    def want(d): a = abs(d); return 0 if a == 0 else (1 if a <= 3 else 2 if a <= 8 else 3) * (1 if d > 0 else -1)
    for i in range(len(ns)):
        lo = min(ps[max(0, i - 6):i + 7]); hi = max(ps[max(0, i - 6):i + 7]); mid = (ps[i] - lo) / max(1, hi - lo) * (n - 1)
        for l in range(n):
            c = .20 * abs(l - mid)
            if i == 0: C[i][l] = c; continue
            w = want(ps[i] - ps[i - 1]); w = max(-(n - 1), min(n - 1, w)); best = None
            for a in range(n):
                g = l - a; k = 0 if g == w else (2.6 if w == 0 or g == 0 else 2.2 if g * w < 0 else .55 * abs(g - w)); k = k * (.35 if ns[i][0] - ns[i - 1][0] > 1.6 else 1); z = C[i - 1][a] + k
                if best is None or z < best[0]: best = (z, a)
            C[i][l] = c + best[0]; bk[i][l] = best[1]
    l = min(range(n), key=lambda x: C[-1][x]); o = [l]
    for i in range(len(ns) - 1, 0, -1): l = bk[i][l]; o.append(l)
    return o[::-1]
def chart(A, lv):
    B, nb = A['B'], A['nb']; ns = [x for x in A['mel']]; gap = {'easy': .60, 'medium': .33, 'hard': .12}[lv]; W = []
    for i, (t, d, m, si) in enumerate(ns):
        b = (t - A['start']) / B; ph = b % nb; on = abs(ph - round(ph)) < .02; p = round(ph) % nb; w = (4 if p == 0 else 3 if nb == 4 and p == 2 else 2) if on else .6; W.append((w + min(d, 1.6) * .7, i))
    keep = []; 
    for w, i in sorted(W, key=lambda x: (-x[0], x[1])):
        if all(abs(ns[i][0] - ns[j][0]) >= gap - .012 for j in keep): keep.append(i)
    keep.sort(); q = [list(ns[i]) + [0] for i in keep]
    if lv == 'hard':
        F = []
        for j, x in enumerate(q):
            nx = q[j + 1][0] if j + 1 < len(q) else A['last']; free = (nx - x[0]) / B
            if free >= 2.9 and x[1] / B >= 1.9:
                c = A['chat'](x[0] + B); step = .5 if B * .5 >= .19 else 1; k = int((free - 1) / step); up = [m for m in range(60, 92) if m % 12 in c and m > x[2]]
                for i in range(min(k, 6 if step == .5 else 4)): F.append([x[0] + B * (1 + i * step), step * B, up[min(i, len(up) - 1) if i < 4 else 6 - i], x[3], up[min(i, len(up) - 1) if i < 4 else 6 - i]])
        q = sorted(q + F)
    n = 3 if lv == 'easy' else 4; L = lanes(q, n); out = []; hmin = {'easy': 1.05, 'medium': .85, 'hard': .72}[lv]
    # a phrase of star notes about every quarter of the song
    ls = [(l[0][0] - .02, l[-1][0] + l[-1][3] - .02) for l in A['lines']]; stars = [ls[i] for i in range(1, len(ls), max(3, round(len(ls) / 4.6)))][:5]
    for j, ((t, d, m, si, fm), l) in enumerate(zip(q, L)):
        nx = q[j + 1][0] if j + 1 < len(q) else 1e9; room = min(d, nx - t - .16); h = round(room - .10, 3) if min(d, nx - t) >= hmin and room > .5 else 0; sp = next((k + 1 for k, (a, b) in enumerate(stars) if a <= t < b), 0); out.append([round(t, 3), l, h, sp] + ([fm] if fm else []))
        b = (t - A['start']) / B; ph = b % nb
        if lv == 'hard' and (ph < .02 or ph > nb - .02) and nx - t > .42 and (j == 0 or t - q[j - 1][0] > .28) and (round(b / nb) % 2 == 0): out.append([round(t, 3), (l + 2) % 4, h, sp])
    out.sort(); return dict(n=n, notes=out)
def master(x):
    x = x - x.mean(0); sos = sg.butter(2, 32, 'high', fs=SR, output='sos'); x = sg.sosfilt(sos, x, axis=0); e = np.abs(x).max(1); a = np.exp(-1 / (.12 * SR)); env = sg.lfilter([1 - a], [1, -a], e) + 1e-5; g = np.minimum(1, (.16 / env)) ** .34; x = x * g[:, None]; m = pyln.Meter(SR); x = x * 10 ** ((-17.5 - m.integrated_loudness(x)) / 20); return np.where(np.abs(x) > .82, np.sign(x) * (.82 + .15 * np.tanh((np.abs(x) - .82) / .15)), x)
def make(k):
    A = arrange(k); L = A['L']; y = play_piano(A['pn'], L) * .62 + play_band(A['bd'], PROG, L, A['s']['bpm'], k) * 1.0; f = int(1.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.4; y = master(y); y[: int(A['lead'] * SR) - 300] = 0
    # a click right at the start, taken off again by the page: it shows exactly where the recording begins, whatever the browser's decoder adds
    c = int(.100 * SR); y[c:c + 40] += (.7 * np.sin(np.arange(40) * .9) * np.hanning(40))[:, None]; sf.write(TMP + k + '.wav', y, SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', TMP + k + '.wav', '-codec:a', 'libmp3lame', '-b:a', '112k', OUT + k + '.mp3'], check=True)
    s = A['s']; ch = {lv: chart(A, lv) for lv in ('easy', 'medium', 'hard')}; keys = sorted({(round(t, 2), min(2.0, round(d, 2)), m) for t, d, m, v in A['pn']}); js = dict(id=k, t=s['t'], by=s['by'], hard=s['hard'], **({'g': 1} if s.get('sing') else {}), bpm=s['bpm'], beats=s['beats'], B=round(A['B'], 5), click=.100, start=round(A['start'], 3), last=round(A['last'], 3), end=round(A['end'], 3), mel=[[round(t, 3), round(d, 3), m] for t, d, m, _ in A['mel']], lines=A['lines'], mood=A['mood'], keys=[list(x) for x in keys], ch={lv: dict(n=c['n'], notes=c['notes']) for lv, c in ch.items()}); json.dump(js, open(OUT + k + '.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    span = A['last'] - A['start']; print(f"{k} {A['end']:5.1f}s  " + '  '.join(f"{lv} {len(c['notes'])} notes, {len(c['notes']) / span:.1f}/s, {sum(1 for n in c['notes'] if n[2])} held" for lv, c in ch.items()), f"  {os.path.getsize(OUT + k + '.mp3') // 1024} KB, json {os.path.getsize(OUT + k + '.json') // 1024} KB", flush=True)
if __name__ == '__main__':
    for k in (sys.argv[1:] or ORDER): make(k)
    L = [json.load(open(OUT + k + '.json')) for k in ORDER if os.path.exists(OUT + k + '.json')]; json.dump([dict(id=x['id'], t=x['t'], by=x['by'], hard=x['hard'], secs=round(x['end']), **({'g': 1} if x.get('g') else {})) for x in L], open(OUT + 'index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
