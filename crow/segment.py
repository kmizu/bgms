#!/usr/bin/env python3
"""録音から一声ずつ切り出し、音の形を数値にする。

カラスの声の主な帯域(500-5000Hz)の音量が、その周辺の静かな部分より十分大きい区間を
「一声」とみなす。BirdNET がカラスと判定した区間に入る声だけを残す。

使い方: python3 segment.py
出力  : data/calls.csv  1行 = 一声
"""
import csv
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FS, NFFT, HOP = 22050, 512, 128
BAND = (500, 5000)
SHAPE = (500, 4000)                # 音色を測る範囲。虫や小鳥の高い声を入れない
ON_DB, OFF_DB = 10.0, 6.0          # 静かな部分に対する立上り / 立下りのしきい値
MIN_LEN, MAX_LEN, JOIN = 0.08, 1.5, 0.035
TAIL_DB = 18.0                     # 一声の最大からこれだけ下がったら終わり(反響の尾を含めない)
VOICED = 0.35                      # 倍音の縞がこれより弱い声は、高さを測れないものとする
CONF = 0.25                        # BirdNET の確信度

FIELDS = ["rec_id", "i", "start", "end", "dur", "snr", "level", "f0", "harmonic", "ridge", "rise", "fall", "top_pos",
          "centroid", "spread", "flatness", "low_ratio", "peak_pos", "am_rate", "am_depth"]


def load(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(-1), "<i2").astype(float) / 32768


def stft(x):
    n = 1 + max(0, len(x) - NFFT) // HOP
    idx = np.arange(NFFT) + HOP * np.arange(n)[:, None]
    return np.abs(np.fft.rfft(x[idx] * np.hanning(NFFT), axis=1)) ** 2


