"""A voice that sounds like a person: Pocket TTS (Kyutai; weights CC BY 4.0) says a line a few different ways, and the best way's kept. The landlady herself isn't
anybody real: her voice is made up, from a mixture of two Kokoro voices (Apache 2.0), and Pocket TTS copies that. Every take's listened to by Whisper (are the words
right?), scored for how natural it sounds by UTMOS22 (1 to 5, trained on what listeners said), and measured for how much its pitch moves (flat is dull).

  pip install kokoro-onnx sherpa-onnx soundfile pyworld pyloudnorm torch torchaudio
  In B: kokoro-v1.0.onnx, voices-v1.0.bin   github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/
        sherpa-onnx-pocket-tts-2026-01-26   github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/<name>.tar.bz2
        sherpa-onnx-whisper-base.en         github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/<name>.tar.bz2
        utmos.pt                            github.com/tarepan/SpeechMOS/releases/download/v1.0.0/utmos22_strong_step7459_v1.pt"""
import os, re, contextlib, numpy as np, sherpa_onnx, pyworld as pw, torch, torch.nn as nn, torch.nn.functional as F, torchaudio
from kokoro_onnx import Kokoro
B = os.environ.get('VOICES', '/home/claude/build/snd/'); M = B + 'm/'; D = M + 'sherpa-onnx-pocket-tts-2026-01-26/'; A = M + 'sherpa-onnx-whisper-base.en/'
@contextlib.contextmanager
def hush():
    """the speech library talks to the screen from C++"""
    s = os.dup(2); o = os.dup(1); n = os.open(os.devnull, os.O_WRONLY); os.dup2(n, 2); os.dup2(n, 1)
    try: yield
    finally: os.dup2(s, 2); os.dup2(o, 1); os.close(n); os.close(s); os.close(o)
K = Kokoro(B + 'kokoro-v1.0.onnx', B + 'voices-v1.0.bin')
P = sherpa_onnx.OfflineTtsPocketModelConfig(lm_flow=D + 'lm_flow.onnx', lm_main=D + 'lm_main.onnx', encoder=D + 'encoder.onnx', decoder=D + 'decoder.onnx', text_conditioner=D + 'text_conditioner.onnx', vocab_json=D + 'vocab.json', token_scores_json=D + 'token_scores.json')
T = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(pocket=P, num_threads=2, provider='cpu')))
R = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=A + 'base.en-encoder.int8.onnx', decoder=A + 'base.en-decoder.int8.onnx', tokens=A + 'base.en-tokens.txt', num_threads=2, language='en', task='transcribe')
def prompt(text, mix, sp=1.0):
    a, sr = K.create(text, voice=sum(K.voices[k] * w for k, w in mix.items()), speed=sp, lang='en-gb'); return a.astype(np.float32), sr
def say(t, ref):
    g = sherpa_onnx.GenerationConfig(); g.reference_audio = ref[0].tolist(); g.reference_sample_rate = ref[1]
    with hush(): o = T.generate(t, g)
    return np.array(o.samples, np.float64), o.sample_rate
def hear(x, sr):
    s = R.create_stream(); x = np.concatenate([np.zeros(int(sr * .25)), x, np.zeros(int(sr * .35))]).astype(np.float32)
    with hush(): s.accept_waveform(sr, x); R.decode_stream(s)
    return s.result.text.strip()
