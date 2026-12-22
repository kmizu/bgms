"""音名・コード・スケールの最小限の道具."""
import re
from functools import lru_cache

PC = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
ACC = {'': 0, '#': 1, '##': 2, 'b': -1, 'bb': -2}

QUALITY = {
    '': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9),
    '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), 'mM7': (0, 3, 7, 11),
    'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9), 'm7b5': (0, 3, 6, 10), 'aug': (0, 4, 8),
    'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '7sus4': (0, 5, 7, 10), 'add9': (0, 4, 7, 14),
    'madd9': (0, 3, 7, 14), '7b9': (0, 4, 7, 10, 13), 'm9': (0, 3, 7, 10, 14),
}
SCALE = {
    'minor': (0, 2, 3, 5, 7, 8, 10), 'harm': (0, 2, 3, 5, 7, 8, 11), 'major': (0, 2, 4, 5, 7, 9, 11),
    'phryg': (0, 1, 3, 5, 7, 8, 10), 'phrdom': (0, 1, 4, 5, 7, 8, 10), 'mel': (0, 2, 3, 5, 7, 9, 11),
    'blues': (0, 3, 5, 6, 7, 10), 'pent': (0, 3, 5, 7, 10), 'dim': (0, 2, 3, 5, 6, 8, 9, 11),
    'chrom': tuple(range(12)),
}


def pc(name):
    m = re.fullmatch(r'([A-Ga-g])(##|bb|#|b)?', name)
    return (PC[m[1].lower()] + ACC[m[2] or '']) % 12


@lru_cache(None)
def pitch(tok):
    """'c4' -> 60"""
    m = re.fullmatch(r'([a-g])(##|bb|#|b)?(-?\d)', tok)
    if not m:
        raise ValueError(f'bad note {tok!r}')
    return 12 * (int(m[3]) + 1) + PC[m[1]] + ACC[m[2] or '']


class Chord:
    def __init__(self, name):
        self.name = name
        body, _, bass = name.partition('/')
        m = re.fullmatch(r'([A-G])(##|bb|#|b)?(.*)', body)
        self.root = pc(m[1] + (m[2] or ''))
        self.iv = QUALITY[m[3]]
        self.pcs = [(self.root + i) % 12 for i in self.iv]
        self.bass = pc(bass) if bass else self.root
        # パワーコードにしてよいか(ベース音に対する完全5度がコードと喧嘩しないか)
        fifth = (self.bass + 7) % 12
        clash = {(self.bass + 6) % 12, (self.bass + 8) % 12} & set(self.pcs)
        self.power = fifth in self.pcs or not clash

    def __repr__(self):
        return self.name


def scale_pitches(root, kind, lo=0, hi=127):
    pcs = {(pc(root) + i) % 12 for i in SCALE[kind]}
    return [p for p in range(lo, hi + 1) if p % 12 in pcs]
