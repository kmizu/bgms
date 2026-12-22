#!/usr/bin/env python3
"""鳴き声の並びに、人間の言葉のような「まとまりの中のまとまり」の印があるかを調べる。

使い方:
  python3 nesting.py check     答えの分かっている模擬データで、検査が正しく動くか確かめる(約1分)
  python3 nesting.py fetch     録音を取得する(カラスは Zenodo、朗読は LibriVox。合計 約1.5GB)
  python3 nesting.py measure   一声ずつ特徴を測る → nesting/calls.csv, nesting/speech.csv
  python3 nesting.py test      検査して比べる → nesting/results.csv(約1分。上の2つの csv があれば録音は不要)
  python3 nesting.py scene     間の短い「ひと場面」の中だけで T1 と T2 をやり直す → nesting/scene.csv(同上)

考え方: 人間の話し声では、句の切れ目が深いほど間が長く、声の変化も大きい。長い間のあとには短い間が続く。
文字列をどの文法で書けるかは、有限個の並びでは決められない。そこで、切れ目の印を人間の朗読と同じ物差しで比べる。

  T1 間の並び        長い間と短い間が交互に出る(言葉なら負)
  T2 切れ目の深さ    間が長いほど、またいだ声の差も大きい(言葉なら正)
  T3 位置            隣のまとまりの先頭どうしが、時間の近い「末尾と先頭」より似る(言葉なら正)
  T4 二段目の間      まとまりを1つの単位とみなして T1(言葉なら負)
  T5 二段目の深さ    まとまりを1つの単位とみなして T2(言葉なら正)

test の T2 には、何分も空いた間も入る。朗読の間はほとんど1秒以内なので、句の切れ目の話をするときは scene の値を使う。
T5 は、模擬データの「句の中に句」にも反応しないので、根拠に使わない。

値は、近所(12声の範囲)だけで並べ替えた偽データに対する z 値。調子がゆっくり変わるだけでは反応しない。
"""
import csv
import itertools
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE / "nesting"
AUDIO = BASE / "audio"
ZIP = "https://zenodo.org/api/records/15843741/files/CC.zip/content"
# 名前: (種類, zip の中での wav の位置, 終わり, csv の位置, 終わり)。種類は声の形を見て決めた
CROW = {
    "BA_Amarilla_1010": ("adult", 1214680320, 1385048267, 2116336189, 2116340000),
    "CW_Amarillo_1019": ("adult", 671306683, 863817621, 2116331239, 2116332889),
    "BV_Morado_1012": ("adult", 489410906, 671304566, 1984914353, 1984915752),
    "BUCK_Azul_1011": ("adult", 1003692551, 1214680320, 2116335543, 2116336189),
    "BD_Rosa_1004": ("adult", 1385063973, 1984914353, 489410116, 489410906),
    "AL_Naranja_1014": ("cuckoo", 180919893, 335794322, 1385053150, 1385063175),
    "N7_Morado_1005": ("cuckoo", 65, 180919893, 1385048267, 1385053150),
    "AL_Azul_1015": ("cuckoo", 863817621, 1003692551, 2116332889, 2116335543),
    "AL_Azul_1008": ("cuckoo", 1984915752, 2116331239, 671304566, 671306683),
}
# 2019年の群れの大きさ。Baglione et al. (2025) の公開データ(Reproductive_Success_dataset.xlsx)から
GROUP_SIZE = {"CW_Amarillo_1019": 2, "BD_Rosa_1004": 3, "BA_Amarilla_1010": 4, "BV_Morado_1012": 5, "BUCK_Azul_1011": 5}
SPEECH = {
    "en_alice": "alice_in_wonderland_librivox/wonderland_ch_02_64kb.mp3",
    "en_artofwar": "art_of_war_librivox/art_of_war_03-04_sun_tzu_64kb.mp3",
    "en_mobydick": "moby_dick_librivox/mobydick_001_002_melville_64kb.mp3",
    "en_tomsawyer": "tom_sawyer_librivox/TSawyer_03-04_twain_64kb.mp3",
    "ja_meian": "meian_1403_librivox/meian_179_natsume_64kb.mp3",
    "ja_okunohosomichi": "oku_no_hosomichi_librivox/okunohosomichi_10-18_basho_64kb.mp3",
}
FEATURES = ("dur", "pitch", "centroid", "level")
TESTS = ("T1", "T2", "T3", "T4", "T5")
SPEECH_SIGN = np.array([-1, 1, 1, -1, 1])
BOUT = 1.0      # カラスのまとまり: 無音がこの秒数以内(classify.py と同じ)
WINDOW = 12     # 並べ替える範囲(声の数)
SCENES = (1, 3, 10)  # ひと場面とみなす間の上限(秒)
WEARER = 20.0   # level がこれ以上の声は、録音機を付けた本人とみなす(録音機は尾羽にある)
NEAR = 6.0      # dB。装着マイクでは、同じ個体の声は音量が近い


