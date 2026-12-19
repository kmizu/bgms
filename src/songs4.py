"""Fourth set: six more original themes in the same vein -- a headlong unison
intro, 16th-note bass, a contrasting middle and a twin-lead climax.  The forms
differ on purpose: riff-driven, figuration-driven, a slow organ opening, a
pre-chorus climb, and two that break into the major at the top."""
from engine import Song
from songs3 import (band, TRUMPET, STRINGS, BRASS, DIST, OVERDRIVE, SAW,
                    HARPSI, CHURCHORGAN, ROCKORGAN)


# ---------------------------------------------------------------------------
# 13. Thunder Margrave -- E minor, falling run, chorus ends on E major
# ---------------------------------------------------------------------------
def thunder_margrave():
    s = Song('Thunder Margrave', 192, 16, 'e f# g a b c d', band(DIST, gtr=(2, DIST, 90, 30)), seed=13)

    def run():
        s.section('Em | B',
                  'e6.1 d6.1 b5.1 g5.1 d6.1 b5.1 g5.1 e5.1 b5.1 g5.1 e5.1 d5.1 g5.1 e5.1 d5.1 b4.1 |'
                  'b4.1 d#5.1 f#5.1 b5.1 d#5.1 f#5.1 b5.1 d#6.1 f#5.1 b5.1 d#6.1 f#6.1 b5.2 b5.2',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.85), ('bass', -36, 1.0), ('arp', 0, 0.8)],
                  drums='four', pad='sus', fill=False)
        s.section('C D | Em',
                  'e6.3 e6.3 e6.2 f#6.3 f#6.3 f#6.2 | g6.3 g6.3 g6.2 e6.8',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.9), ('tp', -12, 0.9)],
                  hits='x..x..x.x..x..x.', timp=True)

    a = ('b5.6 e6.2 g6.4 f#6.2 e6.2 | f#6.3 e6.3 d6.2 b5.8 |'
         'c6.6 e6.2 g6.4 f#6.2 e6.2 | f#6.3 g6.3 a6.2 f#6.4 d6.4 |'
         'b5.6 e6.2 g6.4 a6.2 b6.2 | a6.3 g6.3 f#6.2 e6.8 |'
         'g6.4 e6.2 c6.2 e6.2 g6.2 c7.4 | b6.8 f#6.2 d#6.2 f#6.2 b6.2')
    a_ch = 'Em | Em | C | D | Em | Em | C | B'

    def body():
        s.section(a_ch, a, lead=[('ld', -12, 1.0)],
                  drums='dbeat', bass='16', gtr='chug', pad='sus')
        s.section(a_ch, a, lead=[('ld', -12, 1.0), ('vn', 0, 0.7)],
                  drums='dbeat', bass='16', gtr='chug', pad='kizami', stabs='change')
        s.section('Am | D | G | C | Am | B | Em | B',
                  'r.2 a5.2 c6.2 e6.2 a6.4 g6.2 e6.2 | f#6.4 d6.4 a5.4 d6.4 |'
                  'r.2 g5.2 b5.2 d6.2 g6.4 f#6.2 d6.2 | e6.4 c6.4 g5.4 c6.4 |'
                  'r.2 a5.2 c6.2 e6.2 a6.2 g6.2 a6.2 c7.2 | b6.6 f#6.2 d#6.8 |'
                  'e6.2 g6.2 b6.4 a6.2 g6.2 f#6.2 e6.2 | d#6.4 f#6.4 b6.2 a6.2 f#6.2 d#6.2',
                  lead=[('tp', -12, 1.0), ('vn', 0, 0.6)],
                  drums='drive', bass='8oct', gtr='stab8', pad='sus', arp='wave', timp=True)
        s.section('C | D | Bm | Em | C | D | E | E',
                  'e6.2 g6.6 e6.2 c6.2 e6.4 | f#6.2 a6.6 f#6.2 d6.2 f#6.4 |'
                  'd6.4 f#6.4 b6.4 a6.2 f#6.2 | g6.8 e6.4 b5.4 |'
                  'e6.2 g6.6 c7.2 b6.2 g6.4 | f#6.2 a6.6 d7.2 c7.2 a6.4 |'
                  'b6.8 g#6.4 e6.4 | g#6.2 e6.2 b5.2 e6.2 g#6.8',
                  lead=[('ld', -12, 1.0), ('ld2', 'third', 0.9), ('vn', 0, 0.6)], harmony=-12,
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        run()
    return s, run, body, 4


# ---------------------------------------------------------------------------
# 14. Glacial Sorceress -- F# minor, harpsichord figure, syncopated middle
# ---------------------------------------------------------------------------
def glacial_sorceress():
    s = Song('Glacial Sorceress', 186, 16, 'f# g# a b c# d e',
             band(SAW, ld=(0, SAW, 54, 54), ld2=(1, SAW, 46, 80), vn=(8, STRINGS, 98, 46), gtr=(2, DIST, 88, 30)),
             seed=14)
    fig = ('c#6.1 f#5.1 a5.1 f#5.1 c#6.1 f#5.1 b5.1 f#5.1 '
           'a5.1 f#5.1 g#5.1 f#5.1 a5.1 f#5.1 c#6.1 f#5.1 |'
           'd6.1 f#5.1 a5.1 f#5.1 d6.1 f#5.1 a5.1 f#5.1 '
           'c#6.1 e#5.1 g#5.1 e#5.1 c#6.1 g#5.1 e#6.1 c#6.1')

    def turn():
        s.section('F#m | D C#', lines=[(fig, [('arp', 0, 1.0), ('vn', 12, 0.75), ('ld', 0, 0.7)])],
                  hits='x.....x.x.....x.', timp=True)

    def intro():
        s.section('F#m | D C#', lines=[(fig, [('arp', 0, 1.0), ('arp', 12, 0.7)])],
                  fill=False, crash=False)
        turn()

    def body():
        for voices, pad in (([('vn', 0, 1.0), ('arp', 0, 0.6)], 'sus'),
                            ([('vn', 0, 1.0), ('ld', -12, 0.9), ('arp', 0, 0.6)], 'kizami')):
          s.section('F#m | E | D | C# | F#m | E | D C# | F#m',
                  'f#6.4 c#6.2 a5.2 c#6.2 f#6.2 g#6.2 a6.2 | g#6.6 e6.2 b5.4 e6.4 |'
                  'f#6.4 d6.2 a5.2 d6.2 f#6.2 a6.4 | g#6.6 e#6.2 c#6.8 |'
                  'a6.4 f#6.2 c#6.2 f#6.2 a6.2 b6.2 c#7.2 | b6.6 g#6.2 e6.4 g#6.4 |'
                  'a6.4 f#6.4 g#6.4 e#6.4 | f#6.10 r.2 c#6.2 f#6.2',
                  lead=voices,
                  drums='dbeat', bass='16', gtr='chug', pad=pad, stabs='change')
        s.section('Bm | E | A | D | Bm | C# | F#m | C#',
                  'd6.3 d6.3 f#6.2 b6.4 a6.4 | g#6.3 g#6.3 b6.2 e6.8 |'
                  'c#6.3 c#6.3 e6.2 a6.4 g#6.4 | f#6.3 f#6.3 a6.2 d6.8 |'
                  'd6.3 f#6.3 b6.2 d7.4 c#7.2 b6.2 | c#7.6 g#6.2 e#6.8 |'
                  'a6.3 g#6.3 f#6.2 c#6.8 | e#6.2 g#6.2 c#7.2 g#6.2 e#6.2 g#6.2 c#7.4',
                  lead=[('tp', -12, 1.0), ('vn', -12, 0.6)],
                  drums='16beat', bass='8oct', gtr='power', pad='sus', arp='up', stabs='sync')
        s.section('D | E | C#m | F#m | D | E | C# | C#',
                  'f#6.6 a6.2 d7.4 c#7.2 a6.2 | g#6.6 b6.2 e7.4 d7.2 b6.2 |'
                  'c#7.4 g#6.4 e6.4 g#6.4 | a6.6 g#6.2 f#6.8 |'
                  'f#6.6 a6.2 d7.4 e7.2 f#7.2 | e7.6 b6.2 g#6.4 b6.4 |'
                  'c#7.8 g#6.4 e#6.4 | g#6.2 e#6.2 c#6.2 e#6.2 g#6.2 c#7.2 e#7.4',
                  lead=[('vn', -12, 1.0), ('ld', -12, 1.0), ('ld2', 'third', 0.9)], harmony=-12,
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        turn()
    return s, intro, body, 4


# ---------------------------------------------------------------------------
# 15. Shadow Count -- G minor, syncopated riff, a four-bar climb into the chorus
# ---------------------------------------------------------------------------
def shadow_count():
    s = Song('Shadow Count', 180, 16, 'g a bb c d eb f',
             band(OVERDRIVE, gtr=(2, DIST, 88, 30), pad=(4, STRINGS, 86, 88)), seed=15)
    riff = ('g1.3 g1.3 bb1.2 g1.2 c2.2 r.2 d2.1 f2.1 |'
            'g1.3 g1.3 bb1.2 g1.2 eb2.2 d2.2 c2.1 bb1.1')
    rv = [('bass', 0, 1.0), ('gtr', 12, 0.95), ('gtr', 19, 0.8)]

    def intro():
        s.section('Gm | Gm', lines=[(riff, rv)], drums='hat', fill=False, crash=False)
        s.section('Gm | Gm', 'd6.16 | g6.8 a6.4 bb6.4',
                  lead=[('ld', -12, 1.0), ('vn', -12, 0.8)],
                  lines=[(riff, rv)], drums='16beat', pad='sus')

    def body():
        for extra in ([], [('vn', -12, 0.7)]):
          s.section('Gm | Gm | Gm | Gm',
                  'r.4 d6.2 g6.2 f6.3 d6.3 bb5.2 | c6.3 d6.3 bb5.2 g5.8 |'
                  'r.4 d6.2 g6.2 a6.3 g6.3 f6.2 | g6.3 f6.3 d6.2 d6.8',
                  lead=[('ld', -12, 1.0)] + extra,
                  lines=[(riff + '|' + riff, rv)], drums='16beat', pad='sus', fill=False)
          s.section('Eb | F | Gm | D',
                  'g6.2 bb6.4 g6.2 eb6.4 g6.4 | a6.2 c7.4 a6.2 f6.4 a6.4 |'
                  'bb6.3 a6.3 g6.2 d6.4 bb5.4 | a5.4 d6.4 f#6.4 a6.4',
                  lead=[('ld', -12, 1.0), ('tp', -12, 0.8)] + extra,
                  drums='dbeat', bass='16', gtr='chug', pad='kizami', stabs='change')
        s.section('Cm | D | Eb | F',
                  'c6.2 eb6.2 g6.4 c6.2 eb6.2 g6.4 | d6.2 f#6.2 a6.4 d6.2 f#6.2 a6.4 |'
                  'eb6.2 g6.2 bb6.4 eb6.2 g6.2 bb6.4 |'
                  'f6.2 a6.2 c7.4 a6.1 bb6.1 c7.1 d7.1 eb7.1 f7.1 g7.2',
                  lead=[('ld', -12, 1.0), ('vn', -12, 0.9), ('tp', -12, 0.8)],
                  drums='drive', bass='8oct', gtr='stab8', pad='stacc', stabs='sync', timp=True)
        s.section('Gm | Eb | F | Bb | Gm | Eb | F | D',
                  'd7.6 bb6.2 g6.4 bb6.4 | g6.6 bb6.2 eb7.4 d7.2 bb6.2 |'
                  'c7.6 a6.2 f6.4 a6.4 | d7.8 bb6.4 f6.4 |'
                  'd7.4 bb6.2 g6.2 bb6.2 d7.2 g7.4 | f7.6 eb7.2 bb6.8 |'
                  'c7.3 d7.3 eb7.2 f7.4 c7.4 | d7.8 a6.2 f#6.2 a6.2 d7.2',
                  lead=[('ld', -12, 1.0), ('ld2', 'third', 0.9), ('vn', -12, 0.6)], harmony=-12,
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        s.section('Gm | Gm', lines=[(riff, rv)], drums='16beat')
    return s, intro, body, 4


# ---------------------------------------------------------------------------
# 16. Beast of the Deep Wood -- B minor, galloping bass, 3+3+2 middle
# ---------------------------------------------------------------------------
def deep_wood_beast():
    s = Song('Beast of the Deep Wood', 198, 16, 'b c# d e f# g a', band(DIST, gtr=(2, DIST, 88, 30)), seed=16)

    def call():
        s.section('G A | Bm', 'b5.4 d6.4 c#6.4 e6.4 | f#6.16',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.9), ('tp', -12, 0.9)],
                  hits='x...x...x...x.x.', timp=True)

    def intro():
        s.section('Bm', drums='four', timp=True, fill=False)
        call()

    def body():
        for voices, pad in (([('ld', -12, 1.0)], 'sus'),
                            ([('ld', -12, 1.0), ('tp', -12, 0.8)], 'kizami')):
            s.section('Bm | Bm | G | A | Bm | Bm | G | F#',
                      'f#6.2 f#6.1 f#6.1 b6.4 a6.2 f#6.2 d6.4 | e6.2 f#6.2 d6.4 b5.8 |'
                      'g6.2 g6.1 g6.1 b6.4 a6.2 g6.2 d6.4 | e6.2 a6.2 c#7.4 a6.8 |'
                      'f#6.2 f#6.1 f#6.1 b6.4 c#7.2 d7.2 b6.4 | a6.2 b6.2 f#6.4 d6.8 |'
                      'g6.4 b6.4 d7.4 b6.2 g6.2 | f#6.4 a#6.4 c#7.6 f#6.2',
                      lead=voices, drums='dbeat', bass='gallop', gtr='chug', pad=pad,
                      stabs='change')
        s.section('Em | A | D | G | Em | F# | Bm | F#',
                  'e6.3 g6.3 b6.2 b6.8 | a6.3 g6.3 e6.2 c#6.8 |'
                  'd6.3 f#6.3 a6.2 a6.8 | g6.3 f#6.3 d6.2 b5.8 |'
                  'e6.3 g6.3 b6.2 e7.4 d7.4 | c#7.6 a#6.2 f#6.8 | b6.3 a6.3 f#6.2 d6.8 |'
                  'f#5.2 a#5.2 c#6.2 a#5.2 f#5.1 g#5.1 a#5.1 b5.1 c#6.1 d6.1 e6.1 f#6.1',
                  lead=[('vn', 0, 1.0), ('vn', -12, 0.7)],
                  drums='half', bass='8oct', gtr='power', pad='sus', arp='wave', timp=True)
        s.section('G | A | F#m | Bm | G | A | Bm | Bm',
                  'b6.6 g6.2 d6.2 g6.2 b6.4 | c#7.6 a6.2 e6.2 a6.2 c#7.4 |'
                  'a6.4 f#6.4 c#6.4 f#6.4 | b6.3 c#7.3 d7.2 b6.8 |'
                  'd7.6 b6.2 g6.2 b6.2 d7.4 | e7.6 c#7.2 a6.2 c#7.2 e7.4 |'
                  'f#7.8 d7.4 b6.4 | b6.12 r.4',
                  lead=[('ld', -12, 1.0), ('ld2', 'third', 0.9), ('vn', -12, 0.6)], harmony=-12,
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        call()
    return s, intro, body, 4


# ---------------------------------------------------------------------------
# 17. Astral Magus -- F minor, slow organ opening, chorus lifts to F major
# ---------------------------------------------------------------------------
def astral_magus():
    s = Song('Astral Magus', 188, 16, 'f g ab bb c db eb',
             band(TRUMPET, ld=(0, TRUMPET, 108, 54), ld2=(1, BRASS, 88, 80),
                  arp=(5, CHURCHORGAN, 70, 42), org=(12, CHURCHORGAN, 100, 60),
                  gtr=(2, DIST, 88, 30), pad=(4, STRINGS, 86, 88)), seed=17)

    def run():
        s.section('C',
                  'c5.1 d5.1 e5.1 f5.1 g5.1 ab5.1 bb5.1 c6.1 d6.1 e6.1 f6.1 g6.1 ab6.1 bb6.1 c7.2',
                  lead=[('vn', 0, 1.0), ('org', -12, 0.9), ('bass', -36, 1.0), ('gtr', -24, 0.9)],
                  drums='four', timp=True)

    def intro():
        s.section('Fm | Db | Bbm | C',
                  'c6.8 ab5.4 f5.4 | f6.8 db6.4 ab5.4 | db6.8 bb5.4 f5.4 | e5.4 g5.4 c6.4 e6.4',
                  lead=[('org', 0, 1.0), ('org', -12, 0.8)], pad='sus', bass='long',
                  fill=False, crash=False)
        run()

    def body():
        for voices, dr in (([('ld', -12, 1.0)], 'drive'),
                           ([('ld', -12, 1.0), ('vn', 0, 0.7)], 'dbeat')):
            s.section('Fm | Fm | Db | Eb | Fm | Fm | Db | C',
                      'c6.4 f6.4 ab6.6 g6.2 | f6.2 g6.2 ab6.2 g6.2 f6.4 c6.4 |'
                      'db6.4 f6.4 ab6.6 f6.2 | g6.2 ab6.2 bb6.2 ab6.2 g6.4 eb6.4 |'
                      'c6.4 f6.4 c7.6 bb6.2 | ab6.2 bb6.2 c7.2 bb6.2 ab6.4 f6.4 |'
                      'db7.4 ab6.4 f6.4 ab6.4 | g6.6 e6.2 c6.4 e6.2 g6.2',
                      lead=voices, drums=dr, bass='16', gtr='chug', pad='stacc', arp='wave',
                      stabs='change')
        s.section('Bbm | Eb | Ab | Db | Bbm | C | Fm | C',
                  'f6.6 db6.2 bb5.4 db6.4 | eb6.2 g6.2 bb6.4 g6.8 |'
                  'eb6.6 c6.2 ab5.4 c6.4 | db6.2 f6.2 ab6.4 f6.8 |'
                  'bb6.6 f6.2 db6.4 f6.4 | e6.2 g6.2 c7.4 bb6.4 g6.4 |'
                  'ab6.3 g6.3 f6.2 c6.8 | c6.2 e6.2 g6.2 bb6.2 c7.8',
                  lead=[('org', 0, 1.0), ('vn', 0, 0.7)],
                  drums='half', bass='8oct', gtr='power', pad='sus', timp=True)
        s.section('Db | Eb | Cm | Fm | Db | Eb | F | F',
                  'ab6.4 f6.2 db6.2 f6.2 ab6.2 db7.4 | bb6.4 g6.2 eb6.2 g6.2 bb6.2 eb7.4 |'
                  'c7.6 g6.2 eb6.4 g6.4 | ab6.3 bb6.3 c7.2 ab6.8 |'
                  'ab6.4 f6.2 db6.2 f6.2 ab6.2 db7.4 | eb7.4 bb6.2 g6.2 bb6.2 eb7.2 g7.4 |'
                  'f7.8 c7.4 a6.4 | c7.2 a6.2 f6.2 a6.2 c7.8',
                  lead=[('ld', -12, 1.0), ('ld2', -12, 0.85), ('vn', -12, 0.8)],
                  drums='double', bass='16', gtr='chug', pad='sus', arp='up', stabs='sync',
                  timp=True)
        run()
    return s, intro, body, 4


# ---------------------------------------------------------------------------
# 18. Lords Assembled -- D minor, the fastest; the chorus breaks into D major
# ---------------------------------------------------------------------------
def lords_assembled():
    s = Song('Lords Assembled', 204, 16, 'd e f g a bb c', band(DIST, gtr=(2, DIST, 90, 30)), seed=18)

    def run():
        s.section('Dm | A',
                  'd5.1 e5.1 f5.1 g5.1 a5.1 g5.1 f5.1 g5.1 a5.1 bb5.1 c6.1 d6.1 e6.1 d6.1 c6.1 d6.1 |'
                  'e6.1 c#6.1 a5.1 c#6.1 e6.1 g6.1 e6.1 c#6.1 a5.1 c#6.1 e6.1 g6.1 a6.2 a6.2',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.85), ('bass', -36, 1.0), ('arp', 0, 0.8)],
                  drums='four', pad='sus', timp=True)

    def intro():
        s.section('Dm | Bb C', 'd6.6 d6.2 f6.4 a6.4 | bb6.6 a6.2 g6.4 e6.4',
                  lead=[('ld', -12, 1.0), ('vn', 0, 0.9), ('tp', -12, 0.9)],
                  hits='x.....x.x...x...', timp=True, fill=False)
        run()

    a = ('a5.2 d6.2 f6.2 a6.6 g6.2 f6.2 | e6.2 g6.2 c7.4 g6.4 e6.4 |'
         'd6.2 f6.2 bb6.6 a6.2 g6.2 f6.2 | e6.6 c#6.2 a5.8 |'
         'a5.2 d6.2 f6.2 a6.6 bb6.2 c7.2 | c7.2 g6.2 e6.4 g6.4 c7.4 |'
         'd7.4 bb6.4 c#7.4 a6.4 | d7.10 r.2 a6.2 d7.2')
    a_ch = 'Dm | C | Bb | A | Dm | C | Bb A | Dm'

    def body():
        s.section(a_ch, a, lead=[('ld', -12, 1.0)],
                  drums='dbeat', bass='16', gtr='chug', pad='sus')
        s.section(a_ch, a, lead=[('ld', -12, 1.0), ('vn', 0, 0.7)],
                  drums='dbeat', bass='16', gtr='chug', pad='kizami', stabs='change')
        s.section('Gm | C | F | Bb | Gm | A | Dm | A',
                  'bb5.4 d6.2 g6.6 f6.2 d6.2 | e6.4 g6.2 c7.6 bb6.2 g6.2 |'
                  'a6.4 f6.2 c6.6 f6.2 a6.2 | bb6.8 f6.4 d6.4 |'
                  'g6.4 bb6.2 d7.6 c7.2 bb6.2 | a6.4 c#7.4 e7.4 c#7.4 |'
                  'd7.3 c7.3 a6.2 f6.8 | e6.2 a6.2 c#7.2 e7.2 a6.1 b6.1 c#7.1 d7.1 e7.4',
                  lead=[('tp', -12, 1.0), ('vn', -12, 0.7)],
                  drums='drive', bass='gallop', gtr='power', pad='sus', arp='wave', timp=True)
        s.section('G A | F#m Bm | G A | D | G A | F#m Bm | Em A | D',
                  'b6.4 g6.4 c#7.4 a6.4 | a6.6 f#6.2 d7.6 b6.2 |'
                  'b6.4 d7.4 e7.4 c#7.4 | d7.8 a6.4 f#6.4 |'
                  'b6.4 g6.4 c#7.4 e7.4 | f#7.6 c#7.2 d7.6 b6.2 |'
                  'g6.2 b6.2 e7.4 c#7.2 e7.2 a7.4 | d7.12 r.4',
                  lead=[('ld', -12, 1.0), ('vn', -12, 0.9), ('tp', -12, 0.85)],
                  drums='double', bass='16', gtr='chug', pad='sus', stabs='sync', timp=True)
        run()
    return s, intro, body, 4


SONGS = [
    ('13_thunder_margrave', thunder_margrave),
    ('14_glacial_sorceress', glacial_sorceress),
    ('15_shadow_count', shadow_count),
    ('16_beast_of_the_deep_wood', deep_wood_beast),
    ('17_astral_magus', astral_magus),
    ('18_lords_assembled', lords_assembled),
]
