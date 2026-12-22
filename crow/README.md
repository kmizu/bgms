# crow: カラスの声を集めて測る道具

結果は [PATTERNS.md](PATTERNS.md) にあります。

## 使い方

ffmpeg が必要です。上から順に実行します。

```bash
pip install -r requirements.txt
```

| 順 | スクリプト | すること | 出力 |
|---|---|---|---|
| 1 | `collect.py` | iNaturalist から日本のカラスの録音を集める | `audio/`, `data/recordings.csv` |
| 2 | `detect.py` | BirdNET でカラスが鳴いている区間を探す | `data/windows.csv` |
| 3 | `dedupe.py` | 同じ音声の二重投稿を探す | `data/duplicates.csv` |
| 4 | `segment.py` | 一声ずつ切り出し、長さ・高さ・動き・音色を測る | `data/calls.csv` |
| 5 | `classify.py` | 種類分け、回数・間隔・並びの検定 | `data/typed_calls.csv`, `data/bouts.csv`, `data/results.json` |
| 6 | `figure.py` | 図を作る(日本語フォントに IPAゴシックを使用) | `figures/` |

## 数値の読み方と限界

- `f0`(声の高さ)は1オクターブほど取り違えることがある。`harmonic`(澄み具合)も一声ごとには揺れる。1声の値でなく、まとめた傾向を見る
- `ridge` は一番強い倍音の高さ、`rise` / `fall` はその上がり幅 / 下がり幅(Hz)
- カラスの検出は BirdNET の確信度 0.25 以上。日本のカラスと判定された録音でも、雑音や別の個体の声が混ざりうる
- 「ひと続き」は無音1秒以内で区切った。複数の個体の声が1本に混ざることがある
- ハシボソガラスは録音が少なく、ハシブトガラスとの比較はしていない

## 録音元

iNaturalist の公開 API を使います。xeno-canto にも日本のカラスの録音がありますが、robots.txt で AI による取得を
断っているので使っていません(使うなら、利用者自身の API キーで取得してください)。

## 録音の権利

音声は各投稿者のもので、このリポジトリには入れていません(`audio/` は git の対象外)。
投稿者・ライセンス・元ページは `data/recordings.csv` にあります。CC BY-NC の録音が多く、商用には使えません。
図に使った録音は CC0 と CC BY のものです(投稿者は同じ表を参照)。
