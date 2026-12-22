#!/usr/bin/env python3
"""図を作る: 声の形の例と、鳴き方のリズム。  使い方: python3 figure.py"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

import segment as seg

HERE = Path(__file__).resolve().parent
INK, MUTED, GRID, SURFACE, BLUE = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb", "#2a78d6"
RAMP = LinearSegmentedColormap.from_list("blue", [SURFACE, "#cde2fb", "#86b6ef", "#2a78d6", "#104281", "#0d366b"])
EXAMPLES = [  # (録音, その中の何番目の声か, 見出し)
    ("hashibuto_1718848", 1, "ハシブトガラス「カァ」\n澄んだ声。縞がはっきりして弓なり"),
    ("hashibuto_1573628", 0, "ハシブトガラス「カァ」\n別の録音。縞の間隔が違う"),
    ("hashiboso_2256318", 1, "ハシボソガラス「ガァ」\n濁った声。縞がにじんで帯になる"),
]
plt.rcParams.update({"font.family": ["IPAGothic", "DejaVu Sans"], "font.size": 9,
                     "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.edgecolor": GRID, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE})


def shapes(path):
    calls = {(r["rec_id"], int(r["i"])): r for r in csv.DictReader(open(HERE / "data" / "calls.csv"))}
    fig, ax = plt.subplots(1, len(EXAMPLES), figsize=(9.6, 3.5), sharey=True)
    for a, (rid, i, title) in zip(ax, EXAMPLES):
        r = calls[rid, i]
        x = seg.load(HERE / "audio" / f"{rid}.wav")
        s = max(0, int((float(r["start"]) - 0.1) * seg.FS))
        y = np.pad(x[s:s + int(0.7 * seg.FS)], 512)
        fr = np.lib.stride_tricks.sliding_window_view(y, 1024)[::64] * np.hanning(1024)
        P = 20 * np.log10(np.abs(np.fft.rfft(fr, 2048)) + 1e-6)
        a.imshow(P.T, origin="lower", aspect="auto", cmap=RAMP, vmin=P[:, 50:].max() - 45, vmax=P[:, 50:].max(),
                 extent=[0, 0.7, 0, seg.FS / 2000])
        a.set_ylim(0, 4)
        a.set_xticks([0, 0.2, 0.4, 0.6])
        a.set_title(title, loc="left", fontsize=9)
        a.set_xlabel("秒")
        a.tick_params(length=0)
        a.spines[["top", "right"]].set_visible(False)
    ax[0].set_ylabel("高さ (kHz)")
    fig.tight_layout()
    fig.savefig(path, dpi=200)


def rhythm(path, rows=14, sec=12):
    by = {}
    for r in csv.DictReader(open(HERE / "data" / "typed_calls.csv")):
        by.setdefault(r["rec_id"], []).append((float(r["start"]), float(r["end"])))
    pick = sorted((k for k in by if len(by[k]) >= 8), key=lambda k: np.median(np.diff([c[0] for c in by[k]])))
    pick = [pick[int(i)] for i in np.linspace(0, len(pick) - 1, min(rows, len(pick)))]
    fig, a = plt.subplots(figsize=(9.6, 4.4))
    for n, k in enumerate(pick):
        t0 = by[k][0][0]
        a.broken_barh([(s - t0, e - s) for s, e in by[k] if e - t0 <= sec], (n - 0.3, 0.6), color=BLUE, lw=0)
        name, num = k.split("_")
        a.text(-0.15, n, {"hashibuto": "ブト", "hashiboso": "ボソ"}[name] + " " + num, ha="right", va="center",
               color=MUTED, fontsize=8)
    a.set_xlim(0, sec)
    a.set_ylim(len(pick) - 0.4, -0.6)
    a.set_yticks([])
    a.set_xlabel("最初の一声からの秒数(帯1本 = 一声、1行 = 1つの録音)")
    a.xaxis.grid(True, color=GRID, lw=0.6)
    a.set_axisbelow(True)
    a.tick_params(length=0)
    a.spines[["top", "right", "left"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)


if __name__ == "__main__":
    (HERE / "figures").mkdir(exist_ok=True)
    shapes(HERE / "figures" / "shapes.png")
    rhythm(HERE / "figures" / "rhythm.png")
