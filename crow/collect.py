#!/usr/bin/env python3
"""iNaturalist の公開 API から、日本で録音されたカラスの声を集める。

ライセンスが明記された録音だけを対象にする(全権利保留のものは除く)。
音声は audio/ に置き、git には入れない。出典は data/recordings.csv に残す。

使い方: python3 collect.py
"""
import csv
import json
import subprocess
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO, DATA = HERE / "audio", HERE / "data"
API = "https://api.inaturalist.org/v1/observations"
JAPAN = 6737
SPECIES = {"hashibuto": "Corvus macrorhynchos", "hashiboso": "Corvus corone"}
LICENSES = {"cc0", "cc-by", "cc-by-nc", "cc-by-sa", "cc-by-nc-sa"}
UA = {"User-Agent": "crow-call-study/0.1"}
FIELDS = ["rec_id", "species", "quality", "datetime", "month", "hour", "lat", "lon", "place",
          "license", "attribution", "url", "description"]


def get(url):
    for wait in (0, 2, 5, 15):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except OSError as e:
            err = e
    raise err


def search(taxon):
    page, out = 1, []
    while True:
        q = urllib.parse.urlencode(dict(taxon_name=taxon, place_id=JAPAN, sounds="true",
                                        per_page=200, page=page, order_by="id", order="asc"))
        d = json.loads(get(f"{API}?{q}"))
        out += d["results"]
        if page * 200 >= d["total_results"]:
            return out
        page += 1
        time.sleep(1)


def seconds(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:                  # 空の音声は "N/A" になる
        return 0.0


def fetch(job):
    """元ファイルを保存してから変換する。m4a は pipe で渡すと、エラーなしで空の音声になる。"""
    rec_id, url = job
    wav, tmp = AUDIO / f"{rec_id}.wav", AUDIO / f"{rec_id}.src"
    if wav.exists() and seconds(wav) > 0:
        return rec_id, None
    try:
        tmp.write_bytes(get(url))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ac", "1", "-ar", "22050", str(wav)],
                       check=True, capture_output=True, text=True)
        want, got = seconds(tmp), seconds(wav)
        if got <= 0 or abs(want - got) > 0.5:
            wav.unlink()
            return rec_id, f"length mismatch: source {want:.2f}s, decoded {got:.2f}s"
    except subprocess.CalledProcessError as e:
        return rec_id, e.stderr.strip()[-200:]
    except OSError as e:
        return rec_id, str(e)
    finally:
        tmp.unlink(missing_ok=True)
    return rec_id, None


def main():
    AUDIO.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    rows, jobs, skipped = [], [], 0
    for sp, taxon in SPECIES.items():
        for o in search(taxon):
            det = o.get("observed_on_details") or {}
            has_time = bool(o.get("time_observed_at"))
            lat, lon = (o.get("location") or ",").split(",")
            for s in o["sounds"]:
                if s.get("license_code") not in LICENSES or not s.get("file_url"):
                    skipped += 1
                    continue
                rid = f"{sp}_{s['id']}"
                rows.append(dict(rec_id=rid, species=sp, quality=o["quality_grade"],
                                 datetime=o.get("time_observed_at") or o.get("observed_on"),
                                 month=det.get("month"), hour=det.get("hour") if has_time else "",
                                 lat=lat and round(float(lat), 1), lon=lon and round(float(lon), 1),  # 地域が分かれば足りる place=o.get("place_guess"),
                                 license=s["license_code"], attribution=s.get("attribution"),
                                 url=o["uri"], description=(o.get("description") or "").replace("\n", " ")))
                jobs.append((rid, s["file_url"]))
    with ThreadPoolExecutor(4) as ex:
        failed = {k: v for k, v in ex.map(fetch, jobs) if v}
    rows = [r for r in rows if r["rec_id"] not in failed]
    with open(DATA / "recordings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} recordings, {skipped} skipped (license), {len(failed)} failed")
    for k, v in failed.items():
        print("  failed", k, v)


if __name__ == "__main__":
    main()
