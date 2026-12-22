"""演奏データ → ステム → ミックス → マスター → ループ/フル書き出し."""
import hashlib
import os
import subprocess
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mido
import numpy as np
import pyloudnorm
import soundfile as sf

from . import fx, guitar, sampler, synths
from .band import BAND, GM_EXPORT
from .fx import SR, db
from .score import finalize

XBARS = 2          # ループ頭から何小節余分に録るか(残響のつながりを自然にする)
CACHE = Path(os.environ.get('BGM_CACHE', '/tmp/bgmkit-cache'))
warnings.filterwarnings('ignore', module='pyloudnorm')


def loud(x):
    return pyloudnorm.Meter(SR).integrated_loudness(x)


def to_sec(song):
    """ループ本体の先頭 XBARS を末尾に複製して秒へ."""
    perf = finalize(song, {k: v['human'] for k, v in BAND.items()})
    s0, s1, spt = song.loop_from, song.end, song.spt
    x = XBARS * 16
    out = {}
    for k, notes in perf.items():
        ev = [(n.t * spt, n.d * spt, n.p, n.v, n.f) for n in notes]
        ev += [((n.t + s1 - s0) * spt, n.d * spt, n.p, n.v, n.f) for n in notes if s0 - .3 <= n.t < s0 + x + 2]
        # 本編の最後から複製へまたぐ重複(ヒューマナイズ由来)は起きないよう時刻順に
        out[k] = sorted(ev)
    n = int((s1 + x) * spt * SR) + int(.5 * SR)
    return out, n


def _drums(notes, n):
    pick = lambda *ps: [e for e in notes if e[2] in ps]
    r = lambda ev, prog: sampler.render(ev, n, 0, prog, drum=True) if ev else np.zeros((n, 2), np.float32)
    nm = lambda x, l: x * db(l - loud(x)) if np.abs(x).max() > 1e-4 else x
    k, s = pick(36), pick(38)
    kick = nm(r(k, 16), -20) + nm(fx.pan(synths.kick_layer(k, n), 0), -20.5)
    kick = fx.comp(fx.eq(kick.mean(axis=1), ('peak', 60, 5, .9), ('peak', 320, -5, .9), ('peak', 3500, 4, .9)), -16, 4, 8, 60)
    sn = nm(r(s, 16), -20) + nm(fx.pan(synths.snare_layer(s, n), 0), -23)
    sn = fx.comp(fx.eq(sn.mean(axis=1), ('peak', 200, 2, 1), ('peak', 480, -3, 1), ('peak', 5000, 3, .8)), -18, 4, 7, 70)
    toms = fx.eq(r(pick(41, 43, 47, 48, 50, 45, 37), 16), ('peak', 110, 3, .9), ('peak', 420, -4, .9), ('peak', 4000, 3, .9))
    hats = fx.hp(r(pick(42, 44, 46), 0), 400)
    cym = fx.hp(r(pick(49, 57, 52, 55, 51, 53), 0), 320)
    mono = lambda x, l: nm(fx.pan(x, 0), l)
    out = mono(kick, -16.8) + mono(sn, -16) + nm(fx.width(toms, 1.2), -19) + nm(fx.lp(fx.width(hats, .8), 11000), -30.5) + nm(fx.eq(fx.width(cym, 1.25), ('high', 7000, -4, .7)), -28)
    room = fx.convolve(mono(sn, -18) + nm(toms, -20) + .35 * mono(kick, -20), fx.reverb_ir(.55, .006, 5000, 21, .6))
    out = out + room * .28
    crush = fx.lp(fx.comp(out, -30, 8, 2, 90, makeup=9), 7000)                          # パラレルコンプ
    return (out + .3 * crush).astype(np.float32)


