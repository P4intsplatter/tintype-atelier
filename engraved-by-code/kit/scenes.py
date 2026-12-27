"""scenes.py: the reusable scene types. Each draws its land, buildings and props and returns the lead lines (in 3D) for the art check.
Options come from the town file ("options"); anything left out uses the default written here. All buildings differ, near ones first."""
import numpy as np
import kit as K
from kit import *
import more as MORE
import more2 as M2
import more3 as M3
import more4 as M4
import more5 as M5
import more6 as M6
import more7 as M7
import more8 as M8

# camera per type: horizon y, eye height (m), vanishing point x. Slots: where the front people stand (X, Z in metres)
CAMERA = {'street': (235, 3.4, 930), 'gulch': (235, 3.4, 930), 'fort': (235, 3.4, 930), 'plaza': (235, 3.4, 930), 'depot': (235, 3.4, 930), 'logging': (235, 3.4, 930), 'range': (235, 3.4, 930), 'orchard': (235, 3.4, 930), 'lumberyard': (235, 3.4, 930), 'ford': (235, 3.4, 930), 'harvest': (235, 3.4, 930), 'tideflat': (235, 3.4, 930), 'acequia': (235, 3.4, 930), 'bluff_ford': (235, 3.4, 930), 'falls': (235, 3.4, 930), 'fish_wharf': (250, 3.1, 560), 'ravine': (215, 9.0, 930), 'wharf': (250, 3.1, 560), 'redwood_wharf': (250, 3.1, 560), 'railhead': (250, 3.1, 560), 'grain_wharf': (250, 3.1, 560), 'levee': (250, 3.1, 560), 'wharfboat': (250, 3.1, 560), 'bridge_landing': (235, 3.4, 930), 'freight_road': (235, 3.4, 930), 'orange_grove': (235, 3.4, 930), 'prairie_bridge': (235, 3.4, 930), 'cattle_pens': (235, 3.4, 930), 'mill_road': (235, 3.4, 930), 'coal_yard': (235, 3.4, 930), 'old_post': (235, 3.4, 930), 'rail_shops': (235, 3.4, 930), 'mill_cove': (235, 3.4, 930), 'ore_road': (235, 3.4, 930), 'threshing': (235, 3.4, 930), 'rope_ferry': (235, 3.4, 930)}
SLOTS = {'street': dict(main=(-5.7, 17.5), main2=(-4.1, 17.9), side=(1.35, 18.0)), 'gulch': dict(main=(-6.45, 17.5), main2=(-3.55, 17.9), side=(1.35, 18.0)), 'fort': dict(main=(-5.6, 17.5), main2=(-4.1, 17.9), side=(1.5, 18.0)),
         'plaza': dict(main=(-5.7, 17.5), main2=(-4.1, 17.9), side=(1.4, 18.0)), 'depot': dict(main=(-6.6, 17.5), main2=(-5.3, 17.9), side=(-.2, 18.0)), 'logging': dict(main=(-5.6, 17.5), main2=(-4.0, 17.9), side=(1.4, 18.0)), 'wharf': dict(main=(0, 16.8), main2=(1.5, 17.2), side=(7.44, 18.4)),
         'range': dict(main=(-5.7, 17.5), main2=(-4.1, 17.9), side=(3.4, 18.4)), 'orchard': dict(main=(-6.1, 17.5), main2=(-3.4, 17.9), side=(4.4, 18.6)), 'lumberyard': dict(main=(-5.4, 17.5), main2=(-3.4, 17.9), side=(2.4, 18.4)),
         'ford': dict(main=(-5.4, 17.5), main2=(-8.0, 17.9), side=(3.4, 18.4)), 'harvest': dict(main=(-6.6, 17.5), main2=(-4.2, 17.9), side=(3.4, 18.4)), 'tideflat': dict(main=(-6.2, 17.5), main2=(-3.2, 17.9), side=(3.4, 18.4)), 'acequia': dict(main=(-6.2, 17.5), main2=(-4, 17.9), side=(5.1, 18.4)), 'bluff_ford': dict(main=(-6.6, 17.5), main2=(-3.2, 17.9), side=(3.4, 18.4)),
         'falls': dict(main=(-5.7, 17.9), main2=(-1.6, 22.), side=(5.5, 18.8)), 'fish_wharf': dict(main=(-.9, 17.2), main2=(2.1, 17.6), side=(5, 18.4)), 'ravine': dict(main=(-4.6, 17.5), main2=(-8.1, 17.9), side=(3.4, 18.4))}

SLOTS.update(M6.SLOTS); SLOTS.update(M7.SLOTS); SLOTS.update(M8.SLOTS)


