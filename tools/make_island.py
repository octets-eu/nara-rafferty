"""Generates island.map: a green island with stone houses in which Nara Rafferty looks for books. First step: land, sea, houses, walls, a speeder.
Usage: venv/bin/python make_island.py out.map        Land and pictures: tools/island"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/island']
import kit; from kit import *; import land; from land import GX, GY, GZ, STEP, HX, HY, HOUSES, HZ, floor_z, dykes
kit.scale = lambda t: .11 if t.startswith('is/stone') else .30 if t == 'is/cliff' else .25
SKYI = 'is/sky'; TERR = 'is/land_terrain'; BOT, TOP = -345, 7200; EX, EY = 26000, 22000; DEEP = -250
import numpy as np, json
KIND = np.load(HERE+'/island/kinds.npy'); kind = lambda x, y: land.KINDS[KIND[min(511, max(0, int((y+HY)/(2*HY)*512))), min(511, max(0, int((x+HX)/(2*HX)*512)))]]
def ground_of(T):
    """plants grow on a triangle only if its middle and most of its corners agree"""
    c = [sum(v[k] for v in T)/3 for k in (0, 1)]; k = kind(*c); near = [kind(c[0]+.6*(v[0]-c[0]), c[1]+.6*(v[1]-c[1])) for v in T]
    return TERR if k in ('bare', 'scree') or near.count('bare') or max(v[2] for v in T) < 40 else 'is/%s_terrain' % k
CLX0, CLX1 = -2304, 1152          # from here to there the hill ends in a cliff
def clip(P, n, d):
    """the part of a polygon where n*p >= d"""
    o = []
    for a, b in zip(P, P[1:]+P[:1]):
        u, v = dot(n, a)-d, dot(n, b)-d
        if u >= 0: o.append(a)
        if u*v < 0: t = u/(u-v); o.append(tuple(a[k]+(b[k]-a[k])*t for k in range(3)))
    return o
def holed(p, odd):
    """ground above the mouth of the tunnel: open where the tunnel comes out"""
    ey, top = land.EXIT[1], land.HANGAR[2]+178
    for t in (((0, 1, 2), (0, 2, 3)) if odd else ((0, 1, 3), (1, 2, 3))):
        T = [p[k] for k in t]
        for Q in (clip(T, (0, -1, 0), -(ey-86)), clip(T, (0, 1, 0), ey+86), clip(clip(clip(T, (0, 1, 0), ey-86), (0, -1, 0), -(ey+86)), (0, 0, 1), top)):
            if len(Q) < 3 or math.sqrt(dot(*[cross(sub(Q[1], Q[0]), sub(Q[2], Q[0]))]*2)) < 20 and len(Q) == 3: continue
            lo = min(v[2] for v in Q)-32; b = [(v[0], v[1], lo) for v in Q]; n = len(Q); hull(W0, [(Q, TERR), (b, CAULK)]+[([Q[k], Q[(k+1) % n], b[(k+1) % n], b[k]], CAULK) for k in range(n)])
for i in range(len(GX)-1):
    for j in range(len(GY)-1):
        p = [(float(GX[a]), float(GY[b]), round(float(GZ[a, b]), 1)) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]
        if max(v[2] for v in p) < DEEP or CLX0 <= p[0][0] < CLX1 and p[0][1] == land.CLIFF: continue          # the cliff stands there
        if p[0][0] == land.EXIT[0] and abs(p[0][1]+STEP/2-land.EXIT[1]) < STEP: holed(p, (i+j) % 2); continue
        for t in (((0, 1, 2), (0, 2, 3)) if (i+j) % 2 else ((0, 1, 3), (1, 2, 3))): T = [p[k] for k in t]; lo = min(v[2] for v in T)-32; b = [(v[0], v[1], lo) for v in T]; hull(W0, [(T, ground_of(T)), (b, CAULK)]+[([T[k], T[(k+1) % 3], b[(k+1) % 3], b[k]], CAULK) for k in range(3)])
box(W0, (-EX, -EY, BOT), (EX, EY, BOT+90), CAULK, 'is/sand')
shell((-EX, -EY, BOT-16), (EX, EY, BOT), CAULK); shell((-EX, -EY, TOP), (EX, EY, TOP+16), SKYI)
for a, b in (((-EX-16, -EY, BOT), (-EX, EY, TOP)), ((EX, -EY, BOT), (EX+16, EY, TOP)), ((-EX, -EY-16, BOT), (EX, -EY, TOP)), ((-EX, EY, BOT), (EX, EY+16, TOP))): shell(a, b, SKYI)
kit.SOLIDS.clear()
for x in range(-EX, EX, 6500):          # the sea in tiles
    for y in range(-EY, EY, 5500): box(W0, (x, y, BOT+90), (x+6500, y+5500, 0), 'is/seaside', 'is/sea', 'is/seaside')
def ringwall(F, prof, prof_in, H_, n, door, zs):
    """collision of a stone house: blocks around the room, open at the door (+x)"""
    for z0, z1 in zip(zs, zs[1:]):
        for i in range(n):
            a0, a1 = 2*pi*i/n, 2*pi*(i+1)/n; am = (a0+a1)/2; O = [prof(z0, a0), prof(z0, a1)], [prof(z1, a0), prof(z1, a1)]; I_ = [prof_in(z0, a0), prof_in(z0, a1)], [prof_in(z1, a0), prof_in(z1, a1)]; m = prof(z0, am)
            if m[0] > 0 and abs(m[1]) < door+8 and z0 < 78: continue
            q0 = [(*O[0][0], z0), (*O[0][1], z0), (*I_[0][1], z0), (*I_[0][0], z0)]; q1 = [(*O[1][0], z1), (*O[1][1], z1), (*I_[1][1], z1), (*I_[1][0], z1)]; hull(F, [(q0, SOLID), (q1, SOLID)]+[([q0[k], q0[(k+1) % 4], q1[(k+1) % 4], q1[k]], SOLID) for k in range(4)])
dome = lambda R, H_: (lambda z, a: ((lambda q: (q*cos(a), q*sin(a)))(R*max(.02, 1-(max(z, 0)/(H_*1.03))**2.1)**.62)))
def orat(a_, b_, H_):
    def f(z, a): t = max(z, 0)/H_; A_, B_ = a_*(1-.20*t**1.3), b_*max(.03, 1-t**1.75); c, s = cos(a), sin(a); k = (abs(c)**7+abs(s)**7)**(-1/7); return A_*c*k, B_*s*k
    return f
for (x, y, k, a), h in zip(HOUSES, HZ):
    F = Frame(x, y, h-2, a); ent('misc_model', W0, (x, y, h-2), model='models/map_objects/is/%s.md3' % ('beehive' if k == 'b' else 'oratory'), angle=a, _castshadows=1, _receiveshadows=1)
    if k == 'b': ringwall(F, dome(112, 150), dome(84, 128), 150, 16, 23, [-10, 78, 124]); cyl(F, 52, 12, 122, 150, SOLID, 10); [light(F, 0, 0, z, 75, '.8 .88 1') for z in (34, 104)]
    else:
        P, Q = orat(150, 112, 196), orat(118, 80, 168); zs = [-10, 78, 118, 160]
        for z0, z1 in zip(zs, zs[1:]):
            o0, o1, i0, i1 = P(z0, 0)[0], P(z1, 0)[0], Q(z0, 0)[0], Q(z1, 0)[0]; w0, w1, v0, v1 = P(z0, pi/2)[1], P(z1, pi/2)[1], Q(z0, pi/2)[1], Q(z1, pi/2)[1]
            for s in (-1, 1): A = [(-o0, s*v0, z0), (o0, s*v0, z0), (o0, s*w0, z0), (-o0, s*w0, z0)]; B = [(-o1, s*v1, z1), (o1, s*v1, z1), (o1, s*w1, z1), (-o1, s*w1, z1)]; hull(F, [(A, SOLID), (B, SOLID)]+[([A[q], A[(q+1) % 4], B[(q+1) % 4], B[q]], SOLID) for q in range(4)])
            for s in (-1, 1):
                for y0, y1 in ((-v0, v0),) if s < 0 or z0 >= 78 else ((-v0, -23), (23, v0)): f = v1/v0 if v0 else 1; A = [(s*i0, y0, z0), (s*o0, y0, z0), (s*o0, y1, z0), (s*i0, y1, z0)]; B = [(s*i1, y0*(f if abs(y0) > 24 else 1), z1), (s*o1, y0*(f if abs(y0) > 24 else 1), z1), (s*o1, y1*(f if abs(y1) > 24 else 1), z1), (s*i1, y1*(f if abs(y1) > 24 else 1), z1)]; hull(F, [(A, SOLID), (B, SOLID)]+[([A[q], A[(q+1) % 4], B[(q+1) % 4], B[q]], SOLID) for q in range(4)])
        box(F, (-128, -38, 158), (128, 38, 192), SOLID); box(F, (-124, -21, 154), (124, 21, 166), 'is/stone'); [light(F, x, 0, z, 60, '.8 .88 1') for x, z in ((60, 36), (-50, 36), (0, 110))]
# dry stone walls
def near_house(x, y): return any(math.hypot(x-a, y-b) < 215 for a, b, *_ in HOUSES)
nw = 0
for D in dykes():
    Q = [D[0]]
    for (ax, ay), (bx, by) in zip(D, D[1:]):
        n = max(1, round(math.hypot(bx-ax, by-ay)/95)); Q += [(ax+(bx-ax)*i/n, ay+(by-ay)*i/n) for i in range(1, n+1)]
    J = []          # the pieces share their corners: along the wall no slit and no step
    for i, (x, y) in enumerate(Q):
        (ax, ay), (bx, by) = Q[max(i-1, 0)], Q[min(i+1, len(Q)-1)]; l = math.hypot(bx-ax, by-ay); nx, ny = -(by-ay)/l, (bx-ax)/l; z = floor_z(x, y); h = 38+4*math.sin(x*.37+y*.61)
        J.append([(x+nx*13, y+ny*13, z-22), (x-nx*13, y-ny*13, z-22), (x-nx*8, y-ny*8, z+h), (x+nx*8, y+ny*8, z+h)])
    keep = []
    for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
        z0, z1, xm, ym = floor_z(x0, y0), floor_z(x1, y1), (x0+x1)/2, (y0+y1)/2
        keep.append(not (min(z0, z1) < 30 or abs(z1-z0) > 60 or near_house(xm, ym) or land.way(xm, ym, land.GLEN) < 75 or land.road(xm, ym)[0] < 235 or math.hypot(xm-land.QUARRY[0], ym-land.QUARRY[1]) < 800))
    for i, k in enumerate(keep):
        if not k: continue
        a, b = J[i], J[i+1]; A = [a[0], b[0], b[1], a[1]]; B = [a[3], b[3], b[2], a[2]]; nw += 1
        for tri in ((0, 1, 2), (0, 2, 3)):
            side = lambda p, q: CAULK if {p, q} == {0, 2} or ({p, q} == {1, 2} and i+1 < len(keep) and keep[i+1]) or ({p, q} == {0, 3} and i and keep[i-1]) else 'is/stone'
            hull(W0, [([A[q] for q in tri], CAULK), ([B[q] for q in tri], 'is/stone')]+[(f, side(tri[q], tri[(q+1) % 3])) for q in range(3) for f in ([A[tri[q]], A[tri[(q+1) % 3]], B[tri[(q+1) % 3]]], [A[tri[q]], B[tri[(q+1) % 3]], B[tri[q]]])])
# rocks: screes below the crags, single ones in the glens, big ones to hide behind
HULLS = json.load(open(HERE+'/island/rocks.json')); from scipy.spatial import ConvexHull; ROCKS = []; ENDS = [p[-1] for p in land.ROADP]
def free(x, y, r):
    if any(math.hypot(x-a, y-b) < 235+r for a, b, *_ in HOUSES) or land.road(x, y)[0] < 212+r or land.way(x, y, land.GLEN) < 85+r or any(math.hypot(x-a, y-b) < 420+r for a, b in ENDS): return False
    if x < land.EXIT[0]+230 and x > -2700 and abs(y-land.EXIT[1]) < 300-.3*(x-land.EXIT[0])+r or CLX0 < x < CLX1 and y > land.CLIFF-50-r: return False
    return math.hypot(x-land.QUARRY[0], y-land.QUARRY[1]) > 330 and all(math.hypot(x-a, y-b) > .8*(r+q) for a, b, q in ROCKS)
H_ = 170; import random; MOAI = json.load(open(HERE+'/island/moai.json')); STAND = []
def moai(x, y, z, a, name, s=1.):
    """x, y, z: its foot; the face looks along a"""
    ent('misc_model', W0, (x, y, z), model='models/map_objects/is/moai_%s.md3' % name, angle=round(a), modelscale=round(s, 2), _castshadows=1, _receiveshadows=1); F = Frame(x, y, z, round(a)); STAND.append((x, y, s, name))
    for P in MOAI[name]: P = [tuple(v*round(s, 2) for v in p) for p in P]; hull(F, [([P[i] for i in f], SOLID) for f in ConvexHull(P).simplices])
    ROCKS.append((x, y, 48*s)) if name.endswith(('up', 'lean', 'back')) else [ROCKS.append((x+q*s*cos(math.radians(a))*(1 if name.endswith('face') else -1), y+q*s*sin(math.radians(a))*(1 if name.endswith('face') else -1), 45*s)) for q in (0, 60, 120)]
def rock(x, y, s, k=None):
    k = R.randrange(6) if k is None else k; a = R.uniform(0, 360); zs = [floor_z(x+22*s*cos(t), y+22*s*sin(t)) for t in range(6)]; z = .35*floor_z(x, y)+.65*min(zs)+32*s*R.uniform(.05, .25); ROCKS.append((x, y, 32*s)); ent('misc_model', W0, (x, y, z), model='models/map_objects/is/rock%d%s.md3' % (k, '' if s > 1.9 else '_m' if s > .8 else '_s'), angle=round(a), modelscale=round(s, 2), _castshadows=1 if s > .5 else 0, _receiveshadows=1)
    if s < .55: return
    P = [tuple(v*s for v in p) for p in HULLS[k]]; hull(Frame(x, y, z, round(a)), [([P[i] for i in f], SOLID) for f in ConvexHull(P).simplices])
RM = random.Random(11)
# the way of the two figures that are walked: the last part of each road, a ramp, the free place on the platform. For the game code
WG, WS = 30., 1.12; W_ = []
for w, (p, ago) in enumerate(zip(land.ROADP, (3600, 3000))):
    (ax, ay), (bx, by) = p[-8], p[-1]; a = math.atan2(by-ay, bx-ax); z0 = floor_z(bx, by); F = Frame(bx+cos(a)*150, by+sin(a)*150, z0, math.degrees(a)); q = [(float(x), float(y), floor_z(float(x), float(y))) for x, y in p[-ago//60:-2]]
    lo = [(-290, -64, -150), (-68, -64, -150), (-68, 64, -150), (-290, 64, -150)]; zr = floor_z(*F.p((-290, 0, 0))[:2])-z0-2; hi = [(-290, -64, zr), (-68, -64, 39.5), (-68, 64, 39.5), (-290, 64, zr)]; hull(F, [(lo, CAULK), (hi, 'is/stone')]+[([lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]], 'is/stone') for i in range(4)])
    q = [v for v in q if (v[0]-F.x)*cos(a)+(v[1]-F.y)*sin(a) < -300]+[F.p((x, 0, zr+(39.5-zr)*min(1, max(0, (x+290)/222)))) for x in range(-290, 7, 37)]; q.append(F.p((6, 0, 39.5))); d = np.r_[0, np.cumsum([math.dist(u[:2], v[:2]) for u, v in zip(q, q[1:])])]; s = np.arange(0, d[-1]+WG*.5, WG); s[-1] = min(s[-1], d[-1]); W_.append(np.stack([np.interp(s, d, [v[k] for v in q]) for k in range(3)], 1))
n = max(map(len, W_)); open(HERE+'/../code/OpenJK/code/game/dv_island_data.h', 'w').write('// written by tools/make_island.py: the way of the walked figures, one point every WK_GRID units\n#define WK_GRID %.1ff\n#define WK_SCALE %.2ff\nstatic const int wkPathCount[2] = { %d, %d };\nstatic const float wkPath[2][%d][3] =\n{\n%s\n};\n' % (WG, WS, len(W_[0]), len(W_[1]), n, ',\n'.join('{ '+', '.join('{ %.1ff, %.1ff, %.1ff }' % tuple(v) for v in w)+' }' for w in W_)))
# a row on each platform with their backs to the sea, the place in the middle waits for the one that is walked there
for w, p in enumerate(land.ROADP):
    (ax, ay), (bx, by) = p[-8], p[-1]; a = math.atan2(by-ay, bx-ax); F = Frame(bx+cos(a)*150, by+sin(a)*150, floor_z(bx, by), math.degrees(a))
    for i, k in enumerate((-3.35, -1.75, 1.75, 3.35)): x, y, z = F.p((6, k*92, 38)); moai(x, y, z, math.degrees(a)+180+RM.uniform(-4, 4), 'abc'[(i+w) % 3]+'_up', RM.uniform(.98, 1.22))
# along the roads: fallen ones and one that leans
for w, i, side, name in ((0, 70, 1, 'a_face'), (0, 135, -1, 'c_lean'), (0, 178, 1, 'b_lying'), (1, 62, -1, 'b_lying'), (1, 118, 1, 'a_lean'), (1, 160, -1, 'a_face')):
    p = land.ROADP[w]; (ax, ay), (bx, by) = p[i], p[i+1]; l = math.hypot(bx-ax, by-ay); x, y = ax-(by-ay)/l*side*290, ay+(bx-ax)/l*side*290; flat = name.endswith(('face', 'lying')); s = RM.uniform(.95, 1.15); a = math.degrees(math.atan2(by-ay, bx-ax))+RM.uniform(-35, 35)
    if flat:
        t = math.radians(a) if name.endswith('face') else math.radians(a+180); z = min(floor_z(x+q*s*cos(t), y+q*s*sin(t)) for q in (0, 55, 110, 165))+13*s
    else: z = min(floor_z(x+30*cos(q), y+30*sin(q)) for q in range(6))-24
    moai(x, y, z, a, name, s)
# in the quarry: unfinished ones
qx, qy, _ = land.QUARRY; moai(qx+230, qy-250, land.QZ-14, 200, 'raw_up', 1.15); moai(qx+330, qy+60, land.QZ+12, 20, 'raw_lying', 1.1); moai(qx-40, qy-330, land.QZ+12, 250, 'raw_lying', .95)
# buried to the shoulders on the slopes above the hamlets: cover with a view
SPOTS = ((1200, -6850), (-1700, -400), (2950, 6550), (-8600, 1100), (8800, -800))
for cx, cy in SPOTS:
    n = tries = 0
    while n < 4 and tries < 900:
        tries += 1; t, d = RM.uniform(0, 6.283), RM.uniform(520, 1150); x, y = cx+d*cos(t), cy+d*sin(t); g = floor_z(x, y); g0 = floor_z(cx, cy); sl = max(abs(floor_z(x+60*cos(q), y+60*sin(q))-g) for q in range(6))
        if g < g0+(35 if tries < 600 else -20) or sl > 34 or not free(x, y, 60) or any(math.hypot(x-u, y-v) < 330 for u, v, *_ in STAND): continue
        name = RM.choice(('a_up', 'b_up', 'c_up', 'a_lean', 'b_back')); s = RM.uniform(1.0, 1.3); moai(x, y, min(floor_z(x+34*cos(q), y+34*sin(q)) for q in range(6))-H_*s*(.26 if name.endswith('up') else .30), RM.uniform(0, 360) if name == 'b_back' else math.degrees(math.atan2(cy-y, cx-x))+RM.uniform(-40, 40), name, s); n += 1
# on the hill over the hangar: figures and stones, the man with the rifle stands between them
for x, y, name, a, s in ((-905, 8800, 'c_up', 215, 1.25), (-1015, 8905, 'a_lean', 250, 1.15), (-430, 8990, 'b_up', 180, 1.2), (60, 8820, 'a_up', 120, 1.1), (-620, 8560, 'b_back', 60, 1.2)): moai(x, y, min(floor_z(x+34*cos(q), y+34*sin(q)) for q in range(6))-H_*s*.27, a, name, s)
for x, y, s in ((-1010, 8745, 2.9), (-1085, 8825, 1.7), (-820, 8895, 2.2), (-700, 9040, 3.1), (-250, 8900, 2.6), (-140, 9050, 1.8), (190, 8960, 2.8), (-470, 8700, 1.6), (-1290, 9010, 2.3), (330, 8620, 2.0)): rock(x, y, s)
print(len(STAND), 'stone figures', [(round(x), round(y), m) for x, y, s, m in STAND])
big = 0
while big < 40:
    x, y = R.uniform(-HX, HX), R.uniform(-HY, HY); s = R.uniform(2.0, 4.0)
    if floor_z(x, y) < 60 or min(land.way(x, y, p) for p in (land.GLEN, land.GLEN2, land.GLEN3)) > 1700 or not free(x, y, 32*s+40) or any(q > 60 and math.hypot(x-a, y-b) < 700 for a, b, q in ROCKS): continue
    rock(x, y, s); big += 1
    for _ in range(R.randrange(1, 5)):
        t, d = R.uniform(0, 6.3), 32*s*R.uniform(1.1, 2.2); u, v = x+d*cos(t), y+d*sin(t)
        if free(u, v, 10): rock(u, v, R.uniform(.25, .8))
for _ in range(17000):
    x, y = R.uniform(-HX, HX), R.uniform(-HY, HY); z = floor_z(x, y) if abs(x) < HX and abs(y) < HY else -99
    if z < -25: continue
    k = kind(x, y); up = 0
    for d in (260, 520):
        for t in range(6): u, v = x+d*cos(t*pi/3), y+d*sin(t*pi/3); up = max(up, .5 if floor_z(u, v) > z+60 and kind(u, v) == 'scree' else 0)
    chance = {'scree': .22, 'moor': .035, 'heather': .03, 'meadow': .015, 'wet': .02, 'bracken': .02, 'dune': .03, 'bare': .02}[k]
    if R.random() < max(chance, up*.45):
        s = min(2.6, .30*math.exp(abs(R.gauss(0, .75))))
        if free(x, y, 32*s): rock(x, y, s)
print(len(ROCKS), 'rocks'); print('cover', [(round(a), round(b), round(q)) for a, b, q in ROCKS if q > 85][:12])
# platforms at the ends of the two roads: the figures will stand on them with their backs to the sea
for p in land.ROADP:
    (ax, ay), (bx, by) = p[-8], p[-1]; a = math.atan2(by-ay, bx-ax); F = Frame(bx+cos(a)*150, by+sin(a)*150, floor_z(bx, by), math.degrees(a))
    for k in range(-4, 5): box(F, (-70+R.uniform(-5, 5), k*92-45.5, -160), (70+R.uniform(-5, 5), k*92+45.5, 40+R.uniform(-1.5, 1.5)), 'is/stone')
    for k in range(-3, 4): box(F, (-108+R.uniform(-5, 5), k*92-45, -160), (-72, k*92+45, 20+R.uniform(-2, 2)), 'is/stone')
# speeders at the beach and in the middle; Nara lands in the south bay
def ground(x, y, up=30): return (x, y, floor_z(x, y)+up)
SX, SY = land.GLEN[0][0], land.GLEN[0][1]
while floor_z(SX, SY) < 24: SY += 40
AX, AY, AA = 700, -18000, 87.6          # she arrives over the sea and lands in the south bay, dv_island.cpp puts her on the speeder
for x, y, a in ((-1100, -500, 90),): ent('NPC_Vehicle', W0, ground(x, y, 40), NPC_type='swoop', angle=a)
ent('NPC_Vehicle', W0, (AX, AY, 40), NPC_type='swoop', angle=AA); ent('info_player_start', W0, (AX, AY-120, 40), angle=AA)
tops = []          # mist around the summits
for i in np.argsort(-GZ.ravel()):
    a, b = divmod(int(i), GZ.shape[1]); x, y, z = float(GX[a]), float(GY[b]), float(GZ[a, b])
    if z < 1250 or len(tops) >= 15: break
    if all(math.hypot(x-u, y-v) > 1250 for u, v in tops): tops.append((x, y)); ent('misc_model', W0, (x, y, z-60), model='models/map_objects/is/mist.md3', angle=R.randrange(360), modelscale=round(R.uniform(2.6, 3.8), 2), _castshadows=0, _receiveshadows=0)
print(len(tops), 'summits in the mist')
# ---- the hangar with the TIE fighter, inside the hill. Local: the gate looks along +x, the small way out lies on the left (+y)
hx, hy, hz, ha = land.HANGAR; HF = Frame(hx, hy, hz, ha); IM = 'imperial/'; OW, IW, FL, TR = IM+'outside_wall_base2', IM+'wall_6', IM+'e_concretefloor_2', IM+'trim_2'; ROCKT = 'is/rock'
YE, YW, TU, TL = -470, 350, (-218, -74), 1000          # walls, the tunnel lies at x = TU and ends at y = TL
box(HF, (-430, YE, -40), (420, YW, 2), CAULK, FL)
def slab(a, b, inn): box(HF, a, b, inn)
slab((-430, YE, 2), (-400, YW, 430), IW); slab((-400, YE, 2), (400, YE+30, 430), IW)
slab((-400, YW-30, 2), (TU[0], YW, 430), IW); slab((TU[1], YW-30, 2), (400, YW, 430), IW); slab((TU[0], YW-30, 152), (TU[1], YW, 430), IW)
slab((370, 180, 2), (400, YW-30, 430), IW); slab((370, YE+30, 2), (400, -180, 430), IW); slab((370, -180, 350), (400, 180, 430), IW)
box(HF, (-430, YE, 430), (400, YW, 462), CAULK, None, OW)
for s, y0, y1 in ((-1, -182, -1), (1, 1, 182)): bent('func_door', lambda: box(HF, (346, y0, 3), (364, y1, 350), IM+'e_door1'), targetname='is_gate', angle=(ha+s*90) % 360, speed=55, lip=10, wait=-1, spawnflags=0, dmg=0, soundset='door_large1')
for x in (-300, -60, 180):
    for y in (-370, -210, 210): box(HF, (x-46, y-16, 420), (x+46, y+16, 431), IM+'light_hanger'); light(HF, x, y, 372, 900, '.80 .90 1')
    w = -252 if x == -300 else x+104          # on this side one stands beside the tunnel, not in front of it
    box(HF, (w, YW-51, 2), (w+22, YW-30, 430), TR); box(HF, (x+104, YE+30, 2), (x+126, YE+51, 430), TR)
light(HF, -130, 0, 340, 700, '.8 .9 1'); light(HF, 100, 0, 110, 420, '.8 .9 1'); light(HF, 300, 0, 300, 600, '.8 .9 1'); light(HF, 520, 0, 250, 460, '1 .82 .6')
for x, y, a in ((250, 268, 85), (-330, 250, 0), (-290, 270, 25), (90, 286, 90), (330, 280, 10)): crate(HF, x, y, 2, a)
# the gate: a passage through the rock, a sill, a slope down into the water
GO = 600          # how far the frame stands out
for s in (-1, 1): box(HF, (400, min(s*180, s*222), -210), (GO, max(s*180, s*222), 392), OW)
box(HF, (400, -180, 350), (GO, 180, 392), OW); box(HF, (400, -180, -210), (GO, 180, 1), OW, FL)
for s in (-1, 1): box(HF, (GO-14, min(s*172, s*234), -210), (GO+10, max(s*172, s*234), 404), TR)
box(HF, (GO-14, -234, 342), (GO+10, 234, 404), TR)
lo = [(GO, -180, -210), (GO+420, -180, -210), (GO+420, 180, -210), (GO, 180, -210)]; hi = [(GO, -180, 1), (GO+420, -180, -140), (GO+420, 180, -140), (GO, 180, 1)]; hull(HF, [(lo, CAULK), (hi, FL)]+[([lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]], OW) for i in range(4)])
# the cliff: a net of points in front of the cut edge of the hill, each pushed out or in a little
RC = random.Random(5); CLIFFT = 'is/cliff'; XS = sorted({float(x) for x in GX if CLX0 <= x <= CLX1} | {float(x)+STEP/2 for x in GX if CLX0 <= x < CLX1} | {hx-222., hx+222.}); XS = [x for x in XS if abs(abs(x-hx)-222) < 1 or abs(abs(x-hx)-222) > 40]
LV = [-150., -50., 25., 110., 195., 280., hz+392., 530., 620., 700.]; KG = LV.index(hz+392.); zt = {x: float(np.interp(x, GX, GZ[:, int(round((land.CLIFF-GY[0])/STEP))])) for x in XS}; PT = {}
def out(x, z):
    """how far the rock stands out: buttresses and gullies, ledges that step back"""
    u = 70+430*(float(land.fbm(x/300+3, z/620+1, 2, 2))-.5)+190*(float(land.fbm(x/110, z/100, 2, 6))-.5); s = (z+30*math.sin(x/170))/215; return max(16, u+46*(3.2-(math.floor(s)+min(1, (s%1)*3.2))))
for a, x in enumerate(XS):
    e = min(1, min(x-CLX0, CLX1-x)/260); gate = abs(abs(x-hx)-222) < 1
    for k in range(len(LV)+1):
        last = k == len(LV); z = zt[x] if last else min(LV[k], zt[x]-1); z += 0 if k in (0, KG) or last or z > zt[x]-50 else RC.uniform(-22, 22); near = max(0, 1-max(0, abs(x-hx)-222)/160)*(k <= KG)
        o = 14 if last or z > zt[x]-3 else 14+e*out(x, z)*min(1, .22+(zt[x]-z)/300); o = o*(1-near)+min(o, 118)*near
        PT[a, k] = (x+(0 if gate or a in (0, len(XS)-1) else RC.uniform(-22, 22)), land.CLIFF+o, min(z, zt[x]))
def plate(T):
    B = [(x, land.CLIFF-14, z) for x, y, z in T]; n = cross(sub((T[1][0], 0, T[1][2]), (T[0][0], 0, T[0][2])), sub((T[2][0], 0, T[2][2]), (T[0][0], 0, T[0][2])))
    if math.sqrt(dot(n, n)) > 500: hull(W0, [(T, CLIFFT), (B, CAULK)]+[([T[k], T[(k+1) % 3], B[(k+1) % 3], B[k]], CLIFFT if max(T[k][2], T[(k+1) % 3][2]) > min(zt.values()) and min(zt[min(XS, key=lambda q: abs(q-T[j][0]))]-T[j][2] for j in (k, (k+1) % 3)) < 4 else CAULK) for k in range(3)])
for a in range(len(XS)-1):
    for k in range(len(LV)):
        if abs((XS[a]+XS[a+1])/2-hx) < 222 and k < KG: continue          # the gate
        q = [PT[a, k], PT[a+1, k], PT[a+1, k+1], PT[a, k+1]]
        for t in ((0, 1, 2), (0, 2, 3)) if RC.random() < .5 else ((0, 1, 3), (1, 2, 3)): plate([q[i] for i in t])
# boulders at its foot
def boulder(x, y, z, s): k = RC.randrange(6); a = RC.randrange(360); ent('misc_model', W0, (x, y, z), model='models/map_objects/is/rock%d%s.md3' % (k, '' if s > 1.9 else '_m'), angle=a, modelscale=round(s, 2), _castshadows=1, _receiveshadows=1); P = [tuple(v*s for v in p) for p in HULLS[k]]; hull(Frame(x, y, z, a), [([P[i] for i in f], SOLID) for f in ConvexHull(P).simplices])
for x in range(-2200, 1090, 74):
    if abs(x-hx) < 330: continue
    s = RC.uniform(1.3, 4.2); boulder(x+RC.uniform(-30, 30), land.CLIFF+RC.uniform(150, 330), RC.uniform(-46, -6)*s/2, s)
for x in (CLX0, CLX1): T = [(land.CLIFF, zt[float(x)]), (land.CLIFF+STEP, -150), (land.CLIFF, -150)]; hull(W0, [([(x+d, y, z) for y, z in T], CLIFFT) for d in (-8, 8)]+[([(x+d, *T[(k+e) % 3]) for d, e in ((-8, 0), (-8, 1), (8, 1), (8, 0))], CLIFFT) for k in range(3)])
# the tunnel to the west, cut into the rock, ribs of steel, a few lamps
box(HF, (TU[0]-24, YW, -40), (TU[1]+24, TL, 2), ROCKT, FL); box(HF, (TU[0]-24, YW, 152), (TU[1]+24, TL, 176), ROCKT)
for x0, x1 in ((TU[0]-24, TU[0]), (TU[1], TU[1]+24)): box(HF, (x0, YW, 2), (x1, TL, 152), ROCKT)
for y in range(YW+6, TL, 157):
    for x0, x1 in ((TU[0], TU[0]+8), (TU[1]-8, TU[1])): box(HF, (x0, y, 2), (x1, y+14, 152), TR)
    box(HF, (TU[0]+8, y, 143), (TU[1]-8, y+14, 152), TR)
    if y < TL-250: box(HF, (-160, y+70, 148), (-132, y+100, 152), IM+'light_hanger'); light(HF, -146, y+85, 118, 170, '1 .78 .5')
for x0, x1 in ((TU[0]-30, TU[0]), (TU[1], TU[1]+30)): box(HF, (x0, TL-16, -30), (x1, TL+8, 184), OW)
box(HF, (TU[0]-30, TL-16, 152), (TU[1]+30, TL+8, 184), OW)
def inside(x, y):
    u, v = y-hy, hx-x; return -400 < u < 600 and (YE+30 < v < YW-30 if u < 370 else abs(v) < 180) or TU[0] < u < TU[1] and YW-31 < v < TL+8
def gz(x, y): return hz+2 if inside(x, y) else floor_z(x, y)
for s in (-1, 1): box(HF, (-130-112, s*116-9, 2), (-130+112, s*116+9, 298), SOLID)          # the wings of the TIE fighter, its picture is drawn by the game code
box(HF, (-130-50, -50, 96), (-130+50, 50, 205), SOLID); ent('info_notnull', HF, (-130, 0, 151), targetname='is_tie', angle=ha); ent('target_level_change', HF, (0, 0, 300), targetname='is_end', mapname='disconnect', spawnflags=2)
for q, c in enumerate(('item_medpak_instant', 'ammo_powercell', 'ammo_blaster', 'item_shield_sm_instant')): ent(c, HF, (-375, -150+q*42, 20))
# ---- books, guards, things to find
import random as _r; RB = _r.Random(29); BOOKS = (4, 12, 9, 16, 21)          # numbers in HOUSES: middle, west, north, east, the lonely one in the mist
ST, OFF, SNI = 'NPC_Stormtrooper', 'NPC_Imperial', 'NPC_Rodian'; WAND = dict(spawnscript='common/wander')
def spot(x, y, hw=22):
    for r in range(0, 330, 14):
        for k in range(10 if r else 1):
            u, v = x+r*cos(k*.63), y+r*sin(k*.63); z = floor_z(u, v)
            if not solid_at(u, v, z, hw, 12, 80) and all(abs(floor_z(u+20*cos(q), v+20*sin(q))-z) < 17 for q in range(6)): return u, v
    raise SystemExit('no free spot at %d %d' % (x, y))
def man(c, x, y, a=0, **k): x, y = spot(x, y); kit.ent(c, W0, (x, y, floor_z(x, y)+32), angle=int(a) % 360, **k)
def candles(F, x, y, z): ent('misc_model', F, (x, y, z), model='models/map_objects/is/candles.md3', _castshadows=0); ent('misc_model', F, (x, y, z), model='models/map_objects/is/flames.md3', _castshadows=0); light(F, x+8, y, z+16, 210, '1 .70 .36')
for n, i in enumerate(BOOKS):
    x, y, k, a = HOUSES[i]; F = Frame(x, y, HZ[i], a); bx = -58 if k == 'o' else -44; box(F, (bx-15, -19, -12), (bx+15, 19, 33), 'is/stone'); ent('info_notnull', F, (bx+2, 1, 33.5), targetname='is_book%d' % n, angle=a+90+RB.randint(-14, 14)); candles(F, bx-6, -13, 33)
    for s in (-1, 1): man(ST, *F.p((172, s*62, 0))[:2], a)
TEAMS = {4: ((ST, 420, 40, 1), (ST, 520, 190, 1)), 12: ((ST, 430, 20, 1), (ST, 600, 140, 1), (OFF, 260, 60, 0)), 9: ((ST, 450, 60, 1), (ST, 560, 200, 1), (ST, 620, 320, 0), (SNI, 700, 100, 0)), 16: ((ST, 420, 330, 1), (ST, 520, 110, 1), (ST, 640, 220, 0), (OFF, 300, 30, 0)), 21: ((ST, 330, 60, 1), (ST, 380, 220, 1), (SNI, 300, 140, 0))}
for i, L in TEAMS.items():
    x, y, _, a = HOUSES[i]
    for c, d, t, w in L: t = math.radians(a+t); man(c, x+d*cos(t), y+d*sin(t), math.degrees(t), **(dict(WAND) if w else {}), **(dict(health=60) if c == OFF else {}))
# at the hangar: two outside beside the way in, one with a rifle on the hill, two in the tunnel, the crew in the hall; more when the alarm goes off
def crew(c, u, v, a=0, **k): p = HF.p((u, v, 0)); kit.ent(c, W0, (p[0], p[1], hz+34), angle=(ha+a) % 360, **k)
for x, y, a in ((-1700, 8400, 200), (-1720, 8790, 150)): man(ST, x, y, a)
man(ST, -2050, 8560, 180, **WAND); man(SNI, -940, 8850, 215)
for u, a in ((-245, 90), (-45, 90)): crew(ST, u, 285, a)          # beside the tunnel, not in it: speeders come through
for c, u, v, a in ((ST, 40, 250, 200), (ST, -350, 40, 0), (ST, 300, -120, 180), (ST, -360, -200, 90), (ST, 330, 150, 180), (OFF, -350, 150, 0)): crew(c, u, v, a, **(dict(health=60) if c == OFF else {}))
crew(ST, 220, 60, 90, **WAND)
for c, u, v in (('NPC_HazardTrooper', 60, 0), (ST, 120, 230), (ST, 200, -200)): crew(c, u, v, targetname='is_alarm')
for n in range(4): p = HF.p((-300+n*40, -140, 60)); kit.ent(ST, W0, p, angle=ha, targetname='is_rider%d' % n, NPC_targetname='is_r%d' % n)
for n in range(10): p = HF.p((-385+n*75, -365, 44)); kit.ent('NPC_Vehicle', W0, p, NPC_type='swoop', angle=(ha+90) % 360, targetname='is_park%d' % n)          # the game puts them there at the start, dv_escape.cpp
kit.ent('NPC_Vehicle', W0, HF.p((-300, 120, 60)), NPC_type='swoop', angle=ha, targetname='is_ride')
# some of the empty houses hold something
for i, L in {0: ('ammo_powercell', 'ammo_blaster'), 3: ('item_medpak_instant',), 6: ('ammo_powercell',), 10: ('ammo_powercell', 'item_shield_sm_instant'), 13: ('ammo_powercell',), 17: ('ammo_blaster', 'item_medpak_instant'), 18: ('ammo_powercell', 'ammo_powercell'), 19: ('item_shield_lrg_instant',), 20: ('ammo_powercell', 'item_medpak_instant'), 22: ('ammo_powercell', 'item_shield_sm_instant'), 23: ('ammo_powercell',), 24: ('item_shield_sm_instant',)}.items():
    x, y, k, a = HOUSES[i]; F = Frame(x, y, HZ[i], a)
    for q, c in enumerate(L): ent(c, F, (-30, -18+36*q, 20))
# paths for the guards around their houses
def ok(x, y): z = gz(x, y); return z > 20 and math.hypot(x+1100, y+500) > 110 and not solid_at(x, y, z, 27, 14, 93) and all(abs(gz(x+u, y+v)-z) < 17 for u, v in ((24, 0), (-24, 0), (0, 24), (0, -24)))
def clear(a, b):
    n = int(math.dist(a, b)/14)+1; zs = []
    for k in range(n+1):
        x, y = a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n; z = gz(x, y)
        if solid_at(x, y, z, 19) or (zs and abs(z-zs[-1]) > 11): return False
        zs.append(z)
    return True
NAV, first = [], 0; COVER = 0
for i in BOOKS+(99,):
    x, y, k, a = HOUSES[i] if i < 99 else (hx, hy, '', ha); F = Frame(x, y, HZ[i] if i < 99 else hz, a); P_ = []
    def add(u, v, gap):
        if ok(u, v) and all(math.dist((u, v), p) > gap for p in P_): P_.append((u, v))
    for d in (-6, 40, 100, 165, 240) if i < 99 else (): add(*F.p((d, 0, 0))[:2], 40)
    for u, v in () if i < 99 else ((250, 0), (130, 150), (130, -190), (250, 170), (250, -210), (0, 210), (0, -215), (-146, 215), (-146, -215), (-300, 170), (-300, -190), (-330, 0), (300, 90), *((-146, v) for v in range(320, 1330, 110))): add(*F.p((u, v, 0))[:2], 40)
    if i == 99: x, y = land.EXIT[0]-330, land.EXIT[1]          # and outside around the way in
    for _ in range(2600):
        if len(P_) > 62: break
        t, d = RB.uniform(0, 6.283), 950*math.sqrt(RB.random()); add(x+d*cos(t), y+d*sin(t), 118 if d < 450 else 175)
    links = {j: [] for j in range(len(P_))}; adj = {j: set() for j in links}
    for j, p in enumerate(P_):
        for d, m in sorted((math.dist(p, q), m) for m, q in enumerate(P_) if m != j and math.dist(p, q) < 360)[:9]:
            if len(links[j]) >= 4: break
            if m not in adj[j] and clear(p, P_[m]): links[j].append(m); adj[j].add(m); adj[m].add(j)
    left, groups = set(adj), []
    while left:
        seen, todo = {min(left)}, [min(left)]
        while todo:
            for m in adj[todo.pop()]-seen: seen.add(m); todo.append(m)
        groups.append(seen); left -= seen
    main = max(groups, key=len); print('paths at house', i, len(main), 'of', len(P_), 'inside', 0 in main)
    for j in sorted(main): u, v = P_[j]; ent('waypoint', W0, (u, v, max(gz(u+q, v+w) for q in (-17, 0, 17) for w in (-17, 0, 17))+31), spawnflags=0, targetname='nav_%d_%d' % (i, j), **{('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d_%d' % (i, m) for n, m in enumerate(links[j])})
    for u, v, q in sorted(ROCKS, key=lambda r: math.dist(r[:2], (x, y))):
        if math.dist((u, v), (x, y)) > 1000 or q < 24: continue
        t = RB.uniform(0, 6.283); u, v = u+(q+28)*cos(t), v+(q+28)*sin(t)
        if ok(u, v) and not (i == 99 and floor_z(u, v) > 300): ent('point_combat', W0, (u, v, floor_z(u, v)+27)); COVER += 1
print(COVER, 'cover points,', sum(e['classname'].startswith('NPC_') for e in ents), 'people and speeders')
save(sys.argv[1], dict(classname='worldspawn', message='The Island', _color='.84 .9 1', _minlight=46, gridsize='384 384 256', distanceCull=60000, _foghull=SKYI, fog='textures/is/haze', _blocksize='4096 4096 0'))
print(len(brushes), 'brushes', len(ents), 'entities', nw, 'pieces of wall; start', round(SX), round(SY))
