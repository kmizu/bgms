#!/usr/bin/env python3
"""旋律と和音の衝突・音域の検査。長い音/強拍が和音外(経過音として許容できない)なら報告."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make import load

NN = 'C C# D Eb E F F# G Ab A Bb B'.split()
RANGE = {'tpt': (55, 88), 'tpt2': (52, 84), 'hrn': (41, 79), 'tbn': (28, 74), 'vln': (55, 103), 'vln2': (55, 100), 'svln': (55, 103),
         'lgtr': (45, 95), 'bass': (23, 62), 'slap': (23, 62), 'flute': (60, 98), 'choir': (48, 84), 'timp': (36, 58), 'piano': (28, 104)}
TENSION = {2, 9, 10, 11}      # 9th 13th 7th 系は許容

for s in load():
    bad, rng = [], []
    for tk, notes in s.tracks.items():
        if tk in RANGE:
            lo, hi = RANGE[tk]
            o = [n.p for n in notes if not lo <= n.p <= hi]
            if o:
                rng.append(f'{tk}: {len(o)} notes outside {lo}-{hi} ({min(o)}..{max(o)})')
        if tk not in ('tpt', 'vln', 'svln', 'hrn', 'tbn', 'choir', 'lgtr', 'org', 'tpt2', 'vln2', 'flute', 'bass', 'slap', 'cb', 'timp', 'lgtr2'):
            continue
        for n in notes:
            c = s.chord_at(n.t + .01)
            if n.p % 12 in c.pcs or n.p % 12 == c.bass:
                continue
            if n.d < (3.4 if tk not in ('bass', 'slap', 'cb') else 3):
                continue
            iv = (n.p - c.root) % 12
            # 和音構成音と半音(短2度/短9度)でぶつかるものだけ
            hard = any((n.p - q) % 12 == 1 for q in c.pcs)
            soft = iv in TENSION and not hard
            if soft:
                continue
            sec = next(x for x in s.sections if x.t0 <= n.t < x.t1)
            bad.append(f'{sec.name} bar{int((n.t - sec.t0) // sec.meter) + 1}.{(n.t - sec.t0) % sec.meter:g} {tk} {NN[n.p % 12]}{n.p // 12 - 1} d{n.d:.1f} on {c}{" !!" if hard else ""}')
    print(f'## {s.slug}: {len(bad)} suspicious, range {rng}')
    for b in bad:
        print('  ', b)
