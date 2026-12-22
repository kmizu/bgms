"""弦の物理モデル(Karplus-Strong拡張) + ハイゲインアンプ + キャビネット。サンプル不使用."""
import numpy as np
from numba import njit
from scipy.signal import lfilter, oaconvolve, resample_poly

from .fx import SR, eq, hp, lp


@njit(cache=True, fastmath=True)
def _string(ex, period, gain, damp):
    n = len(ex)
    N = 4096
    buf = np.zeros(N)
    out = np.zeros(n, np.float32)
    z = 0.0
    for i in range(n):
        b = damp[i]
        d = period[i] - b / (1 - b)
        if d < 3:
            d = 3.0
        k = int(d)
        f = d - k
        # 3次ラグランジュ補間
        y0, y1, y2, y3 = buf[(i - k + 1) % N], buf[(i - k) % N], buf[(i - k - 1) % N], buf[(i - k - 2) % N]
        x = (-f * (f - 1) * (f - 2) / 6 * y0 + (f + 1) * (f - 1) * (f - 2) / 2 * y1
             - (f + 1) * f * (f - 2) / 2 * y2 + (f + 1) * f * (f - 1) / 6 * y3)
        z = (1 - b) * x + b * z
        y = ex[i] + gain[i] * z
        buf[i % N] = y
        out[i] = y
    return out


def _burst(rng, per, v, bright, pick=.13):
    """ピッキングの励振: 1周期ぶんの雑音+矩形をピック位置で櫛形に."""
    m = max(8, int(per))
    x = rng.uniform(-1, 1, m) * .55 + np.where(np.arange(m) < m * pick, 1.0, -pick / (1 - pick)) * .7
    k = max(1, int(m * pick))
    y = np.concatenate([x, np.zeros(k)])
    y[k:] -= .75 * x
    c = np.clip(1 - bright * (.45 + .55 * v), .02, .95)
    return lfilter([1 - c], [1, -c], y) * v


def string_track(notes, n, seed=0, bright=.75, sustain=5.0, vibrato=0.0, damp_open=.18):
    """notes: (t_sec, dur_sec, pitch(float), vel, flags) を1本の弦で順に鳴らす.
    flags: m=パームミュート l=ハンマリング s=スライドで入る"""
    rng = np.random.default_rng(seed)
    ex = np.zeros(n + 4096)
    period = np.full(n, 200.0)
    gain, damp = np.full(n, .5), np.full(n, .6)
    prev = None
    for j, (t, d, p, v, f) in enumerate(notes):
        a = int(t * SR)
        e = int((t + d) * SR)
        nxt = int(notes[j + 1][0] * SR) if j + 1 < len(notes) else n
        e = min(e, nxt, n)
        if a >= n or e <= a:
            continue
        hold = min(max(nxt, e), n)
        L = hold - a
        tt = np.arange(L) / SR
        cents = np.zeros(L)
        cents += 9 * v * np.exp(-tt / .05) * ('l' not in f)              # 弾いた瞬間わずかに上ずる
        if prev is not None and ('s' in f or 'l' in f):
            gl = .075 if 's' in f else .006
            cents += (prev - p) * 100 * np.clip(1 - tt / gl, 0, 1) ** 1.3
        if vibrato and d > .28:
            dep = vibrato * np.clip((tt - .16) / .25, 0, 1)
            cents += dep * (np.sin(2 * np.pi * 5.7 * tt + rng.uniform(0, .6)) * .6 + .35)
        per = SR / (440 * 2 ** ((p - 69 + cents / 100) / 12))
        period[a:hold] = per
        mute = 'm' in f
        t60 = (.16 + .1 * v) if mute else sustain
        dm = (.52 if mute else damp_open) * np.clip(1.25 - (p - 40) / 110, .55, 1.3)
        g = np.full(L, 10 ** (-3 * per[-1] / SR / t60))
        rel = e - a
        g[rel:] = 10 ** (-3 * per[-1] / SR / .045)
        gain[a:hold], damp[a:hold] = g, np.clip(dm, .02, .9)
        amp = .12 if ('l' in f and prev is not None) else (1.15 if mute else 1.0)
        if amp > .5 and a > 60:                                             # 弾き直す直前に弦を止める
            gain[a - 60:a] *= .7
        b = _burst(rng, per[0], v, bright * (.8 if mute else 1)) * amp
        ex[a:a + len(b)] += b
        prev = p if hold - e < .08 * SR else None
    y = _string(ex[:n], period, gain, damp)
    # ピックアップ位置の櫛形
    k = 14
    y[k:] = y[k:] - .55 * y[:-k]
    return hp(y, 55)