# ---- 検査 ----

def gaps(t):
    return np.log(np.maximum(t[1:, 0] - t[:-1, 1], 0.02))


def shuffle_near(n, rng):
    block = (np.arange(n) + rng.integers(WINDOW)) // WINDOW
    return np.lexsort((rng.random(n), block))


def rank(v):
    return np.argsort(np.argsort(v)).astype(float)


def zscore(obs, null):
    s = np.std(null)
    return (obs - np.mean(null)) / s if s > 0 else np.nan


def alternation(g, rng, n):
    f = lambda g: np.corrcoef(g[:-1], g[1:])[0, 1]
    return zscore(f(g), [f(g[shuffle_near(len(g), rng)]) for _ in range(n)])


def depth(g, change, rng, n):
    a = rank(change)
    f = lambda g: np.corrcoef(rank(g), a)[0, 1]
    return zscore(f(g), [f(g[shuffle_near(len(g), rng)]) for _ in range(n)])


def change(X):
    return np.sqrt(((X[1:] - X[:-1]) ** 2).mean(1))


def groups(t, q):
    return np.split(np.arange(len(t)), np.flatnonzero(t[1:, 0] - t[:-1, 1] > q) + 1)


def position(t, X, q, rng, n):
    G = groups(t, q)
    P = [(a, b) for a, b in zip(G, G[1:]) if len(a) >= 2 and len(b) >= 2]
    if len(P) < 6:
        return np.nan
    d = lambda i, j: ((X[i] - X[j]) ** 2).mean()

    def f(shuffled):
        s = 0
        for a, b in P:
            if shuffled:
                a, b = rng.permutation(a), rng.permutation(b)
            s += d(a[-1], b[0]) + d(a[0], b[-1]) - d(a[0], b[0]) - d(a[-1], b[-1])
        return s

    return zscore(f(False), [f(True) for _ in range(n)])


def all_tests(t, X, q, rng, n):
    G = groups(t, q)
    t2 = np.array([[t[g[0], 0], t[g[-1], 1]] for g in G])
    X2 = np.array([X[g].mean(0) for g in G])
    two = len(G) >= 15
    return np.array([alternation(gaps(t), rng, n), depth(gaps(t), change(X), rng, n), position(t, X, q, rng, n),
                     alternation(gaps(t2), rng, n) if two else np.nan,
                     depth(gaps(t2), change(X2), rng, n) if two else np.nan])


def same_bird(t, X, loud, near, rng, n):
    """T2 の対照: 音量の近い隣どうしだけで見る。別の個体が割り込んで声が変わっただけの場合を除く。"""
    k = np.abs(np.diff(loud)) <= near
    return depth(gaps(t)[k], change(X[:, :3])[k], rng, n) if k.sum() >= 12 else np.nan


def combine(Z):
    Z = np.asarray(Z, float)
    return np.nansum(Z, 0) / np.sqrt((~np.isnan(Z)).sum(0))


def rank_corr(a, b):
    """順位相関と、全通りの並べ替えによる片側 p 値(正の向き)"""
    mid = lambda v: np.array([(v < x).sum() + (v == x).sum() / 2 for x in v])
    a, b = mid(np.asarray(a, float)), mid(np.asarray(b, float))
    f = lambda b: np.corrcoef(a, b)[0, 1]
    return f(b), float(np.mean([f(np.array(q)) >= f(b) - 1e-9 for q in itertools.permutations(b)]))


