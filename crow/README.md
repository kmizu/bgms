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

場面が分かる録音と動画は、別に扱います。

| コマンド | すること | 出力 |
|---|---|---|
| `scenes.py find [語]` | 投稿者のメモに場面が書かれた録音を GBIF で探す(世界中のハシブトガラス・ハシボソガラス・ズキンガラス) | 画面に表示 |
| `scenes.py fetch` | `scene/recordings.csv` の録音を取得する | `scene/audio/` |
| `scenes.py measure` | 声を切り出し、出来事ごとにまとめて比べる | `scene/summary.csv`, `scene/data/` |
| `scenes.py videos` | `scene/videos.csv` の動画がまだ公開されているか確かめる | 画面に表示 |

鳴き声に「まとまりの中のまとまり」の印があるかは、`nesting.py` で調べます。人間の朗読と同じ物差しで比べます。

| コマンド | すること | 出力 |
|---|---|---|
| `nesting.py check` | 答えの分かっている模擬データで検査を確かめる | 画面に表示 |
| `nesting.py fetch` | 個体に付けた録音機の音と、朗読を取得する(約1.5GB) | `nesting/audio/` |
| `nesting.py measure` | 一声ずつ特徴を測る | `nesting/calls.csv`, `nesting/speech.csv` |
| `nesting.py test` | 検査して比べる(`fetch` なしでも動く) | `nesting/results.csv` |
| `nesting.py scene` | 間の短い「ひと場面」の中だけで検査し直す(同上) | `nesting/scene.csv` |

## 数値の読み方と限界

- `f0`(声の高さ)は1オクターブほど取り違えることがある。`harmonic`(澄み具合)も一声ごとには揺れる。1声の値でなく、まとめた傾向を見る
- `ridge` は一番強い倍音の高さ、`rise` / `fall` はその上がり幅 / 下がり幅(Hz)
- カラスの検出は BirdNET の確信度 0.25 以上。日本のカラスと判定された録音でも、雑音や別の個体の声が混ざりうる
- 「ひと続き」は無音1秒以内で区切った。複数の個体の声が1本に混ざることがある
- ハシボソガラスは録音が少なく、ハシブトガラスとの比較はしていない
- `nesting/results.csv` の T2 には何分も空いた間も入る。句の切れ目の話には `nesting/scene.csv` を使う

## 録音元

iNaturalist の公開 API を使います。xeno-canto にも日本のカラスの録音がありますが、robots.txt で AI による取得を
断っているので使っていません(使うなら、利用者自身の API キーで取得してください)。

場面つきの録音は GBIF で探しましたが、音声ファイルの置き場所は iNaturalist です。動画は YouTube から取得せず、リンクと、
撮影者の説明を短く言い換えたものだけを載せています。

## 録音の権利

音声は各投稿者のもので、このリポジトリには入れていません(`audio/` は git の対象外)。
投稿者・ライセンス・元ページは `data/recordings.csv` と `scene/recordings.csv` にあります。CC BY-NC の録音が多く、商用には使えません。
図に使った録音は CC0 と CC BY のものです(投稿者は同じ表を参照)。

`nesting/calls.csv` は [FASD13](https://zenodo.org/records/15843741)(Hoffman et al. 2025)のカラスの録音から測ったもので、
元データと同じ CC BY-SA 4.0 です。朗読は LibriVox の録音(パブリックドメイン)です。
