"""Third set: four original themes for four elemental lords -- fast unison
intros, relentless 16th-note bass, a lyrical middle and a twin-lead climax."""
from engine import Song

TRUMPET, STRINGS, BRASS, DIST, OVERDRIVE, SAW = 56, 48, 61, 30, 29, 81
PICKBASS, SLAPBASS, PIANO, HARPSI, ORCHHIT = 34, 36, 0, 6, 55
ROCKORGAN, CHURCHORGAN, CHOIR, TIMPANI = 18, 19, 52, 47


def band(lead_prog, **extra):
    ch = {'ld': (0, lead_prog, 100, 54), 'ld2': (1, lead_prog, 84, 80),
          'gtr': (2, DIST, 66, 30), 'bass': (3, PICKBASS, 116, 64),
          'pad': (4, STRINGS, 72, 88), 'arp': (5, HARPSI, 96, 42),
          'stab': (6, BRASS, 84, 76), 'timp': (7, TIMPANI, 104, 64),
          'vn': (8, STRINGS, 104, 46), 'hit': (10, ORCHHIT, 82, 64),
          'tp': (11, TRUMPET, 102, 68), 'drums': (9, 0, 114, 64)}
    ch.update(extra)
    return ch


# ---------------------------------------------------------------------------
# 9. Infernal Duke (fire) -- A minor, arpeggio run and stabbed cadence
# ---------------------------------------------------------------------------
def infernal_duke():
    s = Song('Infernal Duke', 190, 16, 'a b c d e f g', band(DIST), seed=9)

    def run():
        s.section('Am | E',
                  'a4.1 c5.1 e5.1 a5.1 g#5.1 e5.1 c5.1 e5.1 '
                  'a5.1 c6.1 e6.1 c6.1 b5.1 g#5.1 e5.1 g#5.1 |'
                  'a5.1 b5.1 c6.1 d6.1 e6.1 d6.1 c6.1 b5.1 '
                  'c6.1 d6.1 e6.1 f6.1 g#6.1 f6.1 e6.1 d6.1',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.85), ('bass', -36, 1.0), ('arp', 0, 0.8)],
                  drums='four', pad='sus', fill=False)
        s.section('F G | Am',
                  'c6.2 c6.3 c6.3 d6.2 d6.2 d6.4 | e6.2 e6.3 e6.3 e6.2 e6.2 e6.4',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.9), ('tp', -12, 0.9)],
                  hits='x.x..x..x.x.x...', timp=True)

    a = ('e5.2 a5.4 b5.2 c6.4 b5.2 a5.2 | c6.6 a5.2 f5.4 a5.2 c6.2 |'
         'b5.2 d6.4 g6.2 f6.2 e6.2 d6.2 b5.2 | e6.3 d6.3 b5.10 |'
         'a5.2 c6.4 f6.2 e6.4 c6.2 a5.2 | b5.2 d6.4 g6.2 f6.2 e6.2 d6.2 g6.2 |'
         'a6.6 g6.2 e6.4 c6.2 e6.2 | g#6.8 e6.2 b5.2 e6.2 g#6.2')
    a_ch = 'Am | F | G | Em | F | G | Am | E'

    def body():
        s.section(a_ch, a, lead=[('ld', -12, 1.0)],
                  drums='dbeat', bass='16', gtr='chug', pad='sus')
        s.section(a_ch, a, lead=[('ld', -12, 1.0), ('tp', -12, 0.85)],
                  drums='dbeat', bass='16', gtr='chug', pad='kizami', stabs='change')
        s.section('Dm | G | C | F | Dm | E | Am | E',
                  'f5.8 a5.4 d6.4 | b5.6 a5.2 g5.8 | e5.8 g5.4 c6.4 | a5.6 g5.2 f5.4 a5.4 |'
                  'd6.3 e6.3 f6.2 a6.6 g6.2 | g#6.6 e6.2 b5.8 | c6.3 b5.3 a5.2 e6.8 |'
                  'e6.2 g#6.2 b6.2 g#6.2 e5.1 f#5.1 g#5.1 a5.1 b5.1 c6.1 d6.1 e6.1',
                  lead=[('vn', 0, 1.0), ('vn', 12, 0.6)],
                  drums='half', bass='8oct', gtr='power', pad='sus', arp='wave', timp=True)
        s.section('Am | G | F | E7 | Dm | G | C E | Am',
                  'a6.6 e6.2 c6.2 e6.2 a6.4 | g6.6 d6.2 b5.2 d6.2 g6.4 |'
                  'f6.4 a6.4 g6.2 f6.2 e6.2 f6.2 | e6.8 b5.2 e6.2 g#6.4 |'
                  'f6.6 d6.2 a5.2 d6.2 f6.4 | g6.6 b6.2 b6.2 a6.2 g6.4 |'
                  'g6.4 e6.2 c6.2 g#6.4 e6.2 b6.2 | a6.12 r.4',
                  lead=[('ld', -12, 1.0), ('ld2', 'third', 0.9), ('vn', 0, 0.6)], harmony=-12,
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        run()
    return s, run, body, 4


# ---------------------------------------------------------------------------
# 10. Abyssal Tide (water) -- D minor, harpsichord figuration, busy melody
# ---------------------------------------------------------------------------
def abyssal_tide():
    s = Song('Abyssal Tide', 196, 16, 'd e f g a bb c', band(SAW, ld=(0, SAW, 52, 54),
             ld2=(1, SAW, 44, 80), vn=(8, STRINGS, 94, 46)), seed=10)
    fig = ('d5.1 a4.1 f5.1 a4.1 d5.1 a4.1 f5.1 a4.1 e5.1 a4.1 g5.1 a4.1 f5.1 a4.1 a5.1 a4.1 |'
           'd5.1 bb4.1 f5.1 bb4.1 g5.1 bb4.1 f5.1 bb4.1 '
           'e5.1 bb4.1 d5.1 bb4.1 c#5.1 a4.1 e5.1 a4.1')

    def intro():
        s.section('Dm | Bb', lines=[(fig, [('arp', 0, 1.0), ('arp', 12, 0.7)])],
                  fill=False, crash=False)
        s.section('Dm | Bb A', lines=[(fig, [('arp', 0, 1.0), ('vn', 12, 0.8)])],
                  hits='x.....x.x.....x.', timp=True)

    def body():
        for voices, pad in (([('vn', 0, 1.0), ('arp', 0, 0.7)], 'sus'),
                            ([('vn', 0, 1.0), ('ld', -12, 0.9), ('arp', 0, 0.7)], 'kizami')):
          s.section('Dm | Dm | C | C | Bb | Bb | A | A',
                  'd6.2 a5.2 f5.2 a5.2 d6.2 e6.2 f6.4 | e6.2 d6.2 a5.4 r.2 a5.2 d6.2 f6.2 |'
                  'e6.2 c6.2 g5.2 c6.2 e6.2 f6.2 g6.4 | f6.2 e6.2 c6.4 r.2 c6.2 e6.2 g6.2 |'
                  'f6.2 d6.2 bb5.2 d6.2 f6.2 g6.2 a6.4 | g6.2 f6.2 d6.4 r.2 d6.2 f6.2 bb6.2 |'
                  'a6.6 g6.2 e6.4 c#6.4 | e6.2 c#6.2 a5.2 c#6.2 e6.2 g6.2 a6.4',
                  lead=voices,
                  drums='dbeat', bass='16', gtr='chug', pad=pad, stabs='change')
        s.section('Gm | C | F | Bb | Gm | A | Dm | A',
                  'bb5.8 d6.4 g6.4 | e6.6 d6.2 c6.8 | a5.8 c6.4 f6.4 | d6.6 c6.2 bb5.4 d6.4 |'
                  'g6.3 f6.3 d6.2 bb5.8 | c#6.6 e6.2 a6.8 | f6.4 e6.2 d6.2 a5.8 |'
                  'r.2 a5.2 c#6.2 e6.2 g6.2 e6.2 c#6.2 e6.2',
                  lead=[('tp', -12, 1.0), ('vn', 0, 0.7)],
                  drums='half', bass='gallop', gtr='power', pad='sus', arp='up', timp=True)
        s.section('Bb C | Dm | Bb C | Dm | Gm A | Dm C | Bb | A',
                  'd6.4 f6.4 e6.4 g6.4 | a6.8 f6.4 d6.4 | d6.4 f6.4 g6.4 e6.4 | f6.6 e6.2 d6.8 |'
                  'bb5.2 d6.2 g6.4 a6.4 e6.2 c#6.2 | d6.2 f6.2 a6.4 g6.4 e6.2 c6.2 |'
                  'd6.3 f6.3 bb6.2 a6.3 g6.3 f6.2 | e6.8 c#6.4 a5.4',
                  lead=[('vn', 0, 1.0), ('ld', -12, 1.0), ('tp', -12, 0.9)],
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        s.section('Dm | Bb A', lines=[(fig, [('arp', 0, 1.0), ('vn', 12, 0.8), ('ld', 0, 0.7)])],
                  hits='x.....x.x.....x.', timp=True)
    return s, intro, body, 4


# ---------------------------------------------------------------------------
# 11. Gale Marshal (wind) -- Bb minor, galloping riff, ends each loop in Bb major
# ---------------------------------------------------------------------------
def gale_marshal():
    s = Song('Gale Marshal', 184, 16, 'bb c db eb f gb ab', band(DIST), seed=11)
    riff = ('bb1.2 bb1.1 bb1.1 db2.2 bb1.1 bb1.1 eb2.2 bb1.1 bb1.1 f2.2 e2.1 eb2.1 |'
            'bb1.2 bb1.1 bb1.1 db2.2 bb1.1 bb1.1 gb2.2 f2.2 eb2.1 db2.1 c2.1 db2.1')
    rv = [('bass', 0, 1.0), ('gtr', 12, 0.95), ('gtr', 19, 0.8)]

    def intro():
        s.section('Bbm', drums='four')
        s.section('Bbm | Bbm', lines=[(riff, rv)], drums='dbeat', fill=False)
        s.section('Bbm | Bbm', 'f5.16 | bb5.8 c6.4 db6.4',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.8)],
                  lines=[(riff, rv)], drums='double', pad='sus')

    def body():
        s.section('Bbm | Bbm | Bbm | Bbm',
                  'f5.4 bb5.4 r.2 ab5.2 bb5.2 db6.2 | c6.6 bb5.2 f5.8 |'
                  'f5.4 db6.4 r.2 c6.2 db6.2 f6.2 | eb6.6 db6.2 bb5.8',
                  lead=[('ld', -12, 1.0), ('tp', 0, 0.8)],
                  lines=[(riff + '|' + riff, rv)], drums='dbeat', pad='sus', fill=False)
        s.section('Gb | Ab | Bbm | F',
                  'bb5.2 db6.4 gb6.2 f6.4 db6.4 | c6.2 eb6.4 ab6.2 gb6.4 eb6.4 |'
                  'f6.3 gb6.3 f6.2 db6.4 bb5.4 | a5.4 c6.4 f6.6 a6.2',
                  lead=[('ld', -12, 1.0), ('tp', -12, 0.85)],
                  drums='dbeat', bass='16', gtr='chug', pad='kizami', stabs='sync')
        s.section('Ebm | Ab | Db | Gb | Ebm | F | Bbm | F',
                  'gb5.8 bb5.4 eb6.4 | c6.6 bb5.2 ab5.8 | f5.8 ab5.4 db6.4 |'
                  'bb5.6 ab5.2 gb5.4 bb5.4 | eb6.3 f6.3 gb6.2 bb6.6 ab6.2 | a6.6 f6.2 c6.8 |'
                  'db6.3 c6.3 bb5.2 f6.8 | f5.1 g5.1 a5.1 bb5.1 c6.1 db6.1 eb6.1 f6.1 a6.8',
                  lead=[('vn', 0, 1.0), ('vn', -12, 0.7)],
                  drums='half', bass='8oct', gtr='power', pad='sus', arp='wave', timp=True)
        s.section('Gb | Ab | Fm | Bbm | Gb | Ab | Bb | Bb',
                  'db6.4 gb6.4 f6.2 db6.2 bb5.4 | eb6.4 ab6.4 gb6.2 eb6.2 c6.4 |'
                  'f6.6 c6.2 ab5.4 c6.4 | db6.10 r.2 bb5.2 db6.2 |'
                  'gb6.6 db6.2 bb5.2 db6.2 gb6.4 | ab6.6 eb6.2 c6.2 eb6.2 ab6.4 |'
                  'bb6.8 f6.4 d6.4 | f6.2 d6.2 bb5.2 d6.2 f6.8',
                  lead=[('ld', -12, 1.0), ('ld2', 'third', 0.9), ('vn', 0, 0.6)], harmony=-12,
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        s.section('Bbm | Bbm', lines=[(riff, rv)], drums='dbeat')
    return s, intro, body, 4


# ---------------------------------------------------------------------------
# 12. Earthshaker (earth) -- C minor, timpani and hits, marcato brass theme
# ---------------------------------------------------------------------------
def earthshaker():
    s = Song('Earthshaker', 200, 16, 'c d eb f g ab bb',
             band(TRUMPET, ld=(0, TRUMPET, 110, 54), ld2=(1, BRASS, 90, 80)), seed=12)

    def run():
        s.section('Cm | G',
                  'c4.1 d4.1 eb4.1 g4.1 f4.1 eb4.1 d4.1 eb4.1 '
                  'f4.1 g4.1 ab4.1 c5.1 b4.1 g4.1 ab4.1 b4.1 |'
                  'c5.1 d5.1 eb5.1 g5.1 f5.1 eb5.1 d5.1 eb5.1 '
                  'f5.1 g5.1 ab5.1 c6.1 b5.1 d6.1 g6.2',
                  lead=[('vn', 0, 1.0), ('vn', 12, 0.8), ('bass', -24, 1.0), ('gtr', -12, 0.9)],
                  drums='four', timp=True)

    def intro():
        s.section('Cm | Ab G', 'c5.8 eb5.4 g5.4 | ab5.8 g5.4 b5.4',
                  lead=[('ld', 0, 1.0), ('ld2', 0, 0.9), ('vn', 12, 0.8)],
                  hits='x.......x...x...', timp=True, fill=False)
        run()

    def body():
        for voices, dr in (([('ld', -12, 1.0), ('ld2', -12, 0.85)], 'drive'),
                           ([('ld', -12, 1.0), ('ld2', -12, 0.85), ('vn', 0, 0.7)], 'dbeat')):
          s.section('Cm | Cm | Ab | Bb | Cm | Cm | Ab | G',
                  'c5.3 c5.1 eb5.2 g5.2 c6.4 bb5.2 g5.2 | ab5.3 g5.3 eb5.2 g5.8 |'
                  'ab5.3 ab5.1 c6.2 eb6.2 ab6.4 g6.2 eb6.2 | f6.3 eb6.3 d6.2 bb5.8 |'
                  'c6.3 c6.1 eb6.2 g6.2 c7.4 bb6.2 g6.2 | ab6.3 g6.3 eb6.2 c6.8 |'
                  'eb6.4 c6.2 ab5.2 c6.2 eb6.2 ab6.4 | g6.8 d6.2 b5.2 d6.2 g6.2',
                  lead=voices,
                  drums=dr, bass='16', gtr='chug', pad='stacc', stabs='change', timp=True)
        s.section('Fm | Bb | Eb | Ab | Fm | G | Cm | G',
                  'r.2 ab5.2 c6.2 f6.6 eb6.2 c6.2 | d6.6 bb5.2 f5.8 |'
                  'r.2 g5.2 bb5.2 eb6.6 d6.2 bb5.2 | c6.6 ab5.2 eb5.8 |'
                  'r.2 ab5.2 c6.2 f6.6 g6.2 ab6.2 | g6.6 d6.2 b5.8 | eb6.3 d6.3 c6.2 g6.8 |'
                  'r.2 g5.2 b5.2 d6.2 f6.2 d6.2 b5.2 d6.2',
                  lead=[('vn', 0, 1.0), ('vn', -12, 0.7)],
                  drums='half', bass='8oct', gtr='power', pad='sus', arp='wave')
        s.section('Ab | Bb | Cm | Cm | Ab | Bb | G | G',
                  'c6.2 eb6.2 ab6.8 g6.2 eb6.2 | d6.2 f6.2 bb6.8 ab6.2 f6.2 |'
                  'g6.6 eb6.2 c6.4 eb6.4 | g6.10 r.2 g6.2 bb6.2 |'
                  'ab6.6 eb6.2 c6.2 eb6.2 ab6.4 | bb6.6 f6.2 d6.2 f6.2 bb6.4 |'
                  'b6.8 g6.4 d6.4 | g6.2 d6.2 b5.2 d6.2 g6.8',
                  lead=[('vn', 0, 1.0), ('ld', -12, 1.0), ('ld2', -12, 0.9)],
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        run()
    return s, intro, body, 4


SONGS = [
    ('09_infernal_duke', infernal_duke),
    ('10_abyssal_tide', abyssal_tide),
    ('11_gale_marshal', gale_marshal),
    ('12_earthshaker', earthshaker),
]
