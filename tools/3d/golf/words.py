"""words.py: what the umpire says at the crazy golf, and Santa's ho ho ho. Needs Kokoro TTS v1.0 (Apache 2.0): kokoro-v1.0.onnx and
voices-v1.0.bin in the folder you run it from.  python3 words.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../art')
src = open(HERE + '/../art/make_umpire.py').read().split("if __name__")[0].replace("sys.path.insert(0,'/home/claude/snd')", 'pass').replace("/home/claude/v3/gsfx/ump/", HERE + '/../../../3d/gsfx/ump/')
ns = {'__file__': HERE + '/../art/make_umpire.py'}
exec(compile(src, 'ump', 'exec'), ns)
np, sg, sf = ns['np'], ns['sg'], ns['sf']
W = [('g_ace', 'Hole in one!', .92), ('g_eagle', 'Eagle! Superb.', .95), ('g_birdie', 'Birdie!', .95), ('g_par', 'Nicely done. Par.', 1.0), ('g_in', "And it's in.", 1.0), ('g_tee', 'First on the tee.', .98), ('g_last', 'The last hole!', .95), ('g_up', 'Better luck on the next one.', 1.0), ('g_record', 'A new course record!', .95)]
if 'santa' not in sys.argv:
    for k, t, s in W:
        print(k, round(ns['finish'](k, ns['trim'](ns['tts'](t, s))), 2))
# Santa: deeper and rounder than the umpire
a, _ = ns['K'].create('Ho! Ho! Ho!', voice='bm_lewis', speed=.82, lang='en-gb')
a = ns['trim'](a.astype(np.float64))
r = .84
n = int(len(a) / r)
x = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
x = sg.resample_poly(x, 147, 80)
SR = 44100
lo = sg.sosfiltfilt(sg.butter(2, [110, 420], 'band', fs=SR, output='sos'), x)
x = x + .55 * lo
R = np.random.default_rng(3)
m = int(.45 * SR)
h = sg.sosfilt(sg.butter(2, 2600, 'low', fs=SR, output='sos'), R.standard_normal(m) * np.exp(-np.arange(m) / SR / .10))
h /= np.sqrt((h ** 2).sum())
y = np.concatenate([x, np.zeros(m - 1)])
y = y + .16 * sg.fftconvolve(x, h)[:len(y)]
y = np.tanh(y / np.abs(y).max() * 1.5)
y *= .9 / np.abs(y).max()
y[-2000:] *= np.linspace(1, 0, 2000)
sf.write('/tmp/hoho.wav', y, SR)
import subprocess
o = HERE + '/../../../3d/golfset/hoho.mp3'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/hoho.wav', '-codec:a', 'libmp3lame', '-b:a', '80k', o], check=True)
print('hoho', round(len(y) / SR, 2), os.path.getsize(o) // 1024, 'KB')