def standard(F):
    sd = np.nanstd(F, 0)
    return np.clip(np.nan_to_num((F - np.nanmean(F, 0)) / np.where(sd > 0, sd, 1)), -4, 4)


def scene_tests(t, X, cap, rng, n):
    """cap 秒以上の間で場面を区切り、場面の中だけで並べ替えて T1 と T2 を調べる"""
    k = np.flatnonzero(t[1:, 0] - t[:-1, 1] < cap)
    if len(k) < 5:
        return np.nan, np.nan
    scene = np.cumsum(t[1:, 0] - t[:-1, 1] >= cap)[k]
    g, c, p = rank(gaps(t)[k]), rank(change(X)[k]), np.flatnonzero(scene[1:] == scene[:-1])
    f = lambda g: (np.mean(g[p] * g[p + 1]) if len(p) >= 4 else np.nan, np.mean(g * c))
    null = np.array([f(g[np.lexsort((rng.random(len(g)), scene))]) for _ in range(n)])
    return tuple(zscore(o, v) if v.std() > 0 else np.nan for o, v in zip(f(g), null.T))


# ---- 模擬データ ----

def simulate(kind, n, rng):
    """flat: まとまりなし / drift: 調子がゆっくり変わる / phrase: 句が1段 / nested: 句の中に句"""
    X, g = rng.normal(size=(n, 3)), rng.normal(np.log(0.5), 0.5, n)
    if kind == "drift":
        s = np.cumsum(rng.normal(size=(n, 4)) * 0.12, 0)
        s -= s.mean(0)
        X, g = X * 0.8 + s[:, :3], g + 0.4 * s[:, 3]
    i = k = 0
    while kind in ("phrase", "nested") and i < n:
        m = rng.integers(2, 5)
        e = min(i + m - 1, n - 1)
        g[i:e] = rng.normal(np.log(0.3), 0.35, e - i)
        g[e] = rng.normal(np.log(2.5 if kind == "nested" and k % 2 else 1.0), 0.35)
        X[i, 0] += 0.8
        X[e, 0] -= 0.8
        if kind == "nested":
            X[i:e + 1, 1] += 0.7 if k % 2 else -0.7
        i, k = i + m, k + 1
    s = np.cumsum(np.r_[0, np.exp(g[:-1]) + 0.3])
    return np.c_[s, s + 0.3], standard(X)


def check_one(kind):
    rng = np.random.default_rng(3)
    out = []
    for _ in range(40):
        t, X = simulate(kind, 400, rng)
        out.append([*all_tests(t, X, 0.6, rng, 150), *scene_tests(t, X, 10, rng, 150)])
    return kind, np.array(out)


def check():
    print("模擬データ40本ずつで |z| > 1.96 になった割合")
    with ProcessPoolExecutor(4) as ex:
        for kind, Z in ex.map(check_one, ("flat", "drift", "phrase", "nested")):
            print(f"  {kind:7s}", "  ".join(f"{t} {np.mean(np.abs(z) > 1.96):4.0%}" for t, z in zip((*TESTS, "場面内T1", "場面内T2"), Z.T)))


# ---- 録音 ----