def render_stem(args):
    name, notes, n, seed = args
    cfg = BAND[name]
    h = hashlib.sha1(repr((name, notes, n, seed, cfg, {'drums': 'd6'}.get(name, 'v4'))).encode()).hexdigest()
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f'{h}.npy'
    if f.exists():
        return name, f
    g = cfg['gen']
    if g == 'power':
        y = np.stack([guitar.power_guitar(notes, n, seed + 1, 1.0, cab=3), guitar.power_guitar(notes, n, seed + 2, 1.15, cab=5, bright=.8)], 1)
        y = fx.width(y, .92)
    elif g == 'lead':
        y = guitar.lead_guitar(notes, n, seed + 5)
    elif g == 'bass':
        y = guitar.pick_bass(notes, n, seed + 6)
    elif g == 'organ':
        y = synths.rock_organ(notes, n, seed)
    elif g == 'pluck':
        y = synths.saw_synth(notes, n, seed, voices=3, detune=8, cutoff=6500, a=.002, r=.05, pluck=.09)
    elif g == 'riser':
        y = synths.riser(notes, n)
    elif g == 'drums':
        y = _drums(notes, n)
    else:
        y = np.zeros((n, 2), np.float32)
        for bank, prog, gdb, pn, shift, det, tr in cfg['sf']:
            p = sampler.render(notes, n, bank, prog, cfg['expr'], transpose=tr, detune=det, shift=shift)
            p = fx.width(p, .6)
            y += fx.pan(p, pn) * db(gdb)
        if cfg['saw']:
            w = synths.saw_synth(notes, n, seed, **cfg['saw'][1])
            y = y + w * db(cfg['saw'][0]) * (np.std(y) / (np.std(w) + 1e-9))
    y = np.asarray(y, np.float64)
    if y.ndim == 1:
        y = np.stack([y, y], 1)
    y = fx.hp(y, cfg['hp'])
    y = fx.eq(y, *cfg['eq'])
    l = loud(y)
    if np.isfinite(l):
        y *= db(cfg['lufs'] - l)
    if cfg['comp']:
        thr, ratio = cfg['comp']
        y = fx.comp(y, thr + 8, ratio, 8, 110)
        y *= db(cfg['lufs'] - loud(y))
    if cfg['wide'] != 1:
        y = fx.width(y, cfg['wide'])
    if g not in ('power',) and not cfg['sf']:
        y = fx.pan(y, cfg['pan'])
    y = y.astype(np.float32)
    tmp = f.with_suffix(f'.{os.getpid()}.npy')
    np.save(tmp, y)
    tmp.replace(f)
    return name, f


def stem_jobs(song):
    perf, n = to_sec(song)
    seed = int(hashlib.sha1(song.slug.encode()).hexdigest()[:6], 16) % 10000
    return n, [(k, v, n, seed) for k, v in perf.items() if v]


def render_stems(songs, workers=4):
    """全曲のステムをまとめて並列レンダリングし、{slug: (n, {track: npyパス})} を返す."""
    meta = {s.slug: stem_jobs(s) for s in songs}
    flat = [(slug, j) for slug, (_, js) in meta.items() for j in js]
    flat.sort(key=lambda x: x[1][0] not in ('drums', 'rgtr', 'vln', 'ost', 'ostl'))
    out = {slug: (n, {}) for slug, (n, _) in meta.items()}
    with ProcessPoolExecutor(workers) as ex:
        for (slug, _), (name, f) in zip(flat, ex.map(render_stem, [j for _, j in flat])):
            out[slug][1][name] = f
    return out


def mixdown(song, n, stems, log=print, stems_dir=None):
    trim = song.mix.get('trim', {})
    group, sends = {}, {k: np.zeros((n, 2)) for k in ('hall', 'plate', 'delay')}
    for k, f in stems.items():
        c = BAND[k]
        y = np.load(f) * db(trim.get(k, 0))
        if stems_dir:
            sf.write(f'{stems_dir}/{song.slug}_{k}.wav', y, SR)
        group[c['group']] = group.get(c['group'], 0) + y
        for s in sends:
            if c[s]:
                sends[s] += y * c[s]
    z = np.zeros((n, 2))
    g = lambda k: group.get(k, z)
    # 主旋律が鳴っている間だけ伴奏を少し引く / キックでベースを引く
    lead = g('lead')
    duck = lambda x, thr, r: fx.comp(x, thr, r, 25, 260, 8, key=lead) if np.abs(lead).max() > 0 else x
    gtr, bed = duck(g('gtr'), -24, 1.35), duck(g('bed'), -24, 1.45)
    bass = fx.comp(g('bass'), -20, 1.5, 3, 70, key=fx.lp(g('drums'), 120))
    hall = fx.convolve(sends['hall'], fx.reverb_ir(song.mix.get('hall', 2.1), .028, 6500, 1))
    plate = fx.convolve(sends['plate'], fx.reverb_ir(1.3, .012, 9000, 2, .2, 1.0))
    dly = fx.pingpong(sends['delay'], song.spt * 3, .38)
    wet = fx.eq(hall, ('peak', 350, -3, .7)) * .85 + plate * .8 + dly * .8 + fx.convolve(dly, fx.reverb_ir(1.2, .01, 5000, 4)) * .15
    m = g('drums') + bass + gtr + bed + lead + g('orch') + g('band') + g('perc') + wet
    # 区間ごとの音量オートメーション {'F': -3}
    auto = np.zeros(n)
    for sec in song.sections:
        v = song.mix.get('auto', {}).get(sec.name.split()[0], 0)
        auto[int(sec.t0 * song.spt * SR):int(sec.t1 * song.spt * SR)] = v
    m *= db(fx.uniform_filter1d(auto, int(.12 * SR)))[:, None]
    # ---- マスター ----
    m = fx.hp(m, 27)
    m = fx.eq(m, *song.mix.get('eq', (('low', 100, 2.6, .7), ('peak', 420, -1, .7), ('peak', 1700, -1.3, .6), ('high', 4500, -1.3, .7))))
    m *= db(-15 - loud(m))
    m = fx.comp(m, -12, 2, 28, 160, 8)
    target, gain = song.mix.get('lufs', -11.0), 0
    gain = target - loud(m)
    gain += target - loud(fx.limiter(fx.sat(m * db(gain), .55), -1.0))
    out = fx.limiter(fx.sat(m * db(gain), .55), -1.0)
    log(f'{song.slug}: {len(stems)} stems, {n / SR:.1f}s, {loud(out):.1f} LUFS, peak {20 * np.log10(np.abs(out).max()):.2f} dBFS')
    return out


