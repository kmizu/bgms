"""SoundFont(MuseScore_General, MIT)を fluidsynth で1パートずつ鳴らす."""
import os
import subprocess
import tempfile

import mido
import numpy as np
import soundfile as sf

from .fx import SR

SF2 = os.environ.get('BGM_SF2', '/usr/share/sounds/sf2/MuseScore_General_Full.sf2')
TPQ = 9600     # tempo 1秒/拍 固定なので 1tick≒0.1ms


def render(notes, n, bank, prog, expr=None, drum=False, transpose=0, detune=0, shift=0.0):
    """notes: (t,dur,pitch,vel,flags)[sec]. expr='solo' でロングトーンに抑揚とビブラート."""
    mid = mido.MidiFile(ticks_per_beat=TPQ)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=1_000_000))
    ch = 9 if drum else 0
    ev = [(0, 0, mido.Message('control_change', channel=ch, control=0, value=bank)),
          (0, 1, mido.Message('program_change', channel=ch, program=prog)),
          (0, 2, mido.Message('control_change', channel=ch, control=7, value=110))]
    tk = lambda s: max(1, int(round((s + shift) * TPQ)))
    last = None
    for t, d, p, v, f in notes:
        q = p + transpose
        if not 0 <= q <= 127:
            continue
        ev.append((tk(t), 5, mido.Message('note_on', channel=ch, note=q, velocity=int(np.clip(v * 122, 1, 127)))))
        ev.append((max(tk(t) + 1, tk(t + d)), 4, mido.Message('note_off', channel=ch, note=q)))
        if expr == 'solo':
            if d > .22:
                for k in range(0, 13):
                    x = k / 12
                    e = 92 + 32 * np.sin(np.pi * min(1, x * 1.15) ** .8 * .62)
                    ev.append((tk(t + d * x), 3, mido.Message('control_change', channel=ch, control=11, value=int(min(127, e)))))
                    m = 72 * np.clip((d * x - .14) / .25, 0, 1)
                    ev.append((tk(t + d * x), 3, mido.Message('control_change', channel=ch, control=1, value=int(m))))
            else:
                ev.append((tk(t), 3, mido.Message('control_change', channel=ch, control=11, value=112)))
                ev.append((tk(t), 3, mido.Message('control_change', channel=ch, control=1, value=0)))
            leap = last is not None and abs(p - last) >= 5 and d > .22
            for k in range(6):
                b = int(-3000 * (1 - k / 5) ** 1.5 * (1 if p > (last or p) else -.6)) if leap else 0
                ev.append((tk(t + .011 * k), 3, mido.Message('pitchwheel', channel=ch, pitch=b)))
            last = p
        elif expr == 'swell' and d > .3:
            for k in range(0, 11):
                x = k / 10
                ev.append((tk(t + d * x), 3, mido.Message('control_change', channel=ch, control=11, value=int(84 + 43 * x ** 1.3))))
    if detune:
        ev.append((0, 3, mido.Message('pitchwheel', channel=ch, pitch=int(detune / 200 * 8192))))
    ev.append((int(n / SR * TPQ), 9, mido.Message('control_change', channel=ch, control=7, value=110)))
    now = 0
    for t, _, m in sorted(ev, key=lambda e: (e[0], e[1])):
        m.time = t - now
        now = t
        tr.append(m)
    with tempfile.TemporaryDirectory() as td:
        mid.save(td + '/a.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-o', 'synth.dynamic-sample-loading=1', '-o', 'synth.reverb.active=0',
                        '-o', 'synth.chorus.active=0', '-o', 'synth.polyphony=512', '-g', '0.6', '-r', str(SR),
                        '-O', 'float', '-T', 'wav', '-F', td + '/a.wav', SF2, td + '/a.mid'],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        y, sr = sf.read(td + '/a.wav', dtype='float32', always_2d=True)
    assert sr == SR
    if len(y) < n:
        y = np.pad(y, ((0, n - len(y)), (0, 0)))
    return y[:n]
