"""The four instruments the players play, one short recording every three semitones (3d/gsong/i/*.mp3), and the clunk for a missed note."""
import sys, os, subprocess, numpy as np, soundfile as sf; sys.path.insert(0, '/home/claude/pno'); import make_songs as K, mido
OUT = '/home/claude/v3/gsong/i/'; os.makedirs(OUT, exist_ok=True); SR = K.SR; NOTES = list(range(60, 91, 3))
def save(n, y, peak=.8, br='72k'):
    y = y / np.abs(y).max() * peak; f = int(.12 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]; c = int(.02 * SR); y = np.vstack([np.zeros((c, 2)), y]); y[:3] = 0; sf.write('/tmp/s.wav', y, SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/s.wav', '-codec:a', 'libmp3lame', '-b:a', br, OUT + n + '.mp3'], check=True); return os.path.getsize(OUT + n + '.mp3')
tot = 0
for m in NOTES:
    # the grand piano, with a little room round it
    x = K.pnote(12, m)[: int(2.8 * SR)].astype(float); w = np.random.default_rng(1).standard_normal((int(.5 * SR), 2)) * np.exp(-np.arange(int(.5 * SR)) / (.11 * SR))[:, None]; import scipy.signal as sg
    y = np.stack([sg.fftconvolve(x[:, c], w[:, c])[: len(x)] for c in (0, 1)], 1); y = x + y / np.abs(y).max() * np.abs(x).max() * .12; tot += save(f'p{m}', y)
    B = lambda ev, pr, name, d: K.play_band(ev, pr, int(d * SR), 60, name)
    tot += save(f'b{m}', B([(0, 2.4, 0, min(m + 12, 100), .9), (0, 2.4, 1, m, .8)], {0: (9, 110, 60), 1: (8, 96, 70)}, 'sb', 2.6)); tot += save(f's{m}', B([(0, 2.6, 0, m, .95), (0, 2.6, 1, m, .75), (0, 2.6, 2, m + 12, .4)], {0: (48, 110, 58), 1: (40, 96, 72), 2: (48, 90, 64)}, 'ss', 3.0)); tot += save(f'h{m}', B([(0, 2.4, 0, m, .85), (0, 2.4, 1, m - 12, .75)], {0: (56, 92, 60), 1: (60, 110, 70)}, 'sh', 2.8))
r = np.random.default_rng(2); t = np.arange(int(.22 * SR)) / SR; k = (np.sin(2 * np.pi * 96 * t) * np.exp(-t / .045) + .5 * np.sin(2 * np.pi * 211 * t) * np.exp(-t / .02) + .25 * r.standard_normal(len(t)) * np.exp(-t / .008)); tot += save('clunk', np.stack([k, k], 1), .5)
print(len(os.listdir(OUT)), 'files', tot // 1024, 'KB')
