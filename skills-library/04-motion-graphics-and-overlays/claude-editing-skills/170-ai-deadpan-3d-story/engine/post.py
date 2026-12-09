"""post.py reels/<slug> <work>: burn captions + mix voice, ambience beds and hits -> <work>/final.mp4.
Everything is synthesised, no sound files needed: beds (plaza birds/murmur, rain, crowd claps, time-lapse ticks, dusk) and hits
(thud, whoosh, riser, pop, sting). A hit can also name a WAV with "file" (looked up in $REEL_FX or next to sound.json).
Times in sound.json: seconds, "end", "<line>.start|end[+-x]" or "<line>.<word index>[+-x]"."""
import json, re, subprocess, sys, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

reel, work = sys.argv[1], sys.argv[2]; SR = 48000; R = np.random.default_rng(7)
tl = json.load(open(f'{work}/timeline.json')); cap = json.load(open(f'{work}/captions.json')); snd = json.load(open(f'{reel}/sound.json'))
FX = os.environ.get('REEL_FX', reel)
D = tl['duration']; N = int(D * SR)

def when(x):
    if isinstance(x, (int, float)): return float(x)
    if x == 'end': return D
    m = re.match(r'(\w+)\.(\w+)([+-][\d.]+)?$', x); line, k, off = m.group(1), m.group(2), float(m.group(3) or 0)
    if k in ('start', 'end'): return tl['lines'][line][k] + off
    return [w for w in tl['words'] if w['line'] == line][int(k)]['s'] + off

def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def low(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
def chirps(n, rate, gain):
    o = np.zeros(n)
    for _ in range(int(n / SR * rate)):
        a = R.integers(0, max(1, n - SR)); f0 = R.uniform(2600, 5200); k = R.integers(2, 6)
        for j in range(k):
            L = int(SR * R.uniform(0.04, 0.09)); t = np.arange(L) / SR; s = a + j * int(SR * R.uniform(0.07, 0.12))
            if s + L >= n: break
            o[s:s + L] += np.sin(2 * np.pi * (f0 * t + R.uniform(-1, 1) * 9000 * t * t)) * np.hanning(L) * gain * R.uniform(0.4, 1)
    return o
def claps(n, rate, gain):
    o = np.zeros(n); env = np.exp(-np.arange(int(SR * 0.03)) / (SR * 0.006))
    for _ in range(int(n / SR * rate)):
        a = R.integers(0, n - len(env)); o[a:a + len(env)] += band(R.standard_normal(len(env)), 900, 3500) * env * gain * R.uniform(0.3, 1)
    return o
def bed(kind, n):
    w = R.standard_normal(n)
    if kind == 'plaza': return low(w, 380) * 0.5 + band(w, 300, 1800) * 0.05 + chirps(n, 1.2, 0.05)
    if kind == 'dusk': return low(w, 300) * 0.4 + chirps(n, 0.5, 0.035)
    if kind == 'rain': return band(w, 1200, 9000) * 0.22 + low(R.standard_normal(n), 200) * 0.5
    if kind == 'crowd': return low(w, 380) * 0.5 + claps(n, 45, 0.5) * np.clip(np.linspace(0, 6, n), 0, 1) * np.clip(np.linspace(4, 0, n), 0.25, 1)
    if kind == 'time':
        o = low(w, 300) * 0.3; t = np.arange(int(SR * 0.012))
        for i in range(int(n / SR * 9)): a = int(i * SR / 9); o[a:a + len(t)] += np.sin(2 * np.pi * 2400 * t / SR) * np.exp(-t / 120) * 0.12 if a + len(t) < n else 0
        return o
mix = np.zeros(N)
for b in snd['beds']:
    a, e = int(when(b['from']) * SR), min(N, int(when(b['to']) * SR)); x = bed(b['type'], e - a); f = min(int(0.08 * SR), (e - a) // 4)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); mix[a:e] += x / (np.abs(x).max() + 1e-9) * b['gain'] * 0.25
def hit(kind):
    t = np.arange(int(SR * {'thud': 0.9, 'whoosh': 0.8, 'riser': 2.2, 'pop': 0.15, 'sting': 1.6}[kind])) / SR; n = len(t); w = R.standard_normal(n)
    if kind == 'thud': return np.sin(2 * np.pi * (55 * t - 18 * t * t)) * np.exp(-t * 6) + low(w, 200) * np.exp(-t * 30) * 0.6
    if kind == 'whoosh': return band(w, 300, 4000) * np.sin(np.pi * t / t[-1]) ** 2
    if kind == 'riser': return band(w, 500, 6000) * (t / t[-1]) ** 2 + np.sin(2 * np.pi * (200 * t + 300 * t * t)) * (t / t[-1]) ** 3 * 0.3
    if kind == 'pop': return np.sin(2 * np.pi * (900 * t - 1500 * t * t)) * np.exp(-t * 40)
    if kind == 'sting': return sum(np.sin(2 * np.pi * f * t) for f in (220, 261.6, 329.6)) * np.exp(-t * 2.2) / 3
for h in snd['hits']:
    if 'synth' in h: x = hit(h['synth'])
    else:
        sr, x = wavfile.read(os.path.join(FX, h['file'])); x = x.astype(np.float64); x = x.mean(1) if x.ndim > 1 else x
        if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    x /= np.abs(x).max() + 1e-9; a = int(when(h['at']) * SR); x = x[:N - a]; mix[a:a + len(x)] += x * h['gain'] * 0.5
sr, v = wavfile.read(f'{work}/voice.wav'); v = v.astype(np.float64); v = v.mean(1) if v.ndim > 1 else v; v /= np.abs(v).max() + 1e-9
out = np.zeros(N); out[:min(N, len(v))] += v[:N] * 0.9; out += mix; out /= max(1, np.abs(out).max() / 0.97)
wavfile.write(f'{work}/mix.wav', SR, (out * 32767).astype(np.int16))

def ts(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: C,Fredoka,84,&H00FFFFFF,&H00FFFFFF,&H50000000,&H64000000,-1,0,0,0,100,100,0,0,1,4,2.5,2,80,80,330,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for c in cap: ass.append(f"Dialogue: 0,{ts(c['s'])},{ts(c['e'])},C,,0,0,0,,{{\\fscx92\\fscy92\\t(0,70,\\fscx100\\fscy100)}}{c['t']}")
open(f'{work}/captions.ass', 'w').write('\n'.join(ass) + '\n')
fonts = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{work}/picture.mp4', '-i', f'{work}/mix.wav', '-vf', f"ass={work}/captions.ass:fontsdir={fonts}",
                '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{work}/final.mp4'], check=True)
print('wrote', f'{work}/final.mp4')