def fetch_member(path, start, end):
    """zip 全体でなく、必要な1ファイルの範囲だけを取る。切れたら読めた所から再開する。"""
    if path.exists():
        return
    inflate, pos, header, bad = zlib.decompressobj(-15), start, True, 0
    with open(path.with_suffix(".part"), "wb") as o:
        while not inflate.eof:
            try:
                req = urllib.request.Request(ZIP, headers={"Range": f"bytes={pos}-{end - 1}",
                                                           "User-Agent": "crow-call-study/0.1"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    if header:
                        h = r.read(30)
                        skip = int.from_bytes(h[26:28], "little") + int.from_bytes(h[28:30], "little")
                        r.read(skip)
                        pos, header = pos + 30 + skip, False
                    while not inflate.eof:
                        c = r.read(1 << 18)
                        if not c:
                            raise OSError("connection closed early")
                        o.write(inflate.decompress(c))
                        pos, bad = pos + len(c), 0
            except (urllib.error.URLError, OSError):
                bad += 1
                if bad > 10:
                    raise
                time.sleep(min(20, 2 * 2 ** bad))
    path.with_suffix(".part").rename(path)


def fetch():
    AUDIO.mkdir(parents=True, exist_ok=True)
    jobs = [(AUDIO / f"{k}.csv", c, d) for k, (_, a, b, c, d) in CROW.items()]
    jobs += [(AUDIO / f"{k}.wav", a, b) for k, (_, a, b, c, d) in CROW.items()]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda j: fetch_member(*j), jobs))
    for k, v in SPEECH.items():
        p = AUDIO / f"{k}.mp3"
        if not p.exists():
            req = urllib.request.Request("https://archive.org/download/" + urllib.parse.quote(v),
                                         headers={"User-Agent": "crow-call-study/0.1"})
            p.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    print(len(CROW), "animal recordings,", len(SPEECH), "readings")


def measure_crow(name):
    import segment as S

    out = []
    if not (AUDIO / f"{name}.wav").exists():
        return out
    rows = sorted(csv.DictReader(open(AUDIO / f"{name}.csv")), key=lambda r: float(r["Starttime"]))
    with wave.open(str(AUDIO / f"{name}.wav")) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        assert w.getsampwidth() == 2
        for r in rows:
            a, b = float(r["Starttime"]), float(r["Endtime"])
            s0 = max(0, a - 0.6)
            w.setpos(min(int(s0 * sr), w.getnframes()))
            x = np.frombuffer(w.readframes(int((b + 0.6 - s0) * sr)), "<i2").reshape(-1, ch)[:, 0] / 32768
            if len(x) < 0.2 * sr:
                continue
            k = int(round(len(x) * S.FS / sr))          # 帯域を落としてから間引く
            Y = np.fft.rfft(x)[:k // 2 + 1]
            x = np.fft.irfft(Y, k) * k / len(x)
            P = S.stft(x)
            f = np.fft.rfftfreq(S.NFFT, 1 / S.FS)
            db = 10 * np.log10(P[:, (f >= 500) & (f <= 6000)].sum(1) + 1e-12)
            i0 = int((a - s0) * S.FS / S.HOP)
            i1 = min(len(P), max(i0 + 6, int((b - s0) * S.FS / S.HOP)))
            q = S.features(x, P, i0, i1, db - np.percentile(db, 20), db)
            out.append(dict(rec=name, start=a, end=b, dur=b - a, pitch=q["ridge"], centroid=q["centroid"],
                            level=q["level"]))
    return out


def measure_speech(name):
    """朗読を音節くらいの単位(声の包絡の山)に区切る。最初の1分(題名と断り書き)を除いた10分間を使う。"""
    sr, hop, n = 16000, 160, 512
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "60", "-t", "600", "-i", AUDIO / f"{name}.mp3", "-ac", "1",
                          "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    P = np.abs(np.fft.rfft(x[np.arange(n) + hop * np.arange((len(x) - n) // hop)[:, None]] * np.hanning(n), axis=1)) ** 2
    f = np.fft.rfftfreq(n, 1 / sr)
    m = (f > 250) & (f < 3500)
    e = np.convolve(10 * np.log10(P[:, m].sum(1) + 1e-9), np.ones(3) / 3, "same")
    near = np.array([np.percentile(e[max(0, i - 40):i + 40], 55) for i in range(len(e))])
    on = np.r_[0, (e > np.maximum(near, np.percentile(e, 30))).astype(int), 0]
    out = []
    for i, j in zip(np.flatnonzero(np.diff(on) == 1), np.flatnonzero(np.diff(on) == -1)):
        if j - i < 5:
            continue
        s = x[i * hop:j * hop + n]
        s = s - s.mean()
        ac = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * len(s))) ** 2)[:len(s)]
        lo, hi = sr // 400, min(sr // 70, len(ac) - 1)
        S = P[i:j][:, m].mean(0)
        out.append(dict(rec=name, start=i * hop / sr, end=j * hop / sr, dur=(j - i) * hop / sr,
                        pitch=sr / (lo + ac[lo:hi].argmax()), centroid=(S * f[m]).sum() / S.sum(), level=e[i:j].max()))
    return out


