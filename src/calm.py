"""Four candidate "quiet the head" tracks, each built on a different idea.

1 brown_drift   steady brown noise + low drone: masks, carries no events
2 steady_pulse  66 BPM repeating pentatonic cell: predictable, gives an anchor
3 soft_rain     rain-like noise + slow warm chords
4 slow_tide     wave-shaped noise + long swelling low tones
None has sudden onsets or percussion.  Needs numpy and ffmpeg.
Usage: python3 src/calm.py [1 2 3 4]
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100
DUR = 300.0
N = int(DUR * SR)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = np.arange(N) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def noise(rng, slope, lo, hi):
    """Stereo noise with power ~ 1/f^slope between lo and hi Hz, soft band edges."""
    f = np.fft.rfftfreq(N, 1 / SR)
    f[0] = 1.0
    shape = f ** (-slope / 2) / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4)
    mid = np.fft.irfft(np.fft.rfft(rng.standard_normal(N)) * shape, N)
    out = np.zeros((2, N))
    for c in range(2):
        side = np.fft.irfft(np.fft.rfft(rng.standard_normal(N)) * shape, N)
        out[c] = mid + 0.6 * side
    return out / out.std()


def wander(rng, depth_db):
    """Very slow, non-periodic-feeling gain drift (three incommensurate sines)."""
    g = sum(np.sin(2 * np.pi * T / p + rng.uniform(0, 6.28)) for p in (37.0, 53.0, 71.0)) / 3
    return 10 ** (depth_db * g / 20)


def tone(rng, m, start, dur, amp, attack, release, buf, harm=(1.0, 0.22, 0.06)):
    """Slow-attack beating sine cluster added into buf."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    env[:a] = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    env[-r:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
    i = int(start * SR)
    for c, det in enumerate((-0.0007, 0.0007)):
        s = np.zeros(n)
        for k, h in enumerate(harm):
            s += h * np.sin(2 * np.pi * hz(m) * (k + 1) * (1 + det) * t + rng.uniform(0, 6.28))
        s += 0.6 * np.sin(2 * np.pi * hz(m) * t + rng.uniform(0, 6.28))
        lo, hi = max(i, 0), min(i + n, N)
        if hi > lo:
            buf[c, lo:hi] += (s * env * amp)[lo - i:hi - i]


def reverb(rng, x, tau, cutoff):
    L = int(tau * 5 * SR)
    ti = np.arange(L) / SR
    fi = np.fft.rfftfreq(L, 1 / SR)
    size = 1 << int(np.ceil(np.log2(N + L)))
    out = np.zeros_like(x)
    for c in range(2):
        ir = rng.standard_normal(L) * np.exp(-ti / tau)
        ir = np.fft.irfft(np.fft.rfft(ir) / (1 + (fi / cutoff) ** 2), L)
        ir /= np.sqrt((ir ** 2).sum())
        out[c] = np.fft.irfft(np.fft.rfft(x[c], size) * np.fft.rfft(ir, size), size)[:N]
    return out


def chords(rng, buf, prog, every, amp):
    for i in range(int(DUR / every) + 1):
        for k, m in enumerate(prog[i % len(prog)]):
            tone(rng, m, i * every - 3, every + 8, amp * (1.3 if k == 0 else 1.0), 6, 8, buf)


# ---------------------------------------------------------------------------
def brown_drift(rng):
    mix = noise(rng, 2.0, 25, 1800) * 0.20 * wander(rng, 1.2)
    drone = np.zeros((2, N))
    for m, a in ((33, 0.050), (40, 0.035), (45, 0.030), (52, 0.012)):   # A1 E2 A2 E3
        tone(rng, m, -1, DUR + 2, a, 1, 1, drone)
    return mix + drone * wander(rng, 2.0)