def top(o):
    """the long straight top edge of the nearest building on the right"""
    k = o.get('right', ['saloon'])[0]; w, q = K.KINDS.get(k, (8.4, {})); h = q.get('ff', q.get('h', 3.5)); return ('top of the near building', (6.3, h, 19.6), (6.3, h, 19.4 + w - .2))


def salt_lake(o):
    """a very wide straight street: garden wall, ditch and poplars on the left, the turtle-back Tabernacle over low blocks on the right, a mountain wall behind"""
    terrain(street_x=1.2, far='flat'); MORE.ridge(o['ridge'], .10, 640); M3.tabernacle(*o.get('tabernacle', (21, 165, 60, 23)))
    M3.garden_wall(-9.8, 27, 25); house(-14.6, 58, -90, 8, 8, 3.2, 1.9, [(1, 1, 2, 2.4), (3.4, .15, 4.4, 2.3, 'door'), (5.8, 1, 6.8, 2.4)], [(2, 1, 3, 2.3), (5, 1, 6, 2.3)], style='canvas', roof='shingle', chimney=(.5, .4, 'stack'), smoke=1.2, tone=(.20, .30)); row(['gable', 'farm', 'store'], -1, x=10.5, z=74)
    M3.ditch(-4.8, 12.5, 120, 1.3)
    for i, (z, h) in enumerate([(33, 8.6), (41, 9.6), (50, 9.0), (61, 10.6), (75, 10.0), (93, 11.2)]): M3.poplar(-6.6, z, h, 30 + i)
    for i, (x, z, h) in enumerate([(-16.5, 40, 4.6), (-20, 47, 5.2), (-14.5, 49, 4.4)]): M3.apple_tree(x, z, h, 70 + i, False)
    row(o.get('right', ['farm', 'adobe', 'gable', 'store']), 1, x=10.2, z=25)
    return [('foot of the garden wall', (-9.8, 0, 27.2), (-9.8, 0, 51)), ('left edge of the ditch', (-5.45, 0, 14), (-5.45, 0, 40)), ('right wheel rut', (2.6, 0, 14), (2.6, 0, 40))]


def sheep_range(o):
    """open high plains: a scattered flock, a stone roundhouse and a long mill with one tall stack far off, a low mountain line"""
    terrain(far='flat'); MORE.ridge(o['ridge'], .10, 640); M3.roundhouse(*o.get('roundhouse', (-1, 92))); MORE.long_house(61, 116, 62, 17, 7.5, 3.6, [(1.6 + 5.2 * i, 1.4, 3.9 + 5.2 * i, 5.0) for i in range(12)], (), .30, .44, (), 'u'); M3.brick_stack(41, 114, 19)
    for i in range(34): Z = float(np.exp(R.uniform(np.log(13), np.log(48)))); tuft(R.uniform(-.62, .5) * Z, Z, R.uniform(.12, .30), 700 + i)
    for i, (X, Z, k) in enumerate(o['flock']): M3.sheep(X, Z, k, 10 + i)
    if o.get('dog'): M3.dog(*o['dog'])
    return [('left wheel rut', (3.9, 0, 14), (3.9, 0, 60)), ('right wheel rut', (5.4, 0, 14), (5.4, 0, 60))] if o.get('ruts') else [('foot of the flock', (-9, 0, 20), (-9, 0, 60))]


def orchard(o):
    """rows of small apple trees on the left, an open ditch with a sluice gate, a frame farmhouse on the right under dry round hills"""
    terrain(far='flat'); MORE.ridge(o['ridge'], .08, 640); M3.cottonwoods(118, -36, 52, 11)
    for i, (X, Z, h) in enumerate(o['trees']): M3.apple_tree(X, Z, h, 5 + i, Z < 45)
    M3.ditch(*o.get('ditch', (.9, 12.5, 100, 1.3)), gate=o.get('gate', 25)); row(o.get('right', ['farm', 'gap', 'cabin']), 1, x=8.4, z=23)
    for i in range(26): Z = float(np.exp(R.uniform(np.log(13), np.log(40)))); tuft(R.uniform(-.55, .1) * Z, Z, R.uniform(.14, .34), 700 + i)
    return [('foot of the farmhouse', (8.6, 0, 23.2), (8.6, 0, 31))]


