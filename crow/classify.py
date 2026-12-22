#!/usr/bin/env python3
"""一声の分類と、鳴き方(回数・間隔・並び)の検定。

使い方: python3 classify.py
出力  : data/typed_calls.csv, data/bouts.csv, data/results.json

同じ録音の声は同じ個体・同じ場面・同じマイクなので独立ではない。検定はすべて録音を単位にする。
"""
import csv
import json
import wave
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FEATS = ["dur", "ridge", "rise", "fall", "top_pos", "harmonic", "centroid", "spread", "am_depth"]
MIN_SNR = 12.0
GAP = 1.0            # 次の声までの無音がこれより長ければ、別のひと続きとみなす
rng = np.random.default_rng(0)


def load():
    rec = {r["rec_id"]: r for r in csv.DictReader(open(DATA / "recordings.csv"))}
    calls = []
    for r in csv.DictReader(open(DATA / "calls.csv")):
        c = {k: (v if k == "rec_id" else float(v)) for k, v in r.items()}
        c["species"] = rec[c["rec_id"]]["species"]
        if c["snr"] >= MIN_SNR:
            calls.append(c)
    return rec, calls


def matrix(calls):
    X = np.array([[c[f] for f in FEATS] for c in calls])
    X[:, 0] = np.log(X[:, 0])
    med = np.median(X, 0)
    mad = np.median(np.abs(X - med), 0) * 1.4826
    return np.clip((X - med) / mad, -4, 4)


