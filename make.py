#!/usr/bin/env python3
"""python3 make.py [曲番号...] [--check] … 作曲データから loop.ogg / mp3 / mid を dist/ に書き出す."""
import importlib
import pkgutil
import sys
from concurrent.futures import ProcessPoolExecutor

import songs

ALBUM = '四柱決戦曲集'


def load():
    mods = sorted(m.name for m in pkgutil.iter_modules(songs.__path__) if m.name.startswith('s0'))
    return [importlib.import_module('songs.' + m).compose() for m in mods]


def finish(args):
    from bgmkit.mix import export, mixdown
    song, track, total, n, stems = args
    lines = []
    y = mixdown(song, n, stems, log=lines.append)
    a, b, sec = export(song, y, 'dist', ALBUM, track, total)
    return '\n'.join(lines + [f'   LOOPSTART={a} LOOPLENGTH={b - a}  full {sec:.1f}s'])


def main():
    nums = [int(a) for a in sys.argv[1:] if a.isdigit()]
    all_ = load()
    todo = [(i, s) for i, s in enumerate(all_, 1) if not nums or i in nums]
    for i, s in todo:
        print(f'{i}. {s.title}  {s.bpm}BPM  intro {s.loop_from * s.spt:.1f}s / loop {(s.end - s.loop_from) * s.spt:.1f}s / {sum(map(len, s.tracks.values()))} notes', flush=True)
    if '--check' in sys.argv:
        return
    from bgmkit.mix import render_stems
    st = render_stems([s for _, s in todo])
    with ProcessPoolExecutor(min(4, len(todo))) as ex:
        for r in ex.map(finish, [(s, i, len(all_), *st[s.slug]) for i, s in todo]):
            print(r, flush=True)


if __name__ == '__main__':
    main()
