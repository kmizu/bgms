"""信号処理: EQ / コンプ / リバーブ / ディレイ / リミッター."""
import numpy as np
from numba import njit
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, lfilter, oaconvolve, resample_poly, sosfilt

SR = 44100


def db(x):
    return 10 ** (x / 20)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'hp', fs=SR, output='sos'), x, axis=0)


def lp(x, f, order=2, sr=SR):
    return sosfilt(butter(order, f, 'lp', fs=sr, output='sos'), x, axis=0)


def _rbj(kind, f, g, q, sr):
    A, w = 10 ** (g / 40), 2 * np.pi * f / sr
    c, al = np.cos(w), np.sin(w) / (2 * q)
    if kind == 'peak':
        b, a = [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]
    else:
        s = 1 if kind == 'low' else -1
        r = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) - s * (A - 1) * c + r), s * 2 * A * ((A - 1) - s * (A + 1) * c), A * ((A + 1) - s * (A - 1) * c - r)]
        a = [(A + 1) + s * (A - 1) * c + r, -s * 2 * ((A - 1) + s * (A + 1) * c), (A + 1) + s * (A - 1) * c - r]
    return np.array(b) / a[0], np.array(a) / a[0]


def eq(x, *bands, sr=SR):
    """bands: ('peak'|'low'|'high', Hz, dB, Q)"""
    for kind, f, g, q in bands:
        b, a = _rbj(kind, f, g, q, sr)
        x = lfilter(b, a, x, axis=0)
    return x


@njit(cache=True, fastmath=True)
def _comp_gain(level_db, thr, ratio, knee, att, rel):
    g = np.empty(len(level_db), np.float32)
    env = 0.0
    for i in range(len(level_db)):
        o = level_db[i] - thr
        if o <= -knee / 2:
            t = 0.0
        elif o < knee / 2:
            t = (1 / ratio - 1) * (o + knee / 2) ** 2 / (2 * knee)
        else:
            t = (1 / ratio - 1) * o
        c = att if t < env else rel
        env = c * env + (1 - c) * t
        g[i] = env
    return g


def comp(x, thr, ratio=4, att=5, rel=80, knee=6, makeup=0, key=None, mix=1.0):
    k = x if key is None else key
    k = np.abs(k).max(axis=1) if k.ndim > 1 else np.abs(k)
    g = _comp_gain(20 * np.log10(k + 1e-7), thr, ratio, knee, np.exp(-1000 / (att * SR)), np.exp(-1000 / (rel * SR)))
    g = 10 ** ((g + makeup) / 20)
    y = x * (g[:, None] if x.ndim > 1 else g)
    return mix * y + (1 - mix) * x


def sat(x, drive, up=4):
    """オーバーサンプリング付きソフトサチュレーション(小信号利得1)."""
    y = resample_poly(x, up, 1, axis=0)
    return resample_poly(np.tanh(y * drive) / drive, 1, up, axis=0)[:len(x)]


def reverb_ir(t60, pre=.02, bright=6000, seed=0, early=.35, low=1.15):
    """帯域別に減衰の違うステレオ雑音 + 初期反射."""
    rng = np.random.default_rng(seed)
    n = int(SR * (t60 * low * 1.05 + pre))
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    edges = [60, 250, 1000, 3500, 9000, 16000]
    factor = [low, 1.05, .9, .62, .38]
    for (lo, hi), fac in zip(zip(edges, edges[1:]), factor):
        nz = rng.standard_normal((n, 2))
        band = sosfilt(butter(2, [lo, hi], 'bp', fs=SR, output='sos'), nz, axis=0)
        gain = 1 if hi <= bright else bright / hi
        ir += band * (10 ** (-3 * t / (t60 * fac)))[:, None] * gain
    ir *= np.minimum(1, t / .012)[:, None]
    ir = np.roll(ir, int(pre * SR), axis=0)
    ir[:int(pre * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(axis=0)).mean()
    for k in range(14):
        i = int((pre * .4 + rng.uniform(.002, .055)) * SR)
        ir[i, k % 2] += early * rng.choice([-1, 1]) * (1 - k / 18) * .5
    return hp(ir, 130)


def convolve(x, ir):
    x = x if x.ndim > 1 else np.stack([x, x], 1)
    return np.stack([oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


def pingpong(x, sec, fb=.35, taps=6, bright=4500):
    m = x.mean(axis=1) if x.ndim > 1 else x
    m = hp(lp(m, bright), 250)
    out, d = np.zeros((len(m), 2)), int(sec * SR)
    for k in range(1, taps + 1):
        s = k * d
        if s >= len(m):
            break
        out[s:, (k + 1) % 2] += m[:-s] * fb ** (k - 1)
        out[s:, k % 2] += m[:-s] * fb ** (k - 1) * .35
    return out


def pan(x, p):
    """モノ→定位 / ステレオ→等パワーのバランス. p=-1..1"""
    a = (p + 1) * np.pi / 4
    l, r = np.cos(a) * np.sqrt(2), np.sin(a) * np.sqrt(2)
    if x.ndim == 1:
        return np.stack([x * l, x * r], 1)
    return x * np.array([l, r])


def width(x, w):
    m, s = x.mean(axis=1, keepdims=True), (x[:, :1] - x[:, 1:]) / 2
    return np.concatenate([m + s * w, m - s * w], 1)


@njit(cache=True, fastmath=True)
def _release(g, rel):
    e = 1.0
    out = np.empty(len(g), np.float32)
    for i in range(len(g)):
        e = g[i] if g[i] < e else rel * e + (1 - rel) * g[i]
        out[i] = e
    return out


def limiter(x, ceil_db=-1.0, look=.004, rel=.09):
    """4倍オーバーサンプリングでピーク検出する先読みリミッター."""
    c, n = db(ceil_db), len(x)
    pk = np.zeros(n)
    for ch in (0, 1):
        u = np.abs(resample_poly(x[:, ch], 4, 1))[:4 * n].reshape(n, 4).max(axis=1)
        pk = np.maximum(pk, u)
    g = np.minimum(1, c / (pk + 1e-9))
    w = int(look * SR) | 1
    g = minimum_filter1d(g, 2 * w + 1)
    g = _release(g, np.exp(-1 / (rel * SR)))
    g = uniform_filter1d(g, w)
    return x * g[:, None]
