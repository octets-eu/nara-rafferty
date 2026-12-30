"""Generates giants.map: a night valley in a rainforest. The Empire has taken the giants and the leaf spirits; free them, they walk home to the fire.
Usage: python3 make_giants.py out.map        Models and pictures come from tools/giants (run with tools/venv). The mission runs in dv_giants.cpp."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, zipfile, struct, heapq
from kit import *
from giants_land import *
kit.height = height
FLOOR, SKYN = 'gt/floor_terrain', 'gt/sky'
for i in range(len(G)-1):
    for j in range(len(G)-1):
        p = [(G[a], G[b], Z[a, b]) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]
        for t in (((0, 1, 2), (0, 2, 3)) if (i+j) % 2 else ((0, 1, 3), (1, 2, 3))):
            T = [p[k] for k in t]; lo = min(v[2] for v in T)-24; b = [(v[0], v[1], lo) for v in T]; hull(W0, [(T, FLOOR), (b, CAULK)] + [([T[k], T[(k+1) % 3], b[(k+1) % 3], b[k]], CAULK) for k in range(3)])
TOP, BOT = 1900, -300
shell((-E, -E, BOT-16), (E, E, BOT), CAULK); shell((-E, -E, TOP), (E, E, TOP+16), SKYN)
for a, b in (((-E-16, -E, BOT), (-E, E, TOP)), ((E, -E, BOT), (E+16, E, TOP)), ((-E, -E-16, BOT), (E, -E, TOP)), ((-E, E, BOT), (E, E+16, TOP))): shell(a, b, SKYN)
ring(W0, ngon(EDGE+40, 32), ngon(EDGE, 32), BOT, TOP-100, CLIP)
for y in range(-3400, 3400, 200):         # the stream: level water, visible where the land is cut deep enough
    xs = [stream(y+k) for k in (0, 100, 200)]; q = [(min(xs)-150, y), (max(xs)+150, y), (max(xs)+150, y+200), (min(xs)-150, y+200)]; lo, hi = [(a, b, -120) for a, b in q], [(a, b, WATER) for a, b in q]
    if abs(y) < 3000: hull(W0, [(lo, 'gt/waterside'), (hi, 'gt/water')]+[([lo[k], lo[(k+1) % 4], hi[(k+1) % 4], hi[k]], 'gt/waterside') for k in range(4)])
kit.SOLIDS.clear()                         # water and terrain are no walls for people
used = []      # x, y, r
def free(x, y, r): return all((x-a)**2+(y-b)**2 > (r+c)**2 for a, b, c in used)
look = lambda x, y, tx=0, ty=0: math.degrees(math.atan2(ty-y, tx-x))
def put(name, x, y, a=0, s=1.0, z=None, **k):
    """scenery, lit by the compiler"""
    ent('misc_model', W0, (x, y, floor_z(x, y) if z is None else z), model='models/map_objects/gt/%s.md3' % name, angle=int(a) % 360, modelscale=round(s, 3), **k)
def figure(name, x, y, a, s=1.0, r=0, h=0, dz=0):
    """lit by the engine, so the fire plays on it"""
    z = floor_z(x, y)+dz; ent('misc_model_static', W0, (x, y, z), model='models/map_objects/gt/%s.md3' % name, angle=int(a) % 360, modelscale=s); used.append((x, y, r+12))
    if r: cyl(Frame(x, y, z), r, r, -10, h, SOLID, 8)
PAKS = [zipfile.ZipFile(os.path.join(HERE, '../game/base/assets%d.pk3' % i)) for i in range(4)]
def bounds(m):
    for z in PAKS:
        try: d = z.read('models/map_objects/%s.md3' % m)
        except KeyError: continue
        o = struct.unpack('<i', d[92:96])[0]; return struct.unpack('<6f', d[o:o+24])
    raise SystemExit('no model '+m)
def prop(m, x, y, a=0, s=1.0, dz=0, solid=True, r=None):
    """a stock prop on the ground with a box around it"""
    b = bounds(m); z = min(floor_z(x+u, y+v) for u in (-20, 0, 20) for v in (-20, 0, 20))+dz; model(Frame(x, y, z), m, 0, 0, -b[2]*s-1, a, s, clip=((b[0], b[1], b[2]), (b[3], b[4], b[5])) if solid else None); used.append((x, y, r or max(b[3]-b[0], b[4]-b[1])*s*.6))
# --- the fire and the house ------------------------------------------------------------
used.append((0, 0, 110)); put('pyre', 0, 0, _castshadows=0); cyl(W0, 62, 30, -10, 60, SOLID, 10); put('clearing', 0, 0, 0, 2, z=0, _castshadows=0)
HX, HY = 60, 800; hz = height(HX, HY)-6; put('house', HX, HY, 270, 2.3, z=hz, _castshadows=1, _receiveshadows=1); used += [(HX, HY+q, 215) for q in (0, 200, 400)]; F = Frame(HX, HY, hz, 270)
HS = 1.15; ridge = lambda x: 300+190*(1-x)**1.7; roofz = lambda x, y: ridge(x)-(ridge(x)-34)*min(1, abs(y)/(170*(1-.22*x)))**(.86/1.35)
box(F, (-396*HS, -192, -40), (-36*HS, 192, 9), 'dv/planks'); box(F, (-36*HS, -40, -40), (-20*HS, 40, 9), 'dv/planks')
for x0, x1 in ((.0, .25), (.25, .5), (.5, .75), (.75, .95)):       # the roof as slabs that follow its bow
    ys = [0, 30, 65, 105, 170*(1-.22*x1)]
    for s in (-1, 1):
        for y0, y1 in zip(ys, ys[1:]): q = [(s*y0*HS, roofz(x1, y0)*HS), (s*y1*HS, roofz(x1, y1)*HS), (s*(y1+9)*HS, (roofz(x1, y1)+9)*HS), (s*(y0+4)*HS, (roofz(x1, y0)+12)*HS)]; A, B = [(-430*x0*HS, *p) for p in q], [(-430*x1*HS, *p) for p in q]; hull(F, [(A, SOLID), (B, SOLID)]+[([A[i], A[(i+1) % 4], B[(i+1) % 4], B[i]], SOLID) for i in range(4)])
        w = 170*(1-.22*x1); box(F, (-430*x1*HS, min(s*w, s*(w+10))*HS, -40), (-430*x0*HS, max(s*w, s*(w+10))*HS, 60), SOLID)
for x1, xn in ((.25, .5), (.5, .75), (.75, .95)):       # the steps between the slabs, or guards look in where the roof bends
    y1s, yns = [[0, 30, 65, 105, 170*(1-.22*x)] for x in (x1, xn)]
    for s in (-1, 1):
        for k in range(4):
            q = [(s*yns[k]*HS, roofz(xn, yns[k])*HS-1), (s*yns[k+1]*HS, roofz(xn, yns[k+1])*HS-1), (s*(y1s[k+1]+9)*HS, (roofz(x1, y1s[k+1])+9)*HS), (s*(y1s[k]+4)*HS, (roofz(x1, y1s[k])+12)*HS)]; A, B = [(-430*x1*HS+3, *p) for p in q], [(-430*x1*HS-3, *p) for p in q]
            hull(F, [(A, SOLID), (B, SOLID)]+[([A[i], A[(i+1) % 4], B[(i+1) % 4], B[i]], SOLID) for i in range(4)])
for x, rx, gap in ((-34, .07, 36), (-396, .92, 0)):               # gable walls, the front one with the door
    for y0, y1 in ((gap, 75), (75, 115), (115, 168 if gap else 138)):
        for s in (-1, 1): box(F, (x*HS-6, min(s*y0, s*y1)*HS, -40), (x*HS+6, max(s*y0, s*y1)*HS, roofz(rx, y0)*HS), SOLID)
box(F, (-40*HS, -37*HS, 90*HS), (-22*HS, 37*HS, 430*HS), SOLID)
for x in (-110, -205, -300):
    for s in (-1, 1): cyl(F.at(x*HS, s*70*HS), 8, 7, -10, 200, SOLID, 8)
def inside_it(name, x, y, a, s, dz=9, r=0, h=0):
    """a figure in the room; x counts from the door inwards"""
    q = F.p((-x, y, dz)); ent('misc_model_static', W0, q, model='models/map_objects/gt/%s.md3' % name, angle=int(270+a) % 360, modelscale=s)
    if r: cyl(Frame(*q), r, r, -4, h, SOLID, 8)
inside_it('sitter', 405, 0, 0, .95, r=26, h=140); inside_it('drum', 395, -88, 14, .5, r=9, h=90); inside_it('drum', 398, 88, -14, .56, r=10, h=100)
for x in (-110, -205, -300):
    for s in (-1, 1): inside_it('mask', -x*HS-9, s*70*HS, s*-28, .62+.1*((x//5+s) % 3), 62)
for x, i in ((110, 230), (330, 330)): q = F.p((-x, 0, 96)); light(W0, *q, i, '1 .55 .24')
q = F.p((-250, 0, 10)); ent('misc_model', W0, q, model='models/map_objects/gt/pyre.md3', angle=0, modelscale=.2, _castshadows=0); ent('fx_runner', W0, (q[0], q[1], q[2]+2), fxFile='gt/lamp', delay=120); light(W0, q[0], q[1], q[2]+40, 160, '1 .5 .2')
box(F, (-368, -24, 0), (-322, 24, 14), 'dv/planks', 'dv/wood'); box(F, (-364, -20, 14), (-326, 20, 48), 'dv/wood', 'dv/planks'); box(F, (-367, -23, 48), (-323, 23, 53), 'dv/planks', 'dv/wood'); q = F.p((-345, 0, 55)); ent('misc_shield_floor_unit', W0, q, angle=270)       # the only shield in the valley; no health packs, the player heals himself with the Force (user's wish)
for s in (-1, 1): figure('post', HX+s*265, HY-70, 270+s*-8, 1.15, 15, 270); figure('sitter', HX+s*150, HY-105, 270-s*6, .82, 24, 130)
figure('great', -250, -470, look(-250, -470, -40, -760), .72, 6, 230); figure('great', 330, -380, look(330, -380, 40, -760), .62, 6, 200)
figure('great', -1010, 130, look(-1010, 130, -700, -60), .6, 6, 200); figure('great', 960, -500, look(960, -500, 700, -300), .6, 6, 200); figure('post', 640, 1180, look(640, 1180, 560, 800), .8, 12, 190)
for i, (x, y) in enumerate(((-430, 205), (-492, 128), (-512, 40))): figure('drum', x, y, look(x, y)+R.uniform(-12, 12), (1.0, .8, .92)[i], 17, 180)
put('shore', 0, 0, 0, 5, z=0, _castshadows=0)      # pebbles just inside the invisible wall
# --- the figures: cages, the way home, their places at the fire (dv_giants.cpp) ----------------
note = lambda name, x, y, a=0, z=None: ent('info_notnull', W0, (x, y, floor_z(x, y) if z is None else z), targetname=name, angle=int(a) % 360)
CAGES = [(-1930, 330, 104, 150, (-1790, 240)), (1770, -610, 92, 455, (1640, -520)), (250, 2060, 92, 455, (330, 1930))]    # x, y, radius, height, switch
for s, (x, y, rad_, h, (cx, cy)) in enumerate(CAGES):
    z = floor_z(x, y); used += [(x, y, rad_+30), (cx, cy, 60)]; C = Frame(x, y, z); P = ngon(rad_, 6)
    cyl(C, rad_+26, rad_+20, -30, 5, 'dv/metal', 12)
    for (u, v) in P: cyl(C, 6, 4.5, 0, h, 'dv/metal', 8, None, u, v); model(C, 'imperial/field_post', u*1.14, v*1.14, 4, math.degrees(math.atan2(v, u)))
    ring(C, ngon(rad_+7, 6), ngon(rad_-7, 6), h, h+9, 'dv/metal')
    bent('func_usable', lambda: ring(C, ngon(rad_+1, 6), ngon(rad_-1, 6), 5, h, 'gt/field'), targetname='gt_cage%d' % s)
    F2 = Frame(cx, cy, floor_z(cx, cy)); model(F2, 'imperial/control_panel', 0, 0, -1, look(cx, cy, x, y)+180, clip=((-19, -28, 0), (18, 28, 46))); note('gt_console%d' % s, cx, cy, 0, floor_z(cx, cy)+30)
    light(W0, x, y, z+60, 260, '1 .25 .14'); light(W0, x, y, z+h*.75, 260, '1 .25 .14')
for i, (s, dx, dy) in enumerate(((2, 0, 0), (1, 0, 0), (0, -46, 26), (0, 44, 34), (0, 4, -50))):
    x, y = CAGES[s][0]+dx, CAGES[s][1]+dy; note('gt_start%d' % i, x, y, look(x, y, *CAGES[s][4]))
HOME = [(-330, 250), (350, 270), (330, -170), (-330, -130), (440, 30)]
for i, (x, y) in enumerate(HOME): note('gt_home%d' % i, x, y, look(x, y)); used.append((x, y, 50))
for s in range(3):
    way = PATHS[s+1][1:-1]
    for k, (x, y) in enumerate(way): note('gt_way%d_%d' % (s, k), x, y)
# --- the camps of the Empire: cold light against the warm fire ------------------------------------
COLD = '.62 .82 1'
def lamp(x, y, a=0, i=520): prop('factory/light_post', x, y, a, solid=False, r=20); box(Frame(x, y, floor_z(x, y)), (-7, -7, 0), (7, 7, 190), SOLID); light(W0, x, y, floor_z(x, y)+215, i, COLD)
def watchtower(x, y, h=176):
    z = floor_z(x, y); C = Frame(x, y, z, look(x, y)); used.append((x, y, 90))
    for u in (-1, 1):
        for v in (-1, 1): beam(C.p((u*62, v*62, -20)), C.p((u*46, v*46, h+92)), 5, 'dv/metal', 6)
        beam(C.p((u*60, -60, 12)), C.p((u*50, 50, h-14)), 3, 'dv/metal', 5); beam(C.p((-60, u*60, 12)), C.p((50, u*50, h-14)), 3, 'dv/metal', 5)
    box(C, (-60, -60, h-10), (60, 60, h), 'dv/metal'); box(C, (-66, -66, h+92), (66, 66, h+99), 'dv/metal')
    for a, b in (((-60, -60, h), (60, -55, h+30)), ((-60, 55, h), (60, 60, h+30)), ((-60, -55, h), (-55, 55, h+30)), ((55, -55, h), (60, 55, h+30))): box(C, a, b, 'dv/metal')
    light(W0, x, y, z+h+70, 90, COLD); return x, y, z+h
SX, SY = SITES[0][:2]      # the river camp
for m, x, y, a in (('imperial/generator_big', -2120, 330, 20), ('imperial/container', -2060, 80, 45), ('imperial/crate_02', -1950, 70, 10), ('imperial/crate_banded', -1905, 95, 40), ('imp_mine/crate', -1700, 420, 70), ('imperial/crate_01', -1660, 380, 15), ('imperial/crate_02', -1690, 110, 30), ('imp_mine/tank', -2160, 480, 0), ('imperial/crate_banded', -1560, 330, 0)): prop(m, x, y, a)
lamp(-1700, 520, 45); lamp(-2030, 190, 0); lamp(-1640, 60, 100, 420); T1 = watchtower(-1640, 610)
# the hill
for m, x, y, a in (('imperial/generator_big', 1930, -760, 30), ('imperial/antenna', 1560, -800, 0), ('imperial/crate_02', 1530, -640, 25), ('imp_mine/crate', 1500, -560, 80), ('imperial/crate_01', 1560, -380, 5), ('imperial/crate_banded', 1600, -350, 45), ('imperial/tank', 1890, -640, 0), ('imperial/con1', 1870, -480, 200), ('imp_mine/crate', 1850, -380, 20)): prop(m, x, y, a)
lamp(1600, -720, 30); lamp(1900, -540, 110); lamp(1520, -440, 60, 420); T2 = watchtower(1800, -330)
# the landing field
PX, PY = 640, 2120; pz = SITES[2][3]; C = Frame(PX, PY, pz); cyl(C, 330, 316, -80, 5, 'dv/metal', 28, 'desert/concrete_floor_dark'); ring(C, ngon(312, 28), ngon(292, 28), 5, 6, 'dv/rust'); note('gt_shuttle', PX, PY, 200, pz+5); used.append((PX, PY, 350))
for i in range(0, 12): t = rad(i*30); model(C, 'desert/landing_light', 304*cos(t), 304*sin(t), 6, i*30)
for i in range(0, 12, 3): t = rad(i*30); light(C, 300*cos(t), 300*sin(t), 50, 150, COLD)
for m, x, y, a in (('imperial/container', 10, 2150, 20), ('imperial/generator_big', 60, 1880, 10), ('desert/crane', 130, 2200, 300), ('imperial/crate_02', 330, 1760, 0), ('imperial/crate_01', 372, 1780, 40), ('imp_mine/crate', 180, 1770, 70), ('imperial/crate_banded', 520, 1740, 20), ('imperial/crate_04', 600, 1720, 0), ('imperial/con1', 150, 1990, 0), ('imp_mine/crate', 640, 1620, 30)): prop(m, x, y, a, dz=17 if m.endswith('_04') else 0)
lamp(210, 1840, 0); lamp(420, 2230, 90); lamp(560, 1680, 30, 460); T3 = watchtower(-90, 1700)
# --- forest ------------------------------------------------------------------------
SP = PATHS[0][0]; used.append((*SP, 110)); used += [(x, y, r*.93) for x, y, r, _ in SITES]; used += [(x, y, 135) for x, y, h, w in HILLS]
SIGHT = [((x, y), CAGES[s][:2]) for (x, y, h, w), s in zip(HILLS[:3], (0, 1, 2))]+[(HILLS[0][:2], T1[:2]), (HILLS[1][:2], T2[:2]), (HILLS[2][:2], T3[:2]), ((0, -650), HILLS[3][:2])]
trunks = []
def scatter(n, r0, r1, rad, names, s0, s1, clip=0, pathw=80, dz=0, power=.55, shade=1, wet=0):
    c = 0
    for _ in range(n*30):
        if c >= n: break
        a = R.uniform(0, 2*pi); r = r0+(r1-r0)*R.random()**power; x, y = r*cos(a), r*sin(a)
        if path_dist(x, y) < pathw or not free(x, y, rad): continue
        sd = abs(x-stream(y))
        if sd < 105 or (wet and sd > 260) or (rad >= 24 and any(seg(x, y, p, q) < rad+22 for p, q in SIGHT)): continue
        s = R.uniform(s0, s1); put(R.choice(names), x, y, R.uniform(0, 360), s, z=min(floor_z(x+p, y+q) for p, q in ((0, 0), (rad*.5, 0), (-rad*.5, 0), (0, rad*.5), (0, -rad*.5)))+dz, _castshadows=shade); used.append((x, y, rad)); c += 1
        if clip: cyl(Frame(x, y, floor_z(x, y)), clip*s, clip*s*.8, -30, 420, SOLID, 8); trunks.append((x, y, clip*s))
    return c
TREES = ['tree1', 'tree2', 'tree3', 'tree4']; FAR = ['ftree1', 'ftree2', 'ftree3', 'ftree4']
print('trees', scatter(24, 700, 1000, 62, TREES, 2.3, 2.8, 14, 120), scatter(120, 1000, 2330, 62, TREES, 2.2, 3.1, 14), scatter(130, 2370, 3150, 70, FAR, 2.4, 3.3, shade=0, pathw=0))
print('palms', scatter(16, 600, 1300, 26, ['palm1', 'palm2'], .85, 1.2, 8, 135), scatter(26, 1200, 2300, 26, ['palm1', 'palm2'], .85, 1.3, 8), scatter(24, 560, 1500, 30, ['treefern1', 'treefern2'], .8, 1.25, 8, 135), scatter(34, 1300, 2300, 30, ['treefern1', 'treefern2'], .8, 1.3, 8), scatter(24, 560, 1400, 26, ['banana1', 'banana2'], .9, 1.35, 0, 150), scatter(34, 1200, 2300, 26, ['banana1', 'banana2'], .9, 1.4))
P1 = ['fern1', 'fern2', 'fern3', 'fern4']; print('plants', scatter(46, 560, 2300, 24, ['rock1', 'rock2', 'rock3'], .6, 1.5, 0, 70, -10), scatter(40, 900, 2300, 16, ['rock1', 'rock2', 'rock3'], .4, .9, 0, 30, -8, wet=1), scatter(110, 520, 1400, 13, P1, .9, 1.7, 0, 52, -1, 1.1, 0), scatter(240, 1300, 2320, 13, P1, .9, 1.9, 0, 48, -1, .6, 0), scatter(130, 500, 2300, 12, ['anth1', 'anth2'], .8, 1.5, 0, 46, -1, .6, 0), scatter(110, 500, 2300, 11, ['cala1', 'cala2'], .8, 1.6, 0, 46, -1, .6, 0))
# --- light, fire, sound ------------------------------------------------------------------
FIRE = '1 .52 .20'
for z, i in ((270, 3400), (120, 1200)): light(W0, 0, 0, z, i, FIRE)
light(W0, 20, -10, 170, 1300, FIRE)      # steady: a light with a style takes the fog away from the surfaces it reaches
for s in (-1, 1):          # torches in front of the house
    x, y = HX+s*112, HY-215; z = floor_z(x, y); used.append((x, y, 20)); beam((x, y, z-10), (x, y, z+78), 3, 'gt/pole', 7); ent('fx_runner', W0, (x, y, z+80), fxFile='gt/torch', delay=120); light(W0, x, y, z+118, 620, FIRE)
light(Frame(HX, HY), 0, -300, 330, 700, FIRE)
for x, y in ((-90, -700), (110, -470), (0, -1010), (-130, -1500), (-790, 20), (-1085, 90), (770, -250), (1130, -360), (665, 890), (400, 1400), (120, -1960), (-1488, 1036))+tuple((x+46, y-30) for x, y, h, w in HILLS[1:]):      # HILLS[0] lies in the stream, its rifle place is the ridge at (-1525, 1000)       # small fires along the ways
    z = floor_z(x, y); light(W0, x, y, z+50, 420, FIRE); ent('fx_runner', W0, (x, y, z+3), fxFile='gt/lamp', delay=120); put('pyre', x, y, 0, .22, z=z)
ent('fx_runner', W0, (0, 0, 20), fxFile='gt/embers', delay=260, random=120); ent('fx_runner', W0, (0, 0, 16), fxFile='gt/fire0', delay=110); ent('fx_runner', W0, (0, 0, 20), fxFile='gt/column', delay=420)      # smoke over the trees: shows the middle of the valley from everywhere
for i in range(3): ent('fx_runner', W0, (0, 0, 24+i*6), fxFile='gt/fire%d' % (i+1), delay=110, spawnflags=1, targetname='gt_fire%d' % (i+1))
for i in range(26): a = 2*pi*i/26+R.uniform(-.2, .2); r = R.uniform(700, 2100); x, y = r*cos(a), r*sin(a); ent('fx_runner', W0, (x, y, floor_z(x, y)+70), fxFile='gt/mist', delay=1300, random=700)
for y in range(-1900, 2000, 480): ent('fx_runner', W0, (stream(y), y, 26), fxFile='gt/mist', delay=1300, random=700)
for i in range(30): a = 2*pi*i/30+R.uniform(-.2, .2); r = R.uniform(460, 2000); x, y = r*cos(a), r*sin(a); ent('fx_runner', W0, (x, y, floor_z(x, y)+44), fxFile='gt/fireflies', delay=900, random=900)
ent('target_speaker', W0, (0, 0, 60), noise='sound/ambience/gt_fire.wav', spawnflags=1)
for x, y in ((-900, -900), (1100, 500), (-500, 1300), (300, -1600), (1700, -500), (-2000, 900)): ent('target_speaker', W0, (x, y, 260), noise='sound/ambience/yavin/yavin_ext.wav', spawnflags=1)
# --- people ----------------------------------------------------------------------------
WAND = dict(spawnscript='common/wander')
def spot(x, y, hw=22):
    for r in range(0, 240, 14):
        for k in range(10 if r else 1):
            u, v = x+r*cos(k*.63), y+r*sin(k*.63)
            if not solid_at(u, v, floor_z(u, v), hw, 12, 80) and all(math.hypot(u-c[0], v-c[1]) > c[2]+40 for c in CAGES): return u, v
    raise SystemExit('no free spot at %d %d' % (x, y))
def man(c, x, y, a=0, **k): x, y = spot(x, y); npc(c, x, y, a, floor_z(x, y), **k)
ST = 'NPC_Stormtrooper'
for x, y, a, w in ((-1750, 330, 0, 0), (-1880, 180, 300, 0), (-1600, 240, 0, 1), (-2020, 440, 90, 1), (-1420, 200, 0, 0), (1570, -520, 180, 0), (1700, -720, 200, 0), (1840, -520, 90, 1), (1480, -700, 200, 1), (1350, -430, 170, 0), (1720, -430, 150, 0), (330, 1820, 270, 0), (200, 1930, 200, 0), (470, 1900, 270, 1), (90, 2050, 180, 1), (560, 1790, 300, 0), (480, 1480, 270, 0), (400, 2100, 200, 1), (-350, -560, 250, 1), (560, 60, 180, 1), (520, 620, 200, 1)): man(ST, x, y, a, **(WAND if w else {}))
man('NPC_Imperial', 420, 1990, 240, NPC_targetname='commander', health=60, **WAND); man('NPC_ImpWorker' if False else ST, 700, 1760, 250)
man('NPC_RocketTrooper', 300, 1640, 270, health=125); man('NPC_HazardTrooper', 1620, -610, 180)
for x, y, z in (T1, T2, T3): npc('NPC_Rodian', x, y, look(x, y), z)
sx, sy = SP
for c, x, y in (('weapon_disruptor', sx-40, sy+150), ('ammo_powercell', sx-70, sy+150), ('ammo_powercell', sx-70, sy+175), ('weapon_blaster', sx+45, sy+150), ('ammo_blaster', sx+75, sy+150), ('ammo_blaster', sx+75, sy+175), ('ammo_powercell', -1550, 985), ('ammo_powercell', 1060, -1190), ('ammo_powercell', 1130, 1290), ('ammo_blaster', -1960, 110), ('ammo_blaster', 1540, -600), ('ammo_blaster', 350, 1720)):
    x, y = spot(x, y, 14); ent(c, W0, (x, y, floor_z(x, y)+18))
# --- walking network ----------------------------------------------------------------------
def ok(x, y):
    z = floor_z(x, y); return math.hypot(x, y) < EDGE-50 and not solid_at(x, y, z, 21, 18, 93) and all(abs(floor_z(x+u, y+v)-z) < 13 for u, v in ((24, 0), (-24, 0), (0, 24), (0, -24), (17, 17), (-17, -17), (17, -17), (-17, 17))) and all(math.hypot(x-c[0], y-c[1]) > c[2]+36 for c in CAGES)
def clear(a, b):
    n = int(math.dist(a, b)/14)+1; zs = []
    for k in range(n+1):
        x, y = a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n; z = floor_z(x, y)
        if solid_at(x, y, z, 19) or (zs and abs(z-zs[-1]) > 11) or any(math.hypot(x-c[0], y-c[1]) < c[2]+26 for c in CAGES): return False
        zs.append(z)
    return True
NAV = []
def add(x, y, gap):
    if ok(x, y) and all(math.dist((x, y), p) > gap for p in NAV): NAV.append((x, y))
for p in PATHS:
    for a, b in zip(p, p[1:]):
        n = int(math.dist(a, b)/170)+1
        for k in range(n+1): add(a[0]+(b[0]-a[0])*k/n+R.uniform(-14, 14), a[1]+(b[1]-a[1])*k/n+R.uniform(-14, 14), 110)
for x, y, r, _ in SITES:
    for k in range(120): t = R.uniform(0, 2*pi); q = r*1.05*math.sqrt(R.random()); add(x+q*cos(t), y+q*sin(t), 125)
for y in (735, 800, 880, 980, 1090): add(HX, y, 50)          # into the spirit house
for k in range(5000):
    if len(NAV) >= 300: break
    t = R.uniform(0, 2*pi); q = EDGE*math.sqrt(R.random()); add(q*cos(t), q*sin(t), 190)
links = {i: [] for i in range(len(NAV))}; adj = {i: set() for i in links}
for i, a in enumerate(NAV):
    for d, j in sorted((math.dist(a, b), j) for j, b in enumerate(NAV) if j != i and math.dist(a, b) < 340)[:9]:
        if len(links[i]) >= 4: break
        if j not in adj[i] and clear(a, NAV[j]): links[i].append(j); adj[i].add(j); adj[j].add(i)
left, groups = set(adj), []
while left:
    seen, todo = {min(left)}, [min(left)]
    while todo:
        for j in adj[todo.pop()]-seen: seen.add(j); todo.append(j)
    groups.append(seen); left -= seen
main = max(groups, key=len); near = lambda q: min(range(len(NAV)), key=lambda i: math.dist(NAV[i], q))
print('walking network: %d of %d points connected, groups %s | camps %s, fire %s, start %s' % (len(main), len(NAV), sorted(map(len, groups))[-4:], [near(c[4]) in main for c in CAGES], near((120, 120)) in main, near(SP) in main)); print('spirit house reached by guards:', near((HX, 1090)) in main and math.dist(NAV[near((HX, 1090))], (HX, 1090)) < 60)
for i in sorted(main):
    x, y = NAV[i]; ent('waypoint', W0, (x, y, max(floor_z(x+u, y+v) for u in (-17, 0, 17) for v in (-17, 0, 17))+28), spawnflags=0, targetname='nav_%d' % i, **{('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d' % j for n, j in enumerate(links[i])})
pick = []
for x, y, r in sorted(trunks, key=lambda t: min(math.dist(t[:2], s[:2])-s[2] for s in SITES))+[(c[4][0], c[4][1], 40) for c in CAGES]:
    t = R.uniform(0, 2*pi); u, v = x+(r+26)*cos(t), y+(r+26)*sin(t)
    if len(pick) < 70 and ok(u, v) and all(math.dist((u, v), p) > 130 for p in pick): pick.append((u, v)); ent('point_combat', W0, (u, v, floor_z(u, v)+27))
ent('target_level_change', W0, (0, -200, 200), targetname='gt_end', mapname='disconnect', spawnflags=2)
ent('info_player_start', W0, (*SP, floor_z(*SP)+30), angle=int(look(*SP, *PATHS[0][1])) % 360)
for e in ents:             # nothing that burns or can be picked up may stand in the stream
    if e.get('fxFile', '').startswith(('gt/lamp', 'gt/torch')) or e['classname'].startswith(('item_', 'ammo_', 'weapon_')):
        x, y = map(int, e['origin'].split()[:2])
        if abs(x-stream(y)) < 240 and floor_z(x, y) < WATER+6: raise SystemExit('in the water: %s %s' % (e.get('fxFile', e['classname']), e['origin']))
save(sys.argv[1], dict(classname='worldspawn', message='The Night of the Giants', _color='.55 .75 1', _minlight=36, gridsize='80 80 96', _foghull=SKYN, fog='textures/gt/haze', _blocksize='1024 1024 0', music='music/kor_dark/korrib_dark_explore.mp3'))
print(len(brushes), 'brushes', len(ents), 'entities', len(main), 'waypoints', len(pick), 'cover points', 'runtime', sum(e['classname'] not in ('misc_model', 'light', 'waypoint', 'point_combat', 'misc_model_static') for e in ents))