def loop_points(song):
    x = XBARS * 16
    a = int(round((song.loop_from + x) * song.spt * SR))
    b = int(round((song.end + x) * song.spt * SR))
    return a, b


def seam(y, a, b, ms=60):
    """ループ終端 b の直前を、始端 a の直前の波形へクロスフェードして完全につなぐ."""
    k = int(ms / 1000 * SR)
    w = (np.linspace(0, 1, k) ** 1)[:, None]
    z = y[:b].copy()
    z[b - k:b] = z[b - k:b] * (1 - w) + y[a - k:a] * w
    return z


def export(song, y, dist, album, track, total, artist='bgmkit'):
    dist = Path(dist)
    dist.mkdir(parents=True, exist_ok=True)
    a, b = loop_points(song)
    z = seam(y, a, b)
    tmp = CACHE / f'{song.slug}.wav'
    sf.write(tmp, z, SR, subtype='PCM_24')
    meta = ['-t', song.title, '-l', album, '-a', artist, '-N', str(track)]
    subprocess.run(['oggenc', '-Q', '-q', '7', *meta, '-c', f'LOOPSTART={a}', '-c', f'LOOPLENGTH={b - a}', '-c', f'BPM={song.bpm}',
                    '-o', str(dist / f'{song.slug}_loop.ogg'), str(tmp)], check=True)
    # フル版: 2周してフェードアウト
    fade = int(16 * 6 * song.spt * SR)
    second = z[a:]
    full = np.concatenate([z, second])
    full[-fade:] *= (np.cos(np.linspace(0, np.pi / 2, fade)) ** 1.4)[:, None]
    sf.write(tmp, full, SR, subtype='PCM_24')
    subprocess.run(['lame', '--quiet', '-V2', '--tt', song.title, '--tl', album, '--ta', artist, '--tn', f'{track}/{total}', '--id3v2-utf16',
                    str(tmp), str(dist / f'{song.slug}.mp3')], check=True)
    tmp.unlink()
    write_midi(song, dist / f'{song.slug}.mid')
    return a, b, len(full) / SR


def write_midi(song, path):
    """DAWに読み込める標準MIDI(イントロ+本編1周)."""
    mid = mido.MidiFile(ticks_per_beat=480, charset='utf-8')
    t0 = mido.MidiTrack()
    mid.tracks.append(t0)
    t0.append(mido.MetaMessage('track_name', name=song.slug))
    t0.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(song.bpm)))
    ev, last = [], None
    for s in song.sections:
        if s.meter != last:
            num, den = (s.meter // 4, 4) if s.meter % 4 == 0 else (s.meter // 2, 8)
            ev.append((s.t0, mido.MetaMessage('time_signature', numerator=num, denominator=den)))
            last = s.meter
        ev.append((s.t0, mido.MetaMessage('marker', text=s.name)))
    now = 0
    for t, m in sorted(ev, key=lambda e: e[0]):
        m.time = int(round(t * 120)) - now
        now += m.time
        t0.append(m)
    chans = [c for c in range(16) if c != 9]
    for i, (name, notes) in enumerate(sorted(song.tracks.items())):
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        ch = 9 if name == 'drums' else chans[i % 15]
        tr.append(mido.MetaMessage('track_name', name=name))
        cfg = BAND[name]
        prog = 0 if name == 'drums' else GM_EXPORT.get(name, cfg['sf'][0][1] if cfg['sf'] else 0)
        tr.append(mido.Message('program_change', channel=ch, program=prog))
        ev = []
        for n in notes:
            ps = [n.p] + ([n.p + 7, n.p + 12] if 'o' in n.f and 'u' not in n.f else [])
            for p in ps:
                ev.append((int(round(n.t * 120)), 1, mido.Message('note_on', channel=ch, note=p, velocity=int(n.v * 120) + 1)))
                ev.append((int(round((n.t + n.d) * 120)), 0, mido.Message('note_off', channel=ch, note=p)))
        now = 0
        for t, _, m in sorted(ev, key=lambda e: (e[0], e[1])):
            m.time = t - now
            now = t
            tr.append(m)
    mid.save(path)
