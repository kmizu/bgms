#!/usr/bin/env python3
"""BirdNET で「カラスが鳴いている区間」を探す。野外録音から他の鳥や雑音を除くため。

使い方: python3 detect.py   (要: pip install birdnet。初回だけモデルを取得する)
出力  : data/windows.csv    3秒窓を1秒ずつずらした、カラス属の確信度の最大値
"""
import csv
from pathlib import Path

import birdnet

HERE = Path(__file__).resolve().parent


def main(base=HERE):
    model = birdnet.load("acoustic", "2.4", "tf", library="litert")
    corvus = {s for s in model.species_list if s.startswith("Corvus ")}
    files = sorted((base / "audio").glob("*.wav"))
    res = model.predict(files, overlap_duration_s=2.0, top_k=None, custom_species_list=corvus,
                        default_confidence_threshold=0.05)
    best = {}
    for row in res.to_structured_array():
        key = (Path(str(row["input"])).stem, round(float(row["start_time"]), 2), round(float(row["end_time"]), 2))
        c = float(row["confidence"])
        if c > best.get(key, (0, ""))[0]:
            best[key] = (c, str(row["species_name"]).split("_")[0])
    with open(base / "data" / "windows.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rec_id", "start", "end", "confidence", "species"])
        for k in sorted(best):
            w.writerow([*k, round(best[k][0], 3), best[k][1]])
    print(f"{len(files)} files, {len({k[0] for k in best})} with crow windows, {len(best)} windows")


if __name__ == "__main__":
    main()
