"""Seamless 264 s night-castle sound loop for the Yakai video (numpy only).

Water, pine wind, bell crickets, a few koto-like notes, one distant bell and a
low open-fifth drone, plus footsteps on gravel while the picture is dark
between places (the video starts 1.5 s before a place fades in).  The last XF seconds are cross-faded into the first so
the file loops without a seam.  Usage: python3 src/yakai_audio.py out.wav
"""
import sys
import wave

import numpy as np

SR, L, XF = 44100, 264.0, 4.0
N = int((L + XF) * SR)
T = np.arange(N) / SR
rng = np.random.default_rng(1603)          # the castle was built in 1603


def noise(slope, lo, hi):
    f = np.fft.rfftfreq(N, 1 / SR)
    f[0] = 1.0
    shape = f ** (-slope / 2) / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4)
    out = np.stack([np.fft.irfft(np.fft.rfft(rng.standard_normal(N)) * shape, N) for _ in range(2)])
    return out / out.std()


def wander(depth, periods):
    return 1 + depth * sum(np.sin(2 * np.pi * T / p + rng.uniform(0, 6.28)) for p in periods) / len(periods)


def put(buf, when, sig, pan=0.5):
    i = int(when * SR)
    n = min(len(sig), N - i)
    buf[0, i:i + n] += sig[:n] * np.cos(pan * np.pi / 2) * 1.414
    buf[1, i:i + n] += sig[:n] * np.sin(pan * np.pi / 2) * 1.414


dry = np.zeros((2, N))    # goes straight out
wet = np.zeros((2, N))    # also feeds the reverb

# water: broad wash + a brighter trickle whose level flutters
dry += noise(1.0, 500, 2500) * 0.030 * wander(0.25, (7.7, 3.2))
flutter = np.interp(T, np.arange(0, L + XF + 1, 0.17), rng.uniform(0.3, 1.0, int((L + XF + 1) / 0.17) + 1))
dry += noise(0.3, 1800, 4200) * 0.010 * flutter
# wind in the pines
dry += noise(2.2, 60, 600) * 0.045 * wander(0.6, (21.0, 9.1)).clip(0.1)
# drone D2 + A2
for f, a in ((73.42, 0.022), (73.58, 0.016), (110.0, 0.012), (110.25, 0.009)):
    wet += a * np.sin(2 * np.pi * f * T + rng.uniform(0, 6.28))
# bell crickets
for voice, (f0, pan) in enumerate(((4050, 0.2), (4380, 0.75), (3820, 0.55))):
    t = 3.0 + voice
    while t < L - 3:
        d = rng.uniform(0.9, 1.6)
        tt = np.arange(int(d * SR)) / SR
        env = np.minimum(tt / 0.25, 1) * np.minimum((d - tt) / (d - 0.25), 1)
        sig = np.sin(2 * np.pi * (f0 + rng.uniform(0, 40)) * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * (26 + voice * 3) * tt))
        put(dry, t, sig * env * 0.006, pan)
        t += rng.uniform(2.2, 5.0) + voice
# koto: sparse single notes and short gestures in D Eb G A Bb
scale = [293.66, 311.13, 392.0, 440.0, 466.16, 587.33, 622.25, 783.99]
idx, t = 3, 9.0
while t < L - 9:
    w = t
    for _ in range(rng.choice([1, 1, 2, 3])):
        idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2]), 0, 7))
        f = scale[idx]
        tt = np.arange(int(4.5 * SR)) / SR
        bend = 1 + 0.012 * np.exp(-tt / 0.03)
        ph = 2 * np.pi * np.cumsum(f * bend) / SR
        sig = (np.sin(ph) + 0.30 * np.sin(2 * ph) * np.exp(-tt / 0.5) + 0.12 * np.sin(3 * ph) * np.exp(-tt / 0.25))
        sig *= np.exp(-tt / 0.9) * np.minimum(tt / 0.005, 1)
        put(wet, w, sig * rng.uniform(0.030, 0.045), rng.uniform(0.35, 0.65))
        w += rng.uniform(0.9, 2.2)
    t += rng.uniform(8.0, 17.0)
# one distant temple bell per loop
tt = np.arange(int(13 * SR)) / SR
bell = sum(a * np.sin(2 * np.pi * 92 * m * tt) * np.exp(-tt / d)
           for m, a, d in ((1, .5, 3.6), (2.0, .3, 2.6), (2.76, .2, 1.6), (3.5, .1, 1.0), (5.4, .05, 0.5)))
# the one tone: a soft bowl on D every 22 s, together with the ring of light in the picture
tr = np.arange(int(14 * SR)) / SR
bowl = sum(a * np.sin(2 * np.pi * f * tr) * np.exp(-tr / (d / 6.3)) for f, a, d in
           ((293.66, .16, 13), (294.5, .10, 12), (587.6, .035, 7), (796, .016, 4))) * np.minimum(tr / 0.12, 1)
for k in range(13):
    if 9.5 + 22 * k < L + XF - 14:
        put(wet, 9.5 + 22 * k, bowl * 0.11)
put(wet, 108.5, bell * np.minimum(tt / 0.03, 1) * 0.05, 0.4)

# footsteps on gravel while walking from one place to the next
foot = 1
for start in (60.0, 126.0, 192.0, 258.0):
    t = start
    while t < start + 9.5:
        tt = np.arange(int(0.32 * SR)) / SR
        env = np.where(tt < 0.1, np.minimum(tt / 0.012, 1) * np.exp(-tt / 0.04), 0.7 * np.exp(-(tt - 0.13).clip(0) / 0.05) * (tt > 0.12))
        f = np.fft.rfftfreq(len(tt), 1 / SR)
        fc = rng.uniform(2400, 3300)
        crunch = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(tt))) / (1 + ((f - fc) / 1800) ** 2), len(tt))
        foot = -foot
        put(dry, t, crunch / np.abs(crunch).max() * env * rng.uniform(0.020, 0.028), 0.5 + 0.09 * foot)
        t += rng.uniform(0.66, 0.76)
# reverb on the pitched layer
R = int(5 * SR)
ti = np.arange(R) / SR
fi = np.fft.rfftfreq(R, 1 / SR)
size = 1 << int(np.ceil(np.log2(N + R)))
rev = np.zeros_like(wet)
for c in range(2):
    ir = rng.standard_normal(R) * np.exp(-ti / 1.1)
    ir = np.fft.irfft(np.fft.rfft(ir) / (1 + (fi / 3000) ** 2), R)
    ir /= np.sqrt((ir ** 2).sum())
    rev[c] = np.fft.irfft(np.fft.rfft(wet[c], size) * np.fft.rfft(ir, size), size)[:N]
mix = dry + wet + 0.6 * rev

# fold the tail into the head (equal-power) so the loop point is inaudible
x, n = int(XF * SR), int(L * SR)
ramp = np.linspace(0, 1, x)
out = mix[:, :n].copy()
out[:, :x] = mix[:, :x] * np.sin(ramp * np.pi / 2) + mix[:, n:n + x] * np.cos(ramp * np.pi / 2)
out *= 0.5 / np.abs(out).max()
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out.T * 32767).astype('<i2').tobytes())
seam = np.abs(out[:, 0] - out[:, -1]).max()
print('loop %.0fs  peak %.2f  seam step %.4f' % (L, np.abs(out).max(), seam))
