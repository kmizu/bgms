"""1. 深淵の門、四たび軋む  (Em / 160)
4曲の核。長いイントロ、半音刺繍の弦リフ、歌うように動くベース、
3度関係の遠い調へ飛ぶサビ(Em→Cm)という「決戦曲」の文法をいちばん濃く詰めた曲."""
from bgmkit.score import Song
from .parts import *

RIFF_A = 'e2:2. e2:1. e2:1. g2:2* f#2:2* e2:2. b2:2* bb2:2* a2:2*'
RIFF_B = 'e2:2. e2:1. e2:1. g2:2* a2:2* bb2:2* a2:2* g2:2* d#2:2*'
RIFF_AM = 'a2:2. a2:1. a2:1. c3:2* b2:2* a2:2. e3:2* eb3:2* d3:2*'
RIFF_CB = 'c3:3* c3:3* c3:2* b2:3* b2:3* b2:2*'


def plain(t):
    return t.replace('.', '').replace('*', '')


def compose():
    s = Song('01_abyss_gate', '深淵の門、四たび軋む', 160, 'e', 'minor', seed=11,
             auto={'intro-1': 1, 'B': -.8, 'F': -4, 'C': .5})
    needle = ('e5:1 d#5 e5 b4 e5 d#5 e5 g5 f#5 e5 f#5 b4 a5 g5 f#5 d#5 | e5:1 d#5 e5 b4 e5 d#5 e5 g5 a5 g5 a5 b5 c6 b5 a5 f#5')

    # ================= イントロ 28小節 (42秒) =================
    a = s.section('intro-1 軋み', 'Em | Em B7 | Em | Am B7')
    a.mel('ost', needle + ' | ' + needle, v=.7, gate=.7)
    a.mel('cb', 'e2:16 | e2:8 d#2:8 | e2:16 | a2:8 b2:8', v=.6)
    a.mel('timp', 'e2:4 r:10 e2:1 e2 | e2:4 r:4 b2:4 r:4 | e2:4 r:10 e2:1 e2 | a2:4 r:4 b2:2 b2 b2 b2', v=.8)
    a.drums((0, 4), .8, C='X.............../................/................/................')
    a.mel('bell', 'e5:16 | r:16 | b5:16 | r:16', v=.7)
    a.roll('timp', a.bar(3) + 8, 8, 'b2', .3, .9)

    b = s.section('intro-2 四柱の動機', 'Em | Em B7 | Em | C B7')
    b.mel('ost', needle + ' | ' + needle, v=.75, gate=.7)
    b.ost('ostl', '0 1 2 1 0 1 2 1', 52, v=.65)
    b.mel(['hrn', 'tbn:-12'], 'e4:3> g4:3 f#4:2 c5:6> b4:2 | b4:8 a4:4 f#4:4 | e4:3> g4:3 f#4:2 c5:6> d5:2 | e5:8 d#5:8', v=.9)
    b.mel(['bass', 'cb'], 'e2:2 e2 g2 f#2 e2 b1 d2 d#2 | e2:2 e2 g2 e2 d#2 f#2 a2 b2 | e2:2 e2 g2 f#2 e2 d2 b1 d2 | c2:2 c2 g2 c3 b2 a2 f#2 d#2', gate=.8, v=.8)
    b.drums((0, 3), .78, K='X...X...X...X...', H='x.x.x.x.x.x.x.x.', C='X.............../................/................')
    b.fill(3, 'S..SS..SS.SSSSSS')
    b.mel('timp', 'e2:8 e2:8 | e2:8 b2:8 | e2:8 e2:8 | c2:4 c2 b2:2 b2 b2 b2', v=.8)
    b.pad('trem', 55, 76, 3, v=.55).swell(3)

    c = s.section('intro-3 総力', 'Em | Em D#dim | Em | C B7 | Em | Em D#dim | Am | C B7')
    line = [RIFF_A, RIFF_B, RIFF_A, RIFF_CB, RIFF_A, RIFF_B, RIFF_AM, RIFF_CB]
    c.mel('rgtr', ' | '.join(line), v=.88, gate=.9)
    c.mel('bass', plain(' | '.join(line)), v=.88, gate=.85)
    c.mel('ostl:24', plain(' | '.join(line)), v=.72, gate=.7)
    c.mel('ost', needle + ' | ' + needle.split('|')[0] + '| c6:1 b5 c6 g5 e5 g5 c6 e6 d#6 c6 b5 a5 f#5 a5 b5 d#6 |' + needle +
          ' | a5:1 g#5 a5 e5 a5 g#5 a5 c6 b5 a5 b5 e5 d6 c6 b5 g#5 | c6:1 b5 c6 g5 e5 g5 c6 e6 d#6 c6 b5 a5 f#5 a5 b5 d#6', v=.72, gate=.7)
    c.mel(['tpt', 'hrn:-12'], 'e5:3> g5:3 f#5:2 c6:6> b5:2 | b5:8 a5:4 f#5:4 | e5:3> g5:3 f#5:2 c6:6> d6:2 | e6:8 d#6:8 |'
                              'e5:3> g5:3 f#5:2 c6:6> b5:2 | b5:6 g5:2 f#5:8 | a5:3> c6:3 b5:2 f6:6> e6:2 | e6:6 c6:2 d#6:8', v=.9)
    c.mel('tbn', 'e3:16 | e3:8 d#3:8 | e3:16 | c3:3 c3 c3:2 b2:3 b2 b2:2 | e3:16 | e3:8 d#3:8 | a3:16 | c3:3 c3 c3:2 b2:3 b2 b2:2', v=.8)
    groove(c, DRIVE).crash(0, 2, 4, 6)
    c.fill(3, 'C..C..S.S.S1S2S4').fill(7, 'C..C..S.S1S2S3S4')
    c.pad('hit', 52, 68, 2, (0, 1), rhythm='X--.............').pad('hit', 52, 68, 2, (4, 5), rhythm='X--.............')
    c.run('runs', c.bar(1) + 8, 8, 'f#5', 'e6').run('runs', c.bar(5) + 8, 8, 'f#5', 'g6')

    d = s.section('intro-4 七拍の罠', 'E5 | E5 | G5 | B7', meter=14)
    r = 'e{0}:2 e{0}:1 g{0}:2 e{0}:1 a{0}:2 bb{0}:2 a{0}:1 g{0}:2 f#{0}:1'
    r3 = 'g{0}:2 g{0}:1 bb{0}:2 g{0}:1 c{1}:2 db{1}:2 c{1}:1 bb{0}:2 a{0}:1'
    e = 'b{0}:3 b{0}:3 b{0}:2 b{0}:6'
    for tk, o, eo in (('rgtr', 2, 2), ('bass', 2, 1), ('ostl', 4, 3), ('stab', 4, 4), ('tbn', 3, 2), ('ost', 5, 4)):
        t = ' | '.join([r.format(o), r.format(o), r3.format(o, o + 1), e.format(eo)])
        d.mel(tk, st(t) if tk == 'rgtr' else t, v=.9, gate=.85)
    d.drums((0, 3), K='X.xX.xX.X.xX..', S='....X.....X..o', C='X.............', H='x.x.x.x.x.x.x.')
    d.fill(3, 'C..C..C.S1S2S4')
    d.mel('timp', 'e2:14 | e2:14 | g2:14 | b2:3 b2 b2:2 b2:1 b2 b2 b2 b2 b2', v=.85)

    f = s.section('intro-5 せり上がり', 'C | D | D#dim | Em | F | F#dim | G | B7')
    f.mel(['vln', 'tpt:-12'], 'e5:8 g5:8 | f#5:8 a5:8 | a5:8 c6:8 | b5:8 e6:8 | c6:8 f6:8 | c6:8 eb6:8 | d6:8 g6:8 | f#6:3> f#6:3> f#6:2> f#6:8', v=.85)
    f.mel('hrn', 'e4:3 g4:3 c5:2 b4:8 | f#4:3 a4:3 d5:2 c5:8 | f#4:3 a4:3 d#5:2 c5:8 | g4:3 b4:3 e5:2 d5:8 | a4:3 c5:3 f5:2 e5:8 | a4:3 c5:3 f#5:2 eb5:8 | b4:3 d5:3 g5:2 f#5:8 | b4:3 b4 b4:2 d#5:8', v=.82)
    f.ost('ostl', '0 1 2 3 2 1 2 3 4 3 2 3 2 1 2 1', 52, v=.68).ost('ost', '4 3 2 1 2 3 4 5 6 5 4 3 4 3 2 1', 60, (2, 7), v=.66)
    f.bass('R-R5O-R5R-R5O-a-', (0, 7)).rgtr('x-mmx-mmx-mmx-mm/x-mmx-mmx-x-x-x-', (0, 7))
    f.mel('rgtr', st('b2:3 b2 b2:2 b2:8'), bar=7).mel(['bass', 'cb'], 'b1:3 b1 b1:2 b1:8', bar=7)
    f.pad('choir', 57, 77, 3, (0, 7), v=.6).pad('pad', 55, 76, 3, (0, 7), v=.55)
    groove(f, GALLOP, (0, 4)).crash(0, 4)
    f.drums((4, 6), K='X.x.X.x.X.x.X.x.', S='X...X...X...X...', R='x.x.x.x.x.x.x.x.').fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4')
    f.mel('timp', 'c2:4 c2 c2 c2 | d2 d2 d2 d2 | d#2 d#2 d#2 d#2 | e2 e2 e2 e2 | f2:2 ' + 'f2 ' * 7 + '| f#2:2 ' + 'f#2 ' * 7 + '| g2:2 ' + 'g2 ' * 7
          + '| b2:3 b2 b2:2 b2:1 b2 b2 b2 b2 b2 b2 b2', v=.75)
    f.run('runs', f.bar(7) + 6, 10, 'b4', 'd#6', key='e').swell(7)

    # ================= A: 主題 16小節 (ここからループ) =================
    A = s.section('A 主題', 'Em | Em/D | C D | Em B7/D# | Em G | Am Am/G | F#m7b5 F | B7sus4 B7 |'
                  'Em | Em/D | C D | G/B B7/D# | C Am | Em/B G | F#m7b5 B7 | Em', loop=True)
    mA = ('r:2 b4:2 e5:3 f#5:1 g5:6> f#5:2 | e5:3 d5:3 b4:6 d5:2 e5:2 | g5:3 e5:3 c6:2> b5:3 a5:3 f#5:2 | g5:6 f#5:2 d#5:3 f#5:3 b5:2 |'
          'e6:6> d6:2 b5:4 g5:4 | c6:3 b5:3 a5:2 e5:4 a5:2 c6:2 | c6:3 a5:3 f#5:2 f5:3 a5:3 c6:2 | b5:6 e6:2 d#6:4 b5:2 f#5:2 |'
          'r:2 b4:2 e5:3 f#5:1 g5:6> a5:2 | b5:3 a5:3 g5:6 f#5:2 d5:2 | e5:3 g5:3 c6:2 d6:3 c6:3 a5:2 | b5:6 d6:2 f#6:4 d#6:2 b5:2 |'
          'e6:6> d6:2 c6:4 a5:4 | b5:3 g5:3 e5:2 d6:6 b5:2 | a5:3 c6:3 e6:2 d#6:3 f#6:3 b5:2 | e6:12 r:4')
    A.mel('tpt', mA, v=.92)
    A.mel('vln', ' | '.join(mA.split('|')[8:]), bar=8, tr=0, v=.85).harmonize('tpt', 'tpt2', (8, 16), v=.7)
    A.mel('vln', 'e6:16 | d6:8 b5:8 | e5:1 g5 c6 e6 c6 g5 e5 g5 f#5 a5 d6 f#6 d6 a5 f#5 a5 | r:16 | e5:16 | r:8 c6:1 b5 a5 g5 e5 g5 a5 c6 | r:16 | r:8 b5:1 c6 d#6 f#6 a6 f#6 d#6 b5', v=.68)
    groove(A, DRIVE, (0, 8)).crash(0, 4, 8, 12)
    groove(A, DRIVE, (8, 16), H='x.xxx.xxx.xxx.xx')
    A.bass('R-R5O-7-5-R-5-a-/R-R5O-R57-5-3-a-')
    A.rgtr('x-mmx-mmx-mmx-mm/x-mmx-mmx-mmx-x-')
    A.ost('ostl', '0 2 1 2 3 2 1 2', 52, v=.62)
    A.ost('ost', '3 3_ 3 1 3 3_ 3 4 2 1 2 3 4 3 2 1', 59, (8, 15), v=.6)
    A.pad('stab', 57, 76, 3, (0, 8), v=.6, rhythm='..x...x...x...x.', gate=.6)
    A.guide('hrn', 52, 67, v=.62).pad('pad', 55, 74, 3, (8, 16), v=.55)
    A.fill(7, 'S.SSS.SS1122=4=4').fill(15, 'SS1S2SS3S4=4', 4)
    A.run('runs', A.bar(15) + 4, 12, 'b4', 'e6', scale='minor')

    # ================= B: 半音下降のラメント 8小節 =================
    B = s.section('B 半音下降', 'Em | B7/D# | G/D | C#m7b5 | C | G/B | Am | B7')
    mB = ('g4:6> f#4:2 e4:4 b4:4 | a4:6 g4:2 f#4:8 | b4:6> a4:2 g4:4 d5:4 | e5:3 c#5:3 g4:10 |'
          'e5:6> d5:2 c5:4 g4:4 | d5:3 b4:3 g4:10 | c5:4 e5:4 a5:6 g5:2 | f#5:4 a5:4 d#6:8')
    B.mel('hrn', mB, v=.92).mel('tbn', mB, tr=-12, v=.75).mel('tpt', 'c5:4 e5:4 a5:6 g5:2 | f#5:4 a5:4 d#6:8', bar=6, v=.85)
    B.mel('vln', 'r:8 b5:1 e6 g6 e6 b5 g5 e5 g5 | r:8 a5:1 b5 d#6 f#6 a6 f#6 d#6 b5 | r:8 d6:1 g6 b6 g6 d6 b5 g5 b5 | r:6 g5:1 b5 c#6 e6 g6 e6 c#6 b5 g5 e5 |'
                 'r:8 c6:1 e6 g6 e6 c6 g5 e5 g5 | r:6 b5:1 d6 g6 d6 b5 g5 d5 g5 b5 d6 | e6:8 c6:8 | a5:4 b5:4 f#6:8', v=.8)
    B.bass('R-.RR-.RO-.R5-3a/R-.RR-.R5-7-5-a-')
    B.rgtr('x-------x---x---').ost('ostl', '0 1 2 1 3 1 2 1', 52, v=.6).pad('choir', 56, 75, 3, v=.6)
    groove(B, RIDE, (0, 6)).crash(0, 4).fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)
    B.mel('timp', 'e2:8 e2:8 | d#2:8 d#2:8 | d2:8 d2:8 | c#2:8 c#2:8 | c2:8 c2:8 | b2:8 b2:8 | a2:4 a2 a2 a2 | b2:2 b2 b2 b2 b2 b2 b2 b2', v=.78)

    # ================= C: サビ ハ短調へ 16小節 =================
    C = s.section('C サビ', 'Cm | Ab | Bb | Gm | Ab | Bb | Eb | G7 | Cm | Ab | Bb | Gm | Fm | Db | Ab Bb | B7')
    mC = ('g5:6> f5:2 eb5:4 g5:4 | c6:6> bb5:2 ab5:4 eb5:4 | d6:6> c6:2 bb5:4 f5:4 | bb5:3 c6:3 d6:4 bb5:2 g5:4 |'
          'eb6:6> d6:2 c6:4 ab5:4 | f6:6> eb6:2 d6:4 bb5:4 | g6:6> f6:2 eb6:4 bb5:4 | f6:3 d6:3 b5:2 g5:4 b5:4 |'
          'eb6:6> d6:2 c6:4 g5:4 | c6:3 eb6:3 ab6:6 g6:2 eb6:2 | f6:3 d6:3 bb5:6 c6:2 d6:2 | bb6:6> g6:2 d6:4 bb5:4 |'
          'ab6:6> g6:2 f6:4 c6:4 | f6:3 db6:3 ab5:6 db6:2 f6:2 | eb6:3 c6:3 ab5:2 f6:3 d6:3 bb5:2 | f#6:8> d#6:4 b5:4')
    C.mel('vln', mC, v=.92).mel('tpt', mC, tr=-12, v=.9).harmonize('vln', 'vln2', (8, 16), v=.72, key='c')
    groove(C, DRIVE_OPEN, (0, 15)).crash(*range(0, 16, 2))
    C.bass('R-R5O-O-7-5-R-3-/R-R5O-R-3-5-O-a-').rgtr('x-----x-x-----x-/x-----x-x-x-x-x-')
    C.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1 2 1', 62, v=.6).ost('ostl', '0 2 1 2 0 2 1 2', 53, v=.56)
    C.pad('choir', 57, 77, 3, v=.62).pad('pad', 55, 74, 3, v=.58).ost('syn', '0 1 2 3 4 3 2 1', 66, v=.6)
    C.guide('hrn', 52, 68, v=.74)
    C.fill(7, 'S.SSS.SS11SS3344').fill(15, 'C...S.SSS.SS1234')
    C.run('runs', C.bar(7) + 8, 8, 'g5', 'd6', key='c').run('runs', C.bar(15) + 8, 8, 'b5', 'd#7', key='e')

    # ================= D: ヘ調の深淵 リフ間奏 8小節 =================
    D = s.section('D 深淵リフ', 'F | F | Em | Em | F | G | Am | C B7')
    rf = 'f2:2. f2:1. f2:1. ab2:2* g2:2* f2:2. c3:2* b2:2* bb2:2*'
    seq = [rf, rf, RIFF_A, RIFF_B, rf, 'g2:2. g2:1. g2:1. bb2:2* a2:2* g2:2. d3:2* c#3:2* c3:2*', RIFF_AM, RIFF_CB]
    D.mel('rgtr', ' | '.join(seq), v=.9, gate=.9).mel('bass', plain(' | '.join(seq)), v=.9, gate=.85).mel('ostl:24', plain(' | '.join(seq)), v=.7, gate=.7)
    D.mel(['tbn', 'hrn:12'], 'f3:3> ab3:3 g3:2 db4:6> c4:2 | c4:16 | e3:3> g3:3 f#3:2 c4:6> b3:2 | b3:16 | f3:3> ab3:3 g3:2 db4:6> c4:2 | d4:8 b3:8 | c4:8 e4:8 | e4:8 d#4:8', v=.9)
    D.mel('org', 'r:12 c5+f5+ab5:2 r:2 | r:4 c5+f5+a5:2 r:6 c5+f5+ab5:2 r:2 | r:12 b4+e5+g5:2 r:2 | r:4 b4+e5+g5:2 r:6 b4+e5+bb5:2 r:2 | c5+f5+a5:16 | d5+g5+b5:16 | e5+a5+c6:16 | e5+g5+c6:8 d#5+f#5+b5:8', v=.78)
    D.mel('vln', 'r:16 | c6:1 b5 c6 f5 c6 b5 c6 db6 c6 ab5 f5 ab5 c6 f6 ab6 f6 | r:16 | b5:1 bb5 b5 e5 b5 bb5 b5 c6 b5 g5 e5 g5 b5 e6 g6 e6 | f6:8 c6:8 | g6:8 d6:8 | a6:8 e6:8 | g6:8 f#6:8', v=.8)
    D.pad('hit', 52, 68, 2, (0, 1), rhythm='X--.............').pad('hit', 52, 68, 2, (2, 3), rhythm='X--.............').pad('hit', 52, 68, 2, (4, 5), rhythm='X--.............')
    groove(D, DRIVE, K='X.xx..X.X.X...X.').crash(0, 2, 4, 6).fill(7, 'C..C..S.S1S2S3S4').swell(7)

    # ================= E: オルガン→ギター ソロ 16小節 =================
    E1 = s.section('E1 オルガンソロ', 'Em | Em/D | C | B7 | Em | Em/D | C | B7')
    E1.mel('orgs', 'e6:3 d6:1 b5:2 g5:2 b5:1 bb5 a5 g5 e5 g5 a5 b5 | d6:3 b5:1 a5:2 f#5:2 g5:1 a5 bb5 b5 d6 b5 a5 g5 |'
                  'e5:1 g5 c6 g5 e6 c6 g5 c6 e5 g5 c6 e6 g6 e6 c6 g5 | f#5:1 a5 d#6 a5 f#6 d#6 a5 d#6 b5 c6 d#6 f#6 a6 g6 f#6 d#6 |'
                  'g6:2 e6:1 b5 g6:2 e6:1 b5 a6 g6 e6 b5 g5 e5 g5 b5 | f#6:2 d6:1 b5 f#6:2 d6:1 b5 g6 f#6 d6 b5 a5 f#5 a5 b5 |'
                  'c6:1 e6 c6 g5 e5 g5 c6 e6 g6 e6 c6 e6 g6 a6 bb6 b6 | b6:4 a6:2 f#6 d#6 c6:1 b5 a5 f#5 d#5 b4', v=.9)
    E1.mel('org', 'e4+b4:16 | d4+b4:16 | e4+c5:16 | d#4+a4:16 | e4+b4:16 | d4+b4:16 | e4+c5:16 | d#4+a4:16', v=.4)
    E2 = s.section('E2 ギターソロ', 'Am | D | G | C | F#m7b5 | B7 | Em | C B7')
    E2.mel('lgtr', 'e6:6/ d6:2~ c6:2~ b5:2 a5:2 c6:2 | d6:4/ a5:1 c6 d6 f#6~ a6:4/ g6:2~ f#6:2 | g6:1 d6 b5 d6 g6 d6 b5 d6 f#6 d6 b5 d6 e6 d6 b5 g5 |'
                   'c6:1 e6~ g6 e6~ c6 g5~ e5 g5~ c6 e6~ g6 a6~ g6:4 | a6:2 e6:1 c6 a5:2 c6:1 e6 a6:2 g6:1 e6 c6 a5 f#5 a5 |'
                   'b5:1 d#6 f#6 a6 f#6 d#6 b5 a5 b5 c6 d#6 f#6 a6 b6 a6 f#6 | g6:6/ e6:2 b5:3 e6:3 g6:2 | b6:8/ a6:3~ f#6:3~ d#6:2', v=.92)
    for x in (E1, E2):
        groove(x, DRIVE, (0, 7)).crash(0, 4)
        x.bass('R-R5O-7-5-R-5-a-/R-RRO-R57-5-3-a-').rgtr('x-mmmmx-x-mmmmmm/x-mmmmx-x-mmx-x-')
    E2.pad('pad', 55, 74, 3, v=.58).ost('ostl', '0 1 2 1 3 1 2 1', 52, v=.6).guide('hrn', 52, 67, (4, 8), v=.65)
    E2.pad('stab', 57, 76, 3, (4, 8), v=.6, rhythm='X.....x.X.....x.', gate=.6)
    E1.fill(7, 'S.SS1.12SS3344==')
    E2.fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4').swell(7)

    # ================= F: 静けさ 8小節 =================
    F = s.section('F 静けさ', 'C | D | Bm | Em | C | A/C# | D | D#dim B7')
    mF = 'g5:8 e5:8 | f#5:12 d5:4 | f#5:8 d5:8 | e5:16 | e5:8 g5:8 | a5:8 e5:8 | d5:8 a5:8 | c6:8 b5:8'
    F.mel('choir', mF, v=.88).mel('svln', mF, tr=0, v=.7)
    F.pad('pad', 50, 71, 4, v=.6).ost('piano', '0 1 2 3 4 5 4 3 2 3 4 5 6 5 4 3', 52, v=.75, gate=1.2).ost('harp', '0 2 4 6 5 4 3 2', 59, v=.5, gate=1.5)
    F.guide('hrn', 52, 66, (4, 8), v=.65).bass('R-------R-----5-', (0, 4)).bass('R---R---R---R-5a', (4, 8)).rgtr('x---------------', (4, 8), v=.8)
    groove(F, HALF, (0, 6), v=.82).crash(0, 4)
    F.fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)
    F.mel('timp', 'c2:16 | d2:16 | b2:16 | e2:16 | c2:8 c2 | c#2:8 c#2 | d2:4 d2 d2 d2 | d#2:2 d#2 d#2 d#2 b2 b2 b2 b2', v=.78)

    # ================= G: 再び軋む 8小節 → ループ =================
    G = s.section('G 再び軋む', 'Em | Em D#dim | Em | C B7 | Em | Em D#dim | Am | B7')
    gl = [RIFF_A, RIFF_B, RIFF_A, RIFF_CB, RIFF_A, RIFF_B, RIFF_AM]
    G.mel('ost', needle + ' | ' + needle.split('|')[0] + '| c6:1 b5 c6 g5 e5 g5 c6 e6 d#6 c6 b5 a5 f#5 a5 b5 d#6 |' + needle +
          ' | a5:1 g#5 a5 e5 a5 g#5 a5 c6 b5 a5 b5 e5 d6 c6 b5 g#5 | b5:1 a#5 b5 f#5 b5 a#5 b5 d#6 c6 b5 a5 f#5 d#5 f#5 a5 b5', v=.74, gate=.7)
    G.mel('rgtr', ' | '.join(gl) + ' | b2:3* b2:3* b2:2* b2:8*', v=.88, gate=.9)
    G.mel('bass', plain(' | '.join(gl)) + ' | b1:3 b1:3 b1:2 b1:8', v=.88, gate=.85)
    G.mel(['tpt', 'hrn:-12', 'tbn:-24'], 'e5:3> g5:3 f#5:2 c6:6> b5:2 | b5:8 a5:4 f#5:4 | e5:3> g5:3 f#5:2 c6:6> d6:2 | e6:8 d#6:8 |'
          'e5:3> g5:3 f#5:2 c6:6> b5:2 | b5:6 g5:2 f#5:8 | a5:3> c6:3 b5:2 f6:6> e6:2 | d#6:3> d#6:3> d#6:2> d#6:8', v=.9)
    groove(G, DRIVE).crash(0, 2, 4, 6).fill(3, 'C..C..S.S.S1S2S4').fill(7, 'C..C..C.S1S2S3S4')
    G.mel('timp', 'b2:3 b2 b2:2 b2:1 b2 b2 b2 b2 b2 b2 b2', bar=7, v=.85).run('runs', G.bar(7) + 6, 10, 'b4', 'd#6', key='e').swell(7)
    return s
