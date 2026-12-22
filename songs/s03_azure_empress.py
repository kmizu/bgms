"""3. 蒼き渦の女帝  (F#m / 164)
ハープシコードとヴァイオリンが渦を巻く、優雅で冷たい一曲。7/8のイントロ、
スラップベース、五度圏を転がり落ちるバロック調のサビ(Am)."""
from bgmkit.score import Song
from .parts import *


def compose():
    s = Song('03_azure_empress', '蒼き渦の女帝', 164, 'f#', 'minor', seed=33,
             auto={'intro-1': -2.5, 'B': -1.2, 'E': -4, 'C': .5}, trim={'slap': -.8})

    # ================= イントロ 24小節 =================
    a = s.section('intro-1 水面', 'F#m | D | Bm | C#7')
    a.ost('harpsi', '0 2 4 5 4 2 1 2 3 5 7 6 5 4 3 2', 54, v=.75, gate=1.3).ost('harp', '0 1 2 3 4 5 6 7 8 7 6 5 4 3 2 1', 42, v=.6, gate=1.5)
    a.mel('choir', 'c#5:16 | d5:16 | f#5:16 | f5:8 g#5:8', v=.75).pad('pad', 50, 70, 3, v=.5)
    a.mel('bell', 'f#5:16 | r:16 | b4:16 | c#5:16', v=.7)
    a.mel('timp', 'f#2:16 | r:16 | b2:16 | c#2:8 c#2:8', v=.6).roll('timp', a.bar(3) + 8, 8, 'c#2', .3, .95)
    a.swell(3)

    b = s.section('intro-2 七拍の渦', 'F#m | F#m | G/F# | F#m | Bm | C#7 | D | C#7', meter=14)
    b.crash(0, 4)
    b.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1', 61, v=.72, acc='x...x...x.....')
    b.ost('harpsi', '4 3 2 1 2 3 4 5 4 3 2 1 2 3', 54, v=.7, acc='x...x...x.....')
    b.ost('ostl', '0 . 1 . 2 . 1 . 0 . 1 . 2 .', 49, (4, 8), v=.65)
    b.bass('R-RO-RR-O-R5-a', tracks=('slap',)).mel('cb', 'f#2:14 | f#2 | f#2 | f#2 | b2 | c#2 | d2 | c#2', v=.6)
    b.mel(['hrn', 'tbn:-12'], 'f#4:3> a4:3 g#4:2 d5:4> c#5:2 | c#5:14 | b4:3 d5:3 c#5:2 g5:4> f#5:2 | f#5:14 | b4:3> d5:3 c#5:2 g5:4> f#5:2 | f5:8 g#5:6 | a5:8 f#5:6 | g#5:8 f5:6', v=.88)
    b.drums((0, 4), .82, K='X...X...X.....', H='x.x.x.x.x.x.x.', S='............x.')
    b.drums((4, 8), .88, K='X..xX..xX..x..', S='....X.......X.', H='x.x.x.x.x.x.x.')
    b.fill(7, 'S.SSS.SS1122S4').rgtr('x-------x-----', (4, 8), v=.8)
    b.run('runs', b.bar(3) + 4, 10, 'c#5', 'g#6').run('runs', b.bar(7) + 4, 10, 'c#5', 'f6')

    c = s.section('intro-3 満ちる潮', 'Bm | Cdim | C#m | D | D#dim | E | Fdim | C#7sus4 C#7')
    c.mel(['vln', 'tpt:-12'], 'f#5:4> b5:4 d6:6 c#6:2 | c6:4> eb6:4 f#6:6 eb6:2 | e6:6> c#6:2 g#5:4 c#6:4 | f#6:6> e6:2 d6:4 a5:4 |'
                              'a5:4 d#6:4 f#6:6 d#6:2 | g#6:6> f#6:2 e6:4 b5:4 | f6:4 g#6:4 b6:8 | c#7:3> c#7:3> f#6:2> f6:8', v=.88)
    c.harmonize('vln', 'vln2', v=.7)
    c.bass('R-RRO-R-R-RRO-5a', tracks=('slap',)).rgtr('x-mmx-mmx-mmx-x-')
    c.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1 2 1', 59, v=.66).ost('ostl', '0 1 2 1 3 1 2 1', 49, v=.62)
    c.pad('choir', 57, 77, 3, v=.6).pad('stab', 57, 76, 3, v=.65, rhythm='X.....x.X...x...', gate=.6).guide('hrn', 53, 68, v=.7)
    groove(c, DRIVE, (0, 7)).crash(0, 2, 4, 6).fill(6, 'S...S...S.S.S.S.', v=.85).fill(7, 'C..C..C.S1S2S3S4')
    c.mel('timp', 'b2:4 b2 b2 b2 | c2 c2 c2 c2 | c#2 c#2 c#2 c#2 | d2 d2 d2 d2 | d#2 d#2 d#2 d#2 | e2 e2 e2 e2 | f2 f2 f2:2 f2 f2 f2 | c#2:3 c#2 c#2:2 c#2:1 c#2 c#2 c#2 c#2 c#2 c#2 c#2', v=.75)
    c.swell(7)

    # ================= A: 女帝の主題 16小節 =================
    A = s.section('A 主題', 'F#m | D | E | C#m | Bm | E | A | C#7 | F#m | D | E | A/C# | D | B/D# | C#7sus4 | C#7', loop=True)
    mA = ('c#5:2 f#5:2 g#5:2 a5:6> g#5:2 f#5:2 | a5:3 f#5:3 d5:6 e5:2 f#5:2 | g#5:6> a5:2 b5:4 e5:4 | g#5:3 e5:3 c#5:10 |'
          'd5:3 f#5:3 b5:6> a5:2 g#5:2 | b5:3 g#5:3 e5:4 g#5:2 b5:2 d6:2 | c#6:6> b5:2 a5:4 e5:4 | f5:3 g#5:3 b5:4 c#6:6 |'
          'f#5:2 a5:2 c#6:2 f#6:6> e6:2 c#6:2 | f#6:3 d6:3 a5:6 b5:2 c#6:2 | d6:3 b5:3 g#5:4 b5:2 d6:2 e6:2 | c#6:6 e6:2 a5:4 c#6:4 |'
          'f#6:6> e6:2 d6:4 a5:4 | d#6:3 f#6:3 b5:4 a5:2 f#5:2 b5:2 | c#6:6 f#6:2 g#5:4 c#6:4 | f6:6> c#6:2 g#5:8')
    A.mel('svln', mA, v=.92).mel('vln', ' | '.join(mA.split('|')[8:]), bar=8, v=.8).harmonize('svln', 'vln2', (8, 16), v=.72)
    A.mel('tpt', 'r:16 | r:16 | r:16 | r:8 c#5:2 e5:2 g#5:2 b5:2 | r:16 | r:16 | r:8 a4:2 c#5:2 e5:2 a5:2 | g#5:8 f5:8', v=.75)
    groove(A, FLOOR).crash(0, 4, 8, 12)
    A.bass('R.rRO.rR.rRO5.a./R.rRO.rRO.r7.5a.', tracks=('slap',))
    A.rgtr('m-mmx-mmm-mmx-m-', v=.78)
    A.ost('harpsi', '0 1 2 3 4 3 2 1', 54, v=.62).ost('ostl', '0 2 1 2 3 2 1 2', 49, (8, 16), v=.6)
    A.pad('piano', 54, 72, 3, v=.62, rhythm='x..x..x...x..x..', gate=.7).guide('hrn', 53, 67, (8, 16), v=.64).pad('pad', 54, 73, 3, v=.55)
    A.fill(7, 'S.SSS.SS1122=4=4').fill(15, 'S.S.S.S.S1S2S3S4').swell(15)
    A.run('runs', A.bar(7) + 8, 8, 'c#5', 'f#6').run('runs', A.bar(15) + 8, 8, 'c#5', 'c#6')

    # ================= B: 沈む水底 8小節 =================
    B = s.section('B 水底', 'Bm | F#m/A | G#m7b5 | C#7 | D | Bm | Bdim | E7')
    mB = 'f#5:4> d5:4 b4:4 d5:4 | c#5:6 a4:2 f#4:4 a4:4 | b4:4 d5:4 f#5:6 e5:2 | f5:6 g#5:2 c#5:8 | f#5:4> a5:4 d5:4 f#5:4 | b5:6 a5:2 f#5:4 d5:4 | f5:4 d5:4 b4:4 f5:4 | e5:4 g#5:4 b5:4 d6:4'
    B.mel('hrn', mB, tr=-12, v=.88).mel('flute', mB, tr=12, v=.75).mel('tpt', 'f5:4 d5:4 b4:4 f5:4 | e5:4 g#5:4 b5:4 d6:4', bar=6, v=.85)
    B.ost('piano', '4 3 2 1 5 4 3 2 6 5 4 3 5 4 3 2', 54, v=.72, gate=1.1).ost('harp', '0 1 2 3 4 5 6 7', 47, v=.55, gate=1.4)
    B.bass('R--R--R-O--5--a-', tracks=('slap',)).pad('choir', 56, 74, 3, v=.62).pad('pad', 50, 70, 3, v=.55)
    B.rgtr('x---------------/x-------x-------', v=.78)
    groove(B, RIDE, (0, 6)).crash(0, 4).fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)
    B.mel('svln', 'r:8 b5:1 d6 f#6 b6 f#6 d6 b5 f#5 | r:16 | r:8 g#5:1 b5 d6 f#6 d6 b5 g#5 d5 | r:16 | r:8 a5:1 d6 f#6 a6 f#6 d6 a5 f#5 | r:16 | b5:8 f6:8 | g#6:8 e6:8', v=.8)
    B.mel('timp', 'b2:8 b2 | a2 a2 | g#2 g#2 | c#2 c#2 | d2 d2 | b2 b2 | b2:4 b2 b2 b2 | e2:2 e2 e2 e2 e2 e2 e2 e2', v=.72)

    # ================= C: 五度圏のサビ イ短調 16小節 =================
    C = s.section('C サビ', 'Dm | G | C | F | Bm7b5 | E7 | Am | A7 | Dm | G | C | F | Bb | E7 | C#7sus4 | C#7')
    mC = ('f5:3 a5:3 d6:6> c6:2 b5:2 | b5:3 d6:3 g5:6 a5:2 b5:2 | e5:3 g5:3 c6:6> b5:2 a5:2 | a5:3 c6:3 f5:6 g5:2 a5:2 |'
          'd6:6> c6:2 b5:4 f5:4 | g#5:3 b5:3 e6:6> d6:2 b5:2 | c6:4 e6:4 a6:6> g6:2 | e6:4 c#6:4 a5:2 c#6:2 e6:2 g6:2 |'
          'f6:6> e6:2 d6:4 a5:4 | d6:3 e6:3 f6:2 d6:4 b5:4 | e6:6> d6:2 c6:4 g5:4 | c6:3 d6:3 e6:2 c6:4 a5:4 |'
          'd6:6> f6:2 bb5:4 d6:4 | e6:3 d6:3 b5:2 g#5:4 b5:4 | c#6:4 f#6:4 g#6:4 f#6:4 | f6:10> r:6')
    C.mel(['vln', 'tpt:-12'], mC, v=.92).harmonize('vln', 'vln2', v=.72, key='a')
    groove(C, DRIVE_OPEN, (0, 15)).crash(*range(0, 16, 2))
    C.bass('R-R5O-O-7-5-R-3-/R-R5O-R-3-5-O-a-', tracks=('slap',)).rgtr('x-----x-x-----x-/x-----x-x-x-x-x-')
    C.ost('harpsi', '4 3 2 1 2 1 0 1 2 3 4 3 2 3 4 5', 54, v=.66).ost('ost', '0 1 2 3 2 1 2 3', 60, v=.58).ost('ostl', '0 2 1 2 0 2 1 2', 50, v=.55)
    C.pad('choir', 57, 77, 3, v=.62).pad('pad', 52, 72, 3, v=.56).guide('hrn', 52, 68, v=.74)
    C.fill(7, 'S.SSS.SS11SS3344').fill(14, 'S...S...S.S.S.S.').fill(15, 'C..C..C.S1S2S3S4')
    C.run('runs', C.bar(15) + 4, 12, 'g#5', 'c#7').swell(15)
    C.mel('timp', 'c#2:4 c#2 c#2 c#2 | c#2:2 c#2 c#2 c#2 c#2 c#2 c#2 c#2', bar=14, v=.8)

    # ================= D: ピアノ→ヴァイオリン ソロ 16小節 =================
    D1 = s.section('D1 ピアノソロ', 'F#m | E | D | C#7 | F#m | E | D | C#7')
    pno = ('c#6:1 a5 f#5 a5 c#6 f#6 c#6 a5 g#5 a5 b5 c#6 d6 c#6 b5 a5 | b5:1 g#5 e5 g#5 b5 e6 b5 g#5 f#5 g#5 a5 b5 c#6 b5 a5 g#5 |'
           'a5:1 f#5 d5 f#5 a5 d6 a5 f#5 e5 f#5 g#5 a5 b5 a5 g#5 f#5 | g#5:1 f5 c#5 f5 g#5 b5 c#6 d6 f6 g#6 f6 d6 c#6 b5 g#5 f5 |'
           'a6:2> g#6:1 f#6 c#6:2 d6:1 c#6 a5:2 b5:1 a5 f#5:2 g#5 | g#6:2> f#6:1 e6 b5:2 c#6:1 b5 g#5:2 a5:1 g#5 e5:2 f#5 |'
           'f#6:1 a6 f#6 d6 a5 d6 f#6 a6 g#6 f#6 e6 d6 c#6 b5 a5 g#5 | f5:1 g#5 b5 c#6 d6 f6 g#6 b6 c#7:4 b6:2 g#6')
    D1.mel(['pianos', 'pianos:-12'], pno, v=.9).pad('piano', 40, 56, 2, v=.7, rhythm='x..x..x.x..x..x.', gate=.8)
    D2 = s.section('D2 ヴァイオリンソロ', 'Bm | E | A | D | G#m7b5 | C#7 | F#m | F#m C#7')
    D2.mel('svln', 'd6:3 c#6:1~ b5:2 f#5:2 b5:1 c#6 d6 e6 f#6 e6 d6 c#6 | b5:3 a5:1~ g#5:2 e5:2 g#5:1 a5 b5 c#6 d6 c#6 b5 g#5 |'
                   'c#6:3 b5:1~ a5:2 e5:2 a5:1 b5 c#6 d6 e6 f#6 g#6 a6 | f#6:6> e6:2 d6:1 e6 f#6 a6 d7:4 | d6:1 f#6 b6 f#6 d6 b5 d6 f#6 g#5 b5 d6 f#6 d6 b5 g#5 b5 |'
                   'f6:1 g#6 c#7 g#6 f6 c#6 f6 g#6 b5 c#6 f6 g#6 f6 c#6 b5 g#5 | a5:2 c#6 f#6 a6 g#6:3 f#6:3 c#6:2 | f#6:6> a6:2 g#6:4 f6:4', v=.92)
    for x in (D1, D2):
        groove(x, FLOOR, (0, 7)).crash(0, 4)
        x.bass('R.rRO.rR.rRO5.a./R.rRO.rRO.r7.5a.', tracks=('slap',)).rgtr('m-mmx-mmm-mmx-m-/m-mmx-mmx-m-x-x-', v=.8)
        x.pad('pad', 54, 73, 3, v=.55)
    D2.ost('ostl', '0 1 2 1 3 1 2 1', 49, v=.6).guide('hrn', 52, 66, (4, 8), v=.66).pad('stab', 57, 76, 3, (4, 8), v=.6, rhythm='X.....x.X.....x.', gate=.6)
    D1.fill(7, 'S.SS1.12SS3344==')
    D2.fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4').swell(7)

    # ================= E: 凪 8小節 =================
    E = s.section('E 凪', 'D | E | C#m | F#m | Bm | G | G#dim | C#7')
    mE = 'f#5:8 a5:8 | g#5:12 e5:4 | g#5:8 e5:8 | f#5:16 | b4:8 d5:8 | d5:8 g5:8 | b5:8 d6:8 | c#6:8 f5:8'
    E.mel('choir', mE, v=.88).mel('svln', mE, v=.72).mel('flute', 'r:16 | r:16 | r:16 | r:4 f#6:2 g#6:2 a6:4 c#7:4 | r:16 | r:16 | r:16 | r:16', v=.6)
    E.pad('pad', 50, 70, 4, v=.6).ost('harp', '0 1 2 3 4 5 6 7 8 7 6 5 4 3 2 1', 42, v=.62, gate=1.5).ost('piano', '0 2 4 3 5 4 3 2', 54, v=.62, gate=1.3)
    E.guide('hrn', 52, 66, (4, 8), v=.65).bass('R-------R-----5-', (0, 4), tracks=('slap',)).bass('R---R---R---R-5a', (4, 8), tracks=('slap',)).rgtr('x---------------', (4, 8), v=.78)
    groove(E, HALF, (0, 6), v=.8).crash(0, 4).fill(6, 'S...S...S.S.S.S.').fill(7, 'C.......S.S.S.S.').swell(7)
    E.mel('timp', 'd2:16 | e2:16 | c#2:16 | f#2:16 | b2:8 b2 | g2 g2 | g#2:4 g#2 g#2 g#2 | c#2:2 c#2 c#2 c#2 c#2 c#2 c#2 c#2', v=.72)

    # ================= F: 渦、再び 7/8→4/4 =================
    F = s.section('F 渦', 'F#m | F#m | G/F# | C#7', meter=14)
    F.crash(0, 2)
    F.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1', 61, v=.72, acc='x...x...x.....').ost('harpsi', '4 3 2 1 2 3 4 5 4 3 2 1 2 3', 54, v=.7, acc='x...x...x.....')
    F.bass('R-RO-RR-O-R5-a', tracks=('slap',)).rgtr('x-mmx-mmx-mmmm', v=.82)
    F.mel(['tpt', 'hrn:-12', 'tbn:-24'], 'f#5:3> a5:3 g#5:2 d6:4> c#6:2 | c#6:14 | b5:3> d6:3 c#6:2 g5:4> f#5:2 | f5:8 g#5:6', v=.88)
    F.drums(None, .9, K='X..xX..xX..x..', S='....X.......X.', H='x.x.x.x.x.x.x.')
    G = s.section('G 満ちる', 'Bm | D | Fdim | C#7')
    G.mel(['vln', 'tpt:-12'], 'b5:4> d6:4 f#6:6 e6:2 | f#6:6 a6:2 d6:4 f#6:4 | g#6:4 f6:4 b6:8 | g#6:3> g#6:3> g#6:2> g#6:8', v=.88).harmonize('vln', 'vln2', v=.7)
    G.bass('R-RRO-R-R-RRO-5a', (0, 3), tracks=('slap',)).mel('slap', 'c#2:3 c#2 c#2:2 c#2:8', bar=3, v=.9)
    G.rgtr('x-mmx-mmx-mmx-x-', (0, 3)).mel('rgtr', 'c#3:3* c#3:3* c#3:2* c#3:8*', bar=3)
    G.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1 2 1', 59, v=.66).pad('choir', 57, 77, 3, v=.62)
    groove(G, DRIVE, (0, 3)).crash(0, 2).fill(2, 'S.S.S.S.SSSSSSSS').fill(3, 'C..C..C.S1S2S3S4').swell(3)
    G.mel('timp', 'c#2:3 c#2 c#2:2 c#2:1 c#2 c#2 c#2 c#2 c#2 c#2 c#2', bar=3, v=.85).run('runs', G.bar(3) + 6, 10, 'c#5', 'f6')
    return s