def lumberyard(o):
    """a yard where a V flume comes down out of the hills: long stacks of sawn lumber on the right, standing rail cars far off, mountains behind"""
    terrain(left=o.get('left_slope', (40, .045)), far='flat'); MORE.ridge(o['ridge'], .10, 640); timber(sides=(-1,), n=26, z0=120, z1=320, keep=44); MORE.freight_cars(-3, 96, ('flat', 'box', 'flat', 'box'))
    for X, Z, n in o.get('stacks', [(6.0, 22, 7), (6.2, 28.5, 8), (6.0, 35, 6), (6.3, 42, 8), (6.0, 49, 7), (10.4, 29, 9), (10.4, 40, 8)]): lumber(X, Z, n)
    M3.flume(*[tuple(a) for a in o.get('flume', ((-52., 19., 150.), (-3.1, 1.55, 19.2)))]); M3.cordwood(*o.get('cordwood', (3.7, 18.9)))
    return [('foot of the lumber', (4.7, 0, 22), (4.7, 0, 40))]


def san_antonio(o):
    """a wide dry plaza: limestone houses along the right, the unfinished church front across the far side, a market awning"""
    terrain(far='flat'); M3.cathedral(*o.get('cathedral', (1.5, 112))); row(o.get('right', ['lime1', 'lime2', 'adobe', 'lime1', 'lime2', 'adobe']), 1, x=8.6, z=22); row(o.get('left', ['lime1', 'adobe', 'lime2']), -1, x=24, z=74); MORE.store_front(['lime1', 'gable', 'lime2'], -42, 112)
    for a in o.get('stands', [(4.6, 19.6)]): M3.market_stand(*a)
    for i, a in enumerate(o.get('shade_trees', [])): MORE.leafy(*a, 20 + i)
    return [('foot of the houses', (8.7, 0, 22.2), (8.7, 0, 50))]


def ford(o):
    """a wide shallow desert river with sand bars on the left, a walled vineyard in the middle, a small flat-roofed adobe house on the right, bare jagged mountains with a pass"""
    terrain(far='flat'); MORE.ridge(o['ridge'], .16, 640); M4.shallow(K.curve(*o.get('left_bank', ([12, 24, 40, 80, 200], [-21, -23, -34, -64, -110]))), K.curve(*o.get('right_bank', ([12, 17.5, 24, 40, 80, 200], [-1.2, -2.4, -3.8, -9, -26, -64]))))
    for i, a in enumerate(o.get('willows', [])): M4.willow(*a, 10 + i)
    if o.get('wall'): M4.mud_wall(*o['wall'])
    if o.get('vines'): M4.vines(*o['vines'])
    for a in o.get('adobes', []): K.adobe(*a)
    x, z, L = o['adobes'][0][1:4]; return [('foot of the house', (x, -.18, z + .2), (x, -.18, z + L - .2))]


def harvest(o):
    """dead level prairie under a huge sky: wheat stubble and shocks, a railroad with telegraph poles on the right, a low tree line far on the left"""
    terrain(far='flat'); M4.stubble()
    for i, a in enumerate(o.get('clouds', [])): M4.cloud(*a, 20 + i)
    r = np.random.default_rng(3); [MORE.leafy(X, 300 + r.uniform(-20, 30), r.uniform(5, 9), 60 + i, .5) for i, X in enumerate(np.linspace(*o.get('tree_line', (-240, -52, 46))))]
    M4.shock_rows(o['rows']); rails(5.6, z0=13.); M4.poles(8.9, o.get('poles', [31, 50, 80, 125])); K.boxcar(o.get('car', 46), 8.6, 2.7, .42, 'door', x0=4.25); MORE.long_house(*o.get('shed', (-3, 100, 15, 8, 3.4, 2.4)), [(5.2, .1, 8.6, 2.9, 'door'), (11, 1.2, 12.2, 2.3)], (), .18, .42)
    return [('left rail', (4.85, .12, 14), (4.85, .12, 40)), ('right rail', (6.35, .12, 14), (6.35, .12, 40))]


def tideflat(o):
    """a tidal mudflat with shallow pools, a long pier on thin piles, a wooded hill on the right with a white hall in a clearing"""
    terrain(right=o.get('right', (19, .115)), far='flat'); M4.shallow(lambda z: 0 * z - 1e4, lambda z: np.minimum(K.XR(z) - 2, 1e3) * sstep(60, 90, z) - 900 * (1 - sstep(60, 90, z)), 9, 1e4); M4.shallow(lambda z: 0 * z - 1e4, lambda z: K.XR(z) - 5 - 2 * nz(0 * z + 3, z, 20), o.get('pools', -.62), 74, 10, .17); K.add(900, lambda: K.bluffs(17, True, -60, 1000))
    M4.pier(*o.get('pier', ())); M4.capitol(*o.get('capitol', (33, 108))); M4.firs(o.get('firs', 70), tuple(map(tuple, o.get('clear', [(1200, 1420, 112)]))))
    for a in o.get('houses', []): M2.hill_house(*a)
    for i, a in enumerate(o.get('stumps', [])): stump(*a, i + 2)
    M4.shells(); return [('deck of the pier', (13, 4.4, 104), (-36, 4.4, 72))] if o.get('pier_lead') else []


