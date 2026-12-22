#!/usr/bin/env python3
"""場面が分かっているカラスの声を探して測る。

使い方:
  python3 scenes.py find [語]   GBIF から、投稿者のメモに場面が書かれた録音を探して表示する
  python3 scenes.py fetch       scene/recordings.csv の録音を scene/audio/ に取得する
  python3 scenes.py measure     カラスの声を切り出して場面ごとにまとめ、scene/summary.csv に書く
  python3 scenes.py videos      scene/videos.csv の動画が今も公開されているか確かめる

scene/recordings.csv の scene 列は、投稿者のメモ(note 列)を読んで付けた。
新しい録音を足すときは find の出力を見て行を追加する。動画は権利の都合で取得せず、リンクだけを持つ。
"""
import csv
import itertools
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE / "scene"
GBIF = "https://api.gbif.org/v1/occurrence/search?"
INATURALIST = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"  # GBIF に登録された iNaturalist のデータセット
SPECIES = ("Corvus macrorhynchos", "Corvus corone", "Corvus cornix")
WORDS = r"mobb|harass|chas(e|ing)|attack|alarm|warn|beg|juvenile|fledg|chick|feed|roost|flock|court|bow|nest|rattl|威嚇|警戒|幼鳥|雛|ねだ|巣"
MIN_SNR = 12  # dB。classify.py と同じ


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "crow-call-study/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def read(name):
    with open(BASE / name, newline="") as f:
        return list(csv.DictReader(f))


def find(words=WORDS):
    for sp in SPECIES:
        q = dict(scientificName=sp, mediaType="Sound", datasetKey=INATURALIST)
        n = json.loads(get(GBIF + urllib.parse.urlencode({**q, "limit": 0})))["count"]
        for off in range(0, n, 300):
            page = json.loads(get(GBIF + urllib.parse.urlencode({**q, "limit": 300, "offset": off})))
            for x in page["results"]:
                note = (x.get("occurrenceRemarks") or "").replace("\n", " ")
                if re.search(words, note, re.I):
                    print(x["key"], sp, x.get("countryCode"), x.get("references"), note[:200], sep=" | ")


def fetch():
    (BASE / "audio").mkdir(parents=True, exist_ok=True)

    def one(r):
        wav = BASE / "audio" / f"{r['rec_id']}.wav"
        if wav.exists():
            return
        src = wav.with_suffix(".src")
        src.write_bytes(get(r["media"]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "22050", wav], check=True)
        src.unlink()

    rows = read("recordings.csv")
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, rows))
    print(len(rows), "recordings")


def exact_p(a, b):
    """2群の平均差の並べ替え検定(全通り、両側)。"""
    x, n = np.array(a + b), len(a)
    d = abs(np.mean(a) - np.mean(b))
    hit = [abs(x[list(c)].mean() - np.delete(x, c).mean()) >= d - 1e-9
           for c in itertools.combinations(range(len(x)), n)]
    return float(np.mean(hit))


def measure():
    import detect
    import segment

    with open(BASE / "data" / "duplicates.csv", "w") as f:  # segment.py が読む。ここには重複がない
        f.write("drop,keep,correlation\n")
    detect.main(BASE)
    segment.main(BASE)
    calls = {}
    for c in csv.DictReader(open(BASE / "data" / "calls.csv")):
        if float(c["snr"]) >= MIN_SNR:
            calls.setdefault(c["rec_id"], []).append({k: float(c[k]) for k in ("start", "end", "dur", "centroid")})
    events = {}  # 同じ出来事を何本かに分けた録音は、1件として数える
    for r in read("recordings.csv"):
        e = events.setdefault(r["rec_id"].rsplit("_", 1)[0], dict(scene=r["scene"], dur=[], interval=[], centroid=[]))
        c = calls.get(r["rec_id"], [])
        e["dur"] += [x["dur"] for x in c]
        e["centroid"] += [x["centroid"] for x in c]
        e["interval"] += [b["start"] - a["start"] for a, b in zip(c, c[1:]) if b["start"] - a["end"] <= 1]
    keys = ("dur", "interval", "centroid")
    med = {k: {m: float(np.median(e[m])) if len(e[m]) >= 2 else None for m in keys} for k, e in events.items()}
    with open(BASE / "summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scene", "event", "calls", *(f"median_{m}" for m in keys)])
        for k, e in sorted(events.items(), key=lambda t: (t[1]["scene"], t[0])):
            w.writerow([e["scene"], k, len(e["dur"]), *("" if med[k][m] is None else round(med[k][m], 3) for m in keys)])
    for m in keys:
        a, b = ([med[k][m] for k, e in events.items() if e["scene"] == s and med[k][m] is not None]
                for s in ("mobbing", "begging"))
        print(f"{m}: mobbing {np.median(a):.2f} (n={len(a)}) / begging {np.median(b):.2f} (n={len(b)}), p={exact_p(a, b):.3f}")


def videos():
    def one(r):
        try:
            get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(r["video"], safe=""))
            return r, "ok"
        except Exception as e:
            return r, f"NG {e}"

    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, read("videos.csv")))
    for r, s in res:
        if s != "ok":
            print(r["id"], r["video"], s)
    print(sum(s == "ok" for _, s in res), "of", len(res), "videos are public")


if __name__ == "__main__":
    cmds = dict(find=find, fetch=fetch, measure=measure, videos=videos)
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]](*sys.argv[2:])