def _cab_ir(seed, bright=0.0):
    """目標特性から最小位相IRを起こす。スピーカーらしい凹凸をseedで変える."""
    rng = np.random.default_rng(seed)
    f = np.fft.rfftfreq(4096, 1 / SR)
    pts = [(0, -60), (45, -26), (75, -7), (105, 2), (160, 1.5), (260, -1), (420, -4.5), (700, -3.5), (1100, -1), (1700, 1.5),
           (2500, 4 + bright), (3400, 4.5 + bright), (4300, 1 + bright), (5200, -7), (6500, -18), (9000, -33), (13000, -50), (22050, -70)]
    m = np.interp(np.log(f + 20), np.log(np.array([p[0] for p in pts]) + 20), [p[1] for p in pts])
    rip = np.interp(np.log(f + 20), np.linspace(np.log(20), np.log(22070), 60), rng.normal(0, 1.5, 60))
    m = 10 ** ((m + rip * (f > 90)) / 20)
    full = np.concatenate([m, m[-2:0:-1]])
    c = np.fft.ifft(np.log(full + 1e-6)).real
    w = np.zeros(4096)
    w[0], w[1:2048], w[2048] = 1, 2, 1
    ir = np.fft.ifft(np.exp(np.fft.fft(c * w))).real[:1500]
    return ir * np.linspace(1, 0, 1500) ** .5


def amp(x, drive=1.0, tight=130, mid=0.0, bright=0.0, cab=1, chunk=30):
    """TS風プッシュ → 2段歪み → キャビ."""
    x = hp(x, tight, 1)
    x = eq(x, ('peak', 850, 6 + mid, .7), ('low', 110, -3, .8), ('high', 5000, -3, .7))
    act = np.abs(x) > 1e-4
    x = x / (np.sqrt(np.mean(x[act] ** 2)) + 1e-9) * .22
    out, C, pad_ = np.zeros(len(x), np.float32), chunk * SR, 2048
    for a in range(0, len(x), C):                                           # メモリ節約のため分割
        lo, hi = max(0, a - pad_), min(len(x), a + C + pad_)
        u = resample_poly(x[lo:hi], 4, 1)
        s = np.tanh(u * 9 * drive + .15) - np.tanh(.15)
        s = lp(hp_os(s, 60), 8500, 1, SR * 4)
        s = np.tanh(s * 2.6 * drive) * .8 + .2 * np.tanh(s * 8)
        s = lp(s, 7500, 2, SR * 4)
        d = resample_poly(s, 1, 4)[:hi - lo]
        out[a:min(len(x), a + C)] = d[a - lo:a - lo + min(C, len(x) - a)]
    out = eq(out, ('peak', 550, -2.5 + mid * .4, .9), ('peak', 2200, 1.5, 1), ('low', 120, 2, .8))
    return oaconvolve(out, _cab_ir(cab, bright))[:len(x)].astype(np.float32)


def hp_os(x, f):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(1, f, 'hp', fs=SR * 4, output='sos'), x)


def power_guitar(notes, n, seed, drive=1.0, cab=1, bright=0.0):
    """リズムギター1本分: root/5th/octave の3弦をまとめて歪ませる."""
    rng = np.random.default_rng(seed)
    strings = [[], [], []]
    for t, d, p, v, f in notes:
        j = rng.normal(0, .0035)
        if 'o' in f:
            iv = (0, 12, None) if 'u' in f else (0, 7, 12)
        else:
            iv = (0, None if 'u' in f else 7, None)
        down = rng.uniform(.002, .006)
        for k, i in enumerate(iv):
            if i is not None:
                strings[k].append((max(0, t + j + k * down), d, p + i + rng.normal(0, .02), v * rng.uniform(.9, 1.05) * (.8 if k else 1), f))
    y = sum(string_track(s, n, seed * 10 + k, damp_open=.16) for k, s in enumerate(strings) if s)
    return amp(y, drive, cab=cab, bright=bright)


def lead_guitar(notes, n, seed, drive=1.25):
    y = string_track(notes, n, seed, bright=.85, sustain=14, vibrato=38, damp_open=.10)
    return amp(y, drive, tight=170, mid=3, bright=-1.5, cab=7)


def pick_bass(notes, n, seed):
    """ピック弾きベース。クリーン低域 + 歪み中域の並列."""
    y = string_track(notes, n, seed, bright=.8, sustain=6, damp_open=.3)
    clean = lp(y, 420, 2)
    g = hp(y, 180, 2)
    g = g / (np.std(g[np.abs(g) > 1e-4]) + 1e-9) * .3
    u = resample_poly(g, 4, 1)
    dirt = lp(resample_poly(np.tanh(u * 3.2 + .1) - np.tanh(.1), 1, 4)[:n], 4200, 2)
    clean = clean / (np.std(clean[np.abs(clean) > 1e-4]) + 1e-9) * .3
    return clean + .5 * eq(dirt, ('peak', 900, 3, .8), ('peak', 350, -3, 1))