def coach_stop(o):
    """the end of a railroad: depot and platform on the right, the track stopping at a timber bumper, a four-horse stagecoach in front, open oak country on the left"""
    terrain(left=o.get('left_slope', (46, .05)), far='flat'); MORE.ridge(o['ridge'], .10, 640); K.rails(5.0, z0=29.4); M4.bumper(5.0, 29); [boxcar(o.get('cars_from', 50) + 10 * i, 8.6, 2.7, (.44, .28)[i % 2], ('door', 'win')[i % 2], x0=3.65) for i in range(o.get('cars', 2))]
    K.depot(9.6, 31, 17); M4.coach(*o.get('coach', (-4.4, 19.6, 1)))
    for i, a in enumerate(o.get('oaks', [])): M4.oak(*a, 30 + i)
    return [('edge of the platform', (6.2, .55, 27), (6.2, .55, 46)), ('eaves of the depot', (9.6, 4.0, 31), (9.6, 4.0, 48)), ('right rail', (5.75, .12, 30), (5.75, .12, 70))]


def virginia(o):
    """a quiet old mining street: a low stone store and log false fronts on the right, a log printing house facing us across the way, humps of washed gravel on the left, round bare hills"""
    terrain(left=o.get('left_slope', (17, .075)), right=o.get('right_slope', (19, .07)), street_x=1.2, far='hills'); zr = o.get('right_from', 20.); row(o['right'], 1, z=zr); row(o.get('left', []), -1, x=8.4, z=o.get('left_from', 62)); M4.print_shop(*o.get('print', (-12.5, 47)))
    for i, a in enumerate(o.get('tailings', [])): M4.tailings(*a, i + 1)
    for a in o.get('cabins', []): M2.hill_house(*a)
    for i in range(26): Z = float(np.exp(R.uniform(np.log(13), np.log(50)))); tuft(-R.uniform(.12, .62) * Z, Z, R.uniform(.14, .34), 700 + i)
    w, q = K.KINDS[o['right'][0]]; return [('top of the near building', (6.3, q['ff'], zr + .2), (6.3, q['ff'], zr + w - .2)), ('porch base', (4.6, .15, zr), (4.6, .15, zr + w))]


def street(o):
    """a wide dirt street with a full row on the right and a farther row on the left. Options: right, left, far, trees, props"""
    if o.get('salt_lake'): return salt_lake(o)
    if o.get('virginia'): return virginia(o)
    terrain(left=o.get('left_slope'), right=o.get('right_slope'), street_x=0.6, far=o.get('far', 'flat'))
    row(o.get('right', ['saloon', 'store', 'hotel', 'gable', 'livery', 'tent', 'store', 'frame3']), 1); row(o.get('left', ['gable', 'store', 'livery', 'hotel', 'cabin', 'store']), -1, x=9.4, z=o.get('left_from', 33))
    if o.get('depot'): MORE.depot_far(*o['depot'])
    if o.get('cars'): MORE.freight_cars(*o['cars'])
    if o.get('trees'): timber(n=o['trees'], keep=24)
    if o.get('ridge'): MORE.ridge(o['ridge'])
    for a in o.get('hitch', []): add(a[1], lambda a=a: MORE.rail(*a))
    if o.get('far') == 'hills': far_timber(60)
    return [top(o), ('porch base', (4.6, .15, 19.4), (4.6, .15, 27.5))] + ([('foot of the left row', (-9.4, .1, 34), (-9.4, .1, 62))] if o.get('left', True) else [])


def helena(o):
    """a dry gulch: bare hillside with a braced fire tower and cabins on the left, masonry stores on the right, the valley opening beyond"""
    terrain(left=(9.6, .10), right=(17, .07), street_x=1.6, far='flat'); MORE.ridge([(300, 30), (480, 46), (640, 66), (760, 58), (880, 78), (1000, 60), (1120, 72), (1300, 44), (1560, 30)])
    M2.fire_tower(*o.get('tower', (-36, 80)))
    for a in o.get('cabins', []): M2.hill_house(*a)
    for a in [(-11.8, 24.0, .36, .55, 3), (-19, 37, .4, .7, 7)]: stump(*a)
    for i in range(22): Z = float(np.exp(R.uniform(np.log(13), np.log(46)))); tuft(float(K.XL(Z)) - R.uniform(-1.5, 6), Z, R.uniform(.14, .34), 700 + i)
    for i in range(16): Z = float(np.exp(R.uniform(np.log(14), np.log(50)))); stone(float(K.XL(Z)) - R.uniform(-1, 7), Z, R.uniform(.10, .30), 100 + i)
    zr = o.get('right_from', 23.); row(o['right'], 1, z=zr); row(o.get('left', []), -1, x=7.4, z=o.get('left_from', 40)); w, q = K.KINDS[o['right'][0]]
    return [('top of the near building', (6.3, q['ff'], zr + .2), (6.3, q['ff'], zr + w - .2)), ('porch base', (4.6, .15, zr), (4.6, .15, zr + w))]