def noise_floor(db, sec=4.0):
    """前後 sec 秒の下位20%を、その時刻の静けさとする。"""
    h = int(sec * FS / HOP)
    step = max(1, h // 8)
    at = np.arange(0, len(db), step)
    return np.interp(np.arange(len(db)), at, [np.percentile(db[max(0, i - h):i + h + 1], 20) for i in at])


def find_calls(P):
    f = np.fft.rfftfreq(NFFT, 1 / FS)
    e = P[:, (f >= BAND[0]) & (f <= BAND[1])].sum(1)
    e = np.convolve(e, np.ones(3) / 3, "same")
    db = 10 * np.log10(e + 1e-12)
    rel = db - noise_floor(db)
    segs, i = [], 0
    while i < len(rel):
        if rel[i] < ON_DB:
            i += 1
            continue
        a = i
        while a > 0 and rel[a - 1] > OFF_DB:
            a -= 1
        b = i
        while b < len(rel) and rel[b] > OFF_DB:
            b += 1
        if segs and (a - segs[-1][1]) * HOP / FS < JOIN:
            segs[-1][1] = b
        else:
            segs.append([a, b])
        i = b + 1
    for s in segs:
        a, b = s
        pk = a + int(rel[a:b].argmax())
        lim = rel[pk] - TAIL_DB
        while s[0] < pk and rel[s[0]] < lim:
            s[0] += 1
        under = np.nonzero(rel[pk:b] < lim)[0]
        if len(under):
            s[1] = pk + int(under[0])
    return [(a, b) for a, b in segs if MIN_LEN <= (b - a) * HOP / FS <= MAX_LEN], rel, db


def ridge(L, f, lo=700, hi=2400, jump=8, cost=0.12):
    """一番強い倍音の動きを追う(隣の時点へ滑らかにつながる道のうち、音が最も強いもの)。"""
    m = np.nonzero((f >= lo) & (f <= hi))[0]
    E = L[:, m] - L[:, m].max(1, keepdims=True)
    n, k = E.shape
    best, back = E[0].copy(), np.zeros((n, k), int)
    d = np.arange(-jump, jump + 1)
    for t in range(1, n):
        c = np.pad(best, jump, constant_values=-1e9)[np.arange(k)[:, None] + jump + d] - cost * np.abs(d)
        j = c.argmax(1)
        back[t] = np.clip(np.arange(k) + d[j], 0, k - 1)
        best = c[np.arange(k), j] + E[t]
    path = [int(best.argmax())]
    for t in range(n - 1, 0, -1):
        path.append(int(back[t][path[-1]]))
    return f[m[np.array(path[::-1])]]


U = np.arange(0.3, 3.0, 0.005)


def pitch(x, win=1024, n=2048):
    """倍音の間隔から高さ(F0)と声の澄み具合を測る。

    カラスの声は弓なりに動くので、そのまま平均すると倍音の縞がにじむ。そこで、一番強い
    倍音の動きに合わせて各時点のスペクトルを伸縮し、縞を揃えてから平均する。
    戻り値: 最強倍音の軌跡 (Hz), F0 / 最強倍音 の比, 縞のはっきり具合(1に近いほど澄んだ声)
    """
    f = np.fft.rfftfreq(n, 1 / FS)
    x = np.pad(x, (0, max(0, win - len(x))))
    at = np.arange(0, len(x) - win + 1, HOP)
    Y = np.abs(np.fft.rfft(x[at[:, None] + np.arange(win)] * np.hanning(win), n, axis=1))
    L = np.log(Y + 1e-7)
    p = ridge(L, f)
    e = (Y ** 2).sum(1)
    w = np.sqrt(e / e.max())
    A = sum(wi * np.interp(U * pi, f, Li) for wi, pi, Li in zip(w, p, L)) / w.sum()
    k = 141                                             # 大まかな山(共鳴)を引く
    A = A - np.convolve(np.pad(A, k // 2, mode="reflect"), np.ones(k) / k, "valid")
    A = A * np.hanning(len(A)) ** 0.5
    ac = np.correlate(A, A, "full")[len(A) - 1:]
    ac = ac / ac[0]
    score = {}
    for h in range(2, 9):                               # 最強倍音が第 h 倍音だと仮定した時の合い方
        c = int(round(1 / h / 0.005))
        z = max(1, int(c * 0.06))
        score[h] = ac[c - z:c + z + 1].max() / (1 - c / len(A))
    top = max(score.values())
    h = max(k for k, v in score.items() if v >= top - 0.2 * abs(top))
    return p, 1 / h, float(np.clip(top, 0, 1))


def features(x, P, a, b, rel, db):
    f = np.fft.rfftfreq(NFFT, 1 / FS)
    m = (f >= SHAPE[0]) & (f <= SHAPE[1])
    noise = np.median(P[db <= np.percentile(db, 20)], 0)
    S = np.maximum(P[a:b].mean(0) - noise, 1e-14)[m]
    fm = f[m]
    c = (S * fm).sum() / S.sum()
    y = x[a * HOP:b * HOP + NFFT]
    p, ratio, harm = pitch(y)
    p = np.convolve(np.pad(p, 2, mode="edge"), np.ones(5) / 5, "valid")
    top = int(p.argmax())
    env = np.sqrt(P[a:b][:, m].sum(1))
    # 声の中の細かい震え(ガラガラ声): 包絡の 10-60Hz 成分
    k = min(17, len(env) | 1)
    t = np.convolve(np.pad(env, k // 2, mode="edge"), np.ones(k) / k, "valid")[:len(env)] + 1e-9
    d = env / t - 1
    if len(d) >= 24:
        A = np.abs(np.fft.rfft((d - d.mean()) * np.hanning(len(d)), 512))
        fa = np.fft.rfftfreq(512, HOP / FS)
        k = (fa >= 10) & (fa <= 60)
        rate, depth = fa[k][A[k].argmax()], d.std()
    else:
        rate, depth = np.nan, d.std()
    return dict(dur=(b - a) * HOP / FS, snr=rel[a:b].max(), level=db[a:b].max(),
                f0=np.median(p) * ratio if harm > VOICED else np.nan, harmonic=harm,
                ridge=np.median(p), rise=p[top] - p[0], fall=p[top] - p[-1], top_pos=top / max(1, len(p) - 1),
                centroid=c, spread=np.sqrt((S * (fm - c) ** 2).sum() / S.sum()),
                flatness=np.exp(np.log(S).mean()) / S.mean(), low_ratio=S[fm < 1200].sum() / S.sum(),
                peak_pos=env.argmax() / len(env), am_rate=rate, am_depth=depth)


def main(base=HERE):
    win = {}
    for r in csv.DictReader(open(base / "data" / "windows.csv")):
        if float(r["confidence"]) >= CONF:
            win.setdefault(r["rec_id"], []).append((float(r["start"]), float(r["end"])))
    drop = {r["drop"] for r in csv.DictReader(open(base / "data" / "duplicates.csv"))}
    n_all, rows = 0, []
    for p in sorted((base / "audio").glob("*.wav")):
        if p.stem in drop:
            continue
        x = load(p)
        P = stft(x)
        segs, rel, db = find_calls(P)
        n_all += len(segs)
        i = 0
        for a, b in segs:
            mid = (a + b) / 2 * HOP / FS
            if not any(s <= mid <= e for s, e in win.get(p.stem, [])):
                continue
            row = dict(rec_id=p.stem, i=i, start=a * HOP / FS, end=b * HOP / FS, **features(x, P, a, b, rel, db))
            rows.append({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in row.items()})
            i += 1
    with open(base / "data" / "calls.csv", "w", newline="") as fo:
        w = csv.DictWriter(fo, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{n_all} segments, {len(rows)} inside crow windows, {len({r['rec_id'] for r in rows})} recordings")


if __name__ == "__main__":
    main()
