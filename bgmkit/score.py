"""譜面エンジン。1ティック=16分音符。小節線 | で長さを検算する."""
import itertools
import random
import re
from collections import defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction

from .theory import Chord, pitch, scale_pitches

DRUM = {'K': 36, 'S': 38, 'X': 37, 'H': 42, 'P': 44, 'O': 46, 'R': 51, 'B': 53, 'C': 49, 'D': 57,
        'N': 52, 'Z': 55, '1': 50, '2': 48, '3': 47, '4': 43, '5': 41}


@dataclass
class Note:
    t: float
    d: float
    p: int
    v: float
    f: str = ''   # m=palm mute  o=open power chord  l=legato(前の音から滑らかに)  s=slide  u=1&8度のみ


class Song:
    def __init__(self, slug, title, bpm, key, mode='minor', seed=1, **mix):
        self.slug, self.title, self.bpm, self.key, self.mode = slug, title, bpm, key, mode
        self.tracks = defaultdict(list)
        self.sections, self.bars = [], [0]
        self.loop_from = None
        self.rng = random.Random(seed)
        self.mix = mix
        self.chords = []     # (t0, t1, Chord)

    @property
    def end(self):
        return self.bars[-1]

    @property
    def spt(self):
        return 60 / self.bpm / 4

    def section(self, name, chords, meter=16, loop=False):
        if loop:
            self.loop_from = self.end
        s = Section(self, name, chords, meter)
        self.sections.append(s)
        return s

    def chord_at(self, t):
        for a, b, c in self.chords:
            if a <= t < b:
                return c
        return self.chords[-1][2]