def gulch(o):
    """a steep cut-over slope on the left, a creek with a sluice, a street with one row on the right. Options: right, far, dead, sluice"""
    if o.get('helena'): return helena(o)
    terrain(left=(10.2, o.get('steep', .118)), right=(15.5, .078), creek_x=-1.8, street_x=2.4, far=o.get('far', 'hills'))
    timber(n=48, dead=o.get('dead', .38)); far_timber(100)
    for a in [(-10.4, 16.4, .40, .60, 1), (-13.6, 24.0, .36, .6, 3), (-22, 40, .4, .8, 7)]: stump(*a)
    for i in range(60):
        Z = float(np.exp(R.uniform(np.log(12.5), np.log(44)))); sd = R.choice([-1, 1]); stone(float(K.creek(Z)) + sd * (1.45 + abs(R.normal(0, .35))), Z, R.uniform(.07, .24), 100 + i)
    for i in range(26): Z = float(np.exp(R.uniform(np.log(13), np.log(40)))); tuft(float(K.XL(Z)) - R.uniform(-.8, 5), Z, R.uniform(.16, .42), 700 + i)
    row(o.get('right', ['saloon', 'cabin', 'hotel', 'gable', 'store', 'tent', 'frame3', 'gable']), 1); row(o.get('left', ['tent', 'gap', 'cabin', 'store', 'tent', 'gable', 'store']), -1, x=7.8, z=35)
    if o.get('sluice', True): add(16.6, sluice)
    leads = [top(o), ('porch base', (4.6, .15, 19.4), (4.6, .15, 27.5))]
    return leads + ([('sluice board', (-4.65, .72, 16.6), (-4.65, .72, 21.6))] if o.get('sluice', True) else [])


def laramie(o):
    """an open army post: a two-storey quarters with a double veranda facing us, a long plain barracks on the right, river trees behind"""
    terrain(far='flat'); MORE.bedlam(); MORE.grout_barracks(); row(['adobe_long', 'adobe'], 1, x=5.2, z=84); flagpole(-2.2, 80, 17.5); r = np.random.default_rng(5)
    for i in range(26): X = -92 + i * 7.4 + r.uniform(-2, 2); MORE.leafy(X, r.uniform(135, 180), r.uniform(9, 14), 40 + i)
    return [('top of the barracks wall', (8.4, 6.2, 34), (8.4, 6.2, 76)), ('foot of the barracks', (8.4, 0, 34), (8.4, 0, 76))]


def fort(o):
    """a parade ground: barracks along the right, officers' houses across, flagpole, stockade or blockhouse. Options: right, left, far, stockade, blockhouse, trees"""
    if o.get('laramie'): return laramie(o)
    terrain(left=o.get('left_slope'), right=o.get('right_slope'), far=o.get('far', 'flat')); row(o.get('right', ['barracks', 'store', 'barracks', 'gable']), 1, x=7.2, z=21); row(o.get('left', ['gap', 'officers', 'gable', 'officers']), -1, x=12.5, z=38)
    flagpole(-3.4, 84)
    if o.get('stockade'): stockade(-34, 30, 118)
    if o.get('blockhouse'): blockhouse(-17.5, 37)
    if o.get('trees'): timber(n=o['trees'], keep=30)
    return [('eaves of the barracks', (7.2, 3.4, 21), (7.2, 3.4, 36)), ('porch base', (5.5, .15, 21), (5.5, .15, 36)), ('foot of the left row', (-12.5, .1, 45), (-12.5, .1, 80))]


