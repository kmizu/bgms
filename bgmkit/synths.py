"""ロックオルガン・シンセ・打楽器レイヤー."""
import numpy as np
from numba import njit
from scipy.signal import resample_poly

from .fx import SR, eq, hp, lp


def _env(L, a, r, hold):
    e = np.ones(L)
    k = max(2, int(a * SR))
    e[:k] = np.linspace(0, 1, k)[:L]
    h = int(hold * SR)
    if h < L:
        m = np.exp(-np.arange(L - h) / (r * SR))
        e[h:] *= m
    return e


@njit(cache=True, fastmath=True)
def _vdelay(x, d):
    out = np.zeros(len(x), np.float32)
    for i in range(len(x)):
        q = i - d[i]
        k = int(np.floor(q))
        if k >= 1 and k + 1 < len(x):
            f = q - k
            out[i] = x[k] * (1 - f) + x[k + 1] * f
    return out


def rock_organ(notes, n, seed=0, drawbars=(8, 8, 8, 5, 3, 2, 1, 1, 2), drive=2.2, fast=6.8):
    """ドローバー加算合成 → 真空管歪み → レスリー."""
    ratio = np.array([.5, 1.5, 1, 2, 3, 4, 5, 6, 8])
    amps = np.array([0 if d == 0 else 10 ** ((d - 8) * 3 / 20) for d in drawbars])
    x = np.zeros(n)
    rng = np.random.default_rng(seed)
    for t, d, p, v, f in notes:
        a = int(t * SR)
        L = min(int((d + .03) * SR), n - a)
        if L <= 0:
            continue
        tt = (a + np.arange(L)) / SR                                         # トーンホイールは位相連続
        f0 = 440 * 2 ** ((p - 69) / 12)
        s = np.zeros(L)
        for r, g in zip(ratio, amps):
            if g and f0 * r < 11000:
                s += g * np.sin(2 * np.pi * f0 * r * tt)
        s += 2.2 * np.sin(2 * np.pi * f0 * 3 * tt) * np.exp(-(tt - tt[0]) / .11)  # パーカッション
        c = min(L, int(.006 * SR))
        s[:c] += rng.standard_normal(c) * 1.5 * np.linspace(1, 0, c)            # キークリック
        x[a:a + L] += s * _env(L, .003, .006, d) * (.55 + .45 * v)
    act = np.abs(x) > 1e-3
    x = x / (np.std(x[act]) + 1e-9) * .3
    u = resample_poly(x, 2, 1)
    x = resample_poly(np.tanh(u * drive + .2) - np.tanh(.2), 1, 2)[:n]
    x = eq(x, ('peak', 1800, 3, .8), ('low', 180, -4, .8))
    lo = lp(x, 800, 2)
    hi = x - lo
    ph = 2 * np.pi * fast * np.arange(n) / SR
    out = []
    for off in (0, np.pi * .75):
        h = _vdelay(hi.astype(np.float32), 30 + 16 * (1 + np.sin(ph + off))) * (1 + .38 * np.cos(ph + off))
        b = lo * (1 + .18 * np.cos(ph * .87 + off))
        out.append(h + b)
    return np.stack(out, 1)


@njit(cache=True, fastmath=True)
def _saw(freq, ph0):
    out = np.empty(len(freq), np.float32)
    ph = ph0
    for i in range(len(freq)):
        dt = freq[i] / 44100.0
        ph += dt
        if ph >= 1:
            ph -= 1
        y = 2 * ph - 1
        if ph < dt:
            q = ph / dt
            y -= q + q - q * q - 1
        elif ph > 1 - dt:
            q = (ph - 1) / dt
            y -= q * q + q + q + 1
        out[i] = y
    return out


def saw_synth(notes, n, seed=0, voices=5, detune=11, cutoff=5200, a=.004, r=.05, pluck=0.0):
    """デチューンソー。pluck>0 でフィルタが閉じるアルペジオ音色."""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    for t, d, p, v, f in notes:
        i0 = int(t * SR)
        L = min(int((d + r * 5) * SR), n - i0)
        if L <= 0:
            continue
        s = np.zeros((L, 2))
        tt = np.arange(L) / SR
        vib = 14 * np.clip((tt - .2) / .3, 0, 1) * np.sin(2 * np.pi * 5.4 * tt) if d > .3 else np.zeros(L)
        for k in range(voices):
            c = (k / max(1, voices - 1) * 2 - 1) * detune
            fr = 440 * 2 ** ((p - 69 + (c + vib) / 100) / 12)
            w = _saw(fr, rng.uniform())
            pn = (k % 2 * 2 - 1) * (.7 if k else 0)
            s[:, 0] += w * (1 - pn) * .5
            s[:, 1] += w * (1 + pn) * .5
        e = _env(L, a, r, d)
        if pluck:
            m = np.exp(-tt / pluck)[:, None]
            s = lp(s, cutoff * .22) * (1 - m) * .7 + lp(s, cutoff * (.6 + .4 * v)) * m
        else:
            s = lp(s, cutoff * (.5 + .5 * v))
        out[i0:i0 + L] += s * e[:, None] * v
    return out


def kick_layer(notes, n):
    L = int(.22 * SR)
    t = np.arange(L) / SR
    ph = 2 * np.pi * np.cumsum(47 + 130 * np.exp(-t / .018)) / SR
    k = np.sin(ph) * np.exp(-t / .075) + .5 * hp(np.random.default_rng(3).standard_normal(L), 2500) * np.exp(-t / .0035)
    return _place(notes, n, k)


def snare_layer(notes, n):
    L = int(.3 * SR)
    t = np.arange(L) / SR
    rng = np.random.default_rng(5)
    body = (np.sin(2 * np.pi * np.cumsum(188 + 90 * np.exp(-t / .01)) / SR) * np.exp(-t / .055)
            + .5 * np.sin(2 * np.pi * 331 * t) * np.exp(-t / .035))
    nz = eq(hp(rng.standard_normal(L), 1400), ('peak', 4200, 4, .8)) * (np.exp(-t / .075) * .5 + np.exp(-t / .012) * .6)
    return _place(notes, n, body * .9 + nz * .55)


def _place(notes, n, one):
    out = np.zeros(n)
    for t, d, p, v, f in notes:
        a = int(t * SR)
        m = min(len(one), n - a)
        if m > 0:
            out[a:a + m] += one[:m] * v ** 1.4
    return out


def riser(notes, n, seed=9):
    """区間頭へ吸い込まれる逆再生シンバル風ノイズ."""
    out = np.zeros((n, 2))
    rng = np.random.default_rng(seed)
    for t, d, p, v, f in notes:
        a, L = int(t * SR), int(d * SR)
        L = min(L, n - a)
        if L <= 0:
            continue
        x = np.linspace(0, 1, L)
        s = hp(rng.standard_normal((L, 2)), 2800)
        e = x ** 3.2 * np.minimum(1, (1 - x) * L / (.01 * SR))
        out[a:a + L] += lp(s, 11000) * e[:, None] * v
    return out
