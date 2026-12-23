"""The trailer's own soundtrack, made from scratch here, so it needs no license or credit. python music.py out.wav
120 beats a minute; every sound sits on a cut or a tap in shots.js."""
import sys, wave
import numpy as np
SR, END, BEAT = 48000, 19.5, .5
N = int(SR * END); rng = np.random.default_rng(7); T = np.arange(N) / SR
mix = np.zeros((N, 2)); wet = np.zeros((N, 2)); pump = np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def put(bus, at, x, gain=1., pan=0.):
    x = np.asarray(x); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    i = int(at * SR); n = min(len(x), N - i)
    if n > 0: bus[i:i + n] += x[:n] * gain
def band(x, lo, hi):                                       # a gentle band filter
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / np.sqrt(1 + (f / hi) ** 6) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6) if lo else 1)
    return np.fft.irfft(X * (g[:, None] if x.ndim == 2 else g), len(x), axis=0)
def t_(d): return np.arange(int(d * SR)) / SR
def edge(x, a=.005, r=.02): n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m) ** 2; return x

# ---- chords: F, G, A minor, C, F, G, A minor, C (two seconds each, from the reveal on)
CH = [(2, [53, 60, 64, 67, 72]), (4, [55, 59, 62, 69, 74]), (6, [57, 60, 64, 67, 71]), (8, [52, 60, 67, 71, 74]), (10, [53, 60, 64, 69, 72]), (12, [55, 62, 67, 71, 74]), (14, [57, 60, 64, 71, 76]), (16.5, [48, 60, 64, 67, 74])]
def pad(notes, d, bright):
    t = t_(d); y = np.zeros((len(t), 2))
    for i, m in enumerate(notes):
        for k, det in enumerate((-.07, -.025, .03, .08)):
            f = hz(m + det); ph = rng.random() * 2 * np.pi; s = sum(np.sin(2 * np.pi * f * h * t + ph * h) / h ** 1.25 for h in range(1, 9) if f * h < 9000); y[:, k % 2] += s * .8; y[:, 1 - k % 2] += s * .35
    return band(y, 110, bright) / len(notes)
for i, (at, notes) in enumerate(CH):
    end = CH[i + 1][0] if i + 1 < len(CH) else END; d = end - at + .35; y = pad(notes, d, 1500 + 260 * i); e = np.minimum(1, t_(d) / .18) * np.minimum(1, (d - t_(d)) / .35); put(pump, at, y[:len(e)] * e[:, None], .20)
d = 2.2; y = pad([45, 52, 57, 64], d, 700); put(mix, 0, y * (np.minimum(1, t_(d) / 1.4) * np.minimum(1, (d - t_(d)) / .25))[:, None], .26)

# ---- bass, under each chord
for i, (at, notes) in enumerate(CH):
    end = CH[i + 1][0] if i + 1 < len(CH) else END; root = notes[0] - 12
    while root > 43: root -= 12
    if at >= 16.5: t = t_(3); put(mix, at, edge(np.tanh(1.5 * np.sin(2 * np.pi * hz(root) * t)) * np.exp(-t / 1.6)), .30); continue
    b = at
    while b < end - 1e-6: t = t_(.46); f = hz(root + 12 * (round((b - at) / BEAT) % 4 == 3)); put(pump, b, edge(np.tanh(1.7 * np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / .5), .008, .05), .30); b += BEAT

# ---- plucked notes, one every eighth, climbing through the chord
def pluck(m, d=.7, b=1.): t = t_(d); f = hz(m); return edge((np.sin(2 * np.pi * f * t + 1.6 * b * np.exp(-t / .05) * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t / .22) + .25 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / .07)), .002)
order = [0, 2, 1, 3, 2, 4, 3, 1]
for i, (at, notes) in enumerate(CH[:-1]):
    end = CH[i + 1][0]; k = 0; b = at
    while b < end - 1e-6:
        m = notes[1:][order[k % 8] % 4] + 12; g = .105 * (1.2 if k % 4 == 0 else .85) * (.7 if b < 4 else 1); x = pluck(m); p = .45 * (-1) ** k
        for e in range(4): put(mix if e == 0 else wet, b + e * .375, x, g * .42 ** e, p * (-1) ** e)
        b += BEAT / 2; k += 1

