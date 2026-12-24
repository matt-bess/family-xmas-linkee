"""The landlady of the Marley Arms: everything in lines.py, said by voice.py, then put in the pub (3d/pubset/snd/v-*.mp3 and words.json).
  python3 landlady.py say [part of a name …]    says them, a few takes of each, and keeps the best in W (carries on where it left off)
  python3 landlady.py pub                       puts what's in W in the room and writes the mp3s"""
import sys, os, json, subprocess, time
import numpy as np, soundfile as sf, scipy.signal as sg, pyloudnorm as pyln
from lines import everything
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '3d', 'pubset', 'snd')) + '/'; W = '/home/claude/build/snd/landlady/'; os.makedirs(W, exist_ok=True); SR = 44100
# what she's like: the voice being copied is saying this
WHO = ("Oh, that was brilliant! I can't believe you did that! Come on then, who's next? You lot are absolutely terrible at this, honestly. Ha! I love it.", {'bf_isabella': .7, 'bf_emma': .3})
def takes(only=()):
    import voice as v
    ref = v.prompt(*WHO); note = json.load(open(W + 'notes.json')) if os.path.exists(W + 'notes.json') else {}; t0 = time.time(); E = [e for e in everything() if not only or any(o in e[0] for o in only)]
    for n, (k, t) in enumerate(E):
        if k in note and note[k]['t'] == t and not only: continue
        good, any_ = [], []
        for i in range(5):
            x, sr = v.say(t, ref); d = len(x) / sr; h = v.hear(x, sr); w = v.wrong(t, h); m = v.natural(x, sr); r, f = v.lively(x, sr); per = d / max(1, len(t.split())); q = (m + .05 * min(r, 14) - 6 * w - (1 if per > .75 or per < .16 else 0), i, x, sr, dict(t=t, h=h, wrong=round(w, 2), mos=round(m, 2), range=round(r, 1), pitch=round(f), d=round(d, 2)))
            any_.append(q)
            if w == 0 and m > 3.75 and .16 < per < .75: good.append(q)
            if len(good) == 2 or good and m > 4.05 and r > 7.5: break
        b = max(good or any_, key=lambda q: q[0]); sf.write(W + k + '.wav', b[2], b[3]); note[k] = {**b[4], 'n': len(any_), 'ok': bool(good)}; json.dump(note, open(W + 'notes.json', 'w'), indent=0)
        print(f"{n + 1}/{len(E)} {time.time() - t0:.0f}s {k:14s} {'  ' if good else '??'} {b[4]['mos']:.2f} {b[4]['range']:4.1f} {len(any_)}  {t}{'' if good else '   HEARD: ' + b[4]['h']}", flush=True)
def f(kind, fc, x, o=2, sr=SR): return sg.sosfiltfilt(sg.butter(o, fc, kind, fs=sr, output='sos'), x)
def trim(a, sr):
    e = np.sqrt(np.convolve(a ** 2, np.ones(int(.01 * sr)) / int(.01 * sr), 'same')); i = np.where(e > .02 * e.max())[0]; a = a[max(0, i[0] - int(.020 * sr)):i[-1] + int(.09 * sr)].copy(); n = int(.006 * sr); a[:n] *= np.linspace(0, 1, n); n = int(.05 * sr); a[-n:] *= np.linspace(1, 0, n); return a
ir = None
def pub(name, lufs=-16.0):
    """across the bar: near and natural, with only a breath of the room behind her"""
    global ir
    a, sr = sf.read(W + name + '.wav'); x = sg.resample_poly(trim(a, sr), 147, 80) if sr == 24000 else a; x = f('high', 85, np.concatenate([x, np.zeros(600)])); x = x + .12 * f('band', [2600, 5200], x)
    e = np.sqrt(sg.lfilter([.004], [1, -.996], x ** 2) + 1e-7); x = x * np.minimum(1, (.12 / e)) ** .28
    if ir is None:
        r = np.random.default_rng(3); n = int(.45 * SR); t = np.arange(n) / SR; h = f('low', 3200, r.standard_normal(n) * np.exp(-t / .085)); h[:int(.010 * SR)] = 0; ir = h / np.sqrt((h ** 2).sum())
    w = sg.fftconvolve(x, ir)[:len(x) + int(.22 * SR)]; y = np.concatenate([x, np.zeros(len(w) - len(x))]) + .085 * w; n = int(.06 * SR); y[-n:] *= np.linspace(1, 0, n) ** 1.5
    y = y * 10 ** ((lufs - pyln.Meter(SR, block_size=min(.2, len(y) / SR * .9)).integrated_loudness(y)) / 20); k = np.abs(y).max(); y = np.tanh(y * 1.02) if k > .9 else y; p = W + 'pub.tmp.wav'; sf.write(p, np.clip(y, -.96, .96), SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-codec:a', 'libmp3lame', '-b:a', '64k', OUT + 'v-' + name + '.mp3'], check=True); return len(y) / SR
if __name__ == '__main__':
    if sys.argv[1:2] == ['say']: takes(sys.argv[2:])
    elif sys.argv[1:2] == ['pub']:
        for g in os.listdir(OUT):
            if g.startswith('v-'): os.remove(OUT + g)
        l = {k: round(pub(k), 2) for k, _ in everything() if os.path.exists(W + k + '.wav')}; json.dump(list(l), open(OUT + 'words.json', 'w')); print(len(l), 'lines,', sum(os.path.getsize(OUT + g) for g in os.listdir(OUT) if g.startswith('v-')) // 1024, 'KB,', round(sum(l.values())), 'seconds')
    else: print(__doc__)