def steady_pulse(rng):
    beat = 60.0 / 66
    bar = 4 * beat
    cells = [((53, 60, 64, 67), (65, 69, 72, 69, 67, 69, 72, 74)),     # Fadd9
             ((50, 57, 60, 65), (62, 69, 72, 69, 65, 69, 72, 74)),     # Dm7
             ((46, 53, 57, 62), (62, 65, 70, 65, 69, 65, 70, 72)),     # Bbmaj7
             ((48, 55, 62, 67), (60, 67, 72, 67, 62, 67, 72, 74))]     # Csus2
    nbars = int(DUR / bar) - 2
    dry = np.zeros((2, N))
    pad = np.zeros((2, N))
    pl = int(1.6 * SR)
    tp = np.arange(pl) / SR
    for b in range(nbars):
        voicing, cell = cells[(b // 4) % 4]
        if b % 4 == 0:
            for m in voicing:
                tone(rng, m, b * bar - 2, 4 * bar + 5, 0.045, 4, 5, pad)
        sparse = b < 8 or b >= nbars - 8
        for k, m in enumerate(cell):
            if sparse and k % 2:
                continue
            f = hz(m)
            s = (np.sin(2 * np.pi * f * tp) + 0.18 * np.sin(4 * np.pi * f * tp) * np.exp(-tp / 0.12))
            s *= np.exp(-tp / 0.42) * np.minimum(1, tp / 0.012)
            amp = 0.085 if k % 4 == 0 else 0.062
            pan = 0.5 + 0.18 * np.sin(k * 0.9)
            i = int((b * bar + k * beat / 2) * SR)
            n = min(pl, N - i)
            dry[0, i:i + n] += s[:n] * amp * np.cos(pan * np.pi / 2)
            dry[1, i:i + n] += s[:n] * amp * np.sin(pan * np.pi / 2)
        for k in (0, 2):                                   # soft bass pulse on 1 and 3
            f = hz(voicing[0] - 12)
            tb = np.arange(int(1.2 * SR)) / SR
            s = np.sin(2 * np.pi * f * tb) * np.exp(-tb / 0.5) * np.minimum(1, tb / 0.04) * 0.10
            i = int((b * bar + k * beat) * SR)
            n = min(len(s), N - i)
            dry[:, i:i + n] += s[:n] * 0.7
    return 0.8 * dry + 0.35 * reverb(rng, dry, 0.7, 3000) + pad


def soft_rain(rng):
    rain = noise(rng, 1.0, 500, 4500) * 0.050 * wander(rng, 1.0)
    rumble = noise(rng, 2.0, 30, 400) * 0.060
    pad = np.zeros((2, N))
    chords(rng, pad, [(50, 57, 64, 66), (43, 50, 59, 66), (47, 54, 57, 62),
                      (43, 50, 59, 66), (52, 59, 62, 66), (45, 52, 59, 64)], 22.0, 0.055)
    return rain + rumble + pad


def slow_tide(rng):
    env = np.full(N, 0.22)
    hiss = np.zeros(N)
    t0, swell_at = 2.0, []
    while t0 < DUR:
        up, down = rng.uniform(3.5, 5.0), rng.uniform(5.5, 8.0)
        i, a, r = int(t0 * SR), int(up * SR), int(down * SR)
        shape = np.concatenate([0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a),
                                0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)])
        n = min(len(shape), N - i)
        env[i:i + n] += 0.78 * shape[:n]
        hiss[i:i + n] += shape[:n] ** 3
        swell_at.append(t0)
        t0 += rng.uniform(9.0, 13.0)
    mix = noise(rng, 1.6, 50, 2200) * 0.16 * env + noise(rng, 0.8, 1500, 6000) * 0.022 * hiss
    tones = np.zeros((2, N))
    for m, a in ((38, 0.045), (45, 0.030)):                # D2 A2 drone
        tone(rng, m, -1, DUR + 2, a, 1, 1, tones)
    scale, idx = [50, 52, 54, 57, 59, 62, 64, 66], 3
    for k, ts in enumerate(swell_at[1:-2]):
        if k % 2 == 0:
            idx = int(np.clip(idx + rng.choice([-2, -1, 1, 2]), 0, len(scale) - 1))
            tone(rng, scale[idx], ts, 14.0, 0.050, 5, 7, tones)
            tone(rng, scale[idx] + 7 if idx < 5 else scale[idx] - 5, ts + 1, 13.0, 0.022, 5, 7, tones)
    return mix + 0.7 * tones + 0.4 * reverb(rng, tones, 1.2, 2500)


TRACKS = [('calm_1_brown_drift', brown_drift), ('calm_2_steady_pulse', steady_pulse),
          ('calm_3_soft_rain', soft_rain), ('calm_4_slow_tide', slow_tide)]

if __name__ == '__main__':
    want = sys.argv[1:]
    os.makedirs(os.path.join(ROOT, 'mp3'), exist_ok=True)
    for num, (name, fn) in enumerate(TRACKS, 1):
        if want and str(num) not in want:
            continue
        mix = fn(np.random.default_rng(100 + num))
        fi, fo = int(8 * SR), int(14 * SR)
        mix[:, :fi] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi)
        mix[:, -fo:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(fo) / fo)
        mix *= 0.7 / np.abs(mix).max()
        wav = os.path.join(ROOT, 'mp3', name + '.wav')
        with wave.open(wav, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mix.T * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af',
                        'loudnorm=I=-23:TP=-2.0:LRA=11', '-ar', '44100', '-b:a', '160k',
                        os.path.join(ROOT, 'mp3', name + '.mp3')], check=True)
        os.remove(wav)
        mono = mix.mean(0)[20 * SR:-20 * SR]
        spec = np.abs(np.fft.rfft(mono[:1 << 22]))
        fr = np.fft.rfftfreq(1 << 22, 1 / SR)
        w = SR // 4
        r = 20 * np.log10(np.sqrt((mono[:len(mono) // w * w].reshape(-1, w) ** 2).mean(1)) + 1e-9)
        print('%-20s centroid %5.0fHz  level spread(sd) %.1fdB  biggest 250ms jump %.1fdB' % (
            name, (spec * fr).sum() / spec.sum(), r.std(), np.abs(np.diff(r)).max()))