W = dict(zip(map(str, range(17)), 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen'.split()))
def words(t):
    t = re.sub(r"[^a-z0-9' ]", ' ', t.lower().replace('’', "'")); t = ' '.join(W.get(w, w) for w in t.split())
    t = re.sub(r'\b(ooh+|oh+|ah+|oo+|er|erm|uh|hey|whoosh|woosh|shush|shh+|as|and|that|the|a)\b', '', t).replace("'", ''); return [{'practicing': 'practising', 'wellie': 'welly', 'touched': 'touch', 'gray': 'grey', 'molly': 'marley', 'mali': 'marley', 'marly': 'marley', 'reds': 'red', 'blues': 'blue', 'read': 'red', 'blew': 'blue'}.get(w, w) for w in t.split()]
def wrong(want, got):
    """how many words are wrong, as a share of all of them"""
    a, b = words(want), words(got)
    if not a: return 0. if len(b) < 2 else 1.
    d = np.zeros((len(a) + 1, len(b) + 1)); d[:, 0] = range(len(a) + 1); d[0, :] = range(len(b) + 1)
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1): d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    return d[-1, -1] / len(a)
def lively(x, sr):
    """how far the pitch moves, in semitones, and where it usually is"""
    x = np.asarray(x, np.float64); f, t = pw.dio(x, sr, f0_floor=90, f0_ceil=600, frame_period=8); f = pw.stonemask(x, f, t, sr); v = f[f > 0]
    if len(v) < 8: return 0., 0.
    s = 12 * np.log2(v); return float(np.percentile(s, 95) - np.percentile(s, 5)), float(np.median(v))
# ---------- UTMOS22 (strong): wav2vec 2.0, a BLSTM and two layers, written out so that nothing else has to be fetched ----------
S = torch.load(M + 'utmos.pt', map_location='cpu', weights_only=True); w_ = 'wav2vec2.'
_l = nn.LSTM(1024, 512, batch_first=True, bidirectional=True); _l.load_state_dict({k[6:]: v for k, v in S.items() if k.startswith('blstm.')})
def lin(x, n): return F.linear(x, S[n + '.weight'], S[n + '.bias'])
def ln(x, n): return F.layer_norm(x, x.shape[-1:], S[n + '.weight'], S[n + '.bias'])
_g, _v = S[w_ + 'encoder.pos_conv.0.weight_g'], S[w_ + 'encoder.pos_conv.0.weight_v']; PC = _v * (_g / _v.norm(dim=(0, 1), keepdim=True))
@torch.no_grad()
def natural(x, sr):
    x = torch.as_tensor(x, dtype=torch.float32).reshape(1, -1)
    if sr != 16000: x = torchaudio.functional.resample(x, sr, 16000)
    if x.shape[1] < 8000: x = F.pad(x, (0, 8000 - x.shape[1]))
    h = x[:, None]
    for i, (k, st) in enumerate([(10, 5), (3, 2), (3, 2), (3, 2), (3, 2), (2, 2), (2, 2)]):
        h = F.conv1d(h, S[w_ + f'feature_extractor.conv_layers.{i}.0.weight'], stride=st)
        if i == 0: h = F.group_norm(h, 512, S[w_ + 'feature_extractor.conv_layers.0.2.weight'], S[w_ + 'feature_extractor.conv_layers.0.2.bias'])
        h = F.gelu(h)
    h = lin(ln(h.transpose(1, 2), w_ + 'layer_norm'), w_ + 'post_extract_proj')
    p = F.gelu(F.conv1d(h.transpose(1, 2), PC, S[w_ + 'encoder.pos_conv.0.bias'], padding=64, groups=16)[:, :, :-1]).transpose(1, 2); h = ln(h + p, w_ + 'encoder.layer_norm')
    for i in range(12):
        L = w_ + f'encoder.layers.{i}.'; b, t, c = h.shape; q, k, v = [lin(h, L + 'self_attn.' + n).view(b, t, 12, 64).transpose(1, 2) for n in ('q_proj', 'k_proj', 'v_proj')]
        a = F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(b, t, c); h = ln(h + lin(a, L + 'self_attn.out_proj'), L + 'self_attn_layer_norm'); h = ln(h + lin(F.gelu(lin(h, L + 'fc1')), L + 'fc2'), L + 'final_layer_norm')
    t = h.shape[1]; z = torch.cat([h, S['domain_emb'].expand(t, -1)[None], S['judge_emb'].expand(t, -1)[None]], -1); z, _ = _l(z); return float(lin(F.relu(lin(z, 'projection.0')), 'projection.2').mean() * 2 + 3)
