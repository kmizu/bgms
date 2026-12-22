"""4曲で使い回すグルーヴ集."""

DRIVE = dict(K='X..x..x.X.x...x./X..x..x.X.xx..x.', S='....X..o.o..X..o/....X..o.o..X.oo', H='x.x.x.x.x.x.x.x.')
DRIVE_OPEN = dict(K='X.xx..x.X.xx..x.', S='....X..o....X..o', O='x...x...x...x...', P='..x...x...x...x.')
RIDE = dict(K='X..x..x.X.x...x.', S='....X..o.o..X...', R='x.x.x.x.x.x.x.x.', B='x...x...x...x...')
GALLOP = dict(K='X.xxX.xxX.xxX.xx', S='....X.......X...', H='x...x...x...x...')
FLOOR = dict(K='X...X...X...X...', S='....X..o....X.o.', O='..x...x...x...x.', H='x..xx..xx..xx..x')
TWOBEAT = dict(K='X...X...X...X.x.', S='..X...X...X...X.', H='x.x.x.x.x.x.x.x.')
DOUBLE = dict(K='X.x.X.x.X.x.X.x./X.x.X.x.X.xxXxxx', S='....X.......X...', R='x...x...x...x...')
BLAST = dict(K='XxxxXxxxXxxxXxxx', S='....X.......X...', C='X...............', R='x...x...x...x...')
HALF = dict(K='X.....x...x.....', S='........X.......', R='x...x...x...x...')
TOMS = dict(K='X.....x.X.....x.', **{'4': '..x..x....x..x..', '3': '....x.......x...', '5': 'X.......X.......'})
BUILD = 'S...S...S...S...', 'S.S.S.S.S.S.S.S.', 'SSSSSSSS========'


def groove(sec, g, bars=None, v=.88, **over):
    return sec.drums(bars, v, **{**g, **over})


def st(t):
    """すべての音にパワーコード印(*)を付ける."""
    return ' '.join(x + '*' if x[0] not in 'r|' else x for x in t.replace('|', ' | ').split())
