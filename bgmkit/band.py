"""編成表: トラック名 → 音源レイヤー・定位・音量(LUFS)・EQ・センド."""

# sf: (bank, program, gain_db, pan, 先読みsec, detune_cent, transpose)
V1, V2, VA, CE, BA = (20, 48), (25, 48), (30, 48), (40, 48), (50, 48)


def T(sf=(), gen=None, lufs=-22, pan=0, hall=.2, plate=0, delay=0, eq=(), hp=120, comp=None, expr=None,
      group='orch', human=(.005, .05), wide=1.0, saw=None):
    return dict(sf=sf, gen=gen, lufs=lufs, pan=pan, hall=hall, plate=plate, delay=delay, eq=eq, hp=hp, comp=comp,
                expr=expr, group=group, human=human, wide=wide, saw=saw)


BAND = {
    # ---- 主旋律 ----
    'tpt': T([(0, 56, 0, .08, 0, 0, 0), (8, 61, -9, -.25, -.01, 6, 0), (0, 61, -11, .35, -.01, -5, 0)], lufs=-18.2, hall=.20, plate=.14,
             delay=.10, eq=(('peak', 1500, 1.5, .8), ('peak', 3200, 2, .9), ('peak', 420, -2, 1)), hp=190, comp=(-22, 3), expr='solo', group='lead'),
    'tpt2': T([(0, 56, 0, -.3, 0, -5, 0), (0, 61, -9, -.4, -.01, 0, 0)], lufs=-23, hall=.26, plate=.1, hp=190, expr='solo', group='lead'),
    'vln': T([(0, 40, 0, -.12, -.012, 0, 0), (*V1, 0, -.35, -.055, 0, 0), (*V2, -2, .3, -.045, 5, 0), (0, 48, -4, 0, -.03, 0, 0)], lufs=-19, hall=.27,
             plate=.08, delay=.06, eq=(('peak', 2600, 1.5, .8), ('high', 9000, 2, .7), ('peak', 500, -2, .8)), hp=230, comp=(-24, 2.5), expr='solo',
             group='lead', saw=(-15, dict(voices=5, detune=9, cutoff=5200, a=.02, r=.06))),
    'vln2': T([(*V2, 0, .35, -.05, 0, 0), (0, 48, -3, .1, -.03, 4, 0)], lufs=-23.5, hall=.3, hp=220, expr='solo', group='lead'),
    'svln': T([(0, 40, 0, -.05, -.015, 0, 0), (0, 110, -12, .1, -.01, 4, 0)], lufs=-17.6, hall=.2, plate=.25, delay=.2,
              eq=(('peak', 1200, -2, 1), ('peak', 3300, 2, .9), ('high', 9000, 2, .7)), hp=230, comp=(-22, 3), expr='solo', group='lead',
              saw=(-17, dict(voices=2, detune=6, cutoff=4800, a=.02, r=.05))),
    'lgtr': T(gen='lead', lufs=-17.0, pan=.05, hall=.06, plate=.2, delay=.24, eq=(('peak', 1400, 1.5, .8), ('high', 6000, -1.5, .7)), hp=190,
              comp=(-20, 3), group='lead', human=(.004, .05)),
    'lgtr2': T(gen='lead', lufs=-21, pan=-.35, hall=.06, plate=.2, delay=.18, hp=190, comp=(-20, 3), group='lead', human=(.006, .05)),
    # ---- 金管・木管 ----
    'hrn': T([(0, 60, 0, -.25, -.012, 0, 0), (0, 57, -7, -.1, 0, 4, 0)], lufs=-21.5, hall=.34, eq=(('peak', 1100, 2, .8), ('peak', 300, -1.5, 1)), hp=110,
             expr='solo'),
    'tbn': T([(0, 57, 0, .25, 0, 0, 0), (0, 58, -5, .1, 0, 0, 0), (0, 61, -7, .3, -.01, 0, 0)], lufs=-21.5, hall=.26, eq=(('peak', 1500, 2, .8),), hp=70,
             expr='solo'),
    'stab': T([(0, 61, 0, .2, -.012, 0, 0), (0, 56, -5, .4, 0, 5, 0), (0, 57, -4, -.3, 0, -4, 0)], lufs=-22, hall=.25,
              eq=(('peak', 2500, 2, .8),), hp=140, group='orch'),
    'hit': T([(0, 55, 0, 0, 0, 0, 0)], lufs=-21, hall=.3, hp=70, group='perc'),
    'flute': T([(0, 73, 0, -.2, 0, 0, 0), (0, 72, -9, .1, 0, 0, 12)], lufs=-23, hall=.35, hp=250, expr='solo', group='lead'),
    # ---- 弦 ----
    'ost': T([(*V1, 0, -.5, -.05, 0, 0), (*V2, -1, .4, -.045, 5, 0), (0, 48, -2, .1, -.03, 0, 0), (0, 45, -5, -.1, -.012, 0, 0)], lufs=-23.5, hall=.2,
             eq=(('peak', 2800, 3, .8), ('peak', 450, -3, .8)), hp=230, wide=1.25, group='bed',
             saw=(-11, dict(voices=3, detune=10, cutoff=5600, a=.003, r=.03, pluck=.07))),
    'ostl': T([(*VA, 0, .3, -.05, 0, 0), (*CE, 0, .45, -.05, 0, 0), (0, 48, -3, -.2, -.03, 0, 0), (0, 45, -6, .1, -.012, 0, 0)], lufs=-23.5, hall=.18,
              eq=(('peak', 1800, 3, .8), ('peak', 300, -2, .8)), hp=130, wide=1.2, group='bed',
              saw=(-11, dict(voices=3, detune=10, cutoff=3800, a=.003, r=.03, pluck=.07))),
    'pad': T([(20, 49, 0, -.4, -.1, 0, 0), (30, 49, 0, .2, -.1, 0, 0), (40, 49, -1, .5, -.1, 0, 0), (8, 48, -4, 0, -.05, 0, 0)], lufs=-26, hall=.35,
             eq=(('peak', 350, -2, .8),), hp=170, wide=1.35, expr='swell', group='bed'),
    'trem': T([(0, 44, 0, 0, -.03, 0, 0), (20, 44, -2, -.4, -.03, 0, 0)], lufs=-24, hall=.3, hp=180, expr='swell', group='bed'),
    'runs': T([(*V1, 0, -.3, -.05, 0, 0), (0, 48, 0, .25, -.03, 0, 0), (0, 72, -10, .1, 0, 0, 0)], lufs=-22, hall=.3, eq=(('peak', 3000, 3, .8),), hp=230,
              saw=(-10, dict(voices=3, detune=9, cutoff=6000, a=.003, r=.04, pluck=.1))),
    'cb': T([(*BA, 0, .3, -.05, 0, 0), (*CE, -2, .3, -.05, 0, 0)], lufs=-24, hall=.14, hp=38, group='bass'),
    # ---- 声・鍵盤・撥弦 ----
    'choir': T([(0, 52, 0, -.2, -.05, 0, 0), (0, 53, -4, .3, -.03, 6, 0), (0, 52, -4, .4, -.06, -7, 0)], lufs=-23.5, hall=.42,
               eq=(('peak', 2600, 2.5, .8), ('peak', 350, -2, .8)), hp=160, wide=1.4, expr='swell'),
    'pipe': T([(0, 19, 0, 0, -.015, 0, 0), (8, 19, -3, 0, -.015, 5, 0)], lufs=-22, hall=.4, eq=(('peak', 300, -2, .8), ('peak', 3000, 2, .8)), hp=55, wide=1.2),
    'orgs': T(gen='organ', lufs=-15.8, hall=.08, plate=.16, delay=.1, hp=180, eq=(('peak', 1300, 1.5, .8),), group='lead', human=(.004, .05)),
    'org': T(gen='organ', lufs=-22.5, hall=.1, plate=.1, hp=140, group='band', human=(.006, .05)),
    'piano': T([(0, 1, 0, 0, 0, 0, 0)], lufs=-23.5, hall=.16, plate=.08, eq=(('peak', 2800, 3, .8), ('peak', 300, -3, .8)), hp=110, comp=(-24, 3), group='band'),
    'pianos': T([(0, 1, 0, 0, 0, 0, 0), (0, 2, -8, .15, 0, 4, 0)], lufs=-17.5, hall=.14, plate=.14, delay=.06, eq=(('peak', 2800, 3, .8), ('peak', 300, -3, .8)), hp=110,
                comp=(-22, 3), group='lead', human=(.004, .05)),
    'harpsi': T([(8, 6, 0, .3, 0, 0, 0), (0, 6, -2, -.2, 0, 0, 0)], lufs=-25, hall=.2, hp=200, group='band'),
    'harp': T([(0, 46, 0, -.35, 0, 0, 0)], lufs=-25, hall=.35, hp=120),
    'bell': T([(0, 14, 0, .2, 0, 0, 0), (8, 14, -5, -.2, 0, 0, 0)], lufs=-25, hall=.45, hp=150, group='perc'),
    'syn': T(gen='pluck', lufs=-26, hall=.08, plate=.12, delay=.2, hp=300, wide=1.3, group='bed', human=(.0, .05)),
    # ---- 打楽器・低音・リズムギター ----
    'timp': T([(0, 47, 0, -.1, 0, 0, 0)], lufs=-23, hall=.3, hp=45, group='perc'),
    'taiko': T([(0, 116, 0, .1, 0, 0, 0), (8, 116, 0, -.1, 0, 0, 0)], lufs=-22.5, hall=.25, hp=40, group='perc'),
    'rev': T(gen='riser', lufs=-27, hall=.1, hp=400, group='perc', human=(0, 0)),
    'rgtr': T(gen='power', lufs=-19.6, hall=.02, plate=.03, eq=(('low', 160, 2, .7), ('peak', 380, -1, .9), ('high', 4200, -2.5, .7)), hp=75, group='gtr', human=(.0, .03)),
    'bass': T(gen='bass', lufs=-17.6, hall=0, hp=34, comp=(-20, 5), eq=(('low', 95, 5.5, .7), ('peak', 260, -2, .9), ('high', 2500, -3.5, .7)), group='bass',
              human=(.003, .03)),
    'slap': T([(0, 36, 0, 0, 0, 0, 0), (0, 33, -3, 0, 0, 0, 0)], lufs=-18.8, hall=.02, hp=36, comp=(-22, 5),
              eq=(('low', 95, 4, .7), ('peak', 300, -2.5, .9), ('peak', 2600, 3, .8)), group='bass', human=(.003, .04)),
    'drums': T(gen='drums', lufs=-15.8, hall=.05, plate=0, group='drums', human=(.0025, .05)),
}

GM_EXPORT = {'lgtr': 30, 'lgtr2': 30, 'rgtr': 30, 'bass': 34, 'org': 18, 'orgs': 18, 'syn': 81, 'rev': 119}