def plaza(o):
    """an adobe plaza: long portal on the right, lower blocks on the left, a church closing the far end. Options: right, left, far, church, towers"""
    if o.get('san_antonio'): return san_antonio(o)
    terrain(left=o.get('left_slope'), far=o.get('far', 'mountains')); row(o.get('right', ['adobe_long', 'adobe', 'adobe2', 'adobe', 'adobe_long']), 1, x=6.6, z=19.4); row(o.get('left', ['adobe', 'adobe2', 'adobe', 'adobe']), -1, x=10, z=34)
    if o.get('palace'): MORE.palace(); MORE.ridge([(-40, 30), (150, 62), (330, 88), (470, 70), (640, 104), (760, 80), (900, 92), (1080, 60), (1260, 74), (1420, 50), (1580, 36)])
    for i, (X, Z, h) in enumerate(o.get('shade_trees', [])): MORE.leafy(X, Z, h, 20 + i)
    if o.get('ridge'): MORE.ridge(o['ridge'])
    if o.get('old_wall'): M2.old_wall(*o['old_wall'])
    if o.get('ramada'): M2.ramada(*o['ramada'])
    for i, a in enumerate(o.get('saguaros', [])): M2.saguaro(*a, i + 1)
    for i, a in enumerate(o.get('palo_verdes', [])): M2.palo_verde(*a, i + 1)
    if o.get('church', True): church(-2.5, 88, towers=o.get('towers', True))
    if not o.get('right', ['adobe_long'])[0].endswith('long'): x = 6.6 + np.random.default_rng(len(o['right']) * 7 + 66).uniform(0, .6); return [('beam ends of the near house', (x - .2, 3.33, 20.2), (x - .2, 3.33, 26.8)), ('foot of the near house', (x, -.18, 19.6), (x, -.18, 27.2))]
    return [('top of the portal', (4.6, 3.05, 19.4), (4.6, 3.05, 33)), ('foot of the portal', (4.7, 0, 19.4), (4.7, 0, 33))] + ([('foot of the left blocks', (-10, 0, 34), (-10, 0, 62))] if o.get('left', True) else [])


def stockyard(o):
    """rail stock pens at the edge of a prairie town: cattle car on a siding, loading chute, pens at the right, the town beyond"""
    terrain(far='flat'); rails(-8.4, z0=12.5); rails(-3.85, z1=70); MORE.stock_yard(); MORE.chute(); MORE.stock_car(); MORE.hides(-11.9, 31); MORE.river_strip(0, 400); MORE.low_hill(1200, 1660, 42)
    MORE.depot_far(-23, 72, 11, 6, 3.6); MORE.store_front(['gable', 'saloon', 'store', 'hotel', 'cabin', 'livery'], -3, 100)
    return [('near rail of the main track', (-7.65, .12, 14), (-7.65, .12, 34)), ('eaves of the cattle car', (-2.35, 3.35, 19.3), (-2.35, 3.35, 27.8)), ('sill of the cattle car', (-2.5, .95, 19.3), (-2.5, .95, 21.6))]


def depot(o):
    """a railroad depot: platform and depot on the right, track with standing boxcars, water tank. No engines (house rule). Options: far, cars (how many, 0 for none), cars_from (distance), tank, left, trees, crates"""
    if o.get('stockyard'): return stockyard(o)
    if o.get('coach_stop'): return coach_stop(o)
    terrain(left=o.get('left_slope'), far=o.get('far', 'flat')); rails(-3.2)
    K.depot(5.0, 24)
    [boxcar(o.get('cars_from', 34) + 10 * i, 8.6, 2.7, (.5, .3, .6)[i % 3], ('door', 'win', 'door')[i % 3], x0=-4.55) for i in range(o.get('cars', 2))]
    if o.get('tank', True): water_tank(-10.5, 42)
    row(o.get('left', ['gap', 'store', 'livery', 'gable', 'hotel']), -1, x=15, z=52)
    if o.get('crates', True): crates(-8.9, 18.6)
    if o.get('trees'): timber(n=o['trees'], keep=28)
    return [('edge of the platform', (1.6, .55, 20), (1.6, .55, 40)), ('eaves of the depot', (5.0, 4.0, 24), (5.0, 4.0, 41)), ('left rail', (-3.95, .12, 13), (-3.95, .12, 30))]


def pine_town(o):
    """a rough street cut into tall pines: log cabin and big trunks on the left, board storefronts on the right, a rock butte over the hills"""
    terrain(left=(24, .05), right=(26, .06), street_x=1.2, far='hills'); MORE.butte(740, 84); [MORE.ponderosa(X, Z, h, 300 + i) for i, (X, Z, h) in enumerate([(-56, 82, 19), (-47, 76, 16), (-40, 92, 21), (-31, 84, 18), (-27, 104, 22), (-61, 104, 20), (-21, 96, 17), (30, 84, 20), (38, 96, 21), (24, 118, 19)])]; timber(n=34, dead=.04, tall=1.7, z0=120, tree=MORE.ponderosa); far_timber(190)
    for a in [(-16.8, 30, .62), (-21.5, 38, .8), (-13.4, 47, .55), (20, 60, .7)]: trunk(*a)
    house(-17.2, 48, -62, 6.4, 7, 2.7, 1.9, [(.9, .9, 1.7, 1.9), (3.0, .15, 4.0, 2.1, 'door')], [(2.6, 1.0, 3.4, 1.9)], [], style='log', pitch=.30, roof='shingle', chimney=(.75, -.4, 'stack'), smoke=-1.2, tone=(.14, .42)); stump(-12.5, 16.2, .45, .5, 5)
    row(o.get('right', ['store', 'gable', 'hotel', 'cabin', 'store', 'gable', 'livery']), 1, x=6.6, z=20)
    return [('top of the near building', (6.6, 5.0, 20.2), (6.6, 5.0, 26.2)), ('left wheel rut', (-.3, 0, 14), (-.3, 0, 40))][:1] + [('foot of the storefronts', (6.7, 0, 20), (6.7, 0, 33))]