def measure():
    with ProcessPoolExecutor(4) as ex:
        for name, fn, keys in (("calls.csv", measure_crow, CROW), ("speech.csv", measure_speech, SPEECH)):
            rows = [r for q in ex.map(fn, keys) for r in q]
            with open(BASE / name, "w", newline="") as fo:
                w = csv.writer(fo)
                w.writerow(["rec", "start", "end", *FEATURES])
                w.writerows([r["rec"], *(round(float(r[k]), 4) for k in ("start", "end", *FEATURES))] for r in rows)
            print(name, len(rows), "units,", len({r["rec"] for r in rows}), "recordings")


# ---- 比較 ----

def load(name):
    D = {}
    for r in csv.DictReader(open(BASE / name)):
        v = [float(r[k]) for k in FEATURES]
        D.setdefault(r["rec"], []).append([float(r["start"]), float(r["end"]), *np.log(np.maximum(v[:3], 1e-3)), v[3]])
    return {k: (np.array(v)[:, :2], np.array(v)[:, 2:]) for k, v in D.items()}


def test_one(a):
    name, t, F, q = a
    rng = np.random.default_rng(5)
    return name, np.r_[all_tests(t, standard(F), q, rng, 1500), same_bird(t, standard(F), F[:, 3], NEAR, rng, 1500)]


def speech_like_crow(a):
    """朗読から、カラスの各録音と同じ声数の区間を切り出して、同じ手順でまとめる"""
    seed, sizes = a
    rng, D, out = np.random.default_rng(seed), list(load("speech.csv").values()), []
    for _ in range(25):
        Z = []
        for n, k in zip(sizes, rng.permutation(len(D))):
            t, F = D[k]
            i = rng.integers(0, len(t) - n)
            t, F = t[i:i + n], F[i:i + n]
            q = np.percentile(t[1:, 0] - t[:-1, 1], 78)         # カラスの1秒と同じくらいの割合で区切る
            near = np.quantile(np.abs(np.diff(F[:, 3])), 0.65)  # カラスの6dBと同じくらいの割合を残す
            X = standard(F)
            Z.append(np.r_[all_tests(t, X, q, rng, 120), same_bird(t, X, F[:, 3], near, rng, 120)])
        out.append(combine(Z))
    return np.array(out)