class Section:
    """コード進行 "Cm | Ab | Fm G7" (小節内は等分) を持つ区間."""

    def __init__(self, song, name, chords, meter):
        self.song, self.name, self.meter = song, name, meter
        self.t0 = song.end
        bars = [b.split() for b in chords.strip().strip('|').split('|')]
        self.n = len(bars)
        for b in bars:
            t, step = song.end, meter / len(b)
            for i, c in enumerate(b):
                song.chords.append((t + i * step, t + (i + 1) * step, Chord(c)))
            song.bars.append(song.end + meter)
        self.t1 = song.end

    # ---- 基本 ----
    def add(self, track, t, d, p, v=.8, f=''):
        self.song.tracks[track].append(Note(t, d, p, max(.02, min(1, v)), f))

    def bar(self, i):
        return self.t0 + (i % self.n if i < 0 else i) * self.meter

    def at(self, t):
        return self.song.chord_at(t)

    def spans(self, bars=None):
        """区間内の (t0,t1,Chord)"""
        lo, hi = self._range(bars)
        return [(max(a, lo), min(b, hi), c) for a, b, c in self.song.chords if a < hi and b > lo]

    def _range(self, bars):
        if bars is None:
            return self.t0, self.t1
        a, b = bars
        return self.bar(a), self.t0 + b * self.meter

    # ---- 旋律 ----
    def mel(self, tracks, text, bar=0, tr=0, v=.85, gate=.96, at=None):
        """'c5:4 eb5:2' を並べる。+で和音、末尾フラグ: ' stacc, > accent, ~ legato, / slide, . mute, * power
        休符r。長さ省略時は直前の値。| は小節線検算。"""
        if isinstance(tracks, str):
            tracks = [tracks]
        t = start = Fraction(self.bar(bar) if at is None else at)
        dur, notes, bar_t = Fraction(4), [], Fraction(0)
        for tok in text.replace('|', ' | ').split():
            if tok == '|':
                if bar_t % self.meter:
                    raise ValueError(f'{self.song.slug}/{self.name}: bar check failed ({bar_t}) near {notes[-1:]}')
                bar_t = Fraction(0)
                continue
            m = re.fullmatch(r"([^:'>~/.*]+)(?::([\d/]*\d))?(['>~/.*]*)", tok)
            if not m:
                raise ValueError(f'{self.song.slug}/{self.name}: bad token {tok!r}')
            if m[2]:
                dur = Fraction(m[2])
            if m[1] != 'r':
                notes.append((float(t), dur, [pitch(x) + tr for x in m[1].split('+')], m[3]))
            t += dur
            bar_t += dur
        if at is None and (t - start) % self.meter:
            raise ValueError(f'{self.song.slug}/{self.name}: total length {t - start} not whole bars')
        for i, (nt, d, ps, fl) in enumerate(notes):
            g = .5 if "'" in fl else gate
            vel = v + (.12 if '>' in fl else 0) + (.04 if nt % 4 == 0 else 0)
            f = ('m' if '.' in fl else '') + ('o' if '*' in fl else '') + \
                ('l' if '~' in fl else '') + ('s' if '/' in fl else '')
            # 同音連打は切って弾き直す
            if g > .9 and i + 1 < len(notes) and set(notes[i + 1][2]) & set(ps):
                g = .86
            for p in ps:
                for tk in tracks:
                    name, _, sh = tk.partition(':')
                    self.add(name, nt, float(d) * g, p + int(sh or 0), vel, f)
        return self

    def harmonize(self, src, dst, bars=None, v=.7, lo=3, hi=9, key=None):
        """旋律 src の下に、コードトーン優先の3度/6度ハモリを dst へ書く."""
        a, b = self._range(bars)
        key = scale_pitches(key or self.song.key, self.song.mode)
        for n in [n for n in self.song.tracks[src] if a <= n.t < b]:
            ch = self.at(n.t)
            tones = [p for p in range(n.p - hi, n.p - lo + 1) if p % 12 in ch.pcs]
            if n.p % 12 in ch.pcs or n.d >= 3.4:
                p = max(tones)
            else:
                diat = [p for p in key if n.p - 5 < p <= n.p - 3]
                p = diat[-1] if diat else max(tones)
            self.add(dst, n.t, n.d, p, v * n.v / .85, n.f)
        return self

    # ---- 伴奏パターン ----
    def _cycle(self, pattern, bars):
        pats = [p.strip() for p in pattern.split('/')]
        a, b = self._range(bars)
        for i in range(round((b - a) / self.meter)):
            yield a + i * self.meter, pats[i % len(pats)]

    def bass(self, pattern, bars=None, lo=28, v=.85, tracks=('bass',)):
        """R=root O=oct 5=fifth c=fifth below 3=third 7=b7 a=次の根音へ半音下から A=半音上から -=hold .=rest"""
        for bt, pat in self._cycle(pattern, bars):
            assert len(pat) == self.meter, (self.name, pat)
            for i, c in enumerate(pat):
                if c in '-.':
                    continue
                d = 1
                while i + d < len(pat) and pat[i + d] == '-':
                    d += 1
                ch = self.at(bt + i)
                r = lo + (ch.bass - lo) % 12
                nx = self.at(bt + i + d)
                nr = lo + (nx.bass - lo) % 12
                third = next((x for x in ch.iv if x in (3, 4)), 5)
                fifth = 7 if ch.power else (6 if 6 in ch.iv else 0)
                sev = next((x for x in ch.iv if x in (9, 10, 11)), 10)
                p = {'R': r, 'r': r, 'O': r + 12, '5': r + fifth, 'c': r + fifth - 12, '3': r + third,
                     '7': r + sev, 'a': nr - 1, 'A': nr + 1}[c]
                vel = v * (.6 if c == 'r' else 1) * (1.08 if i % 4 == 0 else .95)
                for tk in tracks:
                    self.add(tk, bt + i, d * .92, p, vel)
        return self

    def rgtr(self, pattern, bars=None, lo=36, v=.85, track='rgtr'):
        """m=palm mute x=open power(次の記号まで伸ばす) o=octave mute -=hold .=rest"""
        for bt, pat in self._cycle(pattern, bars):
            assert len(pat) == self.meter, (self.name, pat)
            for i, c in enumerate(pat):
                if c in '-.':
                    continue
                d = 1
                while i + d < len(pat) and pat[i + d] == '-':
                    d += 1
                ch = self.at(bt + i)
                p = lo + (ch.bass - lo) % 12 + (12 if c == 'o' else 0)
                f = ('o' if c == 'x' else 'm') + ('' if ch.power else 'u')
                self.add(track, bt + i, d * .96, p, v * (1.08 if i % 4 == 0 else .94), f)
        return self

    def ost(self, track, pattern, lo, bars=None, v=.7, gate=.7, acc='', step=1, tr=0):
        """コードトーン番号の分散和音。'3_'=半音下の刺繍音 '.'=休符。acc はアクセント位置文字列."""
        for bt, pat in self._cycle(pattern, bars):
            toks = pat.split()
            for i in range(round(self.meter / step)):
                k = toks[i % len(toks)]
                if k == '.':
                    continue
                t = bt + i * step
                ch = self.at(t)
                tones = [p for p in range(lo, lo + 60) if p % 12 in ch.pcs]
                p = tones[int(k.strip('_'))] - (1 if '_' in k else 0)
                a = acc[int(i) % len(acc)] == 'x' if acc else i % 4 == 0
                self.add(track, t, step * gate, p + tr, v * (1.15 if a else .88))
        return self

    def _voicing(self, ch, prev, lo, hi, n):
        cand = [p for p in range(lo, hi + 1) if p % 12 in ch.pcs]
        need = min(n, len(set(ch.pcs)))
        best, bs = None, 1e9
        for c in itertools.combinations(cand, n):
            if len({p % 12 for p in c}) < need:
                continue
            gaps = [b - a for a, b in zip(c, c[1:])]
            if gaps and (min(gaps) < 2 or max(gaps) > 12):
                continue
            s = sum(abs(a - b) for a, b in zip(c, prev)) if prev else abs(sum(c) / n - (lo + hi) / 2) * n
            s += .3 * abs(sum(c) / n - (lo + hi) / 2)
            if s < bs:
                best, bs = c, s
        return best or tuple(cand[:n])

    def pad(self, track, lo, hi, n=3, bars=None, v=.6, rhythm=None, gate=.98, split=None):
        """声部連結した和音。rhythm='x--x--x---------' なら刻み。split=[..] で声部を別トラックへ."""
        prev = None
        for a, b, ch in self.spans(bars):
            vo = prev = self._voicing(ch, prev, lo, hi, n)
            if rhythm is None:
                hits = [(a, b - a, 1)]
            else:
                hits, pats = [], [r.strip() for r in rhythm.split('/')]
                for t in range(int(a), int(b)):
                    k = int((t - self.t0) // self.meter) % len(pats)
                    i = int((t - self.t0) % self.meter)
                    if pats[k][i] in 'xX':
                        d = 1
                        while i + d < self.meter and pats[k][i + d] == '-' and t + d < b:
                            d += 1
                        hits.append((t, d, 1.15 if pats[k][i] == 'X' else 1))
            for t, d, m in hits:
                for j, p in enumerate(vo):
                    self.add(split[j] if split else track, t, d * gate, p, v * m)
        return self

    def guide(self, track, lo, hi, bars=None, v=.6, step=8, start=None):
        """対旋律: 近いコードトーンを渡り歩く内声。主旋律の隙間を埋めるために step ごとに動く."""
        a, b = self._range(bars)
        cur, d, t = start or (lo + hi) // 2, 1, a
        while t < b:
            ch = self.at(t)
            cand = [p for p in range(lo, hi + 1) if p % 12 in ch.pcs and p != cur] or [cur]
            up = [p for p in cand if (p - cur) * d > 0 and abs(p - cur) <= 5]
            nxt = min(up or cand, key=lambda p: abs(p - cur))
            if not up:
                d = -d
            cur = nxt
            self.add(track, t, step * .98, cur, v)
            t += step
        return self

    def run(self, track, t, n, frm, to, scale='harm', key=None, d=1, v=(.6, .95), gate=.95):
        """frm→to へ向かう音階駆け上がり(下がり)。最後の音が to になるよう逆算."""
        sc = scale_pitches(key or self.song.key, scale)
        to_p = pitch(to) if isinstance(to, str) else to
        fr_p = pitch(frm) if isinstance(frm, str) else frm
        sgn = 1 if to_p > fr_p else -1
        i = min(range(len(sc)), key=lambda k: abs(sc[k] - to_p))
        ps = [sc[i - sgn * (n - 1 - k)] for k in range(n)]
        for k, p in enumerate(ps):
            for tk in ([track] if isinstance(track, str) else track):
                name, _, sh = tk.partition(':')
                self.add(name, t + k * d, d * gate, p + int(sh or 0), v[0] + (v[1] - v[0]) * k / max(1, n - 1), 'l')
        return self

    def roll(self, track, t, dur, p, v0, v1, step=.5):
        k = 0
        while k * step < dur:
            self.add(track, t + k * step, step * 1.5, pitch(p) if isinstance(p, str) else p,
                     v0 + (v1 - v0) * k * step / dur)
            k += 1
        return self

    # ---- ドラム ----
    def drums(self, bars=None, v=.9, **parts):
        """K='X..x|..' 形式。X=強 x=普通 o=ゴースト。/ 区切りで小節ごとに循環."""
        for name, pattern in parts.items():
            for bt, pat in self._cycle(pattern.replace('|', ''), bars):
                assert len(pat) == self.meter, (self.name, name, pat)
                for i, c in enumerate(pat):
                    if c != '.':
                        self.add('drums', bt + i, 1, DRUM[name], v * {'X': 1.08, 'x': .88, 'o': .42}[c])
        return self

    def fill(self, bar, text, at=0, v=.9):
        """bar の at ティック目からをフィルで差し替える。'='は32分2連打スネア."""
        t = self.bar(bar) + at
        dr = self.song.tracks['drums']
        dr[:] = [n for n in dr if not (t <= n.t < t + len(text))]
        for i, c in enumerate(text):
            vv = v * (.82 + .22 * i / len(text)) * (1.05 if i % 4 == 0 else .95)
            if c == '=':
                self.add('drums', t + i, .5, 38, vv * .9)
                self.add('drums', t + i + .5, .5, 38, vv * .8)
            elif c == 'C':
                self.add('drums', t + i, 1, 49, v)
                self.add('drums', t + i, 1, 36, v)
            elif c != '.':
                self.add('drums', t + i, 1, DRUM[c], vv)
        return self

    def crash(self, *bars, which='C', v=.95):
        for b in bars:
            self.add('drums', self.bar(b), 4, DRUM[which], v)
        return self

    def swell(self, bar, length=16, v=.8):
        """次の区間へ向かうリバースシンバル. bar の終わりで頂点."""
        self.add('rev', self.bar(bar) + self.meter - length, length, 60, v)
        return self


def finalize(song, humanize):
    """ヒューマナイズし、ループ頭 X 小節を末尾へ複製した演奏データを返す."""
    out = {}
    for name, notes in song.tracks.items():
        jit, vj = humanize.get(name, (.004, .04))
        rng = random.Random(f'{song.slug}/{name}')
        res = []
        for n in sorted(notes, key=lambda n: (n.t, n.p)):
            dt = max(-2.2 * jit, min(2.2 * jit, rng.gauss(0, jit))) / song.spt
            res.append(replace(n, t=max(0, n.t + dt), v=max(.05, min(1, n.v * (1 + rng.gauss(0, vj))))))
        out[name] = res
    return out