def logging(o):
    """a camp cut out of tall timber: big trunks on the left, skid road, mill and lumber on the right. Options: right, far, lumber"""
    if o.get('pine_town'): return pine_town(o)
    terrain(left=(12.5, .11), right=(17, .10), street_x=1.6, far=o.get('far', 'hills')); timber(n=85, dead=.10, tall=1.7, z0=52); far_timber(170)
    for a in [(-13.2, 27, .85), (-17.5, 31, 1.0), (-11.6, 39, .75), (-19, 46, 1.1)]: trunk(*a)
    for a in [(-9.8, 15.8, .62, .85, 1), (-8.6, 30, .55, .8, 3)]: stump(*a)
    logpile(-3.4, 36) if o.get('logs', True) else None
    add(29, lambda: shed_right(6.8, 21, 17, 4.4)); row(o.get('right', ['cabin', 'cabin', 'gable']), 1, x=7.2, z=42)
    if o.get('lumber', True): lumber(4.9, 27, 4)
    return [('eaves of the mill', (6.8, 4.4, 21), (6.8, 4.4, 38)), ('foot of the mill', (6.8, 0, 21), (6.8, 0, 38))]


def shed_right(x, z0, L, h):
    """an open-sided sawmill shed with a tall iron stack"""
    Zc = z0 + L * .4; z_ = np.array([0, 0, 1.])
    o, s = proj([x + 7.5, h, z0 + 9]), F / (z0 + 9); E.form(o, s, [('p', [(-.35, 0), (-.30, 7.5), (.30, 7.5), (.35, 0)])], .72, .3, 88, 2.6, 1.3, Zc, .2)
    E.face(np.array([x, 0, z0]), z_, UP, [(0, 0), (L, 0), (L, h), (0, h)], .20, .3, 'v', Zc, 'board', 1.4, holes=[(.8, .1, 5.4, 3.3, 'door'), (6.6, .1, 11.2, 3.3, 'door'), (12.4, 1.1, 13.8, 2.6)])
    E.face(np.array([x, 0, z0]), np.array([1., 0, 0]), UP, [(0, 0), (11, 0), (11, h), (5.5, h + 2.4), (0, h)], .36, .26, 'v', Zc, 'board', 1.5, holes=[(3.6, .1, 7.2, 3.2, 'door')])
    E.face(np.array([x - .5, h - .15, z0 - .3]), z_, np.array([6., 2.5, 0]) / 6.5, [(0, 0), (L + .6, 0), (L + .6, 6.5), (0, 6.5)], .12, .5, 'v', Zc, 'board', 1.4)


def landing(o):
    """a river landing. bank 'earth' is a bare levee, 'plank' a plank wharf; a sternwheel packet lies alongside.
    Options: bank, bluffs (height in pixels, 0 for a low shore), packet (settings of more2.packet, or false for an empty river), post (adobe blockhouse), left (row), left_at (x, z), sacks, barrels, crates, trees"""
    if o.get('bank', 'earth') == 'earth': M2.bank_ground()
    else: wharf_ground(track=False, hx0=760, hx1=1480, shore=()); [bollard(8.25, z, h, r) for z, h, r in ((14.6, .95, .22), (30, .8, .2))]
    if o.get('bluffs'): M2.clay_bluffs(o['bluffs'])
    if o.get('far_trees'): add(900, lambda: bluffs(o['far_trees'], False, 600))
    if o.get('post'): M2.adobe_post(*o['post'])
    x, z = o.get('left_at', (13.2, 21.5)); row(o.get('left', []), -1, x=x, z=z)
    for i, a in enumerate(o.get('shade_trees', [])): MORE.leafy(*a, 20 + i)
    pk = dict(o.get('packet') or {}); pk['stacks'] = tuple(map(tuple, pk.get('stacks', ((7.0, 15.0), (8.8, 15.2))))); o.get('packet') is not False and add(pk.get('Z', 74.), lambda: M2.packet(**pk))
    for i, a in enumerate(o.get('sacks', [])): M2.sack_pile(*a, seed=i + 1)
    [barrel(*a) for a in o.get('barrels', [])]; [crates(*a) for a in o.get('crates', [])]
    return [('edge of the landing', (8.6, 0, 14), (8.6, 0, 40))] + ([('foot of the left row', (-x, 0, z + 1), (-x, 0, z + 30))] if o.get('left') else [])