def choose_k(X, ids):
    """種類の数ごとに、まとまりの良さと、録音を半分ずつに分けても同じ分け方になるかを見る。"""
    out = {}
    recs = np.unique(ids)
    for k in range(2, 9):
        lab = KMeans(k, n_init=10, random_state=0).fit_predict(X)
        ari = []
        for _ in range(20):
            half = rng.permutation(recs)
            a, b = np.isin(ids, half[:len(recs) // 2]), np.isin(ids, half[len(recs) // 2:])
            A = KMeans(k, n_init=4, random_state=1).fit(X[a])
            B = KMeans(k, n_init=4, random_state=2).fit(X[b])
            ari.append(adjusted_rand_score(A.predict(X), B.predict(X)))
        out[k] = dict(silhouette=round(float(silhouette_score(X, lab)), 3),
                      split_half_ari=round(float(np.mean(ari)), 3))
    return out


def bouts_of(calls):
    out = []
    for c in calls:
        if out and out[-1][-1]["rec_id"] == c["rec_id"] and c["start"] - out[-1][-1]["end"] <= GAP:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def perm_corr(a, b, n=5000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    r = spearman(a, b)
    p = (1 + sum(abs(spearman(a, rng.permutation(b))) >= abs(r) for _ in range(n))) / (n + 1)
    return dict(rho=round(r, 3), p=round(p, 4), n=len(a))


def ngram_cv(seqs, ids, k, order):
    """録音を1つずつ抜いて学習し、抜いた録音の並びを当てる。値は1声あたりの迷い(小さいほど当たる)。"""
    logp, n = 0.0, 0
    for r in np.unique(ids):
        cnt = [np.full((k,) * (o + 1), 0.0) for o in range(order + 1)]
        for s, i in zip(seqs, ids):
            if i != r:
                for t in range(len(s)):
                    for o in range(min(order, t) + 1):
                        cnt[o][tuple(s[t - o:t + 1])] += 1
        for s, i in zip(seqs, ids):
            if i == r:
                for t in range(1, len(s)):
                    p = (cnt[0] + 0.5) / (cnt[0] + 0.5).sum()
                    for o in range(1, min(order, t) + 1):       # 長い文脈は、短い文脈の予測で補う
                        c = cnt[o][tuple(s[t - o:t])]
                        p = (c + 2 * p) / (c.sum() + 2)
                    logp += np.log(p[s[t]])
                    n += 1
    return float(np.exp(-logp / n)), n


def lag_similarity(bouts, V, maxlag=6, n=500):
    """d 個離れた声どうしの似かた。同じひと続きの中で順番を混ぜた場合との差。"""
    out = {}
    for d in range(1, maxlag + 1):
        B = [b for b in bouts if len(b) > d]
        if len(B) < 8:
            break
        def stat(shuffle):
            v = []
            for b in B:
                x = V[rng.permutation(b)] if shuffle else V[b]
                v.append(-np.linalg.norm(x[d:] - x[:-d], axis=1).mean())
            return np.mean(v)
        obs, null = stat(False), np.array([stat(True) for _ in range(n)])
        out[d] = dict(z=round(float((obs - null.mean()) / null.std()), 2),
                      p=round(float((1 + (null >= obs).sum()) / (n + 1)), 4), bouts=len(B))
    return out


def mirror_stat(X):
    """鏡写しの位置にある組が、同じだけ離れた他の組よりどれだけ似ているか。"""
    n, d = len(X), []
    D = np.linalg.norm(X[:, None] - X[None], axis=2)
    for i in range(n // 2):
        j = n - 1 - i
        lag = j - i
        other = [D[a, a + lag] for a in range(n - lag) if a != i]
        if other:
            d.append(np.mean(other) - D[i, j])
    return np.mean(d) if d else np.nan


def sign_test(v, n=5000):
    v = np.asarray(v)
    obs = v.mean()
    null = np.array([(v * rng.choice([-1, 1], len(v))).mean() for _ in range(n)])
    return float(obs), float((1 + (null >= obs).sum()) / (n + 1))


def mirror_test(bouts, V, ids, n=5000):
    by = {}
    for b in bouts:
        if len(b) >= 4:
            s = mirror_stat(V[b])
            if not np.isnan(s):
                by.setdefault(ids[b[0]], []).append(s)
    v = [np.mean(x) for x in by.values()]
    obs, p = sign_test(v, n)
    return dict(effect=round(obs, 3), p=round(p, 4), recordings=len(v),
                bouts=sum(len(x) for x in by.values()))


def mirror_power(bouts, V, ids, share, noise, trials=60):
    """入れ子を作り込んだ模擬データで、検定が見つけられる割合。

    share: ひと続きのうち入れ子になっているものの割合。0 なら順番を混ぜただけの対照
    noise: 対になる声どうしの違い。1 なら、同じ録音の中の声のばらつきと同じ大きさ
    """
    long = [b for b in bouts if len(b) >= 4]
    resid = V - np.array([V[ids == i].mean(0) for i in ids])
    hit = 0
    for _ in range(trials):
        W = V.copy()
        for b in long:
            n = len(b)
            W[b] = V[rng.permutation(b)]
            if rng.random() < share:
                order = [min(i, n - 1 - i) for i in range(n)]
                W[b] = W[b][order] + noise * resid[rng.integers(len(V), size=n)]
        hit += mirror_test(long, W, ids, 1000)["p"] < 0.05
    return round(hit / trials, 2)


def repeatability(rows, key):
    """同じ録音の中のひと続きどうしで、値がどれだけ揃うか(0=ばらばら, 1=いつも同じ)。

    録音の頭と尻で切れているひと続きは、本当の回数が分からないので除く。
    """
    by = {}
    for r in rows:
        if not r["cut"] and r[key] != "":
            by.setdefault(r["rec_id"], []).append(float(r[key]))
    by = {k: v for k, v in by.items() if len(v) >= 2}
    v = np.concatenate([np.array(x) for x in by.values()])
    size = [len(x) for x in by.values()]
    g = np.repeat(np.arange(len(size)), size)

    def icc(v):
        m = np.bincount(g, v) / size
        msb = (size * (m - v.mean()) ** 2).sum() / (len(size) - 1)
        msw = ((v - m[g]) ** 2).sum() / (len(v) - len(size))
        n0 = (len(v) - (np.array(size) ** 2).sum() / len(v)) / (len(size) - 1)
        return (msb - msw) / (msb + (n0 - 1) * msw)
    obs = icc(v)
    null = np.array([icc(rng.permutation(v)) for _ in range(5000)])
    return dict(icc=round(float(obs), 2), p=round(float((1 + (null >= obs).sum()) / 5001), 4),
                recordings=len(size), bouts=len(v))


def main():
    rec, calls = load()
    drop = {r["drop"] for r in csv.DictReader(open(DATA / "duplicates.csv"))}
    res = dict(n_recordings=len(rec) - len(drop), n_duplicates=len(drop), n_calls=len(calls), n_recordings_with_calls=len({c["rec_id"] for c in calls}))
    X = matrix(calls)
    ids = np.array([c["rec_id"] for c in calls])
    res["choose_k"] = choose_k(X, ids)
    grand = ((X - X.mean(0)) ** 2).sum(0)
    within = sum(((X[ids == i] - X[ids == i].mean(0)) ** 2).sum(0) for i in np.unique(ids))
    res["variance_between_recordings"] = {f: round(float(v), 2) for f, v in zip(FEATS, 1 - within / grand)}

    k = max((r["split_half_ari"], kk) for kk, r in res["choose_k"].items())[1]
    res["k"] = k
    lab = KMeans(k, n_init=20, random_state=0).fit_predict(X)
    lab = np.argsort(np.argsort(-np.bincount(lab)))[lab]            # 多い順に番号を振る
    res["types"] = {}
    for t in range(k):
        m = lab == t
        res["types"][t] = dict(calls=int(m.sum()), recordings=len(set(ids[m])),
                               hashiboso_share=round(float(np.mean([calls[i]["species"] == "hashiboso" for i in np.nonzero(m)[0]])), 2),
                               **{f: round(float(np.median([calls[i][f] for i in np.nonzero(m)[0]])), 3) for f in FEATS})
    for c, l in zip(calls, lab):
        c["type"] = int(l)

    B = bouts_of(calls)
    pos = {id(c): i for i, c in enumerate(calls)}
    Bi = [[pos[id(c)] for c in b] for b in B]
    gaps = [b["start"] - a["end"] for a, b in zip(calls, calls[1:]) if a["rec_id"] == b["rec_id"]]
    res["gap_percentiles_5_25_50_75_95"] = np.round(np.percentile(gaps, [5, 25, 50, 75, 95]), 2).tolist()
    length = {}
    for i in np.unique(ids):
        with wave.open(str(HERE / "audio" / f"{i}.wav")) as w:
            length[i] = w.getnframes() / w.getframerate()
    rows = []
    for b in B:
        on = np.diff([c["start"] for c in b])
        r = rec[b[0]["rec_id"]]
        cut = b[0]["start"] < GAP or b[-1]["end"] > length[b[0]["rec_id"]] - GAP
        rows.append(dict(rec_id=b[0]["rec_id"], cut=int(cut), species=b[0]["species"], month=r["month"], hour=r["hour"],
                         start=round(b[0]["start"], 2), n=len(b), types="".join(str(c["type"]) for c in b),
                         interval=round(float(np.mean(on)), 3) if len(on) else "",
                         interval_cv=round(float(np.std(on) / np.mean(on)), 3) if len(on) > 1 else "",
                         dur=round(float(np.mean([c["dur"] for c in b])), 3),
                         ridge=round(float(np.median([c["ridge"] for c in b]))),
                         harmonic=round(float(np.mean([c["harmonic"] for c in b])), 3)))
    res["bouts"] = dict(count=len(B), size_hist={int(n): int(c) for n, c in zip(*np.unique([len(b) for b in B], return_counts=True))})
    multi = [r for r in rows if r["n"] >= 2]
    res["interval_percentiles_5_25_50_75_95"] = np.round(np.percentile([r["interval"] for r in multi], [5, 25, 50, 75, 95]), 2).tolist()
    res["interval_cv_median"] = round(float(np.median([r["interval_cv"] for r in rows if r["n"] >= 3])), 2)

    res["repeatability"] = {q: repeatability(rows, q) for q in ("n", "interval", "dur", "ridge", "harmonic")}
    whole = [r["n"] for r in rows if not r["cut"]]
    res["uncut_size_hist"] = {int(n): int(c) for n, c in zip(*np.unique(whole, return_counts=True))}

    def per_rec(rs, *keys):
        by = {}
        for r in rs:
            by.setdefault(r["rec_id"], []).append([float(r[q]) for q in keys])
        return np.array([np.mean(v, 0) for v in by.values()]).T
    res["count_vs_duration"] = perm_corr(*per_rec(rows, "n", "dur"))
    res["count_vs_interval"] = perm_corr(*per_rec(multi, "n", "interval"))
    res["count_vs_clearness"] = perm_corr(*per_rec(rows, "n", "harmonic"))

    seq = [[calls[i]["type"] for i in b] for b in Bi if len(b) >= 2]
    sid = np.array([ids[b[0]] for b in Bi if len(b) >= 2])
    res["next_call_perplexity"] = {}
    for o in range(4):
        v, n = ngram_cv(seq, sid, k, o)
        res["next_call_perplexity"][o] = round(v, 3)
    res["next_call_n"] = n
    same = np.mean([a == b for s in seq for a, b in zip(s, s[1:])])
    res["same_type_as_previous"] = round(float(same), 3)
    res["lag_similarity"] = lag_similarity(Bi, X)
    res["mirror"] = mirror_test(Bi, X, ids)
    res["mirror_power"] = {f"share={s} noise={z}": mirror_power(Bi, X, ids, s, z)
                           for s, z in ((0, 0), (0.25, 0.5), (0.25, 1), (0.5, 0.5), (0.5, 1), (1, 0.5), (1, 1))}

    # 位置による変化: ひと続きの最初と最後で声は変わるか
    res["first_vs_last"] = {}
    for f in ("dur", "ridge", "harmonic", "level"):
        by = {}
        for b in B:
            if len(b) >= 3:
                by.setdefault(b[0]["rec_id"], []).append(b[-1][f] - b[0][f])
        v = np.array([np.mean(x) for x in by.values()])
        p = 2 * min(sign_test(v)[1], sign_test(-v)[1])
        res["first_vs_last"][f] = dict(mean_change=round(float(v.mean()), 3), p=round(min(1, p), 4), recordings=len(v))

    # 季節(繁殖期 3-7月)と時間帯
    res["season"] = {}
    H = [r for r in rows if r["species"] == "hashibuto" and r["month"]]
    for f in ("n", "interval", "dur", "ridge", "harmonic"):
        by = {}
        for r in H:
            if r[f] != "":
                by.setdefault((r["rec_id"], 3 <= int(r["month"]) <= 7), []).append(float(r[f]))
        g = np.array([key[1] for key in by])
        v = np.array([np.mean(x) for x in by.values()])
        d = v[g].mean() - v[~g].mean()
        null = np.array([(lambda q: v[q].mean() - v[~q].mean())(rng.permutation(g)) for _ in range(5000)])
        res["season"][f] = dict(breeding=round(float(v[g].mean()), 3), other=round(float(v[~g].mean()), 3),
                                p=round(float((1 + (np.abs(null) >= abs(d)).sum()) / 5001), 4), n=[int(g.sum()), int((~g).sum())])

    with open(DATA / "typed_calls.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rec_id", "start", "end", "type"])
        w.writerows([c["rec_id"], round(c["start"], 3), round(c["end"], 3), c["type"]] for c in calls)
    with open(DATA / "bouts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    (DATA / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