def test():
    names, sign = [*TESTS, "T2_same_bird"], np.r_[SPEECH_SIGN, 1]
    D = load("calls.csv")
    adults = [k for k in D if CROW[k][0] == "adult"]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(test_one, [(k, *v, BOUT) for k, v in D.items()]))
        H = np.concatenate(list(ex.map(speech_like_crow, [(s, [len(D[k][0]) for k in adults]) for s in range(4)])))
    rows = [[CROW[k][0], k, len(D[k][0]), *np.round(R[k], 2)] for k in R]
    for kind in ("adult", "cuckoo"):
        K = [k for k in R if CROW[k][0] == kind]
        rows.append([kind, "combined", sum(len(D[k][0]) for k in K), *np.round(combine([R[k] for k in K]), 2)])
    # 別の個体の声が混ざって出た印なら、群れが大きいほど強いはず
    size = [(k, GROUP_SIZE[k]) for k in adults]
    rc = [rank_corr([n for _, n in size], [s * R[k][i] for k, _ in size]) for i, s in enumerate(sign)]
    rows.append(["adult", "rank_corr_with_group_size", "", *(round(a, 2) for a, _ in rc)])
    rows.append(["adult", "one_sided_p_of_rank_corr", "", *(round(b, 3) for _, b in rc)])
    rows.append(["speech", "mean_of_100_sets", "", *np.round(H.mean(0), 2)])
    c = combine([R[k] for k in adults])
    rows.append(["speech", "share_detected", "", *np.round((H * sign > 1.64).mean(0), 2)])
    rows.append(["speech", "share_more_speechlike_than_crow", "", *np.round((H * sign > c * sign).mean(0), 2)])
    with open(BASE / "results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "recording", "calls", *names])
        w.writerows(rows)
    for r in [["kind", "recording", "calls", *names], *rows]:
        print(f"{r[0]:7s} {r[1]:32s} {str(r[2]):>5s} " + " ".join(f"{str(v):>12s}" for v in r[3:]))


def scene_sets():
    """スペイン(全部の声)、スペイン(装着した本人らしい大きな声だけ)、日本"""
    D = load("calls.csv")
    A = [v for k, v in D.items() if CROW[k][0] == "adult"]
    J = {}
    for r in csv.DictReader(open(HERE / "data" / "calls.csv")):
        if float(r["snr"]) >= 12:
            J.setdefault(r["rec_id"], []).append([float(r[k]) for k in ("start", "end", "dur", "ridge", "centroid")])
    J = [np.array(sorted(v)) for v in J.values() if len(v) >= 6]
    return {"spain": [(t, F[:, :3]) for t, F in A],
            "spain_wearer": [(t[m], F[m, :3]) for t, F in A if (m := F[:, 3] >= WEARER).sum() >= 6],
            "japan": [(v[:, :2], np.log(v[:, 2:])) for v in J]}


def scene_one(a):
    """カラスの値と、同じ本数・同じ割合で短い間だけ残した朗読の値"""
    cap, noise, seed = a
    rng, S, H, crow = np.random.default_rng(seed), scene_sets(), list(load("speech.csv").values()), {}
    if noise is None:
        for k, X in S.items():
            crow[k] = np.array([scene_tests(t, standard(F), cap, rng, 2000) for t, F in X])
        return a, crow
    for k, X in S.items():
        sets = []
        for _ in range(30):
            Z = []
            for t, _F in X:
                h, F = H[rng.integers(len(H))]
                i = rng.integers(0, len(h) - len(t))
                h, F = h[i:i + len(t)], F[i:i + len(t), :3]
                F = F + rng.normal(size=F.shape) * noise * np.nanstd(F, 0)
                keep = np.mean(t[1:, 0] - t[:-1, 1] < cap)
                Z.append(scene_tests(h, standard(F), np.quantile(h[1:, 0] - h[:-1, 1], keep) + 1e-6, rng, 120))
            sets.append(Z)
        crow[k] = np.array(sets)
    return a, crow


def scene():
    SEEDS = (1, 2, 3, 4)
    def pool(Z):
        n = np.maximum(1, (~np.isnan(Z)).sum(-2))
        return np.nansum(Z, -2) / np.sqrt(n)
    jobs = [(c, None, 5) for c in SCENES] + [(c, e, s) for c in SCENES for e in (0.0, 1.0) for s in SEEDS]
    with ProcessPoolExecutor(4) as ex:
        R = dict(ex.map(scene_one, jobs))
    rows = []
    for c in SCENES:
        for k in ("spain", "spain_wearer", "japan", "spain+japan"):
            get = lambda d: np.concatenate([d[q] for q in k.split("+")], -2)
            row = [c, k, *np.round(pool(get(R[c, None, 5])), 2)]
            for e in (0.0, 1.0):
                H = np.concatenate([pool(get(R[c, e, s])) for s in SEEDS])
                row += [*np.round(H.mean(0), 2), *np.round((H * [-1, 1] > 1.64).mean(0), 2)]
            rows.append(row)
    head = ["max_gap_s", "crows", "T1", "T2"]
    for e in ("speech", "noisy_speech"):
        head += [f"{e}_T1", f"{e}_T2", f"{e}_T1_found", f"{e}_T2_found"]
    with open(BASE / "scene.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
    for r in [head, *rows]:
        print(" ".join(f"{str(v):>{max(6, len(h))}s}" for v, h in zip(r, head)))


if __name__ == "__main__":
    cmds = dict(check=check, fetch=fetch, measure=measure, test=test, scene=scene)
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