def wharf(o):
    """a plank wharf or levee with a straight edge; town on the left, water and boats on the right.
    Options: shed, left (row behind the shed), track, near_boat, far_boat, sail, shore (line, bluffs, forest), load (bales, lumber, crates, barrels)"""
    if o.get('landing'): return landing(o)
    big = o.get('near_boat', 'schooner'); wharf_ground(track=o.get('track', True), hx0=850 if big == 'schooner' else 790, hx1=1255 if big == 'schooner' else 1440, shore=((700, 868), (1300, 1536)) if o.get('shore', 'line') == 'line' else ())
    if o.get('shore') in ('bluffs', 'forest'): add(900, lambda: bluffs(26 if o['shore'] == 'forest' else 17, o['shore'] == 'forest'))
    if o.get('shed', True): add(30, shed)
    row(o.get('left', ['brick2', 'brick3', 'store', 'brick3']), -1, x=20.5 if o.get('shed', True) else 13.2, z=45 if o.get('shed', True) else 21.5)
    if o.get('track', True): boxcar(43, 8.4, 2.7, .55, 'door'); boxcar(53, 8.8, 2.7, .42, 'win')
    if big: add(70, {'schooner': lambda: schooner(), 'sternwheeler': lambda: sternwheeler(12.5, 74)}[big])
    far = o.get('far_boat', 'steamer')
    if far: add(230, {'steamer': lambda: steamer(), 'sternwheeler': lambda: sternwheeler(-14, 190), 'schooner': lambda: schooner(-8, 210)}[far])
    if o.get('sail', True): add(330, lambda: far_sail())
    for z, h, r in ((14.2, 1.0, .24), (26, .8, .2), (70, .8, .2)): bollard(8.25, z, h, r)
    load = o.get('load', 'bales')
    if load == 'bales':
        for X, Z, yaw, up, t in ((5.0, 21.3, 5, 0, .10), (6.5, 21.7, -6, 0, .10), (5.9, 21.5, 11, .73, .05)): add(Z + .02 - up * .05, lambda X=X, Z=Z, yaw=yaw, up=up, t=t: block(X, Z, yaw, 1.42, .76, .72, up, (t, .50), 4, pitch=.17))
    elif load == 'lumber': lumber(4.6, 21.5, 4)
    elif load == 'crates': crates(4.8, 21.4)
    elif load == 'barrels': (crates(4.4, 21.6), barrel(6.4, 21.2), barrel(7.05, 21.7))
    x = -13.2; return [('wharf edge', (8.6, 0, 14), (8.6, 0, 40)), ('foot of the shed', (x, 0, 23), (x, 0, 40)), ('eaves of the shed', (x, 4.7, 23), (x, 4.7, 40))] if o.get('shed', True) else [('wharf edge', (8.6, 0, 14), (8.6, 0, 40)), ('foot of the left row', (-13.2, 0, 22), (-13.2, 0, 50))]


BUILD = dict(street=street, gulch=gulch, fort=fort, plaza=plaza, depot=depot, logging=logging, wharf=wharf, range=sheep_range, orchard=orchard, lumberyard=lumberyard, ford=ford, harvest=harvest, tideflat=tideflat, **M5.SCENES, **M6.SCENES, **M7.SCENES, **M8.SCENES)


def extras(o):
    """props and background life from the town file: [name, X, Z]"""
    P_ = {'barrel': lambda X, Z: barrel(X, Z), 'crates': crates, 'lumber': lumber, 'logs': logpile, 'cattle': cattle, 'stump': lambda X, Z: stump(X, Z, .4, .6, int(abs(X * Z))), 'water_tank': water_tank, 'church': church, 'blockhouse': blockhouse, 'trunk': lambda X, Z: trunk(X, Z, .8),
          'tent': lambda X, Z: tent(X, Z, -58 if X < 0 else 58, 3.6, 4.6, 2.6), 'pine': lambda X, Z: pine(X, Z, 9, int(abs(X * Z)), .1), 'bucket': lambda X, Z: add(Z, lambda: bucket(X, Z)), 'pay_dirt': lambda X, Z: add(Z, lambda: heap(X, Z))}
    for n, X, Z in o: P_[n](X, Z)