# ---- drums: a soft kick on every beat, a clap on two and four, light hats
def kick(): t = t_(.38); return edge(np.sin(2 * np.pi * (46 * t + 95 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t / .12) + .12 * band(rng.standard_normal(len(t)), 2000, 7000) * np.exp(-t / .004), .001)
def clap(): t = t_(.24); x = band(rng.standard_normal((len(t), 2)), 900, 6500); return x * (np.exp(-t / .055) + .6 * np.exp(-np.abs(t - .011) / .004))[:, None]
def hat(): t = t_(.07); return band(rng.standard_normal(len(t)), 7500, 15000) * np.exp(-t / .016)
duck = np.ones(N); beats = [b for b in np.arange(2, 16.25, BEAT) if not 11.9 < b < 12.4]
for n, b in enumerate(beats):
    put(mix, b, kick(), .62 if b >= 4 or b == 2 else .45); i = int(b * SR); m = min(int(.30 * SR), N - i); duck[i:i + m] = np.minimum(duck[i:i + m], .38 + .62 * (np.arange(m) / m) ** .8)
    if b >= 4 and round(b / BEAT) % 2 == 1: put(mix, b, clap(), .11); put(wet, b, clap(), .05)
    if b >= 4:
        for o, g in ((.25, .15), (.375, .06)): put(mix, b + o, hat(), g, .3)
mix += pump * duck[:, None]

# ---- moves and moments
def whoosh(d, lo, hi, peak=.6):                             # air rushing past, left to right
    t = t_(d); u = t / d; x = np.zeros(len(t)); n = rng.standard_normal(len(t)); c = np.linspace(0, 1, 7)
    for i in range(7): x += band(n, lo * (hi / lo) ** c[i] * .8, lo * (hi / lo) ** c[i] * 1.5) * np.exp(-((np.where(u < peak, u / peak, (1 - u) / (1 - peak)) - c[i]) / .16) ** 2)
    x *= np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5); p = u * 1.4 - .7; return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1)
for at, d, g in ((2, .95, .55), (4, .6, .30), (5.5, .55, .28), (7, .6, .30), (8.5, .6, .30), (10.5, .55, .28), (12, .85, .42), (13.5, .9, .45), (16.5, .95, .48)): w = whoosh(d, 260, 5200); put(mix, at - d * .6, w, g); put(wet, at - d * .6, w, g * .3)
t = t_(1.55); u = t / 1.55; rise = band(rng.standard_normal(len(t)), 900, 8000) * u ** 3 * .16 + np.sin(2 * np.pi * np.cumsum(110 * 2 ** (u * 2)) / SR) * u ** 2 * .05; put(mix, .45, edge(rise, .01, .015), 1); put(mix, 14.95, edge(rise, .01, .015), .9)
def boom(): t = t_(1.8); return edge(np.sin(2 * np.pi * (34 * t + 60 * .09 * (1 - np.exp(-t / .09)))) * np.exp(-t / .5), .002)
put(mix, 2, boom(), .50); put(mix, 16.5, boom(), .55); put(mix, 13.5, boom(), .28)
for o, g in ((0, .5), (.055, .38)): t = t_(.05); put(mix, 5 + o, band(rng.standard_normal(len(t)), 1800, 9000) * np.exp(-t / .006), g)      # the shutter
for at, m in ((3.55, 79), (6.12, 79), (6.37, 83), (6.62, 86)): t = t_(.12); put(mix, at, edge(np.sin(2 * np.pi * hz(m) * t) * np.exp(-t / .025), .001), .16)   # taps
def chime(at, notes, g, step=.055):
    for i, m in enumerate(notes): t = t_(1.9); x = edge((np.sin(2 * np.pi * hz(m) * t) + .35 * np.sin(2 * np.pi * hz(m) * 2.756 * t) * np.exp(-t / .2)) * np.exp(-t / .55), .002); put(mix, at + i * step, x, g, (-.6, .5, -.2, .7, 0)[i % 5]); put(wet, at + i * step, x, g * 1.1)
chime(.35, [81, 88], .05); chime(2.05, [84, 88, 91, 96], .06); chime(8.55, [83, 86, 91, 95, 98], .085); chime(16.6, [84, 88, 91, 96, 103], .085, .08)
for i in range(18): t = t_(.03); put(mix, 13.85 + 1.1 * (i / 18) ** 1.5, edge(np.sin(2 * np.pi * (1500 + 45 * i) * t) * np.exp(-t / .006), .001, .005), .06, .4 * (-1) ** i)   # the numbers counting up

# ---- a hall, then an even level with soft peaks
L = int(2.4 * SR); ir = band(rng.standard_normal((L, 2)), 250, 6500) * np.exp(-np.arange(L) / SR / .55)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); M = N + L
send = wet + mix * .10; hall = np.fft.irfft(np.fft.rfft(send, M, axis=0) * np.fft.rfft(ir, M, axis=0), M, axis=0)[:N]
y = mix + hall * .75; y = band(y, 28, 17000); y *= 10 ** (-15 / 20) / np.sqrt((y[2 * SR:16 * SR] ** 2).mean()) * 1.0
c = .55; k = np.abs(y) > c; y[k] = np.sign(y[k]) * (c + (.92 - c) * np.tanh((np.abs(y[k]) - c) / (.92 - c)))
r = int(.02 * SR); y[:r] *= np.linspace(0, 1, r)[:, None]; r = int(1.1 * SR); y[-r:] *= np.cos(np.linspace(0, np.pi / 2, r))[:, None] ** 2
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
print('loudness by second', [round(float(20 * np.log10(np.sqrt((y[i:i + SR] ** 2).mean()) + 1e-6)), 1) for i in range(0, N, SR)], 'peak', round(float(np.abs(y).max()), 2), 'left/right', np.round(np.sqrt((y ** 2).mean(0)), 3))
