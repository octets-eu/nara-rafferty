"""Generates payday2.map: the second plan of Payday, after the drawing of the user (2026-12-30). First step: bare shapes only.
A round park, around it one ring of four white marble buildings: temple (the whole north, three halls), two small palaces, the bank in the south. Four streets run out into the sand.
The floor of temple and palaces lies a bit higher than a person; stairs lead up from the park and end half way between columns and wall.
Usage: python3 make_payday2.py out.map, then ../build.sh payday2 final"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *SC = dict(oak=.14, stripe=.11, parch=.1, terra=.1, old_380=.3, old_440=.3, old_500=.3, old_plain=.3, tiles=.1875, ground2=.75, wood=.12); old = kit.scale
kit.scale = lambda t: SC.get(t[3:].replace('_round', ''), .25) if t.startswith('pd/') else 1.1 if t == 'dv/sand_terrain' else old(t)
# --- old marble: the picture runs along the wall (unbent), its lower edge lies on the ground ------------------------------------------------
import json
AGED = [None]          # (first angle, last angle, name of the picture for the outside) while an old building is made
_hull = kit.hull
def hull(F, faces, detail=True):
    if AGED[0] is None: return _hull(F, faces, detail)
    a0, a1, out_ = AGED[0]; mid = (a0+a1)/2; new, along = [], []
    for f, t in faces:
        P_ = [F.p(v) for v in f]; z = [p[2] for p in P_]; e = None
        if t in ('pd/marble', 'pd/marble_wall', 'pd/marble_floor') and max(z)-min(z) > 1:
            A = P_[0]; B = max(P_, key=lambda p: math.hypot(p[0]-A[0], p[1]-A[1])); L_ = math.hypot(B[0]-A[0], B[1]-A[1])
            if L_ > 1 and abs(cross(sub(P_[1], P_[0]), sub(P_[2], P_[0]))[2]) < .02*L_*(max(z)-min(z)):          # upright
                rA, rB = math.hypot(*A[:2]), math.hypot(*B[:2]); c = [(A[i]+B[i])/2 for i in (0, 1)]; w = math.degrees(math.atan2(c[1], c[0])) % 360
                if abs(rA-rB) < 3: tA, tB = (math.radians(math.degrees(math.atan2(p[1], p[0])) % 360)*(1970 if rA > 1960 else rA) for p in (A, B)); outside = rA > 1968 or max(z) <= 73
                else: tA, tB = rA, rB; outside = min(abs(w-a0), abs(w-a1)) < .12 or max(z) <= 73
                e = (A, B, tA, tB); t = 'pd/'+(out_ if outside else 'old_plain') if t == 'pd/marble_wall' or (max(z)-min(z) > 60) else 'pd/old_marble'
                if t == 'pd/old_marble': e = None
        if e is None: t = {'pd/marble': 'pd/old_marble', 'pd/marble_wall': 'pd/old_plain', 'pd/marble_floor': 'pd/old_floor'}.get(t, t)
        new.append((f, t)); along.append(e)
    _hull(F, new, detail); rows = brushes[-1].split('\n')
    if len(rows) == len(new)+2:
        for i, e in enumerate(along):
            if e is None: continue
            A, B, tA, tB = e; nx, ny = B[1]-A[1], A[0]-B[0]; k = 1 if abs(nx) >= abs(ny) else 0; sc = (B[k]-A[k])/((tB-tA)/.3); q = rows[i+1].split(); j = q.index(new[i][1]); q[j+1:j+6] = ['%.4f' % ((tA/.3-A[k]/sc) % 4096), '0', '0', '%.6f' % sc, '.3']; rows[i+1] = ' '.join(q)
        brushes[-1] = '\n'.join(rows)
kit.hull = hull
F = W0; M, MW, MG, MR, WD, SKY, SAND = 'pd/marble', 'pd/marble_wall', 'pd/marble', 'pd/marble_round', 'pd/wood', 'pd/sky2', 'dv/sand_terrain'; IR, FL = 'pd/iron', 'pd/marble_floor'
PARK, EDGE, COL, FRONT, BACK = 1060, 1210, 1272, 1490, 1970          # radii: grass, foot of the platform, columns, wall, back wall
Z0, ZR, ZP, BZ = 72, 380, 440, 500          # floor on the platform, roofs of temple, palaces, bank: each a jump higher than the last (user)
HALF = (COL+FRONT)//2          # upper end of the stairs
ZC = 302          # upper end of the columns
STREETS = (0, 180, 239, 301); SW = 150          # middle of the streets, half their width
def P(r, a): return (r*cos(rad(a)), r*sin(rad(a)))
def _ent(cls, F=W0, p=(0, 0, 0), **k):          # exact places
    q = F.p(p); e = dict(classname=cls, origin='%.2f %.2f %.2f' % q); e.update({a: str(b) for a, b in k.items()}); ents.append(e)
ent = kit.ent = _ent
GRID = []          # angles at which every ring of a building is divided, so that floor, walls, steps and roof have the same corners and no gaps
def grid(a0, a1, marks, step=4):
    q = [a0]
    for m in sorted(marks)+[a1]:
        if m-q[-1] < .12: continue
        n = math.ceil((m-q[-1])/step-1e-6); b = q[-1]; q += [b+(m-b)*(i+1)/n for i in range(n)]
    GRID[:] = q
def sec(r0, r1, a0, a1, z0, z1, side, top=None, bot=None):          # piece of a ring
    if a1-a0 < .02: return
    pts = [a0]+[g for g in GRID if a0+.1 < g < a1-.1]+[a1]
    for b0, b1 in zip(pts, pts[1:]):
        q = [P(r0, b0), P(r1, b0), P(r1, b1), P(r0, b1)]; frustum(F, q, q, z0, z1, side, top, bot or side)
deg = lambda w, r: math.degrees(w/r)
def wall(r, th, a0, a1, z0, z1, op=(), tex=MW, sink=24, up=14):          # bent wall; op: (angle, width, from, to). It goes down into the floor and up into the roof, no gaps
    cur = a0; zz = z0; z0 -= sink; z1 += up
    for a, w, lo, hi in sorted(op):
        h = deg(w/2, r); sec(r, r+th, cur, a-h, z0, z1, tex); cur = a+h
        if lo > zz: sec(r, r+th, a-h, cur, z0, lo, tex)
        if hi < z1: sec(r, r+th, a-h, cur, hi, z1, tex)
    sec(r, r+th, cur, a1, z0, z1, tex)
def radial(a, r0, r1, z0, z1, th=20, gap=None, tex=MW):          # straight wall from the middle outwards
    G = Frame(0, 0, 0, a)
    for x0, x1, lo in ([(r0, r1, z0)] if not gap else [(r0, gap[0], z0), (gap[1], r1, z0), (gap[0], gap[1], gap[2])]): box(G, (x0, -th/2, lo), (x1, th/2, z1), tex)
def column(r, a, z0, z1, k=24):          # models of payday/make_columns.py, inside a simple solid shape
    x, y = P(r, a); n, rb, rt = ('1', 29, 23) if z1-z0 == 230 else ('2', 38, 30); assert z1-z0 in (230, 434); G = Frame(x, y, 0, a)
    ent('misc_model', G, (0, 0, z0), model='models/pd/column%s.md3' % (n+('o' if AGED[0] else '')), angle='%.1f' % a, _castshadows=1, _receiveshadows=1); cyl(G, rb-1, rt-1, z0, z1, SOLID, 10)
def flight(a, w, r0, r1, z, n=9):          # stairs that follow the curve of the building, a: middle, w: half the width in degrees; from r0 up to r1
    s = (r1-r0)/n
    for i in range(n): lo, hi = sorted((r0+s*i, r0+s*(i+1))); sec(lo, hi, a-w, a+w, -8, z*(i+1)/n, M)
def round_stairs(r0, r1, a, dirn, z0, z1, solid_from=None, n=None, run=21):          # along the wall, returns the angle of its upper end
    n = n or math.ceil((z1-z0)/16.3); s = deg(run, (r0+r1)/2)
    for i in range(n):
        b0, b1 = sorted((a+dirn*s*i, a+dirn*s*(i+1))); sec(r0, r1, b0, b1, z0 if solid_from is None else solid_from, z0+(z1-z0)*(i+1)/n, MG, M)
    return a+dirn*s*n
# --- world: sand to the horizon --------------------------------------------------------------------------------------------------------
E, H = 15000, 5200
for a, b in (((-E, -E, H), (E, E, H+16)), ((-E-16, -E, -128), (-E, E, H)), ((E, -E, -128), (E+16, E, H)), ((-E, -E-16, -128), (E, -E, H)), ((-E, E, -128), (E, E+16, H))): shell(a, b, SKY)
shell((-E, -E, -144), (E, E, -128), CAULK)
def ang(a, b): return abs((a-b+180) % 360-180)
def land(x, y):          # flat in town and on the streets, dunes outside
    r, t = math.hypot(x, y), math.degrees(math.atan2(y, x)); off = min(r*math.sin(rad(min(90, ang(t, s)))) for s in STREETS); k = smooth(8000, 10800, r)*smooth(700, 1900, off)
    d = (1-abs(2*vn(x/1500+7, y/2600+3, 3)-1))**1.3*330+vn(x/600, y/600, 4)*70; return k*d+smooth(9500, 14000, r)*smooth(750, 3400, off)*420
RR = [0, 500, 1000, 1500, 2000, 2500, 3000, 3600, 4400, 5400, 6600, 8000, 9000, 10000, 11200, 12600, 14600]; NA = 72
for i, (r0, r1) in enumerate(zip(RR, RR[1:])):
    for k in range(NA):
        a, b = 360*k/NA, 360*(k+1)/NA; q = [(*P(r, t), land(*P(r, t))) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]
        for t in ((0, 1, 2), (0, 2, 3)):
            v = [q[j] for j in t]
            if i == 0 and t == (0, 2, 3): continue
            lo = [(x, y, -100) for x, y, _ in v]; hull(F, [(v, SAND if r1 > 1500 else 'pd/ground2'), (lo, CAULK)]+[([lo[j], lo[(j+1) % 3], v[(j+1) % 3], v[j]], CAULK) for j in range(3)])
for k in range(48): a, b = k*7.5, k*7.5+7.5; q = [P(2484, a), P(2504, a), P(2504, b), P(2484, b)]; frustum(F, q, q, -40, 1500, CLIP)          # border, right behind the water (user: "no one goes collecting olives")
# --- park ------------------------------------------------------------------------------------------------------------------------------
sec(0.01, PARK, 0, 360, -20, 4, MG, 'pd/lawn_dry', step=15) if False else None
# mosaic floors, pictures of payday/make_mosaic.py; thin flat pieces just above the floor
def disc(G, r, z, tex): [patch(G, [[(r*q*cos(rad(b)), r*q*sin(rad(b)), z, .5+q*cos(rad(b))/2*.994, .5-q*sin(rad(b))/2*.994) for b in (a, a+15, a+30)] for q in (0, .5, 1)], 'pd/mos_'+tex) for a in range(0, 360, 30)]
def mosaic(a0, a1, name, middles):          # floor of a hall between two straight walls; middles: (angle, medallion)
    r0, r1 = FRONT+20, BACK-20; L = rad(a1-a0)*(r0+r1)/2; n = max(1, round(L/440)); k = round((a1-a0)/4); z = Z0+.5; T = 'pd/mos_'+name
    for i in range(k):
        b0, b1 = a0+(a1-a0)*i/k, a0+(a1-a0)*(i+1)/k; patch(F, [[(*P(r0-3+(r1-r0+6)*j/2, b0+(b1-b0)*m/2), z, n*(i+m/2)/k, 1-(-3+(r1-r0+6)*j/2)/440) for m in range(3)] for j in range(3)], T)
    for a, s in ((a0, 1), (a1, -1)):          # border along the straight walls, between the two long borders
        G = Frame(0, 0, 0, a); g = [[(r0+66+(r1-r0-132)*i/2, s*(8+70*j/2), z+.3, .7*i/2+(0 if name != 'left' else .0), 1-70*j/2/440) for j in range(3)] for i in range(3)]; patch(F if False else G, g if s > 0 else [q[::-1] for q in g], T)
    for a, m in middles: disc(Frame(*P(1700, a), 0, a-90), 150, z+.3, m)
def fountain(x, y):
    G = F.at(x, y); block(G, 230, 230); cyl(G, 100, 100, 0, 10, 'pd/old_marble', 32); ring(G, ngon(110, 32), ngon(92, 32), 0, 48, 'pd/old_round', 'pd/old_marble'); ent('misc_model', G, (0, 0, 2), model='models/pd/stones1.md3', angle=int(x*7) % 360, _castshadows=0)          # one light rim, no dark rings (user)
    disc(G, 95, 10.6, 'pool'); patch(G, [[(97*q_*cos(rad(45*i)), 97*q_*sin(rad(45*i)), 36, .5+q_*cos(rad(45*i)), .5+q_*sin(rad(45*i))) for q_ in (0, .5, 1)] for i in range(9)], 'pd/water'); cyl(G, 18, 14, 10, 88, 'pd/old_round', 12); cyl(G, 16, 50, 88, 104, 'pd/old_round', 16)
for r, a in ((640, 120), (700, 210), (720, 318), (620, 52)): fountain(*P(r, a))
for i, (r, a) in enumerate(((820, 95), (800, 150), (830, 190), (810, 247), (840, 293.5), (800, 28), (520, 170))): c = P(r, a); ent('misc_model', F, (*c, 2), model='models/pd/tree%d.md3' % (1+i % 2), angle=i*77 % 360, modelscale=1.1, _castshadows=1, _remap='models/pd/leaves;models/pd/leaves_dry'); cyl(F, 13, 11, 4, 170, SOLID, 8, None, *c); ent('misc_model', F, (*c, 2), model='models/pd/stones2.md3', angle=i*131 % 360, modelscale=(.9, 1.1, 1)[i % 3], _castshadows=0)
# the park is looked after by people (user): beds in rows around the fountains, a low edge of marble, four ways to the water. Pictures and models payday/make_flowers.py
for x, y in [P(r, a) for r, a in ((640, 120), (700, 210), (720, 318), (620, 52))]:
    for q in range(4):
        b = math.degrees(math.atan2(-y, -x))+45+90*q; G = Frame(x, y, 0, b); ent('misc_model', G, (0, 0, 4), model='models/pd/bed.md3', angle='%.1f' % (b % 360), _castshadows=0)
        def piece(r0, r1, a0, a1, z, tex, top=None, n=8):
            for i in range(n): c, d = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; k = [(r_*cos(rad(t)), r_*sin(rad(t))) for r_, t in ((r0, c), (r1, c), (r1, d), (r0, d))]; frustum(G, k, k, -6, z, tex, top)
        piece(129, 134, -38.4, 38.4, 8, 'pd/old_marble'); piece(177, 182, -38.4, 38.4, 8, 'pd/old_marble'); piece(134, 177, -38.4, -36.6, 8, 'pd/old_marble', None, 1); piece(134, 177, 36.6, 38.4, 8, 'pd/old_marble', None, 1); piece(134, 177, -36.6, 36.6, 4.5, 'pd/earth')
# outside, between the olive trees: wild lavender, daisies, everlastings (user: "lavender etc would fit outside between all the olive trees")
FLR = random.Random(17); wild = []
while len(wild) < 150:
    r, a = 2570+2300*FLR.random()**1.5, FLR.uniform(0, 360); x, y = P(r, a); near = lambda q, w: math.cos(rad(a-q)) > 0 and abs(r*math.sin(rad(a-q))) < w
    if any(near(q, 330) for q in STREETS) or any(near(q, 175) for q in (42, 90, 138, 209.5, 270, 330.5)) or any(math.hypot(x-u, y-v) < 250 for u, v in wild): continue
    wild.append((x, y)); k = FLR.random(); ent('misc_model', F, (x, y, 0), model='models/pd/field_%s.md3' % ('lavender1' if k < .34 else 'lavender2' if k < .68 else 'mixed'), angle='%.1f' % ((a+90+FLR.uniform(-9, 9)) % 360), modelscale='%.2f' % FLR.uniform(.9, 1.15), _castshadows=0)
for a in STREETS:          # the streets are only pebbles, dense in the middle
    ent('misc_model', F, (*P(1210, a), .6), model='models/pd/street0.md3', angle=a, modelscale=3.3333, _castshadows=0)
    for i in range(6): ent('misc_model', F, (*P(1960+1500*i, a), .6), model='models/pd/street.md3', angle=a, modelscale=3.3333, _castshadows=0)
# --- why there is a town: olive groves and water (user) ------------------------------------------------------------------------------------
import json; GR = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/payday/grove.json'))
for i, (x, y, k, z, a) in enumerate(GR['real']):
    ent('misc_model', F, (x, y, 0), model='models/pd/olive%d.md3' % (k+1), angle=a, modelscale=z, _castshadows=1); ent('misc_model', F, (x, y, .7), model='models/pd/patch.md3', angle=a, modelscale=z, _castshadows=0)
    if math.hypot(x, y) < 2500: cyl(F, 13*z, 9*z, 0, 80*z, SOLID, 6, None, x, y)
for n, x, y in GR['cells']: ent('misc_model', F, (x, y, 1), model='models/pd/%s.md3' % n, modelscale=10, _castshadows=1)
CANALS = (42, 90, 138, 209.5, 270, 330.5); C0, C1, CH, CW = 2400, 2460, 15, 9          # ring of water behind the buildings, low enough to step over, and channels out to the trees
def water(pts): patch(F, pts, 'pd/water')
grid(0, 360, [])
for a0, a1 in ((5, 175), (185, 234), (244, 296), (306, 355)):          # under the streets it runs in a pipe
    sec(C0-CW, C0, a0, a1, -8, CH, 'pd/old_marble'); sec(C1, C1+CW, a0, a1, -8, CH, 'pd/old_marble'); sec(C0, C1, a0, a1, -8, 1, 'pd/old_marble')
    for a, s in ((a0, -1), (a1, 1)): w = deg(14, C0)*s; sec(C0-CW-6, C1+CW+6, min(a, a+w), max(a, a+w), -8, CH+9, 'pd/old_marble')
    n = round((a1-a0)/4)
    for i in range(n): b0, b1 = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; water([[(*P(C0+30*j, b0+(b1-b0)*k/2), 9.5, (i+k/2)*1.3, j*.25) for j in range(3)] for k in range(3)])
for a in CANALS:
    G = Frame(0, 0, 0, a)
    for x0, x1 in ((C1+CW, 3600), (3600, 5200), (5200, 7600)):
        for s in (-1, 1): box(G, (x0, min(s*24, s*33), -8), (x1, max(s*24, s*33), CH), 'pd/old_marble')
        box(G, (x0, -24, -8), (x1, 24, 1), 'pd/old_marble'); n = round((x1-x0)/260); patch_ = lambda u0, u1: patch(G, [[(u0+(u1-u0)*k/2, -24+24*j, 9.5, (u0+(u1-u0)*k/2)/190, j*.2) for j in range(3)] for k in range(3)], 'pd/water'); [patch_(x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n) for i in range(n)]
GRID.clear()
# --- ship, marks, vault ------------------------------------------------------------------------------------------------------------------
def strip(x0, x1, y0, y1, w0, w1, tex, z, k=300):
    L = x1-x0; m = max(1, round(abs(L)/k))
    for i in range(m):
        g = []
        for a in range(3): t = (i+a/2)/m; x = x0+L*t; y = y0+(y1-y0)*t*t; w = w0+(w1-w0)*t; g.append([(x, y-w/2+w*b/2, z, b/2, t*abs(L)/k) for b in range(3)])
        patch(F, g[::-1] if L < 0 else g, tex)
# --- the round temple in the middle (user: after a photo of a round temple), the ship ran its nose into the steps; pictures and models payday/make_tholos.py ---
TZ, TR = 56, 172          # its floor, circle of the columns
def around(pr, tex, u, inside=False, down=False):          # turned around the middle in twelve pieces, true circles; pr: (radius, height, v), odd number; u: pictures in one piece
    for q in range(12):
        g = [[(r*k*cos(rad(30*q+15*i)), r*k*sin(rad(30*q+15*i)), z, u*(i/2), v) for r, z, v in pr] for i, k in enumerate((1, 1/cos(rad(15)), 1))]; patch(F, g[::-1] if inside else g, tex)
for i in range(7): cyl(F, 278-12*i, 278-12*i, 8*i-(8 if i == 0 else 0), 8*(i+1), 'pd/old_round', 48, 'pd/old_marble')
disc(F, 148, TZ+.5, 'c1')
E_ = 286          # upper end of the columns
def flat3(r0, r1, z): return [(r0, z, r0/128), ((r0+r1)/2, z, (r0+r1)/256), (r1, z, r1/128)]
def up3(r, z0, z1): return [(r, z0, 1), (r, (z0+z1)/2, .5), (r, z1, 0)]
around(flat3(156, 188, E_), 'pd/old_marble', .7); around([(188, E_, .3), (188, E_+6, .25), (188.6, E_+12, .2), (190, E_+13, .19), (190, E_+14, .18)], 'pd/old_marble', .75); around(up3(188.4, E_+14, E_+36), 'pd/frieze', 1); around([(189, E_+36, 1), (190, E_+43, .5), (201, E_+50, 0)], 'pd/cornice', 2); around([(201, E_+50, .5), (200, E_+51, .45), (191, E_+53, .4)], 'pd/old_marble', .8)
around([(191, E_+53, .4), (191, E_+57, .35), (191, E_+61, .3)], 'pd/old_marble', .8); around([(191, E_+61, .4), (188, E_+61.5, .38), (185, E_+62, .36)], 'pd/old_marble', .8)
around(up3(156, E_, E_+14)[::1], 'pd/old_marble', .6, True); around(up3(156, E_+14, E_+36), 'pd/frieze', 1, True)
def bowl_(R_, h, z, n): s = (R_*R_+h*h)/(2*h); return [((s*math.sin(t) if i < n else .01), z+h-s+s*math.cos(t), i/n) for i, t in ((i, math.asin(R_/s)*(1-i/n)) for i in range(n+1))]
D_ = bowl_(185, 66, E_+62, 8); around([(r, z, 1-v) for r, z, v in D_], 'pd/dome', 1); D_ = bowl_(156, 52, E_+36, 6); around([(r, z, 1-v) for r, z, v in D_], 'pd/coffer', 1, True)
ring(F, ngon(186, 24), ngon(159, 24), E_+1, E_+52, SOLID); [cyl(F, a, b, z0, z1, SOLID, 24) for a, b, z0, z1 in ((180, 150, E_+50, E_+74), (150, 98, E_+74, E_+98), (98, 15, E_+98, E_+114))]
for i in range(12):
    a = 15+30*i; x, y = P(TR, a); G = Frame(x, y, TZ, a+45)
    if i in (0, 11): ent('misc_model', G, (0, 0, 0), model='models/pd/stump.md3', angle=a+45, _castshadows=1, _receiveshadows=1); cyl(G, 21, 17, 0, 40, SOLID, 8); continue
    ent('misc_model', G, (0, 0, 0), model='models/pd/column3.md3', angle='%.1f' % (a+45), _castshadows=1, _receiveshadows=1); cyl(G, 17, 14, 0, 230, SOLID, 8)
cyl(F, 34, 34, TZ, TZ+5, 'pd/old_round', 24, 'pd/old_marble'); cyl(F, 29, 29, TZ+5, TZ+42, 'pd/old_round', 24, 'pd/old_marble'); cyl(F, 33, 33, TZ+42, TZ+47, 'pd/old_round', 24, 'pd/old_marble')
def lies(n, x, y, a, l, lo, tilt=0, z=17):          # a piece of a column in the grass, l: its length, lo: where the piece begins in the model
    c, s = cos(rad(a)), sin(rad(a)); ent('misc_model', F, (x-c*(lo+l/2), y-s*(lo+l/2), z), model='models/pd/%s.md3' % n, angles='%d %d 0' % (90+tilt, a), _castshadows=1, _receiveshadows=1); G = Frame(x, y, 0, a); box(G, (-l/2, -14, 0), (l/2, 14, 31), SOLID)
lies('drum1', 330, 78, 20, 74, 60); lies('drum2', 440, -40, 250, 52, 140); lies('drum3', 424, 96, 160, 40, 24); lies('drum1', 236, 208, 138, 74, 60); lies('drum2', 160, 292, 100, 52, 140)
for x, y, a in ((520, 40, 200), (300, 262, 70)): lies('capital', x, y, a, 34, 196, z=20)
def lump(x, y, a, w, d, h): G = Frame(x, y, 0, a); Z = random.Random(int(x*3+y)); A = [(-w, -d), (-w*.2, -d*1.12), (w, -d), (w*.8, d), (-w*.9, d*.9)]; frustum(G, A, [(u*Z.uniform(.8, 1), v*Z.uniform(.8, 1)) for u, v in A], -3, h, 'pd/old_marble')
lump(372, 10, 30, 36, 17, 42); lump(306, 160, -20, 30, 18, 38); lump(316, 24, 80, 15, 11, 15); lump(196, 250, 10, 13, 10, 13)          # from the edge of the roof
# it slid in from the east, the nose hit the steps, then the tail swung round towards the bank (user): the room behind the open end is the hiding place of the commander
NX, NY, SA = 215, -8, 108; SX, SY = NX-232*cos(rad(SA)), NY-232*sin(rad(SA))          # the nose, where it points, the middle of the model
strip(2900, 1050, -20, 4, 140, 220, 'pd/skid', 2.4); strip(1050, 330, 4, 0, 220, 240, 'pd/skid', 2.4)
for s, y in ((1, 104), (-1, -86)): strip(900, 480, y, y+4, 96, 116, 'pd/furrow', 2.8, 260)
def swing(R_, w, a0, a1, tex, z, m=4):          # marks of the tail, around the nose
    for i in range(m): patch(F, [[(NX+(R_+w/2-w*b/2)*cos(rad(t)), NY+(R_+w/2-w*b/2)*sin(rad(t)), z, b/2, rad(abs(t-a0))*R_/300) for b in range(3)] for t in (a0+(a1-a0)*(i+a/2)/m for a in range(3))][::-1], tex)
swing(300, 230, -3, SA-184, 'pd/skid', 2.6)
def ship(p, pt=rad(4), yw=rad(SA), rl=rad(7)):          # a place in the tilted ship, as q3map2 turns the model
    x, y, z = p; y, z = y*cos(rl)-z*sin(rl), y*sin(rl)+z*cos(rl); x, z = x*cos(pt)+z*sin(pt), z*cos(pt)-x*sin(pt); return SX+x*cos(yw)-y*sin(yw), SY+x*sin(yw)+y*cos(yw), z-4
def tilted(a, b, t):
    q = [[ship((x, y, z)) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))] for z in (a[2], b[2])]; hull(F, [(q[0], t), (q[1], t)]+[([q[0][i], q[0][(i+1) % 4], q[1][(i+1) % 4], q[1][i]], t) for i in range(4)])
ent('misc_model', F, (SX, SY, -4), model='models/pd/ship.md3', angles='4 %d 7' % SA, _castshadows=1)
for a_, b_ in (((-90, 96, 4), (110, 116, 140)), ((-90, -116, 4), (110, -96, 140)), ((-118, -96, 4), (62, 96, 40)), ((-96, -96, 138), (110, 96, 150)), ((60, -96, 12), (112, 96, 138)), ((112, -84, 22), (172, 84, 112)), ((172, -46, 32), (226, 46, 82))): tilted(a_, b_, SOLID)
tilted((0, 116, 62), (105, 190, 84), SOLID)          # the flat wing
_l, _r = ship((-117, 60, 40)), ship((-117, -60, 40)); _z = min(_l[2], _r[2]); _d = (-cos(rad(SA)), -sin(rad(SA))); _A = [(*_l[:2], _z), (*_r[:2], _z)]; _B = [(p[0]+_d[0]*104, p[1]+_d[1]*104, .5) for p in _A]          # a torn plate as ramp
_C = [(p[0], p[1], -6) for p in _A]; _D = [(p[0], p[1], -6) for p in _B]; hull(F, [((_A[0], _A[1], _B[1], _B[0]), IR), ((_C[0], _C[1], _D[1], _D[0]), IR), ((_A[0], _A[1], _C[1], _C[0]), IR), ((_B[0], _B[1], _D[1], _D[0]), IR), ((_A[0], _B[0], _D[0], _C[0]), IR), ((_A[1], _B[1], _D[1], _C[1]), IR)])
light(F, *ship((25, 0, 118)), 130, '1 .5 .26'); ent('info_notnull', F, ship((-150, 0, 60)), targetname='pd_wreck')
ent('misc_model', F, (850, 205, 42), model='models/pd/engine.md3', angles='6 205 0', _castshadows=1); box(Frame(850, 205, 0, 205), (-78, -44, 0), (66, 44, 86), SOLID)
V = Frame(-60, -470, 0, -22); box(V, (-80, -62, 0), (80, 62, 8), IR)
def rot(k, r): return r*cos(rad(k)), r*sin(rad(k))
def vault():
    box(V, (-64, -48, 8), (64, 48, 112), 'pd/steel'); [box(V, (x-6, -53, 8), (x+6, 53, 118), IR) for x in (-60, 60)]; box(V, (-68, -53, 112), (68, 53, 120), IR); box(V, (-66, -52, 8), (66, 52, 16), IR)
    beam(V.p((0, -56, 62)), V.p((0, -48, 62)), 38, IR, 24); beam(V.p((0, -60, 62)), V.p((0, -56, 62)), 31, 'pd/steel', 24)
    for q in range(0, 360, 45): x, z = rot(q, 25); beam(V.p((x, -63, 62+z)), V.p((x, -59, 62+z)), 2.6, IR, 6)
    for q in (0, 60, 120): x, z = rot(q, 16); beam(V.p((-x, -65, 62-z)), V.p((x, -65, 62+z)), 1.8, 'dv/metal', 6)
    beam(V.p((0, -67, 62)), V.p((0, -58, 62)), 5, 'dv/metal', 10)
def burst():          # what is left: torn walls bent outwards, the door and the lid lie in the grass. dv_money.cpp shows it after the blast
    Z = random.Random(11); box(V, (-62, -46, 8), (62, 46, 9.5), 'pd/scorch')
    for x0, y0, x1, y1, ox, oy in ((-64, -48, 64, -48, 0, -1), (-64, 48, 64, 48, 0, 1), (-64, -48, -64, 48, -1, 0), (64, -48, 64, 48, 1, 0)):
        n = 3 if oy else 2
        for i in range(n):          # broad shards, closed at the foot, a point somewhere at the top
            a, b = i/n, (i+1)/n; h = Z.uniform(38, 88)*(.4 if oy < 0 else 1); q = h*Z.uniform(.3, .75); A = [(x0+(x1-x0)*t-ox*u, y0+(y1-y0)*t-oy*u) for t, u in ((a, 4), (b, 4), (b, 0), (a, 0))]; c = a+(b-a)*Z.choice((.05, .3, .7, .9)); e = min(b, c+(b-a)*Z.uniform(.06, .22))
            B = [(x0+(x1-x0)*t+ox*(q-u), y0+(y1-y0)*t+oy*(q-u)) for t, u in ((c, 3), (e, 3), (e, 0), (c, 0))]; frustum(V, A, B, 8, 8+h, IR)
            frustum(V, [(x-ox*4.6, y-oy*4.6) for x, y in A], [(x-ox*4.6, y-oy*4.6) for x, y in B], 8, 8+h*.8, 'pd/scorch')
    G = V.at(26, -158, 0, 24); cyl(G, 38, 37, 0, 7, IR, 24); cyl(G, 31, 31, 7, 11, 'pd/steel', 24); cyl(G, 5, 5, 11, 18, 'dv/metal', 10); box(G, (-16, -2, 14), (16, 2, 17), 'dv/metal'); box(G, (-2, -16, 14), (2, 16, 17), 'dv/metal')
    G = V.at(158, 62, 0, 63); frustum(G, [(-66, -50), (66, -50), (66, 50), (-66, 50)], [(-64, -47), (66, -50), (60, 50), (-66, 44)], 0, 8, IR)
    for x, y, a in ((112, -70, 20), (-104, -92, 80), (60, 104, 130), (150, 30, 200)): G = V.at(x, y, 0, a); frustum(G, [(-16, -9), (18, -11), (12, 10), (-10, 12)], [(-12, -5), (14, -8), (8, 6), (-8, 8)], 0, 5, 'pd/steel')
bent('func_wall', vault, targetname='mn_vault'); bent('func_wall', burst, targetname='mn_open'); ent('info_notnull', V, (0, 0, 122), targetname='mn_place')
for x, y, z, a in ((236, -468, 0, 20), (232, -510, 0, 50), (234, -488, 36, 33), (540, -262, 0, 75), (566, -228, 0, 12), (-214, -420, 0, 60), (-218, -380, 0, 12), (-216, -400, 36, 40), (900, -120, 0, 10), (620, 300, 0, 40)): crate(F, x, y, z, a, 'imperial/crate_banded')          # from the ship, cover for the troopers
def leap(a, s, z):          # edge of a roof at a street: low wall with a gap, there the roof juts out, place to jump over (user: "still jumpable")
    G = Frame(0, 0, 0, a); y0, y1 = sorted((-s*46, s*4)); box(G, (1510, y0, z-20), (1670, y1, z), M, MG)
    for r0, r1 in ((FRONT+10 if z != BZ else 1240, 1510), (1670, BACK-16)): radial(a+s*deg(8, 1700), r0, r1, z, z+40, 16, tex=M)
HIDE = []          # for the renderer (tr_world.cpp, "what walls hide"): halls R, their openings P, closed walls O
def hall(a0, a1, zr, doors, back, windows, stairs):
    k = sum(l.startswith('R') for l in HIDE); HIDE.append('R %.3f %.3f %g' % (a0, a1, zr)); q = lambda *p: ' '.join('%.2f' % v for c in p for v in c)
    for r, w, z0, z1, angles in ((FRONT+10, 114, Z0-3, Z0+153, doors), (FRONT+10, 56, Z0+31, Z0+153, windows), (BACK-10, 114, Z0-3, Z0+153, back)):
        for a in angles: d = deg(w/2, r); HIDE.append('P %d ' % k+q((*P(r, a-d), z0), (*P(r, a+d), z0), (*P(r, a+d), z1), (*P(r, a-d), z1)))
    lo, hi = stairs; o = (BACK-12)/cos(rad((hi-lo)/2+.3)); HIDE.append('P %d ' % k+q((*P(BACK-128, lo-.4), zr-10), (*P(o, lo-.4), zr-10), (*P(o, hi+.4), zr-10), (*P(BACK-128, hi+.4), zr-10)))
    cur = a0+.3
    for a in sorted(back)+[None]:
        end = a1-.3 if a is None else a-deg(59, BACK-10); n = math.ceil((end-cur)/15)
        for i in range(n): b, c = cur+(end-cur)*i/n, cur+(end-cur)*(i+1)/n; HIDE.append('O %d ' % k+q((*P(BACK-10, b), -3000), (*P(BACK-10, c), -3000), (*P(BACK-10, c), zr-22), (*P(BACK-10, b), zr-22)))
        if a is not None: cur = a+deg(59, BACK-10)
# --- buildings on the platform ------------------------------------------------------------------------------------------------------------
def building(a0, a1, stairs, doors, back, windows, zr, inner, ncol, cols, aged=None):
    AGED[0] = (a0, a1, aged) if aged else None; _building(a0, a1, stairs, doors, back, windows, zr, inner, ncol, cols)
    if aged: weathered(a0, a1, back, zr)
    AGED[0] = None
def weathered(a0, a1, back, zr, edge=True):          # some blocks stand out a little, exactly those of the picture; the low wall on the roof is worn
    Q = random.Random(9); per = 4096*.3
    for bx, bw, bz, bh in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/payday/old.json')):
        for rep in range(int(rad(a0)*BACK/per), int(rad(a1)*BACK/per)+1):
            u0 = (rep*4096+bx)*.3+1.2; u1 = u0+bw*.3-2.4; b0, b1 = u0/BACK*57.29578, u1/BACK*57.29578
            if b0 < a0+.3 or b1 > a1-.3 or bz+bh > zr-30 or bz < 2 or any(b0 < b+2.3 and b1 > b-2.3 for b in back) or Q.random() > .17: continue
            sec(BACK-3, BACK+Q.uniform(1.4, 2.6), b0, b1, bz+1.2, bz+bh-1.2, MW)
    if edge:
      for a in (Q.uniform(a0+2, a1-2) for _ in range(round((a1-a0)/5))): w = Q.uniform(.25, .8); sec(BACK-17, BACK+1, a-w, a+w, zr+34, zr+40+Q.uniform(1.5, 3), M)          # stones that were put back on
def _building(a0, a1, stairs, doors, back, windows, zr, inner, ncol, cols):
    """a0 to a1 in degrees; stairs: angles of the flights in the park; doors, back: angles of doors; inner: (angle of the stairs to the roof, direction); cols: first and last column"""
    w = deg(60, EDGE); cur = a0; d_ = deg(55, FRONT)
    grid(a0, a1, [s+k*w for s in stairs for k in (-1, 1)]+[s+k*d_ for s in doors for k in (-1, 1)]+[s+k*deg(26, FRONT) for s in windows for k in (-1, 1)]+[s+k*deg(55, BACK-20) for s in back for k in (-1, 1)])
    for s in sorted(stairs): sec(EDGE, HALF, cur, s-w, -20, Z0, M, FL); flight(s, w, EDGE, HALF, Z0); cur = s+w
    for s in back: flight(s, deg(60, BACK), BACK+171, BACK, Z0)          # behind the temple the same stairs
    sec(EDGE, HALF, cur, a1, -20, Z0, M, FL); sec(HALF, BACK, a0, a1, -20, Z0, MW, FL)
    for i in range(ncol): column(COL, cols[0]+(cols[1]-cols[0])*i/(ncol-1), Z0, ZC)
    sec(EDGE, FRONT, a0, a1, ZC, ZC+26, M, M, M); sec(EDGE-10, EDGE+10, a0, a1, ZC+26, ZC+38, MG)          # roof over the columns, also a path
    wall(FRONT, 20, a0, a1, Z0, zr-20, [(a, 110, Z0, Z0+150) for a in doors]+[(a, 52, Z0+34, Z0+150) for a in windows])
    wall(BACK-20, 20, a0, a1, Z0, zr-20, [(a, 110, Z0, Z0+150) for a in back])
    for a, s in ((a0, 1), (a1, -1)): radial(a+s*deg(10, 1700), FRONT+20, BACK-20, Z0-24, zr-6)
    # stairs to the roof along the back wall, the opening above them
    h0, h1 = BACK-118, BACK-20; ia, d = inner; ie = round_stairs(h0, h1, ia, d, Z0, zr); lo, hi = sorted((ia+d*2, ie)); T = dict(side=M, top=MG, bot=M); hall(a0, a1, zr, doors, back, windows, (lo, hi))
    sec(FRONT, h0, a0, a1, zr-20, zr, **T); sec(h0, BACK, a0, lo, zr-20, zr, **T); sec(h0, BACK, hi, a1, zr-20, zr, **T); sec(h1, BACK, lo, hi, zr-20, zr, **T)
    sec(h0-8, h0, lo, hi, zr, zr+36, M); x = lo if d > 0 else hi; radial(x-d*deg(4, 1900), h0-8, h1, zr, zr+36, 8, tex=M)
    # low wall on the roof, open in front above every door (way down to the roof of the columns)
    wall(FRONT-6, 16, a0, a1, zr, zr+40, [(a, 120, zr, zr+40) for a in doors], M, 8, 0)
    if not AGED[0]: wall(BACK-16, 16, a0, a1, zr, zr+40, (), M, 8, 0)
    else:
        Q = random.Random(4); cur = a0
        while cur < a1-.01: w = min(Q.uniform(1.6, 3.6), a1-cur); w = a1-cur if a1-cur-w < 1 else w; wall(BACK-16+Q.uniform(-.8, .8), 16, cur, cur+w-(.12 if cur+w < a1-.01 else 0), zr, zr+40-Q.choice((0, .8, 1.6, 2.4, 3, 9)), (), M, 8, 0); cur += w
    leap(a0, 1, zr); leap(a1, -1, zr)
    sec(FRONT-12, FRONT, a0, a1, zr-26, zr-10, MG); [sec(BACK, BACK+12, b0, b1, zr-26, zr-10, MG) for b0, b1 in ([(a0, a1)] if not AGED[0] else [(a0, a0+13.2), (a0+14.1, a0+31), (a0+31.5, a1-.7)])]; return ie
S = 34.3, 95.06, 145.7          # flights and doors of the temple, each in the middle between two columns
building(5.8, 174.2, S, S, S, [a for a in range(12, 172, 8) if all(abs(a-s) > 5 for s in S) and all(abs(a-q) > 3 for q in (66, 118))], ZR, (57, -1), 17, (9, 171), aged='old_380')
AGED[0] = (5.8, 174.2, 'old_380')
for a in (66, 118): radial(a, FRONT+20, BACK-20, Z0-24, ZR-6, gap=(1660, 1790, Z0+170))          # three halls, open to each other
AGED[0] = None
for q in ((5.8, 66, 't1', S[0]), (66, 118, 't2', S[1]), (118, 174.2, 't3', S[2])): mosaic(q[0], q[1], 'temple', [(q[3], q[2])])
mosaic(185.8, 233.2, 'left', [(209, 'l1')]); mosaic(306.8, 354.2, 'right', [(331, 'r1')])
building(185.8, 233.2, (209,), (209,), (), (191, 197, 203, 215, 221, 228), ZP, (222, -1), 6, (189, 230), aged='old_440')
for n in ('left', 'right', 'temple', 'bank'): ent('misc_model', F, (0, 0, 0), model='models/pd/foot_%s.md3' % n, modelscale=6, _castshadows=0)          # payday/make_foot.py
def chips(where, seed):          # pieces of marble that fell off and lie at the foot
    Z = random.Random(seed)
    for x, y, n, big in where:
        for i in range(n):
            q, a, k = Z.uniform(0, 46), Z.uniform(0, 360), big if i == 0 else Z.uniform(3, 8); C_ = Frame(x+q*cos(rad(a)), y+q*sin(rad(a)), 0, Z.uniform(0, 360)); A_ = [(k*cos(rad(b))*Z.uniform(.75, 1), k*sin(rad(b))*Z.uniform(.6, .9)) for b in (0, 70, 140, 215, 290)]; frustum(C_, A_, [(u*.66+Z.uniform(-1, 1), v*.66) for u, v in A_], -1, k*Z.uniform(.5, .85), 'pd/old_marble')
chips([(*P(2010, 201), 8, 17), (*P(2006, 219.5), 6, 13), (*P(1172, 199), 6, 11), (*P(1175, 224), 5, 9), (*P(2002, 231), 6, 15),
    (*P(2008, 320), 7, 16), (*P(2004, 345), 6, 12), (*P(1172, 344), 6, 11), (*P(1174, 316), 5, 8), (*P(2008, 20), 7, 15), (*P(2006, 56), 6, 12), (*P(2010, 76), 8, 18), (*P(2005, 120), 6, 12), (*P(2008, 164), 7, 16), (*P(1172, 20), 6, 10), (*P(1174, 62), 5, 9), (*P(1172, 118), 6, 11), (*P(1173, 163), 5, 9), (*P(2010, 250), 7, 16), (*P(2006, 288), 6, 13), (*P(1195, 262), 5, 9)], 3)
building(306.8, 354.2, (331,), (331,), (), (312, 319, 325, 337, 343, 349), ZP, (318, 1), 6, (310, 351), aged='old_440')
# --- the bank: closed, guards on the roof, stairs outside at the back ------------------------------------------------------------------------
B0, B1 = 244.8, 295.2; BL, BR, BD = 263.5, 276.5, deg(50, 1460); grid(B0, B1, [BL, 270-BD, 270+BD, BR]); AGED[0] = (B0, B1, 'old_500')
sec(1230, FRONT, B0, B1, -20, 16, MG, FL); [sec(1460, BACK, a, b, 0, BZ, MW, MG) for a, b in ((B0, BL), (BR, B1))]; sec(1720, BACK, BL, BR, 0, BZ, MW, MG); [sec(1460, 1480, a, b, z, BZ, MW, MG) for a, b, z in ((BL, 270-BD, 0), (270-BD, 270+BD, 186), (270+BD, BR, 0))]
sec(1480, 1720, BL, BR, 230, BZ, M, MG, M); sec(1480, 1720, BL, BR, 0, 16, M, FL); sec(1460, 1480, 270-BD, 270+BD, 0, 16, M, FL)          # the room behind the door: from here come new troopers (dv_payday.cpp)
light(F, 0, -1600, 180, 170, '1 .8 .6'); sec(1230, 1460, B0, B1, BZ-50, BZ, M, MG, M)
for i in range(8): column(1300, 249+42*i/7, 16, BZ-50, 27)          # eight, so that the door is free
for a in (258, 282):          # banners of the Empire, the only red in town (user), under the edge of the roof between the columns
    G = Frame(0, 0, 0, a); beam(G.p((1246, -47, BZ-54)), G.p((1246, 47, BZ-54)), 2.5, 'pd/bronze_round', 8); patch(G, [[(1246, 41-82*j/4, 118+(BZ-54-118)*i/8, j/4, 1-i/8) for j in range(5)][::-1] for i in range(9)], 'pd/banner')
G = Frame(0, 0, 0, 270); [box(G, a, b, MG) for a, b in (((1452, -62, 16), (1461, -50, 200)), ((1452, 50, 16), (1461, 62, 200)), ((1452, -50, 186), (1461, 50, 200)))]
bent('func_door', lambda: box(Frame(0, 0, 0, 270), (1466, -54, 15), (1474, 54, 187), IR), targetname='pd_door', angle=-1, speed=130, lip=4, wait=9, dmg=0, soundset='door_large1'); box(G, (1476, -56, 16), (1479, 56, 187), 'pd/keepout')          # she cannot go in
for r in (1224,): wall(r, 16, B0, B1, BZ, BZ+40, (), M, 8, 0)
be = round_stairs(BACK, BACK+100, 258, 1, 0, BZ); round_stairs(BACK+100, BACK+110, 258, 1, 36, BZ+36, 0, 31); sec(BACK+100, BACK+110, be, be+4, 0, BZ+36, M); radial(be+4, BACK, BACK+110, 0, BZ+36, 10, tex=M); sec(BACK, BACK+100, be, be+4, 0, BZ, MW, M)
sec(BACK+92, BACK+100, 262, be+4, BZ if False else 0, 0.5, M) if False else None
wall(BACK-16, 16, B0, B1, BZ, BZ+40, [(be+2, deg(1, 1)*0+110, BZ, BZ+40)], M, 8, 0)
leap(B0, 1, BZ); leap(B1, -1, BZ); weathered(B0, 257.6, (), BZ, False); weathered(be+4.2, B1, (), BZ, False); AGED[0] = None
# --- the halls ------------------------------------------------------------------------------------------------------------------------------
def bowl(r, a, s=1.):          # bronze bowl with a small fire
    G = Frame(*P(r, a), Z0, a); pr = [(26, 0), (26, 4), (14, 6), (6, 9), (6, 24), (6, 32), (12, 34), (6, 36), (6, 42), (28, 43), (36, 64), (40, 65), (39, 68), (36, 68), (34, 64), (28, 56), (0, 56)]          # turned on a lathe, four curved pieces
    for q in range(4): patch(G, [[(x*s*k_*cos(rad(90*q+45*i)), x*s*k_*sin(rad(90*q+45*i)), z*s, q+i/2, j/4) for j, (x, z) in enumerate(pr)] for i, k_ in enumerate((1, 1.4142, 1))], 'pd/bronze')
    cyl(G, 22*s, 8*s, 0, 20*s, SOLID, 8); cyl(G, 10*s, 34*s, 20*s, 60*s, SOLID, 8)
    cyl(G, 32*s, 32*s, 60*s, 61*s, 'pd/scorch', 14); ent('fx_runner', G, (0, 0, 66*s), fxFile='gt/torch', delay=120); light(G, 0, 0, 100*s, 260, '1 .56 .24')
def bench(a, w):          # marble, bent with the wall
    sec(1903, 1940, a-w, a+w, Z0+24, Z0+31, 'pd/old_marble'); [sec(1908, 1935, b-.35, b+.35, Z0, Z0+24, 'pd/old_marble') for b in (a-w+.9, a+w-.9)]
def sun(a, z, R_, tex):          # bronze sun on the back wall
    b = lambda q: 5+9*max(0, 1-(q/.62)**2); g = []
    for i in range(9): row = [((j-4)/4, (i-4)/4) for j in range(9)]; g.append([(1949-b(math.hypot(u, v)), u*R_, z+v*R_, .5-u/2, .5-v/2) for u, v in row])
    patch(Frame(0, 0, 0, a), g, 'pd/'+tex); G = Frame(0, 0, 0, a); beam(G.p((1953, 0, z)), G.p((1940, 0, z)), 5, 'pd/bronze_round', 8)
GRID.clear()
sun(89.4, Z0+182, 82, 'sun1'); sun(100.72, Z0+182, 66, 'sun2'); bowl(1890, 89.4); bowl(1890, 100.72)          # hall of the two suns: they hang over the fire
for a in (75, 82.5, 108.5): bench(a, 2.6)
# --- furniture of the other halls, everything made here; frames: x away from the park, y along the wall ---------------------------------------
_box = box
def box(G, a, b, side, top=None, bot=None):          # cloth and planks lie along the furniture, not along the map
    _box(G, a, b, side, top, bot); rows = brushes[-1].split('\n')
    for i in (1, 2):
        q = rows[i].split(); t = next((t for t in ('pd/oak', 'pd/stripe') if t in q), None)
        if t: q[q.index(t)+3] = '%.2f' % (ROT*G.a % 360); rows[i] = ' '.join(q)
    brushes[-1] = '\n'.join(rows)
ROT = 1
def spot(r, a, rot=0): return Frame(*P(r, a), Z0, a+rot)
def turn(G, x, y, z, s, pr, tex, ush=1):          # turned on a lathe: outline from the foot up, odd number of points
    L = [0]
    for p, q in zip(pr, pr[1:]): L.append(L[-1]+math.dist(p, q))
    out = max(i for i, p in enumerate(pr) if p[1] == max(q[1] for q in pr)); top = L[out]; out_ = max(p[0] for p in pr)          # the picture of a jar ends at the lip
    for q in range(4): patch(G, [[(x+u*s*k*cos(rad(90*q+45*i)), y+u*s*k*sin(rad(90*q+45*i)), z+w*s, (q+i/2)/2 if 'jar' in tex else round(max(1, out_*s/10))*(q+i/2)/2, 1-min(1, L[j]/top)*.995 if 'jar' in tex else L[j]*s/22) for j, (u, w) in enumerate(pr)] for i, k in enumerate((1, 1.4142, 1))], tex)
AMPH = [(7, 0), (7, 3), (9, 6), (16, 14), (24, 28), (28, 42), (26, 54), (20, 63), (10, 66), (9, 72), (9, 78), (11, 82), (13, 85), (10, 84), (8, 78), (8, 70), (0, 66)]
PITH = [(12, 0), (12, 3), (15, 6), (27, 16), (33, 32), (35, 46), (31, 60), (24, 69), (18, 71), (17, 74), (20, 77), (21, 80), (17, 79), (15, 72), (0, 66)]
CUP, DISH = [(4, 0), (4, 1), (2, 2), (2, 4), (6, 6), (8, 10), (8, 14), (6, 9), (0, 6)], [(6, 0), (6, 1), (8, 2), (14, 4), (17, 8), (14, 5), (0, 3.4)]
SACK, BALL, TUB = [(14, 0), (18, 2), (21, 10), (18, 20), (10, 27), (5, 30), (8, 34), (6, 35), (0, 33)], [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2)], [(20, 0), (22, 1), (25, 14), (29, 28), (33, 30), (33, 36), (28, 36), (27, 33), (0, 32)]
def amphora(G, x, y, z=0, s=1., tex='jar1', solid=True):
    turn(G, x, y, z, s, AMPH, 'pd/'+tex)
    if s > .5:
        for t in (-1, 1): p = [G.p((x, y+t*u*s, z+w*s)) for u, w in ((9, 79), (18, 78), (21, 71), (20, 61))]; [beam(a, b, 1.7*s, 'pd/terra' if tex == 'jar1' else 'pd/parch_round', 6) for a, b in zip(p, p[1:])]
    if solid: cyl(G, 12*s, 22*s, z, z+80*s, SOLID, 8, None, x, y)
_amphora = amphora
def jar(G, x, y, z, s, kind, tex, make, olives=0):          # something that can break, code dv_jars.cpp: small ones turn around their middle, large ones around their foot
    H_, hit = dict(amph=(85, ((0, 7), (42, 27), (66, 10), (84, 12))), pith=(80, ((0, 12), (42, 34), (70, 19), (80, 20))), cup=(14, ((0, 3), (14, 8))), dish=(8, ((0, 6.5), (8, 16))))[kind]; m = z if s > .5 and kind in ('amph', 'pith') else z+H_*s/2
    def go():
        make(); box(G, (x-1, y-1, m-1), (x+1, y+1, m+1), 'system/origin')
        for (z0, r0), (z1, r1) in zip(hit, hit[1:]): frustum(G, ngon(r0*s, 10, x, y), ngon(r1*s, 10, x, y), z+z0*s, z+z1*s, SOLID, SOLID, SOLID if z0 else 'pd/terra')          # its bottom is seen when it falls
    bent('func_breakable', go, message='jar %s %s %.3f %.1f %d' % (kind, tex, s, G.a % 360, olives), health=1, material=4, spawnflags=2048, _castshadows=1)
def amphora(G, x, y, z=0, s=1., tex='jar1', solid=True, olives=0): jar(G, x, y, z, s, 'amph', tex, lambda: _amphora(G, x, y, z, s, tex, False), olives)
def pithos(G, x, y, s=1., tex='jar1', z=0, olives=0): jar(G, x, y, z, s, 'pith', tex, lambda: turn(G, x, y, z, s, PITH, 'pd/'+tex), olives)
def cup(G, x, y, z, s=1.): jar(G, x, y, z, s, 'cup', 'terra', lambda: turn(G, x, y, z, s, CUP, 'pd/terra'))
def plate(G, x, y, z, s=1.): jar(G, x, y, z, s, 'dish', 'terra', lambda: turn(G, x, y, z, s, DISH, 'pd/terra'))
def table(G, w, l, h=34, top='pd/oak', leg='pd/oak'):          # w away from the park, l along the wall
    box(G, (-w/2, -l/2, h-4), (w/2, l/2, h), top)
    if leg == 'pd/oak':
        for i in (-1, 1): [box(G, (i*(w/2-7)-3, j*(l/2-9)-3, 0), (i*(w/2-7)+3, j*(l/2-9)+3, h-4), leg) for j in (-1, 1)]; box(G, (i*(w/2-7)-1.5, -l/2+12, h-10), (i*(w/2-7)+1.5, l/2-12, h-4), leg)
    else: [box(G, (-w/2+6, j*(l/2-20)-6, 0), (w/2-6, j*(l/2-20)+6, h-4), leg) for j in (-1, 1)]
def stool(G, x, y): [box(G, (x+i*9-1.6, y+j*9-1.6, 0), (x+i*9+1.6, y+j*9+1.6, 17), 'pd/oak') for i in (-1, 1) for j in (-1, 1)]; box(G, (x-12, y-12, 17), (x+12, y+12, 19.5), 'pd/oak'); box(G, (x-11, y-11, 19.5), (x+11, y+11, 23), 'pd/stripe')
def couch(G, l=168, w=54, e=1):          # e: end with the pillows
    for i in (-1, 1): [box(G, (i*(w/2-4)-4, j*(l/2-4)-4, 0), (i*(w/2-4)+4, j*(l/2-4)+4, 20), 'pd/oak') for j in (-1, 1)]
    box(G, (-w/2, -l/2, 16), (w/2, l/2, 23), 'pd/oak'); box(G, (-w/2+2, -l/2+(8 if e < 0 else 2), 23), (w/2-2, l/2-(8 if e > 0 else 2), 32), 'pd/stripe'); y = e*(l/2-4); box(G, (-w/2, min(y-e*4, y+e*4), 23), (w/2, max(y-e*4, y+e*4), 48), 'pd/oak')
    beam(G.p((-w/2+5, e*(l/2-17), 39)), G.p((w/2-5, e*(l/2-17), 39)), 8.5, 'pd/stripe_round', 12); beam(G.p((-w/2+9, e*(l/2-33), 37)), G.p((w/2-9, e*(l/2-33), 37)), 6, 'pd/parch_round', 10)
def roll(G, x, y, z, a, l=22, r=2.2): c, s = l/2*cos(rad(a)), l/2*sin(rad(a)); beam(G.p((x-c, y-s, z+r)), G.p((x+c, y+s, z+r)), r, 'pd/parch_round', 8)
def open_scroll(G, x, y, z, l=56, w=24): patch(G, [[(x-w/2+w*i/2, y-l/2+l*j/2, z+.4, 1-j/2, 1-i/2) for j in range(3)] for i in range(3)], 'pd/scroll_open'); [roll(G, x, y+j*(l/2+1), z, 0, w+3, 2.6) for j in (-1, 1)]
def dish(G, x, y, z, s=1., fruit=0, seed=1):
    turn(G, x, y, z, s, DISH, 'pd/bronze_cup'); Z = random.Random(seed)
    for i in range(fruit): k = 0 if i < 6 else 1; q = (8.6, 4.2)[k] if i < 9 else 0; b = i*60 if i < 6 else i*120+30; turn(G, x+q*s*cos(rad(b)), y+q*s*sin(rad(b)), z+(3.6+5.6*k+(3 if i == 9 else 0))*s, Z.uniform(3.9, 4.5)*s, BALL, 'pd/fruit')
def scrolls(r, a, seed):          # shelf full of scrolls
    G = spot(r, a); Z = random.Random(seed); box(G, (-20, -76, 0), (22, 76, 132), 'pd/oak'); box(G, (-23, -79, 132), (22, 79, 137), 'pd/oak'); quad(G, (-20.5, 75, 2), (-20.5, -75, 2), (-20.5, -75, 131), (-20.5, 75, 131), 'pd/scrolls')
    y = Z.uniform(-60, -30)
    for i in range(5): roll(G, Z.uniform(-6, 4), y+i*5.2, 137, Z.uniform(-7, 7), 24)
    for i in range(4): roll(G, 0, y+2.6+i*5.2, 141, Z.uniform(-7, 7), 24)
    amphora(G, 0, Z.uniform(25, 55), 137, .42, Z.choice(('jar1', 'jar2')), False)
def shelf(r, a, seed):          # open shelf with jars
    G = spot(r, a); Z = random.Random(seed); [box(G, (-18, y-3, 0), (22, y+3, 126), 'pd/oak') for y in (-73, 73)]; box(G, (19, -70, 0), (22, 70, 126), 'pd/oak')
    for k in range(4):
        z = 6+k*38; box(G, (-18, -70, z), (19, 70, z+4), 'pd/oak'); y = -56
        while y < 60:
            s = Z.uniform(.30, .38); t = Z.random(); tex = 'jar1' if Z.random() < .55 else 'jar2'
            if t < .5: amphora(G, 0, y, z+4, s, tex, False)
            elif t < .8: pithos(G, 0, y, s*.95, tex, z+4)
            else: cup(G, 0, y, z+4, 1.1)
            y += Z.uniform(24, 33)
def tub(r, a, k): G = spot(r, a); turn(G, 0, 0, 0, 1, TUB, 'pd/terra'); cyl(G, 21, 30, 0, 36, SOLID, 8); ent('misc_model', G, (0, 0, 31), model='models/pd/olive%d.md3' % k, angle=a*3 % 360, modelscale=.42, _castshadows=1)
# 1 hall of gifts
for i, a in enumerate((9.6, 12.4, 15.2, 18.0, 20.8, 23.6)): G = spot(1908, a); pithos(G, 0, 0, (1.05, .9)[i % 2], ('jar1', 'jar2', 'jar1')[i % 3], 0, (110, 0, 90)[i % 3])          # some are full of olives
for a, s, t in ((11.0, .8, 'jar2'), (16.6, .85, 'jar1'), (22.2, .78, 'jar2')): amphora(spot(1856, a), 0, 0, 0, s, t, True, 60 if t == 'jar2' else 0)
G = spot(1690, 14); table(G, 58, 156, 36, 'pd/old_marble', 'pd/old_marble'); dish(G, 0, 0, 36, 1.5, 10, 3); amphora(G, 6, 52, 36, .42, 'jar2', False); amphora(G, -8, 64, 36, .34, 'jar1', False); dish(G, -4, -44, 36, 1.1); [box(G, (-12, -76+0, 36+i*2.6), (12, -58, 38.6+i*2.6), 'pd/stripe') for i in range(4)]; turn(G, -14, 30, 36, 1, CUP, 'pd/bronze_cup')
# 3 hall of scrolls
for i, a in enumerate((123.6, 128.8, 134.0, 156.4, 161.6, 166.8)): scrolls(1927, a, i+3)
for a, e in ((127.5, 1), (162, -1)):
    G = spot(1700, a); table(G, 70, 150); open_scroll(G, -8, 14*e, 34); [roll(G, 18+i*5, -46*e+i, 34, 80+i*6) for i in range(3)]; roll(G, 20.5, -46*e, 38.4, 86); cup(G, 20, 54*e, 34, .9); stool(G, -56, 14*e); stool(G, 56, -20*e)
# 4 dining room
G = spot(1700, 194.2); table(G, 72, 214)
for i in range(4): y = -78+52*i; [(stool(G, t*56, y), plate(G, t*22, y, 34, .72), cup(G, t*14, y+15, 34, .62)) for t in (-1, 1)]
dish(G, 0, 0, 34, 1.25, 10, 8); amphora(G, 0, -52, 34, .4, 'jar2', False); amphora(G, 0, 52, 34, .4, 'jar1', False)
couch(spot(1914, 191.2)); couch(spot(1914, 198.4), e=-1); couch(spot(1700, 231.75, 90))
G = spot(1852, 231.6); pithos(G, 0, 0, .9, 'jar2', 0, 100); tub(1558, 188.4, 1); tub(1552, 231.2, 2)
# 5 house of a trader
for i, a in enumerate((336.6, 342.0, 347.4)): shelf(1927, a, i+20)
for x, y, s in ((1880, 351.6, 1.15), (1916, 352.0, 1.25), (1846, 352.2, 1.0)): G = spot(x, y); turn(G, 0, 0, 0, s, SACK, 'pd/sack'); cyl(G, 15*s, 12*s, 0, 28*s, SOLID, 8)
G = spot(1712, 345.6); table(G, 66, 128, 36, 'pd/old_marble', 'pd/old_marble'); stool(G, 54, 0)          # scales, coins, a list
turn(G, 0, 10, 36, .9, [(9, 0), (9, 1.5), (3, 3), (1.6, 8), (1.6, 40), (3, 42), (0, 45)], 'pd/bronze_cup'); beam(G.p((0, -14, 72)), G.p((0, 34, 72)), 1.1, 'pd/bronze_round', 6)
for y, z in ((-14, 46), (34, 50)): turn(G, 0, y, z, .62, DISH, 'pd/bronze_cup'); [beam(G.p((u*9, y+v*9, z+4)), G.p((0, y, 72)), .35, 'pd/bronze_round', 4) for u, v in ((1, 0), (-.5, .87), (-.5, -.87))]
Z = random.Random(6); [cyl(G, 2.6, 2.6, 36, 36+Z.uniform(2, 9), 'pd/bronze', 8, None, -20+Z.uniform(-5, 5), 6+i*6.2) for i in range(6)]; open_scroll(G, 10, -38, 36, 34, 22)
couch(spot(1866, 308.08, 90), 150, 56, -1)
G = spot(1650, 308.2, 90)          # loom at the end wall
for y in (-44, 44): beam(G.p((-12, y, 0)), G.p((-1, y, 118)), 3, 'pd/oak_round', 8)
beam(G.p((-2, -52, 112)), G.p((-2, 52, 112)), 3.4, 'pd/oak_round', 8); beam(G.p((-11, -46, 22)), G.p((-11, 46, 22)), 2, 'pd/oak_round', 6)
g = lambda s: [[(6.5-i*2.6, 34*(j-1), 109-26*i, .5+j*.85, i*.55) for j in ((0, 1, 2) if s else (2, 1, 0))] for i in range(3)]; patch(G, g(1), 'pd/stripe'); patch(G, g(0), 'pd/stripe')
for j in range(12): y = -33+6*j; beam(G.p((1.2, y, 58)), G.p((1.2, y, 14)), .45, 'pd/parch_round', 4); turn(G, 1.2, y, 8, 2.6, BALL, 'pd/terra')
box(G, (18, -20, 0), (44, 20, 18), 'pd/oak'); box(G, (19, -19, 18), (43, 19, 22), 'pd/stripe'); tub(1556, 352.0, 1)
turn(F, 0, 0, TZ+47, 1.0, [(13, 0), (13, 3), (8, 6), (5, 10), (9, 14), (24, 22), (30, 38), (32, 47), (34, 50), (31, 51), (28, 46), (20, 34), (0, 28)], 'pd/old_marble')          # a wide marble urn
# --- light, start -------------------------------------------------------------------------------------------------------------------------------
for a in list(range(10, 175, 9))+list(range(189, 233, 9))+list(range(310, 354, 9)): light(F, *P(1700, a), 250, 1000, '1 .95 .86')
def supplies(r, a, rot=0):          # the only ammunition and medpacks in town (user): one shelf in each palace
    G = spot(r, a, rot); assert not any(solid_at(*G.p((-4, y, 0))[:2], Z0, 11, 16, 100) for y in (-44, 0, 44)), ('shelf', a); [box(G, (-16, y-3, 0), (18, y+3, 96), 'pd/oak') for y in (-51, 51)]; box(G, (15, -48, 0), (18, 48, 96), 'pd/oak'); [box(G, (-16, -48, z), (15, 48, z+4), 'pd/oak') for z in (10, 46)]; box(G, (-19, -56, 96), (18, 56, 100), 'pd/oak'); box(G, (-20, -40, 100), (18, 40, 101.5), 'pd/stripe'); quad(G, (-20.3, 40, 82), (-20.3, -40, 82), (-20.3, -40, 101), (-20.3, 40, 101), 'pd/stripe')
    for n, y, z in (('item_medpak_instant', -30, 50), ('item_medpak_instant', 0, 50), ('item_shield_sm_instant', 30, 50), ('ammo_blaster', -30, 14), ('ammo_blaster', 0, 14), ('ammo_powercell', 30, 14)): ent(n, G, (-11, y, z+2), spawnflags=1, angle='%.0f' % ((a+rot+180) % 360))
    light(G, -50, 0, 120, 110, '1 .9 .75')
supplies(1931, 204); supplies(1531, 322, 180)
ent('info_player_start', F, (*P(2220, 200), 32), angle=20)
# --- the fight: dv_payday.cpp. 19 of the Empire, never replaced; villagers on the roofs, replaced ---------------------------------------------------
def free(x, y, z=0, hw=20): return not solid_at(x, y, z, hw, 16, 80)
def place(x, y, hw=22):          # the nearest free place in the park
    for r in range(0, 200, 8):
        for a in range(0, 360, 30):
            q = (x+r*cos(rad(a)), y+r*sin(rad(a)))
            if free(*q, 0, hw): return q
    raise SystemExit('no free place at %d %d' % (x, y))
n_ = 0
def man(c, x, y, a=0, z=0, **k):          # z: exactly there, else the nearest free place on the ground
    global n_; x, y = place(x, y) if not z else (x, y); assert free(x, y, z, 16), (x, y, z); k.setdefault('NPC_targetname', 'pd_s%d' % n_); n_ += 1; npc(c, x, y, a, z, **k)
ST_, WAND = 'NPC_Stormtrooper', dict(spawnscript='common/wander')
for x, y, a, w in ((920, 360, 40, 0), (980, -230, 330, 0), (-420, -60, 180, 1), (330, 740, 90, 1), (-430, 430, 140, 1), (230, -800, 270, 1)): man(ST_, x, y, a, **(WAND if w else {}))
for i, (x, y, a) in enumerate(((290, -470, 250), (470, -330, 330), (190, -560, 230), (530, -190, 20))): man(ST_, x, y, a, NPC_targetname='pd_def%d' % i)          # stay with the commander
_c = ship((20, 0, 40)); npc('NPC_Imperial', _c[0], _c[1], SA+180, _c[2]+3, health=60, NPC_targetname='commander')          # hides in the wreck (user)
for i in range(6):          # behind the door of the bank: the call for help, then the answer to his death, then the last two
    x, y = P((1545, 1625)[i//3], (267, 270, 273)[i % 3]); [npc(ST_, x, y, 90, 16, targetname='%s%d' % (t, i), NPC_targetname='%s%d' % (s, i)) for t, s, n in (('pd_call', 'pd_c', 4), ('pd_next', 'pd_n', 6)) if i < n]
    if i < 2: npc('NPC_RocketTrooper', x+(i*2-1)*30, y, 90, 16, targetname='pd_rocket%d' % i, NPC_targetname='pd_rock%d' % i); ent('info_notnull', V, ((-130, 120)[i], -60, 24), targetname='pd_rplace%d' % i)
for x, y, a in ((-200, 330, 120), (760, -330, 300)): x, y = place(x, y, 30); npc_type('probe', x, y, a, 60, health=70)
x, y = place(430, -470); npc_type('assassin_droid', x, y, 300, 0, health=110, targetname='pd_hard', NPC_targetname='pd_droid'); npc(ST_, x, y, 300, 0, targetname='pd_soft', NPC_targetname='pd_s_extra')          # dv_payday.cpp calls one of them: the droid only in the highest difficulty (user)
STEP = 13          # stone steps behind the low walls: without them they shoot into the wall
def ledge(r, a0, a1, z, doors=()):          # all along the low wall (user), open above the doors and at the ends, where one jumps over the street
    cur = a0+4
    for d in (*sorted(doors), None):
        end = a1-4 if d is None else d-deg(62, r); grid(cur, end, [], 2.5); sec(r-3, r+44, cur, end, z, z+STEP, 'pd/old_marble', 'pd/old_marble'); GRID.clear()          # short pieces, they follow the bend
        if d is not None: cur = d+deg(62, r)
GRID.clear(); ledge(1240, B0, B1, BZ); ledge(1500, 5.8, 174.2, ZR, S); ledge(1500, 185.8, 233.2, ZP, (209,)); ledge(1500, 306.8, 354.2, ZP, (331,))
for a in (250.5, 270, 289.5): man(ST_, *P(1264, a), a+180, BZ+STEP)          # guards and snipers on the bank (user)
for a in (260, 280): man('NPC_Rodian', *P(1264, a), a+180, BZ+STEP)
for i, (a, z) in enumerate([(a, ZR) for a in (18, 46, 64, 82, 108, 128, 160)]+[(a, ZP) for a in (194, 202, 219, 317, 324, 338, 346)]):
    x, y = P(1524, a); assert free(x, y, z+STEP, 16), ('villager', a); npc_type('pd_man%d' % (1+i*3 % 4), x, y, a+180, z+STEP, targetname='pd_post%d' % i, NPC_targetname='pd_man%d' % i, count=-1, spawnscript='dv/civil')
for i, t in enumerate(('NPC_Merchant', 'NPC_Jawa', 'NPC_Merchant', 'NPC_Ugnaught', 'NPC_Merchant', 'NPC_Bartender')*3):          # come running when all is over, from behind the buildings
    a = (12, 168, 230, 310, 194, 346)[i % 6]+(i//6-1)*2.4; x, y = P(2130+60*(i//6), a); x, y = place(x, y); npc(t, x, y, a+180, 0, targetname='pd_crowd%d' % i, NPC_targetname='mn_man%d' % i, spawnscript='dv/civil')
# --- walking points: park, streets, behind the buildings, halls, roofs, all stairs ----------------------------------------------------------------
WP, LK, FEET = [], {}, set()          # (x, y, floor, layer); FEET: at the foot of stairs a little higher
def clear(a, b, hw=19):
    n = int(math.dist(a[:2], b[:2])/16)+1; return not any(solid_at(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n, a[2], hw, 17, 80) for k in range(n+1))
def join(a, b): LK.setdefault(a, set()).add(b); LK.setdefault(b, set()).add(a)
def add(r, a, z, layer, must=False):
    x, y = P(r, a); ok = free(x, y, z, 26) if not must else True
    if must and not free(x, y, z, 19): print('point in a wall', r, a, z)
    if not ok: return None
    WP.append((x, y, z, layer)); return len(WP)-1
def fill(r, a0, a1, step, z, layer, gap=95):          # along a ring
    n = max(1, round(rad(a1-a0)*r/step)); [add(r, a0+(a1-a0)*(i+.5)/n, z, layer) for i in range(n) if all(q[3] != layer or math.dist(P(r, a0+(a1-a0)*(i+.5)/n), q[:2]) > gap for q in WP)]
def steps(pts, layers):          # stairs: explicit points, joined in a row; the middle ones hang higher so that the line clears the steps
    ids = []
    for i, (r, a, z) in enumerate(pts): e = i in (0, len(pts)-1); ids.append(add(r, a, z if e else z+32, layers[0] if i == 0 else layers[1] if i == len(pts)-1 else 'stair', e))
    [join(i, j) for i, j in zip(ids, ids[1:])]; FEET.add(ids[0]); return ids
for a0, a1, st, back, ia, d, zr, k in ((5.8, 174.2, S, S, 57, -1, ZR, 't'), (185.8, 233.2, (209,), (), 222, -1, ZP, 'l'), (306.8, 354.2, (331,), (), 318, 1, ZP, 'r')):
    H_, R_ = 'hall'+k, 'roof'+k
    for s in st: steps([(1165, s, 0), (1296, s, 36), (1408, s, Z0)], ('g', H_)); add(1500, s, Z0, H_, True); add(1580, s, Z0, H_, True)
    for s in back: steps([(BACK+205, s, 0), (BACK+88, s, 36), (BACK-6, s, Z0)], ('g', H_)); add(1880, s, Z0, H_, True)
    if k == 't': [add(1725, s, Z0, H_, True) for s in (66, 118)]
    n = math.ceil((zr-Z0)/16.3); w = deg(21, BACK-69)*n*d; steps([(BACK-69, ia-d*1.1, Z0), (BACK-69, ia+w*.3, Z0+(zr-Z0)*.3), (BACK-69, ia+w*.65, Z0+(zr-Z0)*.65), (BACK-69, ia+w, zr), (BACK-69, ia+w+d*2.2, zr)], (H_, R_))
    fill(1434, a0+1.5, a1-1.5, 150, Z0, H_); [fill(r, a0+2, a1-2, 165, Z0, H_) for r in (1575, 1715, 1840)]; [fill(r, a0+3, a1-3, 190, zr, R_) for r in (1560, 1690, 1820)]
for s in (90, 150, 180, 210, 270): steps([(318, s, 0), (242, s, 28), (178, s, TZ)], ('g', 'round'))
[add(106, s, TZ, 'round', True) for s in (0, 90, 150, 180, 210, 270)]
pol = lambda x, y: (math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360)
_p = [ship((x, 0, 40)) for x in (-245, -110, -30)]; _i = [add(*pol(*p[:2]), z, l, True) for p, z, l in zip(_p, (0, _p[1][2]+14, _p[2][2]+12), ('g', 'stair', 'wreck'))]; join(_i[0], _i[1]); join(_i[1], _i[2]); FEET.add(_i[0])          # into the wreck, no room to hang the middle point higher
steps([(1186, 270, 0), (1262, 270, 16), (1400, 270, 16), (1530, 270, 16), (1600, 270, 16)], ('g', 'bank'))
w = be-258; steps([(BACK+50, 256.9, 0)]+[(BACK+50, 258+w*q, BZ*q) for q in (.2, .4, .6, .8, 1)]+[(BACK+50, be+2.2, BZ)], ('g', 'roofb')); add(1925, be+2, BZ, 'roofb', True); [fill(r, B0+3, B1-3, 190, BZ, 'roofb') for r in (1290, 1440, 1600, 1760, 1880)]
for r in range(0, 1200, 135): fill(max(r, 40), 0, 360, 150, 0, 'g', 105)
for a in STREETS: [add(r, a+t, 0, 'g') for r in (1300, 1450, 1600, 1750, 1900) for t in (-deg(80, r), deg(80, r))]
for r in (2080, 2230, 2360): fill(r, 0, 360, 190, 0, 'g', 120)
near = lambda i, far, n: [j for _, j in sorted((math.dist(WP[i][:2], WP[j][:2]), j) for j in range(len(WP)) if j != i and WP[j][3] == WP[i][3] and abs(WP[j][2]-WP[i][2]) < 2 and math.dist(WP[i][:2], WP[j][:2]) < far)[:n]]
for i in range(len(WP)):
    if WP[i][3] == 'stair': continue
    for j in near(i, 330, 9):
        if len(LK.get(i, ())) < 5 and j not in LK.get(i, ()) and clear(WP[i], WP[j]): join(i, j)
seen, todo = {0}, [0]
while todo:
    for j in LK.get(todo.pop(), ()):
        if j not in seen: seen.add(j); todo.append(j)
lost = {}
for i in range(len(WP)): lost.setdefault(WP[i][3], [0, 0])[0 if i in seen else 1] += 1
print(len(WP), 'walking points, joined and lost:', lost)
own = {i: [] for i in seen}          # a point names at most four others
for i in sorted(seen):
    for j in LK[i]:
        if j > i: a = min((i, j), key=lambda q: len(own[q])); own[a].append(j if a == i else i)
assert max(map(len, own.values())) <= 4
for i in sorted(seen): ent('waypoint', W0, (WP[i][0], WP[i][1], WP[i][2]+31+(8 if i in FEET else 0)), spawnflags=0, targetname='nav_%d' % i, **{('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d' % j for n, j in enumerate(own[i])})
# below every staircase: its foot, and two places in the hall that cannot be seen from above (dv_guards.cpp, DV_WaitBelow)
for k, (ia, d) in {0: (57, -1), 1: (222, -1), 3: (318, 1)}.items():
    ent('info_notnull', F, (*P(BACK-69, ia-d*1.1), Z0+24), targetname='pd_foot%d' % k)
    for j, w_ in enumerate((5, 9)):
        q = next((r, ia+d*(w_+e)) for r in (1640, 1600, 1700, 1560, 1760) for e in (0, .7, -.7, 1.4, -1.4) if free(*P(r, ia+d*(w_+e)), Z0, 26)); ent('info_notnull', F, (*P(*q), Z0+24), targetname='pd_wait%d%d' % (k, j))
ent('info_notnull', F, (*P(BACK+50, 256.9), 24), targetname='pd_foot2')
for j, r in enumerate((1900, 1790)): x, y = P(r, 243); assert free(x, y); ent('info_notnull', F, (x, y, 24), targetname='pd_wait2%d' % j)          # the bank: around the corner
HOLES = []          # hiding places around everything solid, dv_guards.cpp (DV_FindHole) looks which of them Nara cannot see into
def hole(x, y, z=0, gap=44):
    if free(x, y, z, 17) and all(math.dist((x, y), q[:2]) > gap or abs(z-q[2]) > 30 for q in HOLES): HOLES.append((x, y, z)); ent('point_combat', W0, (x, y, z+27))
def round_(G, x0, y0, x1, y1, d=27, step=58):          # along the four sides of a box
    for u in range(max(1, round((x1-x0)/step))+1): t = x0+(x1-x0)*u/max(1, round((x1-x0)/step)); [hole(*G.p((t, y, 0))[:2]) for y in (y0-d, y1+d)]
    for u in range(max(1, round((y1-y0)/step))+1): t = y0+(y1-y0)*u/max(1, round((y1-y0)/step)); [hole(*G.p((x, t, 0))[:2]) for x in (x0-d, x1+d)]
round_(V, -80, -62, 80, 62); round_(Frame(SX, SY, 0, SA), -130, -116, 172, 116); round_(Frame(850, 205, 0, 205), -78, -44, 66, 44)
for x, y in ((234, -488), (553, -245), (-216, -400)): round_(W0, x-38, y-38, x+38, y+38)
for x, y in ((900, -120), (620, 300), (372, 10), (306, 160), (424, 96), (330, 78), (440, -40), (236, 208)): round_(W0, x-24, y-24, x+24, y+24, 24, 50)
for r, a in ((640, 120), (700, 210), (720, 318), (620, 52)): x, y = P(r, a); [hole(x+q*cos(rad(b)), y+q*sin(rad(b))) for q in (134, 200) for b in range(0, 360, 20)]          # fountains, between water and flowers and outside
for r, a in ((820, 95), (800, 150), (830, 190), (810, 247), (840, 293.5), (800, 28), (520, 170)): x, y = P(r, a); [hole(x+34*cos(rad(b)), y+34*sin(rad(b))) for b in range(0, 360, 60)]          # trees
for b in range(0, 360, 12): hole(*P(302, b))          # foot of the round temple
for a in range(8, 353, 4): hole(*P(1186, a))          # foot of the platforms
for i in range(1, 11): x, y = P(118, 15+30*i); ent('point_combat', W0, (x, y, TZ+27))          # behind the columns of the round temple
for a in range(8, 354, 4):          # behind the columns, under their roof
    if a < 172 or 188 < a < 231 or a > 309: hole(*P(1318, a), Z0); hole(*P(1440, a+2), Z0)
for a in range(248, 294, 6): hole(*P(1264, a), BZ+STEP); hole(*P(1420, a+3), BZ)          # the bank roof, for its guards
print(len(HOLES), 'hiding places')
HIDE.append('O -1 '+' '.join('%.2f' % v for c in ((*P(BACK-10, B0+.3), -3000), (*P(BACK-10, B1-.3), -3000), (*P(BACK-10, B1-.3), BZ-2), (*P(BACK-10, B0+.3), BZ-2)) for v in c))          # the bank is solid
open(sys.argv[1].replace('.map', '.hide'), 'w').write('\n'.join(HIDE)+'\n')
save(sys.argv[1], dict(classname='worldspawn', message='A Rainy Day', _color='1 .95 .88', _minlight=112, gridsize='128 128 128', _lightmapscale=1, distanceCull=45000, _blocksize='2048 2048 0'))
print(len(brushes), 'brushes', len(patches), 'patches', len(ents), 'entities')
