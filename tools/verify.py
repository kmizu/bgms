#!/usr/bin/env python3
"""書き出した loop.ogg の検品: 長さ・ループ継ぎ目・ラウドネス・ピーク・無音/片寄り."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pyloudnorm
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def tags(p):
    raw = p.read_bytes()[:8192]
    out = {}
    for k in (b'LOOPSTART=', b'LOOPLENGTH='):
        i = raw.index(k) + len(k)
        j = i
        while raw[j:j + 1].isdigit():
            j += 1
        out[k.decode()[:-1]] = int(raw[i:j])
    return out


def check(p):
    y, sr = sf.read(p, always_2d=True)
    t = tags(p)
    a, L = t['LOOPSTART'], t['LOOPLENGTH']
    ok_len = a + L == len(y)
    # 継ぎ目: 終端の次に来るサンプルは始端。直前の数サンプルから線形予測した段差を通常時と比べる
    j = np.concatenate([y[-2000:], y[a:a + 2000]])
    d2 = np.abs(np.diff(j, 2, axis=0)).max(axis=1)
    seam = d2[1996:2002].max() / np.percentile(d2, 99)
    # 終端直前と始端直前の一致(同じ波形なら継ぎ目は原理的に聞こえない)
    m = 1323
    corr = np.corrcoef(y[-m:].mean(1), y[a - m:a].mean(1))[0, 1]
    rms = lambda s: 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
    k = int(.05 * sr)
    fr = np.sqrt((y[:len(y) // k * k].mean(1).reshape(-1, k) ** 2).mean(1))
    hole = (fr[10:] < 1e-3).sum() * .05
    return (f'{p.name:32s} len_ok={ok_len} seam_step={seam:.2f}x(<~3) tail/head_corr={corr:.3f} '
            f'{pyloudnorm.Meter(sr).integrated_loudness(y):.1f}LUFS peak={20 * np.log10(np.abs(y).max()):.2f}dB '
            f'LRbal={rms(y[:, 0]) - rms(y[:, 1]):+.2f}dB silence={hole:.1f}s nan={np.isnan(y).any()}')


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(check, sorted((ROOT / 'dist').glob('*_loop.ogg'))):
            print(r)
