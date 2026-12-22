#!/usr/bin/env python3
"""同じ音声が二重に投稿されたものを探し、data/duplicates.csv に書く(segment.py が読んで除く)。

同じ投稿者の録音どうしで、片方の一番大きい1秒の波形が、もう片方にそのまま含まれるかを見る。
使い方: python3 dedupe.py
"""
import csv
from itertools import combinations
from pathlib import Path

import numpy as np

import segment as seg

HERE = Path(__file__).resolve().parent
STEP = 3                                   # 7350Hz に間引いて照合する


def small(path):
    x = np.convolve(seg.load(path), np.hanning(2 * STEP + 1) / STEP, "same")[::STEP]
    return np.diff(x, prepend=0)


def power(x, n):
    c = np.concatenate([[0], np.cumsum(x ** 2)])
    return c[n:] - c[:-n]


def contains(a, b, n=seg.FS // STEP):
    """a の一番大きい1秒が b の中にあるか。正規化した相互相関の最大値(1 なら同一)。"""
    if min(len(a), len(b)) < n:
        return 0.0
    q = a[int(power(a, n).argmax()):][:n]
    m = 1 << (len(b) + n).bit_length()
    c = np.fft.irfft(np.fft.rfft(b, m) * np.conj(np.fft.rfft(q, m)), m)[:len(b) - n + 1]
    p = power(b, n)
    ok = p > 1e-4 * p.max()
    return float((np.abs(c[ok]) / np.sqrt(p[ok] * (q ** 2).sum() + 1e-20)).max())


def main():
    rec = list(csv.DictReader(open(HERE / "data" / "recordings.csv")))
    by = {}
    for r in rec:
        by.setdefault(r["attribution"], []).append(r["rec_id"])
    dup, seen = [], []
    for ids in by.values():
        X = {i: small(HERE / "audio" / f"{i}.wav") for i in ids}
        gone = set()
        for a, b in combinations(ids, 2):
            if a in gone or b in gone:
                continue
            s, l = sorted((a, b), key=lambda i: len(X[i]))
            c = contains(X[s], X[l])
            seen.append(c)
            if c > 0.8:
                gone.add(s)
                dup.append((s, l, round(c, 3)))
    with open(HERE / "data" / "duplicates.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["drop", "keep", "correlation"])
        w.writerows(dup)
    print(f"{len(seen)} pairs compared, {len(dup)} duplicates; next highest correlations",
          np.round(sorted(c for c in seen if c <= 0.8)[-4:], 2).tolist())
    for d in dup:
        print(" ", *d)


if __name__ == "__main__":
    main()
