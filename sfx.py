"""Cinematic sound effects for story reels (no music): boom impacts, risers, whooshes, heartbeat,
a low dark ambience and a soft chime at the end. All made with numpy, nothing downloaded."""
import numpy as np

SR = 44100
rng = np.random.default_rng(11)

def _env(n, tau): return np.exp(-np.arange(n) / (tau * SR))

def lowpass(x, a):
    """One-pole low-pass, a in (0,1): smaller = darker."""
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def _lp_fast(x, w):
    """Cheap smoothing by moving average (w samples)."""
    if w <= 1: return x
    return np.convolve(x, np.ones(w) / w, mode='same')

def boom(d=2.2, f0=95, f1=32):
    """Deep cinematic impact: falling sub sine + thump + dark noise tail."""
    n = int(d * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / .18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(ph) * _env(n, .55)
    thump = np.sin(2 * np.pi * 55 * t) * _env(n, .06) * 1.2
    noise = _lp_fast(rng.standard_normal(n), 60) * _env(n, .35) * 2.5
    click = rng.standard_normal(n) * _env(n, .003) * .6
    x = sub + thump + noise + click
    return x / (np.abs(x).max() + 1e-9)

def hit(d=1.1):
    """Shorter impact for each point."""
    return boom(d, 120, 45) * .85

def riser(d=.9):
    """Rising noise swell that leads into an impact."""
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n)
    for i in range(0, n, 512):
        w = int(60 - 54 * i / n); out[i:i + 512] = _lp_fast(x[i:i + 512], max(2, w))
    t = np.linspace(0, 1, n)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * t ** 2) / SR) * .15
    return (out * 3 + tone) * t ** 2.2

def whoosh(d=.5):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n)
    for i in range(0, n, 512):
        w = int(40 - 36 * i / n); out[i:i + 512] = _lp_fast(x[i:i + 512], max(2, w))
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 2.4

def heartbeat(beats, bpm=72):
    gap = 60 / bpm; n = int(beats * gap * SR) + SR; out = np.zeros(n)
    def thump(g):
        m = int(.18 * SR); t = np.arange(m) / SR
        return np.sin(2 * np.pi * (48 + 30 * np.exp(-t / .03)) * t) * _env(m, .05) * g
    for b in range(beats):
        s = int(b * gap * SR); a = thump(1.0); out[s:s + len(a)] += a
        s2 = s + int(.23 * SR); c = thump(.7); out[s2:s2 + len(c)] += c
    return out

def ambience(d, theme):
    """Deep cinematic drone under the whole reel: sub tone, a slow fifth, filtered air, slow swells."""
    n = int(d * SR); t = np.arange(n) / SR
    base = {'fire': 41.2, 'night': 46.2, 'green': 43.7, 'dawn': 49.0}.get(theme, 45)
    swell = .65 + .35 * np.sin(2 * np.pi * t / 9.0 - 1.2)
    drone = (np.sin(2 * np.pi * base * t) + .7 * np.sin(2 * np.pi * base * 2 * t + .4)
             + .35 * np.sin(2 * np.pi * base * 3 * t + 1.1) + .25 * np.sin(2 * np.pi * base * 1.5 * t + .7)) * swell
    air = _lp_fast(rng.standard_normal(n), 90) * 3.0 * (.7 + .3 * np.sin(2 * np.pi * t / 6.5))
    fade = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 2.0)
    return (drone * .6 + air) * fade

def chime(d=2.2):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k, f in enumerate((659, 988, 1319)):
        s += np.sin(2 * np.pi * f * t) / (k + 1)
    return s * _env(n, .7) * np.minimum(1, np.arange(n) / (.005 * SR))
