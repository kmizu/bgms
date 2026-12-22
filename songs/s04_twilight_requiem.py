"""4. 黄昏に死を謳う者  (Dm / 176)
パイプオルガンの独奏で幕が開く終曲。Dm→Fm→G#mと短3度ずつ吊り上がり、
半音上のA7へ墜落してDmへ帰る。1〜3曲目の断片も回想する."""
from bgmkit.score import Song
from .parts import *


def compose():
    s = Song('04_twilight_requiem', '黄昏に死を謳う者', 176, 'd', 'minor', seed=44, hall=2.5,
             auto={'intro-1': -2, 'intro-2': -1, 'B': -.8, 'E': -4, 'C': .3, 'C2': 1})

    # ================= イントロ 32小節 (44秒) =================
    a = s.section('intro-1 葬送のオルガン', 'Dm | Dm/C | Bb | A7 | Gm | Eb | A7sus4 | A7')
    a.mel(['pipe', 'pipe:12'], 'd4:6> f4:6 e4:4 | bb4:12> a4:4 | f4:6 d5:6 c5:4 | c#5:8 a4:8 | bb4:6> d5:6 c#5:4 | g5:12> f5:4 | e5:8 d5:8 | c#5:16', v=.85)
    a.pad('pipe', 50, 69, 3, v=.65).mel('pipe', 'd2+d3:16 | c2+c3:16 | bb1+bb2:16 | a1+a2:16 | g1+g2:16 | eb2+eb3:16 | a1+a2:16 | a1+a2:16', v=.8)
    a.pad('choir', 57, 77, 3, (4, 8), v=.7)
    a.mel('bell', 'd5:16 | r:16 | d5:16 | r:16 | d5:16 | r:16 | a4:16 | a4:8 a4:8', v=.85)
    a.mel('timp', 'd2:16 | r:16 | r:16 | a2:16 | g2:16 | eb2:16 | r:16 | r:16', v=.75).roll('timp', a.bar(6), 32, 'a2', .2, .95)
    a.pad('trem', 57, 76, 3, (4, 8), v=.6).swell(7, 16)

    b = s.section('intro-2 トッカータ', 'Dm | Dm | Bb/D | A7/C# | Dm | Gm/D | Eb/D | A7')
    b.crash(0, 4)
    b.ost('pipe', '3 5 4 5 3 5 4 5 2 5 3 5 4 5 3 5', 57, v=.72, gate=.9).ost('ostl', '0 1 2 1 3 1 2 1', 50, v=.68).ost('ost', '3 2 1 2 3 2 1 2 4 3 2 3 4 3 2 1', 62, (4, 8), v=.68)
    b.mel(['bass', 'cb'], 'd2:2 ' + 'd2 ' * 23 + 'c#2 ' * 8 + 'd2 ' * 24 + 'a1 a1 a1 a1 a1 a1 b1 c#2', v=.75, gate=.8)
    b.mel(['hrn', 'tbn:-12'], 'r:16 | r:16 | d4:3> f4:3 e4:2 bb4:6> a4:2 | a4:8 g4:8 | f4:3> a4:3 g4:2 d5:6> c5:2 | bb4:8 d5:8 | g4:3 bb4:3 a4:2 eb5:6> d5:2 | c#5:8 e5:8', v=.88)
    b.drums((0, 4), .78, K='X...X...X...X...', H='x.x.x.x.x.x.x.x.').drums((4, 7), .85, K='X.x.X.x.X.x.X.x.', H='x.xxx.xxx.xxx.xx', S='....x.......x...').fill(7, 'S..SS..SS.SSSSSS')
    b.mel('timp', 'd2:8 d2:6 d2:2 | d2:8 d2:6 d2:2 | d2:8 d2:6 d2:2 | c#2:8 c#2:8 | d2:8 d2:6 d2:2 | d2:8 d2:6 d2:2 | d2:8 d2:8 | a2:2 a2 a2 a2 a2 a2 a2 a2', v=.78)
    b.swell(7)

    c = s.section('intro-3 四柱、揃う', 'Dm | Dm/C | Bb | A7 | Dm | Eb | Gm Em7b5 | A7')
    groove(c, DOUBLE).crash(0, 2, 4, 6)
    c.rgtr('x-mmmmx-x-mmx-x-/x-mmmmx-x-mmmmmm', lo=38).bass('R-RRR-O-R-RR7-5-/R-RRR-O-R-5-3-a-')
    c.mel(['tpt', 'tbn:-12'], 'd5:3> f5:3 e5:2 bb5:6> a5:2 | g5:3 a5:3 e5:10 | d5:3> f5:3 e5:2 bb5:6> d6:2 | c#6:6 a5:2 e5:4 g5:4 | d5:3> f5:3 e5:2 bb5:6> a5:2 |'
                              'bb5:3 g5:3 eb5:6 g5:2 bb5:2 | d6:6 bb5:2 d6:4 e6:4 | c#6:3> c#6:3> c#6:2> e6:8', v=.9)
    c.ost('pipe', '3 5 4 5 3 5 4 5', 57, v=.6, gate=.9).ost('ost', '0 1 2 3 4 3 2 1 2 3 4 5 4 3 2 1', 62, v=.68).pad('choir', 57, 77, 3, v=.62)
    c.guide('hrn', 50, 67, v=.7).fill(3, 'S.S.S1S1S2S3S4S4').fill(7, 'C..C..C.S1S2S3S4')
    c.run('runs', c.bar(3) + 4, 12, 'a4', 'a6').run('runs', c.bar(7) + 6, 10, 'a4', 'c#6')

    d = s.section('intro-4 回想と断罪', 'D5 | F5 | G#5 | B5 | E7 | E7 | A7sus4 | A7')
    cell = 'd{0}:2 d{0}:1 f{0}:2 d{0}:1 g{0}:2 ab{0}:2 g{0}:1 f{0}:2 e{0}:2 c#{0}:1'
    for tk, o in (('rgtr', 2), ('bass', 2), ('ostl', 4), ('stab', 4), ('tbn', 3)):
        for i, tr in enumerate((0, 3, 6, 9 if tk != 'bass' else -3)):
            d.mel(tk, st(cell.format(o)) if tk == 'rgtr' else cell.format(o), bar=i, tr=tr, v=.9, gate=.85)
    d.drums((0, 4), K='X.xx.xX.Xx.x.X.x', S='....X.......X...', C='X...............', H='x.x.x.x.x.x.x.x.')
    d.mel(['vln', 'tpt:-12'], 'g#5:3> b5:3 a5:2 f6:6> e6:2 | d6:8 b5:8 | d6:4 e6:4 g6:8 | c#6:3> e6:3> g6:2> a6:8', bar=4, v=.88)
    d.rgtr('x-mmx-mmx-mmx-mm', (4, 7), lo=38).mel('rgtr', st('a2:3 a2 a2:2 a2:8'), bar=7).bass('R-R5O-R5R-R5O-a-', (4, 7)).mel(['bass', 'cb'], 'a1:3 a1 a1:2 a1:8', bar=7)
    d.pad('choir', 57, 77, 3, (4, 8), v=.66).ost('ost', '4 3 2 1 2 3 4 5 6 5 4 3 4 3 2 1', 61, (4, 7), v=.66)
    d.drums((4, 6), K='X.x.X.x.X.x.X.x.', S='X...X...X...X...', R='x.x.x.x.x.x.x.x.').fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4').crash(4)
    d.mel('timp', 'e2:4 e2 e2 e2 | e2:2 e2 e2 e2 e2 e2 e2 e2 | a2:2 a2 a2 a2 a2 a2 a2 a2 | a2:3 a2 a2:2 a2:1 a2 a2 a2 a2 a2 a2 a2', bar=4, v=.8)
    d.run('runs', d.bar(7) + 6, 10, 'a4', 'g6').swell(7)

    # ================= A: 終曲の主題 16小節 =================
    A = s.section('A 主題', 'Dm | C | Bb | A7 | Dm | C | Bb Gm | A7 | Dm | F/C | Bb | C | Gm | Dm/F | E7 | A7', loop=True)
    mA = ('a5:6> g5:2 f5:4 d5:4 | e5:3 f5:3 g5:4 c5:2 e5:2 g5:2 | f5:6 g5:2 d5:4 f5:4 | e5:3 g5:3 c#5:4 e5:2 a5:4 |'
          'd6:6> c6:2 a5:4 f5:4 | g5:3 a5:3 c6:4 e5:2 g5:2 c6:2 | d6:4 bb5:4 g5:4 bb5:4 | a5:3 c#6:3 e6:4 g5:2 a5:4 |'
          'f6:6> e6:2 d6:4 a5:4 | c6:3 d6:3 c6:2 a5:4 f5:4 | bb5:3 d6:3 f6:4 d6:2 bb5:4 | e6:6> d6:2 c6:4 g5:4 |'
          'd6:3 bb5:3 g5:4 bb5:2 d6:2 g6:2 | f6:6> e6:2 d6:4 a5:4 | g#5:3 b5:3 d6:4 e6:6 | c#6:4 e6:4 g6:4 e6:4')
    A.mel('tpt', ' | '.join(mA.split('|')[:8]), v=.92).mel('vln', ' | '.join(mA.split('|')[:8]), tr=0, v=.72)
    A.mel('vln', ' | '.join(mA.split('|')[8:]), bar=8, v=.9).mel('tpt', ' | '.join(mA.split('|')[8:]), bar=8, tr=-12, v=.88).harmonize('vln', 'vln2', (8, 16), v=.72)
    groove(A, DRIVE, (0, 8)).crash(0, 4, 8, 12)
    groove(A, DOUBLE, (8, 16))
    A.rgtr('x-mmmmx-x-mmmmmm/x-mmmmx-x-mmx-x-', lo=38).bass('R-R5O-7-5-R-3-a-/R-R5O-R57-5-3-a-')
    A.ost('ostl', '0 2 1 2 3 2 1 2', 50, v=.6).ost('ost', '0 1 2 3 4 3 2 1 2 3 4 3 2 1 2 3', 62, (8, 16), v=.6)
    A.pad('stab', 57, 76, 3, (0, 8), v=.62, rhythm='..x...x...x...x.', gate=.6).guide('hrn', 50, 66, v=.64).pad('choir', 57, 76, 3, (8, 16), v=.56)
    A.fill(7, 'S.SSS.SS1122=4=4').fill(15, 'S.S.S.S.S1S2S3S4').swell(15)
    A.run('runs', A.bar(3) + 8, 8, 'e5', 'd6').run('runs', A.bar(7) + 8, 8, 'e5', 'f6').run('runs', A.bar(15) + 8, 8, 'a5', 'd7')

    # ================= B: 弔いの詠唱 8小節 =================
    B = s.section('B 詠唱', 'Dm | Eb | Dm | Eb | Gm | Db | C7sus4 | C7')
    mB = ('d4:3> a4:3 f4:6 e4:4 | eb4:3> bb4:3 g4:6 f4:4 | d4:3> a4:3 d5:6 c5:4 | bb4:3 g4:3 eb5:6 d5:4 | d5:4 bb4:4 g4:4 bb4:4 | f5:6> ab4:2 db5:4 f5:4 | g5:6 f5:2 c5:8 | e5:4 g5:4 bb5:4 c6:4')
    B.mel(['hrn', 'tbn:-12'], mB, v=.92).mel('choir', mB, v=.85).mel('tpt', 'g5:6 f5:2 c5:8 | e5:4 g5:4 bb5:4 c6:4', bar=6, v=.88)
    B.mel('vln', 'r:12 a5:1 d6 f6 a6 | r:12 bb5:1 eb6 g6 bb6 | r:12 a5:1 d6 f6 a6 | r:8 bb6:1 g6 eb6 bb5 g5 bb5 eb6 g6 | r:8 d6:1 g6 bb6 g6 d6 bb5 g5 bb5 | r:8 ab5:1 db6 f6 ab6 f6 db6 ab5 f5 | g6:8 f6:8 | e6:8 bb6:8', v=.8)
    B.rgtr('x-----x-x-------', lo=38).bass('R-.RR-.RO-.R5-a-').ost('pipe', '0 1 2 1 3 1 2 1', 50, v=.55, gate=.9).ost('ostl', '0 1 2 1 3 1 2 1', 50, v=.55)
    groove(B, TOMS, (0, 6)).crash(0, 2, 4, which='N').drums((0, 6), S='....X.......X...').fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)
    B.mel('taiko', 'd3:3 d3 d3:2 d3:4 d3:4 | d3:3 d3 d3:2 d3:4 d3:2 d3 | d3:3 d3 d3:2 d3:4 d3:4 | d3:3 d3 d3:2 d3:4 d3:2 d3 | d3:3 d3 d3:2 d3:4 d3:4 | d3:3 d3 d3:2 d3:4 d3:2 d3 | d3:4 d3 d3 d3 | d3:2 d3 d3 d3 d3 d3 d3 d3', v=.8)
    B.mel('timp', 'd2:8 d2 | eb2 eb2 | d2 d2 | eb2 eb2 | g2 g2 | db2 db2 | c2:4 c2 c2 c2 | c2:2 c2 c2 c2 c2 c2 c2 c2', v=.78)

    # ================= C: サビ ヘ短調 16小節 =================
    C = s.section('C サビ', 'Db | Eb | Fm | Fm/Eb | Db | Eb | Ab | C7/G | Db | Eb | Cm | Fm | Bbm | Gb | Db | Eb7')
    mC = ('c6:6> ab5:2 f5:4 ab5:4 | bb5:6> c6:2 g5:4 eb5:4 | ab5:3 bb5:3 c6:6 f5:4 | g5:3 ab5:3 c5:6 f5:2 g5:2 |'
          'ab5:6> bb5:2 c6:4 db6:4 | eb6:6> db6:2 bb5:4 g5:4 | c6:3 db6:3 eb6:6 ab5:4 | bb5:4 g5:4 e5:4 g5:2 c6:2 |'
          'f6:6> eb6:2 db6:4 ab5:4 | g5:3 bb5:3 eb6:6 f6:2 g6:2 | eb6:4 c6:4 g5:4 c6:4 | ab5:3 c6:3 f6:6 eb6:2 c6:2 |'
          'db6:6> c6:2 bb5:4 f5:4 | bb5:3 db6:3 gb6:6 f6:2 db6:2 | f6:6> db6:2 ab5:4 db6:4 | eb6:4 g6:4 bb5:4 db6:4')
    C.mel('tpt', ' | '.join(mC.split('|')[:8]), v=.92).mel('vln', ' | '.join(mC.split('|')[:8]), tr=12, v=.82)
    C.mel('vln', ' | '.join(mC.split('|')[8:]), bar=8, v=.92).mel('tpt', ' | '.join(mC.split('|')[8:]), bar=8, tr=-12, v=.9).harmonize('vln', 'vln2', (8, 16), v=.74, key='f')
    groove(C, DRIVE_OPEN, (0, 8)).crash(*range(0, 16, 2))
    groove(C, DOUBLE, (8, 15))
    C.rgtr('x-----x-x-----x-/x-----x-x-x-x-x-', lo=37).bass('R-R5O-O-7-5-R-3-/R-R5O-R-3-5-O-a-')
    C.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1 2 1', 62, v=.6).ost('ostl', '0 2 1 2 0 2 1 2', 51, v=.55).ost('syn', '0 1 2 3 4 3 2 1', 65, v=.6)
    C.pad('choir', 57, 77, 3, v=.64).pad('pad', 53, 72, 3, v=.56).pad('pipe', 48, 67, 3, (8, 16), v=.55).guide('hrn', 51, 67, v=.74)
    C.fill(7, 'S.SSS.SS11SS3344').fill(15, 'C..C..S.S1S2S3S4').run('runs', C.bar(15) + 8, 8, 'eb5', 'eb6', key='g#').run('runs', C.bar(7) + 8, 8, 'c5', 'c6', key='f')

    # ================= C': さらに短3度上 嬰ト短調 8小節 =================
    X = s.section('C2 極点', 'E | F# | D#m | G#m | E | F# | G#m | A7')
    mX = ('d#6:6> b5:2 g#5:4 b5:4 | c#6:6> d#6:2 a#5:4 f#5:4 | f#6:6> f6:2 d#6:4 a#5:4 | b5:3 a#5:3 g#5:4 d#6:2 g#6:4 |'
          'g#6:6> f#6:2 d#6:4 b5:4 | a#5:3 c#6:3 f#6:6 g#6:2 a#6:2 | g#6:12 d#6:4 | g6:4> e6:4 c#6:4 a5:4')
    X.mel(['vln', 'tpt:-12'], mX, v=.95).harmonize('vln', 'vln2', v=.76, key='g#').mel('lgtr2', mX, tr=-12, v=.8)
    groove(X, BLAST, (0, 7)).rgtr('x-----x-x-----x-', (0, 7), lo=37).mel('rgtr', st('a2:4 a2:4 a2:4 a2:4'), bar=7).bass('R-R5O-O-R-R5O-a-')
    X.ost('ost', '4 3 2 3 4 5 6 5 4 3 2 3 4 3 2 1', 62, v=.62).ost('ostl', '0 2 1 2 0 2 1 2', 51, v=.56).pad('choir', 58, 78, 3, v=.68).pad('pipe', 48, 68, 3, v=.6)
    X.guide('hrn', 52, 68, v=.76).fill(7, 'C...C...S.SSSSSS').run('runs', X.bar(6) + 8, 8, 'g#5', 'g#6', key='g#')
    X.mel('timp', 'e2:4 e2 e2 e2 | f#2 f#2 f#2 f#2 | d#2 d#2 d#2 d#2 | g#2 g#2 g#2 g#2 | e2 e2 e2 e2 | f#2 f#2 f#2 f#2 | g#2 g#2 g#2 g#2 | a2 a2 a2:2 a2 a2 a2', v=.75)

    # ================= D: オルガン→ギター&ヴァイオリン ソロ 16小節 =================
    D1 = s.section('D1 オルガンソロ', 'Dm | Gm | C | F | Bb | Em7b5 | A7 | A7')
    osolo = ('d6:1 a5 f5 a5 d6 f6 d6 a5 e6 d6 c#6 d6 a5 f5 e5 d5 | bb5:1 g5 d5 g5 bb5 d6 bb5 g5 c6 bb5 a5 bb5 g5 d5 c5 bb4 | c6:1 g5 e5 g5 c6 e6 c6 g5 d6 c6 b5 c6 g5 e5 d5 c5 |'
             'a5:1 f5 c5 f5 a5 c6 a5 f5 bb5 a5 g5 a5 f5 c5 bb4 a4 | d6:2 bb5:1 d6 f6:2 d6:1 f6 bb6:4 a6:2 f6 | g6:2 e6:1 g6 bb6:2 g6:1 e6 d6:4 e6:2 g6 |'
             'a6:1 g6 e6 c#6 g6 e6 c#6 a5 e6 c#6 a5 g5 c#6 a5 g5 e5 | c#5:1 e5 g5 a5 c#6 e6 g6 a6 bb6:2 a6 g6 e6')
    D1.mel('orgs', osolo, v=.92).mel('pipe', osolo, v=.62)
    D2 = s.section('D2 一騎討ち', 'Dm | C | Bb | A7 | Gm | Dm/F | E7 | A7')
    D2.mel('lgtr', 'a5:4/ d6:2~ f6:2 e6:1 f6~ e6~ d6 c6 d6~ c6~ a5 | g5:4/ c6:2~ e6:2 d6:1 e6~ d6~ c6 bb5 c6~ bb5~ g5 | f5:4/ bb5:2~ d6:2 c6:1 d6~ c6~ bb5 a5 bb5~ a5~ f5 |'
                   'e5:2 g5 a5 c#6 e6:1 f6~ e6~ c#6 bb5~ a5 g5~ e5 | d6:1 g5 bb5 d6 g6 d6 bb5 g5 d6 g5 bb5 d6 g6 a6 bb6 a6 | f6:1 a5 d6 f6 a6 f6 d6 a5 f6 a5 d6 f6 a6 f6 d6 a5 |'
                   'e6:1 g#5 b5 d6 g#6 d6 b5 g#5 f6 g#5 b5 d6 g#6 e6 d6 b5 | c#6:1 e6 g6 bb6 a6 g6 e6 c#6 a6:8', v=.92)
    D2.mel('svln', 'r:8 a6:1 bb6 a6 f6 e6 f6 e6 d6 | r:8 g6:1 a6 g6 e6 d6 e6 d6 c6 | r:8 f6:1 g6 f6 d6 c6 d6 c6 bb5 | r:8 a5:1 c#6 e6 g6 a6 bb6 a6 g6', v=.85)
    D2.harmonize('lgtr', 'svln', (4, 8), v=.82)
    for x in (D1, D2):
        groove(x, DOUBLE, (0, 7)).crash(0, 4)
        x.bass('R-R5O-7-5-R-5-a-/R-RRO-R57-5-3-a-').rgtr('x-mmmmx-x-mmmmmm/x-mmmmx-x-mmx-x-', lo=38).pad('pad', 53, 72, 3, v=.55)
    D2.ost('ostl', '0 1 2 1 3 1 2 1', 50, v=.58).guide('hrn', 50, 66, (4, 8), v=.68).pad('choir', 57, 76, 3, (4, 8), v=.6).pad('stab', 57, 76, 3, (4, 8), v=.62, rhythm='X.....x.X.....x.', gate=.6)
    D1.fill(7, 'S.SS1.12SS3344==')
    D2.fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4').swell(7)

    # ================= E: 黄昏 8小節 =================
    E = s.section('E 黄昏', 'Dm | Bb | Gm | A7 | Dm | Bb | Eb | A7')
    mE = 'a4:8 d5:8 | f5:12 d5:4 | bb4:8 d5:8 | c#5:16 | a5:8 f5:8 | d5:8 f5:8 | g5:8 bb5:8 | a5:8 c#6:8'
    E.mel('choir', mE, v=.92).mel('svln', mE, v=.72).pad('pipe', 45, 67, 4, v=.6).pad('pad', 50, 70, 3, v=.55).ost('piano', '0 1 2 3 4 5 4 3 2 3 4 5 6 5 4 3', 50, v=.72, gate=1.2)
    E.mel('bell', 'd5:16 | r:16 | d5:16 | r:16 | d5:16 | r:16 | bb4:16 | a4:16', v=.85).guide('hrn', 50, 65, (4, 8), v=.66)
    E.bass('R-------R-----5-', (0, 4)).bass('R---R---R---R-5a', (4, 8)).rgtr('x---------------', (4, 8), lo=38, v=.8)
    groove(E, HALF, (0, 6), v=.82).crash(0, 4).fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)
    E.mel('timp', 'd2:16 | bb2:16 | g2:16 | a2:16 | d2:8 d2 | bb2 bb2 | eb2:4 eb2 eb2 eb2 | a2:2 a2 a2 a2 a2 a2 a2 a2', v=.78)

    # ================= F: 最後の刻み 8小節 → ループ =================
    F = s.section('F 最後の刻み', 'Dm | Dm/C | Bb | A7/C# | Dm | Eb | Gm Em7b5 | A7')
    F.ost('pipe', '3 5 4 5 3 5 4 5 2 5 3 5 4 5 3 5', 57, v=.66, gate=.9).ost('ostl', '0 1 2 1 3 1 2 1', 50, v=.66).ost('ost', '3 2 1 2 3 2 1 2 4 3 2 3 4 3 2 1', 62, (4, 7), v=.66)
    F.mel(['tpt', 'hrn:-12', 'tbn:-24'], 'd5:3> f5:3 e5:2 bb5:6> a5:2 | g5:3 a5:3 e5:10 | d5:3> f5:3 e5:2 bb5:6> d6:2 | c#6:6 a5:2 e5:4 g5:4 | d5:3> f5:3 e5:2 bb5:6> a5:2 |'
          'bb5:3 g5:3 eb5:6 g5:2 bb5:2 | d6:6 bb5:2 d6:4 e6:4 | c#6:3> c#6:3> c#6:2> e6:8', v=.9)
    F.rgtr('x-mmmmx-x-mmx-x-/x-mmmmx-x-mmmmmm', (0, 7), lo=38).mel('rgtr', st('a2:3 a2 a2:2 a2:8'), bar=7).bass('R-RRR-O-R-RR7-5-/R-RRR-O-R-5-3-a-', (0, 7)).mel('bass', 'a1:3 a1 a1:2 a1:8', bar=7)
    groove(F, DOUBLE, (0, 6)).crash(0, 2, 4).fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4').swell(7)
    F.pad('choir', 57, 77, 3, (4, 8), v=.64).mel('timp', 'a2:3 a2 a2:2 a2:1 a2 a2 a2 a2 a2 a2 a2', bar=7, v=.85).run('runs', F.bar(7) + 6, 10, 'a4', 'g6')
    return s
