"""2. 紅蓮の戦王  (Cm / 168)
トゥッティの一撃で始まる直球の重戦車。サビは短3度上のEbmへ、最後はギターとヴァイオリンの一騎討ち."""
from bgmkit.score import Song
from .parts import *


def compose():
    s = Song('02_crimson_warlord', '紅蓮の戦王', 168, 'c', 'minor', seed=22,
             auto={'intro-2': -1.5, 'B': -.8, 'F': -4, 'G': -1, 'C': .5})

    # ================= イントロ 24小節 =================
    a = s.section('intro-1 四柱の動機', 'Cm | Cm G7 | Ebm | Bb G7')
    a.mel(['tpt', 'hrn:-12', 'tbn:-24'], 'c5:3> eb5:3 d5:2> ab5:6> g5:2 | g5:10 r:6 | eb5:3> gb5:3 f5:2> cb6:6> bb5:2 | bb5:8 b5:8', v=.92)
    a.pad('stab', 55, 74, 3, v=.85, rhythm='X--X--X-X-------/X-------X-------')
    a.pad('hit', 48, 64, 2, v=.85, rhythm='X--.............')
    a.mel(['timp', 'cb'], 'c2:3 c2:3 c2:2 c2:8 | c2:8 g2:8 | eb2:3 eb2:3 eb2:2 eb2:8 | bb2:8 g2:8', v=.9)
    a.mel('rgtr', 'c2:3* c2:3* c2:2* c2:8* | c2:8* g2:8* | eb2:3* eb2:3* eb2:2* eb2:8* | bb2:8* g2:8*', v=.9)
    a.mel('bass', 'c2:3 c2:3 c2:2 c2:8 | c2:8 g1:8 | eb2:3 eb2:3 eb2:2 eb2:8 | bb1:8 g1:8', v=.9)
    a.run('runs', a.bar(1) + 2, 14, 'c5', 'd6').run('runs', a.bar(3) + 2, 14, 'd5', 'g6')
    a.run('ostl', a.bar(1) + 2, 14, 'c4', 'd5').run('ostl', a.bar(3) + 2, 14, 'd4', 'g5')
    a.drums(K='X..X..X.X......./X.......X.......', C='X...............')
    a.fill(1, '..S.SS11223344', 2).fill(3, 'SS11SS22SS33S4S5')
    a.swell(3, 12)

    b = s.section('intro-2 刻み', 'Cm | Db/C | Cm | Bdim7 | Cm | Db/C | Fm/C | G7')
    b.crash(0)
    b.ost('ostl', '0 1 2 0 1 2 0 1 2 0 1 2 0 2 1 2', 55, acc='x..x..x..x..x.x.', v=.72)
    b.ost('ost', '0 1 2 0 1 2 0 1 2 0 1 2 0 2 1 2', 67, bars=(4, 8), acc='x..x..x..x..x.x.', v=.72)
    b.mel('cb', 'c2:2 c2 c2 c2 c2 c2 c2 c2 | c2 c2 c2 c2 c2 c2 c2 c2 | c2 c2 c2 c2 c2 c2 c2 c2 | b1 b1 b1 b1 b1 b1 b1 b1 |'
                'c2 c2 c2 c2 c2 c2 c2 c2 | c2 c2 c2 c2 c2 c2 c2 c2 | c2 c2 c2 c2 c2 c2 c2 c2 | g1 g1 g1 g1 g1 g1 g1 g1', gate=.6, v=.8)
    b.mel('bass', 'c2:2 ' + 'c2 ' * 55 + 'g1 g1 g1 g1 g1 g1 a1 b1', gate=.8, v=.75)
    b.mel('hrn', 'r:16 | r:16 | c4:3 eb4:3 d4:2 ab4:6 g4:2 | f4:8 d4:8 | r:16 | r:16 | f4:3 ab4:3 g4:2 db5:6 c5:2 | b4:8 d5:8', v=.8)
    b.mel('tbn', 'r:16 | r:16 | r:16 | r:16 | c3:16 | db3:16 | c3:16 | g3:8 b3:8', v=.7)
    b.mel('timp', 'c2:8 c2:6 c2:2 | c2:8 c2:6 g2:2 | c2:8 c2:6 c2:2 | b2:8 b2:4 b2:4 | c2:8 c2:6 c2:2 | c2:8 c2:6 g2:2 | c2:8 c2:4 c2:4 | g2:4 g2 g2:2 g2 g2 g2', v=.8)
    b.drums((0, 4), .75, H='x..x..x..x..x.x.', K='X.......X.......')
    b.drums((4, 7), .82, H='x.xxx.xxx.xxx.xx', K='X...X...X...X...')
    b.fill(7, 'S..SS..SS.SSSSSS')
    b.swell(7)

    c = s.section('intro-3 全軍', 'Cm | Cm/Bb | Ab | G7 | Cm | Db | Fm Dm7b5 | G7sus4 G7')
    groove(c, DRIVE).crash(0, 2, 4, 6)
    c.rgtr('x-mx-mx-mmx-mmx-/x-mx-mx-mmx-x-x-')
    c.bass('R-RR-RR-RRO-RRO-/R-RR-RR-RRO-5-a-')
    c.ost('ost', '0 1 2 3 2 1 2 0 1 2 3 2 1 2 3 2', 67, acc='x..x..x..x..x.x.', v=.75)
    c.ost('ostl', '0 1 2 0 1 2 0 1 2 0 1 2 0 2 1 2', 55, acc='x..x..x..x..x.x.', v=.7)
    c.mel(['tpt', 'tbn:-12'], 'c5:3> eb5:3 d5:2 ab5:6> g5:2 | f5:3 g5:3 d5:10 | c5:3> eb5:3 d5:2 ab5:6> c6:2 | b5:6 g5:2 d5:4 b4:4 |'
                              'c5:3> eb5:3 d5:2 ab5:6> g5:2 | ab5:3 f5:3 db5:6 f5:2 ab5:2 | c6:6 ab5:2 ab5:4 f5:4 | g5:8 b5:8', v=.88)
    c.mel('hrn', 'g4:16 | f4:8 g4:8 | ab4:8 eb4:8 | d4:8 f4:8 | g4:16 | ab4:8 f4:8 | ab4:8 ab4:8 | c5:8 b4:8', v=.72)
    c.run('runs', c.bar(1) + 8, 8, 'd5', 'c6').run('runs', c.bar(3) + 8, 8, 'g5', 'g6').run('runs', c.bar(7), 16, 'g4', 'g6')
    c.fill(7, 'S.SSS.SS11223344').swell(7)

    d = s.section('intro-4 ユニゾン', 'C5 | C5 | Db | G7')
    riff = 'c{0}:2 c{0}:1 eb{0}:2 c{0}:1 f{0}:2 gb{0}:2 f{0}:1 eb{0}:2 b{1}:2 c{0}:1'
    for tk, o in (('rgtr', 2), ('bass', 2), ('ostl', 4), ('stab', 4), ('tbn', 3)):
        r = riff.format(o, o - 1)
        e = {2: 'db2:3 db2:3 db2:2 ab2:3 f2:3 db2:2 | g2:8', 4: 'db4:3 f4:3 ab4:2 db5:3 ab4:3 f4:2 | g4:8', 3: 'db3:3 db3:3 db3:2 ab3:3 f3:3 db3:2 | g3:8'}[o]
        fl = lambda t: ' '.join(x + '*' if ':' in x and x[0] != 'r' else x for x in t.split()) if tk == 'rgtr' else t
        d.mel(tk, fl(r + ' | ' + r + ' | ' + e) + ' r:8', v=.9, gate=.85)
    d.drums((0, 2), K='X.xx.xX.Xx.x.X.x', S='....X.......X...', C='X...............', H='x.x.x.x.x.x.x.x.')
    d.drums((2, 3), K='X..X..X.X..X..X.', S='X..X..X.X..X..X.', C='X.......X.......')
    d.fill(3, 'C.......S1S2S3S4')
    d.mel('timp', 'c2:16 | c2:16 | db2:3 db2 db2:2 db2:3 db2 db2:2 | g2:2 g2 g2 g2 g2:1 g2 g2 g2 g2 g2 g2 g2', v=.85)
    d.mel('runs', 'r:16 | r:16 | r:16 | g5:1 ab5 b5 c6 d6 eb6 f6 g6 g6:8', v=.85)
    pick = 'g4:2 c5:2 d5:2'
    d.mel(['tpt', 'vln'], 'r:10 ' + pick, bar=3, v=.85)

    # ================= A: 主題 16小節 (ここからループ) =================
    A = s.section('A 主題', 'Cm | Cm | Ab | Bb | Cm | Fm | Db | G7sus4 G7 | Cm | Cm/Bb | Ab | Bb | Eb/G | Ab | Fm G7 | Cm', loop=True)
    mA = ('eb5:6> d5:2 c5:4 g5:4 | f5:3 eb5:3 d5:2 eb5:6 c5:2 | c5:3 eb5:3 ab5:6> g5:2 f5:2 | f5:3 g5:3 d5:6 bb4:2 d5:2 |'
          'eb5:6> f5:2 g5:4 c6:4 | ab5:3 g5:3 f5:2 ab5:6 c6:2 | ab5:3 f5:3 db5:4 f5:2 ab5:2 db6:2 | c6:6 g5:2 b5:4 g5:2 d5:2 |'
          'eb5:6> d5:2 c5:4 g5:4 | bb5:3 ab5:3 g5:2 f5:3 g5:3 eb5:2 | c6:6> bb5:2 ab5:4 eb5:4 | d5:3 f5:3 bb5:6 c6:2 d6:2 |'
          'eb6:6> d6:2 bb5:4 g5:4 | c6:3 bb5:3 ab5:2 g5:2 ab5:2 bb5:2 c6:2 | ab5:3 f5:3 c6:2 b5:3 d6:3 b5:2 | c6:12 r:4')
    A.mel('tpt', mA, v=.9).mel(['vln:12'], mA, v=.78)
    A.harmonize('tpt', 'tpt2', (8, 16), v=.7)
    groove(A, DRIVE, (0, 8)).crash(0, 4, 8, 12)
    groove(A, DRIVE, (8, 16), H='x.xxx.xxx.xxx.xx')
    A.rgtr('x-mmx-mmx-mmx-mm/x-mmx-mmx-mmx-x-')
    A.bass('R-R5O-R57-5-3-a-/R-R5O-7-5-R-3-a-')
    A.pad('stab', 58, 77, 3, (0, 8), v=.62, rhythm='..x...x...x...x.', gate=.6)
    A.ost('ostl', '0 2 1 2 3 2 1 2', 55, v=.62)
    A.ost('ost', '0 1 2 3 4 3 2 1 2 3 4 3 2 1 2 3', 67, (8, 16), v=.62)
    A.guide('hrn', 53, 67, v=.6)
    A.pad('pad', 55, 76, 3, (8, 16), v=.6)
    A.run('runs', A.bar(3) + 8, 8, 'd5', 'eb6').run('runs', A.bar(7) + 8, 8, 'b4', 'd6').run('runs', A.bar(15) + 8, 8, 'c5', 'c6')
    A.fill(7, 'S.SSS.SS1122=4=4').fill(15, 'SS1S2SS3S4=4', 4)
    A.swell(15)

    # ================= B: 低い応答 8小節 =================
    B = s.section('B 応答', 'Db | Eb | Cm | Cm/Bb | Ab | Fm | Abm | Bb7sus4 Bb7')
    mB = ('f4:6 ab4:2 db5:8 | eb5:3 db5:3 bb4:2 g4:8 | g4:3 c5:3 eb5:6 d5:4 | d5:3 c5:3 g4:10 |'
          'ab4:6 c5:2 eb5:8 | f5:3 eb5:3 c5:2 ab4:8 | ab4:4 cb5:4 eb5:4 ab5:4 | eb5:8 ab5:4 bb5:4')
    B.mel(['hrn', 'tbn:-12'], mB, v=.9)
    B.mel('tpt', 'r:16 | r:16 | r:16 | r:16 | r:16 | r:16 | ab4:4 cb5:4 eb5:4 ab5:4 | f5:8 ab5:4 bb5:4', v=.85)
    B.mel('vln', 'r:8 ab5:1 db6 f6 db6 ab5 f5 db5 f5 | r:8 g5:1 bb5 eb6 bb5 g5 eb5 bb4 eb5 | r:12 g5:1 b5 c6 d6 | eb6:1 d6 c6 bb5 ab5 g5 f5 eb5 d5 eb5 f5 g5 ab5 bb5 c6 d6 |'
                 'r:8 c6:1 eb6 ab6 eb6 c6 ab5 eb5 ab5 | r:8 ab5:1 c6 f6 c6 ab5 f5 c5 f5 | eb6:4 cb6 ab6 eb6 | f6:8 d6:8', v=.8)
    B.rgtr('x---------------/x---------x-x-x-')
    B.bass('R--R--R-R--R--5a')
    B.ost('ostl', '0 1 2 1 3 1 2 1', 55, v=.62)
    B.pad('choir', 58, 77, 3, v=.62)
    B.mel('timp', 'db2:8 db2:8 | eb2:8 eb2:8 | c2:8 c2:8 | bb2:8 bb2:8 | ab2:8 ab2:8 | f2:8 f2:8 | ab2:4 ab2 ab2 ab2 | bb2:2 bb2 bb2 bb2 bb2 bb2 bb2 bb2', v=.8)
    groove(B, RIDE, (0, 6)).crash(0, 4)
    B.fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)

    # ================= C: サビ(変ホ短調) 16小節 =================
    C = s.section('C サビ', 'Cb | Db | Bbm | Ebm | Cb | Db | Gb | Bb7 | Cb | Db | Bbm | Ebm | Abm | Fm7b5 Bb7 | Cb Db | Ebm')
    mC = ('gb5:6> ab5:2 bb5:6 gb5:2 | ab5:6 bb5:2 cb6:3 bb5:3 ab5:2 | bb5:6> ab5:2 f5:4 db5:4 | eb5:3 f5:3 gb5:6 bb5:4 |'
          'cb6:6> bb5:2 ab5:4 gb5:4 | ab5:3 bb5:3 cb6:2 db6:8 | eb6:3 db6:3 bb5:6 gb5:4 | f5:4 ab5:4 bb5:2 cb6:2 d6:4 |'
          'eb6:6> db6:2 cb6:4 bb5:4 | db6:3 cb6:3 bb5:2 ab5:8 | f5:3 ab5:3 bb5:6 db6:4 | eb6:8 bb5:4 gb5:4 |'
          'cb6:6> bb5:2 ab5:4 eb6:4 | ab5:3 cb6:3 eb6:2 d6:3 bb5:3 f5:2 | eb6:3 db6:3 cb6:2 db6:3 eb6:3 f6:2 | eb6:16')
    C.mel('tpt', mC, v=.92).mel('vln:12', mC, v=.86)
    C.harmonize('tpt', 'tpt2', v=.72, key='eb').harmonize('vln', 'vln2', (8, 16), v=.7, key='eb')
    groove(C, DRIVE_OPEN, (0, 15)).crash(0, 2, 4, 6, 8, 10, 12, 14)
    C.rgtr('x-----x-x-----x-/x-----x-x-x-x-x-')
    C.bass('R-R5O-O-7-5-R-3-/R-R5O-R-3-5-O-a-')
    C.ost('ost', '0 1 2 3 2 1 2 3 4 3 2 3 2 1 2 1', 65, v=.64)
    C.ost('ostl', '0 2 1 2 0 2 1 2', 56, v=.58)
    C.pad('choir', 58, 78, 3, v=.62).pad('pad', 58, 75, 3, v=.6)
    C.guide('hrn', 54, 70, v=.72)
    C.ost('syn', '0 1 2 3 4 3 2 1', 66, v=.6)
    C.fill(7, 'S.SSS.SS11SS3344').fill(15, 'C...S.SSS.SS1234').mel('timp', 'eb2:4 eb2:2 eb2 eb2 eb2 eb2 eb2', bar=15, v=.8)
    C.run('runs', C.bar(7) + 8, 8, 'bb4', 'bb5', key='eb').run('runs', C.bar(15) + 4, 12, 'eb5', 'd6', key='c')

    # ================= D: リフ間奏 8小節 =================
    D = s.section('D リフ', 'C5 | C5 | Db | C5 | C5 | C5 | Db Eb | F G7')
    r = riff.format(2, 1)
    D.mel('rgtr', st(r) + ' | ' + st(r) + ' | ' + st('db2:3 db2:3 db2:2 f2:3 ab2:3 f2:2') + ' | ' + st(r) + ' | ' + st(r) + ' | ' + st(r)
          + ' | ' + st('db2:3 db2:3 db2:2 eb2:3 eb2:3 eb2:2') + ' | ' + st('f2:3 f2:3 f2:2 g2:3 g2:3 g2:2'), gate=.85, v=.9)
    D.mel('bass', f'{r} | {r} | db2:3 db2:3 db2:2 f2:3 ab2:3 f2:2 | {r} | {r} | {r} | db2:3 db2 db2:2 eb2:3 eb2 eb2:2 | f2:3 f2 f2:2 g1:3 g1 g1:2', gate=.85, v=.9)
    D.mel('org', 'c5+eb5+gb5:3 r:13 | r:8 c5+eb5+g5:2 r:2 c5+eb5+gb5:2 r:2 | db5+f5+ab5:12 r:4 | c5+eb5+g5:3 r:13 | c5+eb5+gb5:3 r:13 | r:8 c5+eb5+g5:2 r:2 c5+eb5+gb5:2 r:2 |'
                 'db5+f5+ab5:8 eb5+g5+bb5:8 | f5+a5+c6:8 g5+b5+f6:8', v=.8)
    D.mel(['tbn', 'hrn:12'], 'r:16 | r:16 | r:16 | r:16 | c3:3 eb3:3 d3:2 ab3:6 g3:2 | gb3:8 f3:4 eb3:4 | f3:8 g3:8 | a3:8 b3:8', v=.88)
    D.pad('hit', 48, 66, 2, (0, 1), rhythm='X--.............').pad('hit', 48, 66, 2, (4, 5), rhythm='X--.............')
    D.pad('stab', 58, 77, 3, (6, 8), rhythm='X--X--X-X--X--X-', gate=.7, v=.85)
    groove(D, DRIVE, (0, 6), K='X.xx.xX.Xx.x.X.x').drums((6, 8), K='X..X..X.X..X..X.', S='X..X..X.X..X..X.', C='X.......X.......')
    D.crash(0, 2, 4).fill(7, 'S1S2S3S4', 8)
    D.run('runs', D.bar(7), 16, 'c5', 'c7')

    # ================= E: ギターソロ→ヴァイオリンソロ 16小節 =================
    E1 = s.section('E1 ギターソロ', 'Cm | Bb | Ab | G7 | Cm | Bb | Ab | G7')
    E1.mel('lgtr', 'g5:6 f5:2~ eb5:2~ d5:2 c5:2 d5:2 | f5:4 bb5:6/ ab5:2~ f5:2 d5:2 | eb5:1 c5 eb5 ab5 eb5 ab5 c6 ab5 c6 eb6 c6 ab5 eb5:2 c5 |'
                   'b5:1 d6 b5 g5 d6 f6 d6 b5 g5:2 f5 d5 b4 | c5:1 d5~ eb5~ f5 g5~ ab5~ b5 c6~ d6~ eb6 d6~ c6~ b5 ab5~ g5~ f5 |'
                   'd5:1 f5 bb5 d6 bb5 f5 d5 f5 bb5 d6 f6 d6 bb5:4 | c6:3 bb5:1~ ab5:4 c6:2 eb6 ab6:4/ | g6:6 f6:2~ d6 b5 g5:4', v=.9)
    E2 = s.section('E2 弦ソロ', 'Fm | Bb | Eb | Ab | Db | Dm7b5 | G7sus4 | G7')
    E2.mel('svln', 'c6:2 ab5:1 c6 f6:2 c6:1 f6 ab6:4 g6:2 f6 | f6:2 d6:1 f6 bb6:2 f6:1 d6 bb5:4 c6:2 d6 | eb6:2 bb5:1 eb6 g6:2 eb6:1 g6 bb6:4 ab6:2 g6 |'
                   'ab6:2 eb6:1 c6 ab5:2 c6:1 eb6 ab6:4 g6:2 f6 | f6:1 ab6 f6 db6 ab5 db6 f6 ab6 f6 db6 ab5 f5 ab5 db6 f6 ab6 |'
                   'd6:1 f6 ab6 f6 d6 ab5 f5 ab5 d6 f6 ab6 c7 ab6 f6 d6 c6 | c7:4 g6 f6 c6 | b5:1 c6 d6 eb6 f6 g6 ab6 b6 d7:4 b6:4', v=.9)
    for e in (E1, E2):
        groove(e, DRIVE, (0, 7)).crash(0, 4)
        e.bass('R-RRO-R-R-RRO-5a/R-R5O-7-5-3-R-a-').rgtr('x-mmmmx-x-mmmmmm/x-mmmmx-x-mmx-x-')
        e.pad('pad', 55, 74, 3, v=.55)
    E1.pad('org', 60, 77, 3, v=.55, rhythm='x-----x-x-----x-')
    E2.ost('ostl', '0 1 2 1 3 1 2 1', 53, v=.6).guide('hrn', 53, 68, v=.6).pad('stab', 58, 77, 3, (4, 8), v=.6, rhythm='X.....x.X.....x.', gate=.6)
    E1.fill(7, 'S.SS1.12SS3344==')
    E2.fill(6, 'S.S.S.S.SSSSSSSS').fill(7, 'C..C..C.S1S2S3S4').swell(7)

    # ================= F: 祈り 8小節 (ハーフタイム) =================
    F = s.section('F 祈り', 'Ab | Bb | Cm | Eb/G | Ab | F/A | Bb | Bdim7 G7')
    mF = 'c5:8 eb5:8 | d5:12 bb4:4 | eb5:8 g5:8 | g5:12 f5:4 | ab5:8 g5:4 eb5:4 | a5:8 c6:8 | d6:8 bb5:8 | b5:8 d6:8'
    F.mel('choir', mF, v=.85).mel('vln', mF, v=.72).pad('choir', 53, 70, 2, v=.6).pad('pad', 50, 72, 4, v=.6)
    F.ost('piano', '0 1 2 3 4 5 4 3 2 3 4 5 6 5 4 3', 55, v=.75, gate=1.2).ost('harp', '0 2 4 6 5 4 3 2', 60, v=.55, gate=1.5)
    F.guide('hrn', 53, 68, v=.65)
    F.bass('R-------R-----5-', (0, 4)).bass('R---R---R---R-5a', (4, 8))
    F.rgtr('x---------------', (4, 8), v=.8)
    groove(F, HALF, (0, 6), v=.82).crash(0, 4)
    F.fill(6, 'S...S...S.S.S.S.').fill(7, 'SSSSSSSSS1S2S3S4').swell(7)
    F.mel('timp', 'ab2:16 | bb2:16 | c2:16 | g2:16 | ab2:8 ab2 | a2:8 a2 | bb2:4 bb2 bb2 bb2 | b2:2 b2 b2 b2 g2 g2 g2 g2', v=.8)
    F.mel('bell', 'c5:16 | r:16 | g5:16 | r:16 | c5:16 | r:16 | d5:16 | r:16', v=.7)

    # ================= G: 再びの刻み 8小節 → ループ =================
    G = s.section('G 再臨', 'Cm | Db/C | Cm | Bdim7 | Cm | Db/C | Fm Db | G7')
    G.crash(0, 4)
    G.ost('ostl', '0 1 2 0 1 2 0 1 2 0 1 2 0 2 1 2', 55, acc='x..x..x..x..x.x.', v=.75)
    G.ost('ost', '0 1 2 0 1 2 0 1 2 0 1 2 0 2 1 2', 67, (2, 8), acc='x..x..x..x..x.x.', v=.7)
    G.bass('R-RRR-RRR-RRR-RR')
    G.rgtr('m-mm-mm-mmm-mmm-', (0, 4), v=.75).rgtr('x-mx-mx-mmx-mmx-', (4, 7)).mel('rgtr', 'g2:3* g2:3* g2:2* g2:8*', bar=7)
    G.mel(['hrn', 'tbn:-12'], 'c4:3 eb4:3 d4:2 ab4:6 g4:2 | f4:8 ab4:8 | c4:3 eb4:3 d4:2 ab4:6 g4:2 | f4:8 d4:8 |'
          'eb4:3 g4:3 f4:2 c5:6 bb4:2 | ab4:8 f4:8 | c5:8 db5:8 | b4:8 r:8', v=.85)
    G.mel('tpt', 'r:16 | r:16 | r:16 | r:16 | c5:3> eb5:3 d5:2 ab5:6> g5:2 | f5:8 ab5:8 | c6:8 ab5:8 | b5:3> b5:3> b5:2> b5:2 ' + pick, v=.88)
    G.mel('vln', 'r:10 ' + pick, bar=7, v=.8)
    G.drums((0, 2), .8, K='X...X...X...X...', H='x..x..x..x..x.x.').drums((2, 4), .85, K='X...X...X...X...', H='x.xxx.xxx.xxx.xx', S='....x.......x...')
    groove(G, DRIVE, (4, 7))
    G.fill(7, 'C..C..C.S1S2S3S4').mel('timp', 'g2:3 g2 g2:2 g2:1 g2 g2 g2 g2 g2 g2 g2', bar=7, v=.85)
    G.run('runs', G.bar(6), 16, 'c5', 'b6').swell(7)
    return s
