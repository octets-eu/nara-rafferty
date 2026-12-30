"""Generates village.map: a Star Wars style desert village. Usage: python3 make_village.py out.map
Units: a person is 64 high. +x east, +y north. The suns stand low in the west-south-west."""
import sys, math, random
R = random.Random(42)
brushes, patches, ents, blocks, waypts = [], [], [], [], []
DV = 'dv/'; CAULK, CLIP, SOLID, SKY = 'system/caulk', 'system/clip', 'system/nodraw_solid', 'dv/sky'
TILE = dict(sand_terrain=.375, ground_terrain=.3, ripple_terrain=.75, plaster=.3, plaster2=.25, plasterold=.3, adobe=.25, stone=.19, cobble=.22, wood=.12, planks=.13, rust=.13, metal=.14, clay=.25, hessian=.1)
cos, sin, rad, pi = math.cos, math.sin, math.radians, math.pi
def scale(t):
    if not t.startswith(DV): return .25
    return TILE.get(t[3:], TILE.get(t[3:].replace('_round', ''), .25))
# --- local frame -----------------------------------------------------------
class Frame:
    def __init__(s, x=0, y=0, z=0, a=0): s.x, s.y, s.z, s.a, s.c, s.s = x, y, z, a, cos(rad(a)), sin(rad(a))
    def p(s, v): return (s.x + v[0]*s.c - v[1]*s.s, s.y + v[0]*s.s + v[1]*s.c, s.z + v[2])
    def at(s, x, y, z=0, a=0): q = s.p((x, y, z)); return Frame(*q, s.a + a)
W0 = Frame()
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def hull(F, faces, detail=True):
    """faces: [(points, texture)], convex; winding is fixed here."""
    P = [([F.p(v) for v in f], t) for f, t in faces]; al = [v for f, _ in P for v in f]
    c = tuple(sum(v[i] for v in al)/len(al) for i in range(3)); rows = ['{']
    for f, t in P:
        best = None
        for i in range(1, len(f)-1):
            n = cross(sub(f[i], f[0]), sub(f[i+1], f[0])); m = dot(n, n)
            if best is None or m > best[0]: best = (m, f[0], f[i], f[i+1], n)
        if best[0] < 1e-3: continue
        _, a, b, d, n = best
        if dot(n, sub(a, c)) > 0: b, d = d, b
        k = scale(t)
        rows.append(' '.join('( %.3f %.3f %.3f )' % q for q in (a, b, d)) + ' %s 0 0 0 %g %g %d 0 0' % (t, k, k, 134217728 if detail else 0))
    brushes.append('\n'.join(rows + ['}']))
def frustum(F, A, B, z0, z1, side, top=None, bot=None):
    bot = bot or (side if z0 > -4 else CAULK)
    n = len(A); lo = [(x, y, z0) for x, y in A]; hi = [(x, y, z1) for x, y in B]
    hull(F, [(lo, bot), (hi, top or side)] + [([lo[i], lo[(i+1) % n], hi[(i+1) % n], hi[i]], side) for i in range(n)])
def box(F, a, b, side, top=None, bot=None):
    x0, y0, z0 = a; x1, y1, z1 = b; q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; frustum(F, q, q, z0, z1, side, top, bot or side)
def ngon(r, n=12, cx=0, cy=0, a0=0): return [(cx + r*cos(rad(a0)+2*pi*i/n), cy + r*sin(rad(a0)+2*pi*i/n)) for i in range(n)]
def rrect(w, d, r, n=3, cx=0, cy=0):
    o = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n+1):
            t = rad(a + 90*i/n); o.append((cx + sx*(w/2-r) + r*cos(t), cy + sy*(d/2-r) + r*sin(t)))
    return o
def cyl(F, r0, r1, z0, z1, tex, n=12, top=None, cx=0, cy=0): frustum(F, ngon(r0, n, cx, cy), ngon(r1, n, cx, cy), z0, z1, tex, top)
def ring(F, A, B, z0, z1, tex, top=None):
    """wall between two matching polygons"""
    n = len(A)
    for i in range(n):
        j = (i+1) % n
        if math.dist(A[i], A[j]) < .5: continue
        frustum(F, [A[i], A[j], B[j], B[i]], [A[i], A[j], B[j], B[i]], z0, z1, tex, top)
def dome(F, r, h, tex, n=20, m=6, cx=0, cy=0, z=0):
    pr = [(r*cos(pi/2*i/m), z + h*sin(pi/2*i/m)) for i in range(m+1)]; pr[-1] = (r*.05, pr[-1][1])
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]): cyl(F, r0, r1, z0, z1, tex, n, None, cx, cy)
def beam(a, b, r, tex, n=6):
    d = sub(b, a); L = math.sqrt(dot(d, d)); d = tuple(v/L for v in d); u = cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); m = math.sqrt(dot(u, u)); u = tuple(v/m for v in u); v = cross(d, u)
    rg = lambda o: [tuple(o[k] + r*(cos(2*pi*i/n)*u[k] + sin(2*pi*i/n)*v[k]) for k in range(3)) for i in range(n)]
    A, B = rg(a), rg(b); hull(W0, [(A, tex), (B, tex)] + [([A[i], A[(i+1) % n], B[(i+1) % n], B[i]], tex) for i in range(n)])
def patch(F, grid, tex):
    """grid[w][h] = (x, y, z, u, v), odd sizes"""
    w, h = len(grid), len(grid[0]); o = ['{', 'patchDef2', '{', tex, '( %d %d 0 0 0 )' % (w, h), '(']
    for col in grid: o.append('( ' + ' '.join('( %.3f %.3f %.3f %.4f %.4f )' % (*F.p(q[:3]), q[3], q[4]) for q in col) + ' )')
    patches.append('\n'.join(o + [')', '}', '}']))
FLIP = False
def quad(F, bl, br, tr, tl, tex, u=(0, 1), v=(1, 0)):
    """flat panel seen with bl at the lower left"""
    g = []
    for i in range(3):
        s = i/2; col = []
        for j in range(3):
            t = j/2; q = [(bl[k]*(1-s)+br[k]*s)*(1-t) + (tl[k]*(1-s)+tr[k]*s)*t for k in range(3)]; col.append((*q, u[0]+(u[1]-u[0])*s, v[0]+(v[1]-v[0])*t))
        g.append(col)
    patch(F, g[::-1] if FLIP else g, tex)
def ent(cls, F=W0, p=(0, 0, 0), **k):
    q = F.p(p); e = dict(classname=cls, origin='%d %d %d' % q); e.update({a: str(b) for a, b in k.items()}); ents.append(e)
RUNTIME = set(['cairn/barrels', 'danger/ship_item01', 'desert/3po_head', 'desert/3po_torso', 'desert/crawler_junk2', 'desert/crawler_junk3', 'desert/crawler_junk5', 'desert/wall_light', 'factory/s_crate_03', 'imperial/airpurifier', 'imperial/dish', 'nar_shaddar/plant', 'rocky_ruins/bone_pile', 'roof_top/junkpile1', 'roof_top/junkpile3', 'roof_top/mech1', 'roof_top/mech2', 'roof_top/podbod', 'ships/falcon2', 'ships/ore_cart', 'ships/tie_fighter_broke1'])   # their shaders are lit by the engine, not by the baked light
def model(F, m, x, y, z=0, a=0, s=1.0, clip=None, **k):
    kk = dict(model='models/map_objects/%s.md3' % m, angle=int(round(F.a + a)) % 360, _castshadows=1, _receiveshadows=1); 
    if s != 1: kk['modelscale'] = s
    kk.update(k)
    if m in RUNTIME: kk.pop('_castshadows'); kk.pop('_receiveshadows'); ent('misc_model_static', F, (x, y, z), **kk)
    else: ent('misc_model', F, (x, y, z), **kk)
    if clip:
        G = F.at(x, y, z, a); (x0, y0, z0), (x1, y1, z1) = clip; box(G, (x0*s, y0*s, z0*s), (x1*s, y1*s, z1*s), SOLID)
def light(F, x, y, z, i=90, c='1 .66 .34'): ent('light', F, (x, y, z), light=i, _color=c)
def block(F, w, d, pad=0): blocks.append((F.x, F.y, F.c, F.s, w/2+pad, d/2+pad))
def inside(x, y, g=0):
    for bx, by, c, s, hw, hd in blocks:
        dx, dy = x-bx, y-by; u, v = dx*c+dy*s, -dx*s+dy*c
        if abs(u) < hw+g and abs(v) < hd+g: return True
    return False
# --- terrain ----------------------------------------------------------------
def vn(x, y, s):
    def h(i, j): n = (i*374761393 + j*668265263 + s*1442695041) & 0xffffffff; n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff)/65535
    i, j = math.floor(x), math.floor(y); fx, fy = x-i, y-j; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
    return (h(i, j)*(1-fx)+h(i+1, j)*fx)*(1-fy) + (h(i, j+1)*(1-fx)+h(i+1, j+1)*fx)*fy
def smooth(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
PAD = (2080, 120); FARM = (-2100, -500); drift = []; FLOORS = [(Frame(-60, 690, 0, 2), 560, 400), (Frame(640, 470, 0, -8), 264, 264)]
def height(x, y):
    r = math.hypot(x, y*1.06); z = (vn(x/190, y/190, 1)-.5)*13 + (vn(x/70, y/70, 2)-.5)*5
    ux, uy = x*.94+y*.34, -x*.34+y*.94                       # dunes run across the wind
    ridge = 1-abs(2*vn(ux/900+vn(uy/700, ux/900, 5)*.8, uy/2300, 3)-1); small = 1-abs(2*vn(ux/330, uy/800, 4)-1)
    out = smooth(1480, 2300, r); flat = min(smooth(560, 900, math.hypot(x-PAD[0], y-PAD[1])), smooth(420, 800, math.hypot(x-FARM[0], y-FARM[1])))
    z += out*flat*(small**2*70 + smooth(0, 1.05, ridge)*95) + smooth(2300, 3700, r)*(smooth(0, 1.05, ridge)*430 + small**2*60 + 60)
    if r < 1750:
        for f in drift: z += f(x, y)
    for F, w, d in FLOORS:                                  # keep the sand below indoor floors
        dx, dy = x-F.x, y-F.y
        if abs(dx*F.c+dy*F.s) < w/2+6 and abs(-dx*F.s+dy*F.c) < d/2+6: return -14
    return z
def add_drift(F, w, d, hgt=20, reach=70):
    def f(x, y, F=F, w=w/2, d=d/2):
        dx, dy = x-F.x, y-F.y
        if dx*dx+dy*dy > (w+d+200)**2: return 0
        u, v = dx*F.c+dy*F.s, -dx*F.s+dy*F.c; e = max(abs(u)-w, abs(v)-d, 0)
        return hgt*math.exp(-e/reach*1.6)*(.25+.9*vn(x/120, y/120, 9))*(1.0 if x < F.x else .55)
    drift.append(f)
def ground(F, x, y): q = F.p((x, y, 0)); return height(q[0], q[1]) - F.z
# --- props ------------------------------------------------------------------
def pot(F, x, y, z=0, s=1.0, tex='dv/clay_round'):
    prof = R.choice([[(5, 0), (11, 9), (12, 17), (7, 25), (5, 28), (7, 31)], [(6, 0), (13, 7), (14, 14), (10, 20), (11, 22)], [(4, 0), (8, 10), (9, 20), (5, 30), (4, 38), (6, 41)]])
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): cyl(F.at(x, y, z), r0*s, r1*s, z0*s, z1*s, tex, 10, 'dv/dark')
def crate(F, x, y, z=0, a=0, k=None):
    k = k or R.choice(['cairn/cargo_sm', 'imperial/crate_02', 'imperial/crate_01', 'imperial/crate_banded', 'imp_mine/crate', 'cairn/cargo_big', 'imperial/crate_04'])
    B = {'cairn/cargo_sm': ((-20,-20,0),(19,20,39)), 'imperial/crate_02': ((-17,-16,0),(16,17,45)), 'imperial/crate_01': ((-16,-15,0),(16,16,42)), 'imperial/crate_banded': ((-13,-12,0),(12,12,33)), 'imp_mine/crate': ((-22,-41,0),(22,40,54)), 'cairn/cargo_big': ((-23,-38,0),(21,37,92)), 'imperial/crate_04': ((-26,-25,0),(26,25,27)), 'cairn/barrels': ((-16,-32,0),(19,32,48)), 'factory/s_crate_01': ((-32,-28,0),(32,30,64)), 'factory/s_crate_03': ((-32,-24,0),(31,24,64))}[k]
    model(F, k, x, y, z + (17 if k == 'imperial/crate_04' else 0), a, clip=(B if k != 'imperial/crate_04' else ((-26,-25,-17),(26,25,27))))
def pile(F, x, y, n=4):
    z = ground(F, x, y)
    for i in range(n):
        a = R.uniform(0, 360); d = 0 if i == 0 else R.uniform(38, 62); px, py = x+d*cos(rad(a)), y+d*sin(rad(a)); crate(F, px, py, ground(F, px, py)-3, R.uniform(0, 90))
    if n > 3: crate(F, x+2, y, z+36, R.uniform(0, 90), 'imperial/crate_banded')
def canopy(F, w, d, z0, z1, tex, sag=16, rep=None, poles=True, back=False):
    """sagging cloth; y from 0 (back, z1) to -d (front, z0)"""
    g = []; rep = rep or w/110
    for i in range(5):
        u = i/4; col = []
        for j in range(5):
            v = j/4; s = sag*(1-(2*u-1)**2)*(.5+v*.5) + sag*.6*(1-(2*v-1)**2); col.append((-w/2+w*u, -d*v, z1+(z0-z1)*v - s, u*rep, v*d/110))
        g.append(col)
    patch(F, g, tex)
    f = [[(-w/2+w*i/8, -d, z0-sag*(1-(2*i/8-1)**2) - (0, 7, 15)[j] - (3 if i % 2 and j == 2 else 0), i/8*rep, j*.12) for j in range(3)] for i in range(9)]; patch(F, f, tex)
    if poles:
        for x in (-w/2+3, w/2-3):
            for y, z in [(-d+2, z0)] + ([(-3, z1)] if back else []): q = F.p((x, y, 0)); beam((q[0], q[1], height(q[0], q[1])-10), F.p((x*1.0, y, z+5)), 2.6, 'dv/wood')
        a, b = F.p((-w/2, -d+2, z0)), F.p((w/2, -d+2, z0)); beam(a, b, 1.8, 'dv/wood', 5)
def stall(x, y, a, tex, kind=0):
    F = Frame(x, y, height(x, y), a); block(F, 150, 110); canopy(F.at(0, 52), 150, 112, 88, 106, tex, 13, back=True)
    box(F, (-64, -34, -12), (64, -4, 34), 'dv/planks'); box(F, (-68, -38, 34), (68, 0, 38), 'dv/wood')
    if kind == 0:
        for i in range(7): pot(F, -54+i*18, -22+R.uniform(-6, 6), 38, R.uniform(.42, .7))
    elif kind == 1:
        for bx in (-44, -14, 16, 46):
            F2 = F.at(bx, -20, 38); cyl(F2, 9, 13, 0, 8, 'dv/hessian', 10); c = R.choice(['dv/cloth_red', 'dv/clay', 'dv/cloth_green', 'dv/rust'])
            for i in range(6): dome(F2, 4, 4, 'dv/clay' if c != 'dv/rust' else c, 6, 2, R.uniform(-7, 7), R.uniform(-7, 7), 7)
    else:
        for i, m in enumerate(['danger/ship_item01', 'danger/ship_item02', 'desert/3po_head', 'danger/ship_item03', 'desert/3po_torso']): model(F, m, -50+i*25, -18, 38 + (14 if 'item01' in m else 20 if 'torso' in m else 0), R.uniform(0, 360))
    crate(F, -48, 30, 0, R.uniform(-9, 9)); crate(F, 40, 32, 0, R.uniform(0, 40)); pot(F, 82, 22, ground(F, 82, 22)-1, 1.1); pot(F, -86, 14, ground(F, -86, 14)-1, .9)
def cable(a, b, sag=40, tex='dv/cable', flags=False):
    n = 8; pts = [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, a[2]+(b[2]-a[2])*i/n - sag*(1-(2*i/n-1)**2)) for i in range(n+1)]
    patch(W0, [[(x, y, z+o, i, (o+1)/2) for o in (-.9, 0, .9)] for i, (x, y, z) in enumerate(pts)], tex)
    if flags:
        L = math.dist(a[:2], b[:2]); m = int(L/34); dx, dy = (b[0]-a[0])/L, (b[1]-a[1])/L
        for k in range(1, m):
            t = k/m; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; z = a[2]+(b[2]-a[2])*t - sag*(1-(2*t-1)**2); c = ['dv/cloth_red', 'dv/cloth_ochre', 'dv/cloth_blue', 'dv/cloth_plain'][k % 4]; w = 9; sw = R.uniform(-4, 6)
            patch(W0, [[(x+dx*w*s*(1-j*.5)+sw*j*.4, y+dy*w*s*(1-j*.5)+sw*j*.3, z-j*11, .04+(s+1)*.04, j*.1) for j in range(3)] for s in (-1, 0, 1)], c)
def evaporator(x, y, s=1.0, a=None):
    z = height(x, y); F = Frame(x, y, z); cyl(F, 46*s, 40*s, -24, 6, 'dv/plaster2_round', 14); model(F, 'desert/evaporator', 0, 0, 5, R.uniform(0, 360) if a is None else a, s); cyl(F, 17*s, 17*s, 6, 250*s, SOLID, 6); block(F, 90*s, 90*s)
def rocks(x, y, n=3, s=1.0):
    for i in range(n):
        px, py = x+R.uniform(-90, 90)*s, y+R.uniform(-90, 90)*s; k = R.uniform(.35, 1.0)*s
        model(Frame(px, py, height(px, py)), 'desert/rock', 0, 0, 16*k, R.uniform(0, 360), round(k, 2), ((-46, -62, -56), (46, 62, 34)))
# --- buildings --------------------------------------------------------------
TAPER = .055
SIDE = dict(s=0, e=90, n=180, w=270)
def side(F, w, d, s):
    """frame on a wall: x along it, -y outwards"""
    o = d/2 if s in 'sn' else w/2; return F.at(*{'s': (0, -o), 'n': (0, o), 'e': (o, 0), 'w': (-o, 0)}[s], 0, SIDE[s])
def door(G, u, h0, big=False, tex=None):
    """G: wall frame, y=0 at the wall foot"""
    w, h, t = (104, 118, 'desert/door_1024') if big else (56, 108, 'desert/mos_eisley_door'); t = tex or t; y = -4
    for s in (-1, 1): frustum(G, rrect(16, 26, 5, 2, u+s*(w/2+8), 2), rrect(14, 22, 5, 2, u+s*(w/2+7), 4), -20, h+2, 'dv/plaster2_round')
    frustum(G, rrect(w+44, 30, 9, 3, u, 3), rrect(w+34, 24, 9, 3, u, 5), h, h+18, 'dv/plaster2_round'); box(G, (u-w/2, y+2, -20), (u+w/2, 20, h), 'dv/dark')
    quad(G, (u-w/2, y, 0), (u+w/2, y, 0), (u+w/2, y, h), (u-w/2, y, h), 'textures/'[9:]+t); box(G, (u-w/2-12, -26, -20), (u+w/2+12, 0, 3), 'dv/stone')
    model(G, 'desert/wall_light', u+w/2+30, -3, 86, -90, .7); light(G, u+w/2+30, -26, 88, 70)
def window(G, u, z, h0, w=26, h=34, lit=False):
    y = TAPER*z - 1; box(G, (u-w/2, y-2, z), (u+w/2, y+10, z+h), 'dv/window_glow' if lit else 'dv/dark')
    for a, b in (((u-w/2-7, y-7, z-7), (u-w/2, y+10, z+h+7)), ((u+w/2, y-7, z-7), (u+w/2+7, y+10, z+h+7)), ((u-w/2-11, y-10, z-13), (u+w/2+11, y+10, z-6)), ((u-w/2-9, y-9, z+h), (u+w/2+9, y+12, z+h+8))): box(G, a, b, 'dv/plaster2')
    for i in (-1, 0, 1): box(G, (u+i*w/4-1, y-4, z), (u+i*w/4+1, y-2, z+h), 'dv/rust')
def body(F, w, d, h, tex='plaster', r=22, z0=-40, roof='dv/adobe', parapet=26):
    t = TAPER; A, B = rrect(w-2*t*z0, d-2*t*z0, r), rrect(w-2*t*h, d-2*t*h, r); frustum(F, A, B, z0, h, 'dv/'+tex+'_round', roof)
    P0, P1 = rrect(w+16, d+16, r+8), rrect(w+7, d+7, r+4); frustum(F, P0, P1, -40, 17, 'dv/stone', 'dv/plaster2')
    if parapet:
        ring(F, B, rrect(w-2*t*h-26, d-2*t*h-26, max(r-13, 4)), h, h+parapet, 'dv/'+tex); ring(F, rrect(w-2*t*h+8, d-2*t*h+8, r+4), rrect(w-2*t*h-32, d-2*t*h-32, max(r-16, 3)), h+parapet, h+parapet+6, 'dv/plaster2')
    for s in 'sewn':
        G = side(F, w, d, s); L = (w if s in 'sn' else d)-2*r; n = max(1, round(L/170)); L2 = L-2*t*h; o = R.random()
        quad(G, (-L/2, t*17-.7, 17), (L/2, t*17-.7, 17), (L/2, t*92-.7, 92), (-L/2, t*92-.7, 92), 'dv/grime_low', (o, o+n)); quad(G, (-L/2, t*(h-72)-.7, h-72), (L/2, t*(h-72)-.7, h-72), (L/2, t*h-.7, h), (-L/2, t*h-.7, h), 'dv/grime_top', (o, o+n))
def vigas(F, w, d, h, sides='sn'):
    for s in sides:
        G = side(F, w, d, s); L = (w if s in 'sn' else d)-90; n = int(L/46)
        for i in range(n+1): u = -L/2+L*i/max(n, 1); beam(G.p((u, TAPER*h+8, h-15)), G.p((u, -15+R.uniform(-3, 3), h-16)), 4.6, 'dv/wood')
def pipes(F, w, d, h, s, u):
    G = side(F, w, d, s); t = TAPER
    for k, r in ((0, 5), (14, 3.4), (24, 3.4)): beam(G.p((u+k, -6, -12)), G.p((u+k, t*h-7, h+30)), r, 'dv/rust' if k else 'dv/metal', 8); beam(G.p((u+k, t*h-7, h+28)), G.p((u+k, 40, h+30)), r, 'dv/rust' if k else 'dv/metal', 8)
    for z in (40, h*.6): box(G, (u-8, t*z-12, z), (u+31, t*z+6, z+5), 'dv/metal')
def roofkit(F, w, d, h, n=3):
    k = [('desert/vent', 89), ('cairn/receptor', 7), ('roof_top/mech2', 0), ('imperial/airpurifier', 0), ('factory/vent', 0), ('imp_mine/tank', 0), ('desert/landing_light', 0)]
    for i in range(n): m, o = R.choice(k); model(F, m, R.uniform(-w*.3, w*.3), R.uniform(-d*.3, d*.3), h+o, R.choice([0, 90, 180, 270]))
def stairs(F, w, d, h, s, u0, dirn=1, wid=54):
    """outside stairs up to the roof along side s; needs a parapet gap, so walls end at the top landing"""
    G = side(F, w, d, s); n = math.ceil(h/14); rise = h/n
    for i in range(n): u = u0+dirn*i*20; box(G, (min(u, u+dirn*20), -wid, max(-30, (i+1)*rise-60)), (max(u, u+dirn*20), 14, (i+1)*rise), 'dv/plaster2', 'dv/stone')
    for k, zt in ((1, 1), (2, -11), (3, -23)): box(G, (min(u0-dirn*20*k, u0-dirn*20*(k-1)), -wid, -50), (max(u0-dirn*20*k, u0-dirn*20*(k-1)), 14, zt), 'dv/plaster2', 'dv/stone')
    e = u0+dirn*n*20; box(G, (min(e, e+dirn*60), -wid, -30), (max(e, e+dirn*60), 30, h), 'dv/plaster', 'dv/stone')
    box(G, (min(e, e+dirn*60), -wid-8, h), (max(e, e+dirn*60), -wid, h+26), 'dv/plaster2'); box(G, (e+dirn*52 if dirn > 0 else e+dirn*60, -wid, h), (e+dirn*60 if dirn > 0 else e+dirn*52, 6, h+26), 'dv/plaster2')
    q = G.p(((u0+e)/2, -wid/2, 0)); blocks.append((q[0], q[1], G.c, G.s, abs(e-u0)/2+64, wid/2+4)); return G, e
def house(x, y, w, d, h, a=0, tex='plaster', doors=(('s', 0, 0),), wins=(), dm=None, vig='sn', pip=None, kit=3, awn=None, stair=None, tier=None, parapet=26):
    F = Frame(x, y, 0, a); block(F, w, d, 14); add_drift(F, w, d); 
    if stair:
        s, u0, dr = stair; gap = True
    body(F, w, d, h, tex, parapet=0 if stair else parapet)
    if stair:                      # low corner blocks instead of a closed parapet, open next to the landing
        G, e = stairs(F, w, d, h, s, u0, dr); B = rrect(w-2*TAPER*h, d-2*TAPER*h, 22); C = rrect(w-2*TAPER*h-26, d-2*TAPER*h-26, 9); lx, ly, _ = G.p((e+dr*30, 10, 0)); n = len(B)
        for i in range(n):
            j = (i+1) % n; L = math.dist(B[i], B[j]); m = max(1, int(L/36))
            for k in range(m):
                t0, t1 = k/m, (k+1)/m; f = lambda P, t: (P[i][0]+(P[j][0]-P[i][0])*t, P[i][1]+(P[j][1]-P[i][1])*t); q = [f(B, t0), f(B, t1), f(C, t1), f(C, t0)]; mx = F.p((sum(v[0] for v in q)/4, sum(v[1] for v in q)/4, 0))
                if math.dist(mx[:2], (lx, ly)) > 50 and L > .5: frustum(F, q, q, h, h+34, 'dv/'+tex, 'dv/plaster2')
    for s2, u, big in doors: door(side(F, w, d, s2), u, h, bool(big))
    for s2, u, z, *l in wins: window(side(F, w, d, s2), u, z, h, lit=bool(l))
    if vig: vigas(F, w, d, h, vig)
    if pip: pipes(F, w, d, h, *pip)
    if tier: tw, td, th, ox, oy = tier; T = F.at(ox, oy, h); body(T, tw, td, th, tex, 18, -4); roofkit(T, tw, td, th, 1); window(side(T, tw, td, 's'), 0, 34, th, lit=True)
    if dm: r, dh, ox, oy = dm; cyl(F, r+9, r+7, h-2, h+16, 'dv/plaster2_round', 24, None, ox, oy); dome(F, r, dh, 'dv/plaster_round', 24, 7, ox, oy, h+14); cyl(F, 7, 3, h+12+dh, h+40+dh, 'dv/metal', 8, None, ox, oy)
    if kit and not dm: roofkit(F, w, d, h, kit)
    if awn: s2, u, aw, ad, t = awn; G = side(F, w, d, s2); canopy(G.at(u, TAPER*116), aw, ad, 94, 122, t, 12)
    return F
def dome_hut(x, y, r, h, a=0, tex='plaster', big=1.0):
    F = Frame(x, y, 0, a); block(F, 2*r, 2*r, 6); add_drift(F, 1.7*r, 1.7*r, 24); cyl(F, r+10, r+6, -40, 14, 'dv/stone', 24, 'dv/plaster2'); cyl(F, r, r-4, -40, h, 'dv/'+tex+'_round', 24); dome(F, r-4, r*.62, 'dv/'+tex+'_round', 24, 7, 0, 0, h); cyl(F, r+3, r+1, h-8, h+2, 'dv/plaster2_round', 24)
    G = F.at(0, -r+4); box(G, (-52, -40, -30), (-34, 30, 118), 'dv/plaster2'); box(G, (34, -40, -30), (52, 30, 118), 'dv/plaster2'); frustum(G, rrect(116, 84, 14, 3, 0, -4), rrect(104, 74, 14, 3, 0, -2), 112, 130, 'dv/plaster2_round'); box(G, (-34, -18, -30), (34, 20, 112), 'dv/dark'); quad(G, (-30, -19, 0), (30, -19, 0), (30, -19, 110), (-30, -19, 110), 'desert/mos_eisley_door'); cyl(F, 9, 7, h+r*.62-14, h+r*.62+14, 'dv/metal_round', 10); cyl(F, 12, 12, h+r*.62+14, h+r*.62+18, 'dv/rust', 10); light(G, 0, -34, 100, 60)
    return F
def hollow(F, w, d, h, th, tex, opens, z0=-30, top=None):
    """straight walls with openings: side -> [(u, width, sill, head)]"""
    for s in 'sewn':
        G = side(F, w, d, s); L = w if s in 'sn' else d-2*th; cur = -L/2
        for u, ow, z1, z2 in sorted(opens.get(s, [])):
            box(G, (cur, 0, z0), (u-ow/2, th, h), 'dv/'+tex); cur = u+ow/2
            if z1 > z0: box(G, (u-ow/2, 0, z0), (cur, th, z1), 'dv/'+tex)
            box(G, (u-ow/2, 0, z2), (cur, th, h), 'dv/'+tex)
        box(G, (cur, 0, z0), (L/2, th, h), 'dv/'+tex)
def tower(x, y, a=0):
    F = Frame(x, y, 0, a); W, th, H = 264, 22, 448; block(F, W, W, 14); add_drift(F, W, W); i0 = W/2-th; sw = 60
    slit = lambda zs: [(o, 18, z, z+58) for z, o in zs]
    # openings may not overlap in u, so each side gets staggered slits
    hollow(F, W, W, H, th, 'plaster', dict(s=[(-68, 60, -30, 112), (30, 18, 250, 312)], e=[(-40, 18, 150, 212), (50, 18, 340, 402)], n=[(-50, 18, 200, 262), (40, 18, 60, 122)], w=[(-30, 18, 300, 362), (60, 18, 130, 192)]))
    box(F, (-i0, -i0, -30), (i0, i0, 2), 'dv/stone')
    for sx in (-1, 1):
        for sy in (-1, 1): C = F.at(sx*(W/2-6), sy*(W/2-6)); cyl(C, 34, 22, -40, H+6, 'dv/plaster_round', 14); dome(C, 24, 22, 'dv/plaster2_round', 14, 4, z=H+6)
    corners = [(-1, -1, 0), (1, -1, 90), (1, 1, 180), (-1, 1, 270)]; z = 0; run = 2*i0-2*sw; n = 7; st = run/(n-1)
    # start beside the door, climb along s->e->n->w walls
    order = [90, 180, 270, 0]
    for k, ang in enumerate(order):
        G = F.at(0, 0, 0, ang)     # local: wall at y=-i0, walking +x
        if k: pass
        for i in range(n-1): z += 16; box(G, (-run/2+i*st, -i0, z-14), (-run/2+(i+1)*st, -i0+sw, z), 'dv/planks', 'dv/wood')
        z += 16; box(G, (run/2, -i0, z-14), (i0, -i0+sw, z), 'dv/planks', 'dv/wood'); beam(G.p((run/2+2, -i0+sw-2, z-14)), G.p((run/2+2, -i0+sw-2, z+40)), 3, 'dv/wood')
    # floor below the platform leaves the last flight open
    box(F, (-i0+0, -i0+sw, H-14), (i0, i0, H), 'dv/planks', 'dv/wood'); box(F, (i0-sw, -i0, H-14), (i0, -i0+sw, H), 'dv/planks', 'dv/wood')
    ring(F, rrect(W+26, W+26, 20), rrect(W-10, W-10, 8), H-10, H+4, 'dv/plaster2'); 
    for s in 'sewn':
        G = side(F, W+20, W+20, s); 
        for u in range(-120, 121, 48): box(G, (u-16, 0, H+4), (u+16, 16, H+46), 'dv/plaster', 'dv/plaster2')
        box(G, (-136, 1, H+4), (136, 15, H+26), 'dv/plaster', 'dv/plaster2')
        G = side(F, W, W, s)
        for u in range(-108, 109, 36): beam(G.p((u, 8, H-22)), G.p((u, -20, H-20)), 4.6, 'dv/wood')
        quad(G, (-100, -.7, 0), (100, -.7, 0), (100, -.7, 90), (-100, -.7, 90), 'dv/grime_low', (0, 1)); quad(G, (-100, -.7, H-110), (100, -.7, H-110), (100, -.7, H-10), (-100, -.7, H-10), 'dv/grime_top', (0, 1))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(F, 11, 9, H, H+118, 'dv/plaster_round', 10, None, sx*88, sy*88)
    cyl(F, 142, 142, H+118, H+130, 'dv/plaster2_round', 24); dome(F, 134, 92, 'dv/plaster_round', 24, 7, 0, 0, H+130); model(F, 'imperial/antenna', 0, 0, H+214, 0, .5)
    crate(F, 60, 62, H, 12, 'imperial/crate_01'); ent('weapon_disruptor', F, (30, 40, H+20)); 
    for i in range(3): ent('ammo_powercell', F, (-10-22*i, 60, H+20))
    ent('item_medpak_instant', F, (-60, 60, H+20)); light(F, 0, 0, 200, 170); light(F, 0, 0, 380, 150); light(F, 0, 0, 60, 120); light(F, 0, 0, H+95, 60)
    G = side(F, W, W, 's'); 
    for s in (-1, 1): cyl(G, 15, 11, -30, 124, 'dv/plaster2_round', 10, None, -68+s*44, 0)
    frustum(G, rrect(128, 40, 12, 3, -68, 4), rrect(112, 32, 12, 3, -68, 4), 116, 138, 'dv/plaster2_round'); model(G, 'desert/wall_light', 6, -3, 92, -90); light(G, 6, -26, 94, 70)
    patch(G, [[(60+22*u, -3-(j % 2)*3-(6 if j == 4 else 0), 330-j*40, .1+(u+1)*.4, j*.35) for j in range(5)] for u in (-1, 0, 1)], 'dv/cloth_red'); beam(G.p((30, -4, 331)), G.p((90, -4, 331)), 2.4, 'dv/wood')
    return F
def cantina(x, y, a=0):
    F = Frame(x, y, 0, a); w, d, h, th = 560, 400, 172, 20; block(F, w, d, 14); add_drift(F, w, d)
    hollow(F, w, d, h, th, 'plaster', dict(s=[(0, 84, -30, 118), (-170, 30, 70, 104), (170, 30, 70, 104)], e=[(40, 60, -30, 112), (-90, 30, 74, 108)], w=[(60, 30, 74, 108), (-70, 30, 74, 108)], n=[(-120, 30, 80, 110), (120, 30, 80, 110)]))
    box(F, (-w/2+th, -d/2+th, -30), (w/2-th, d/2-th, 1), 'dv/stone'); box(F, (-w/2, -d/2, h), (w/2, d/2, h+14), 'dv/plaster2', 'dv/adobe')
    ring(F, rrect(w+10, d+10, 16), rrect(w-26, d-26, 8), h+14, h+40, 'dv/plaster'); ring(F, rrect(w+18, d+18, 18), rrect(w-32, d-32, 6), h+40, h+46, 'dv/plaster2'); ring(F, rrect(w+20, d+20, 18), rrect(w-4, d-4, 8), h-4, h+4, 'dv/plaster2')
    for sx in (-1, 1):
        for sy in (-1, 1): C = F.at(sx*(w/2-4), sy*(d/2-4)); cyl(C, 44, 34, -40, h+52, 'dv/plaster_round', 16); dome(C, 36, 30, 'dv/plaster2_round', 16, 5, z=h+52)
    cyl(F, 132, 128, h+12, h+44, 'dv/plaster2_round', 28, None, -90, 20); dome(F, 124, 84, 'dv/plaster_round', 28, 8, -90, 20, h+44); cyl(F, 60, 58, h+12, h+30, 'dv/plaster2_round', 20, None, 150, 40); dome(F, 56, 40, 'dv/plaster_round', 20, 6, 150, 40, h+30); model(F, 'imperial/antenna', 200, -120, h+14, 0, .45); model(F, 'imperial/antenna', 225, -90, h+14, 90, .3); roofkit(F, 300, 260, h+14, 2)
    G = side(F, w, d, 's')
    for s in (-1, 1): cyl(G, 20, 15, -30, 134, 'dv/plaster2_round', 14, None, s*60, -2); model(G, 'nar_shaddar/plant', s*118, -40, ground(G, s*118, -40), 0, .62); model(G, 'desert/wall_light', s*88, -3, 100, -90); light(G, s*88, -28, 104, 90)
    frustum(G, rrect(168, 52, 16, 4, 0, 0), rrect(148, 40, 16, 4, 0, 2), 122, 148, 'dv/plaster2_round'); box(G, (-52, -40, -20), (52, 0, 2), 'dv/stone'); canopy(G.at(0, -14), 150, 130, 100, 126, 'dv/cloth_ochre', 10); quad(G, (180, -1, 118), (270, -1, 118), (270, -1, 158), (180, -1, 158), 'desert/mp_neon_sign2'); light(G, 225, -40, 138, 70, '.4 .7 1')
    for u, ww in ((-170, 30), (170, 30)): 
        for z in (62, 104): box(G, (u-24, -8, z), (u+24, 4, z+8), 'dv/plaster2')
    for s in 'sewn':
        G2 = side(F, w, d, s); L = (w if s in 'sn' else d)-110; quad(G2, (-L/2, -.7, 0), (L/2, -.7, 0), (L/2, -.7, 86), (-L/2, -.7, 86), 'dv/grime_low', (0, round(L/170))); quad(G2, (-L/2, -.7, h-70), (L/2, -.7, h-70), (L/2, -.7, h), (-L/2, -.7, h), 'dv/grime_top', (0, round(L/170)))
    # inside: bar, booths, columns
    B = F.at(-90, 30); ring(B, ngon(92, 16), ngon(66, 16), 1, 44, 'dv/planks'); ring(B, ngon(100, 16), ngon(60, 16), 44, 49, 'dv/metal'); cyl(B, 26, 22, 0, 128, 'dv/metal_round', 12); 
    for i in range(8): t = rad(i*45+20); model(B, 'nar_shaddar/beerglass' if i % 3 else 'nar_shaddar/coffee_pot', 82*cos(t), 82*sin(t), 49, 0, 1.6)
    for i in range(7): t = rad(i*51+10); cyl(B, 9, 7, 0, 26, 'dv/metal', 8, 'dv/cloth_red', 122*cos(t), 122*sin(t))
    for tx, ty in ((120, -90), (190, 60), (110, 120), (-215, -120)): model(F, 'nar_shaddar/table01', tx, ty, 1, 0); model(F, 'imperial/chair', tx+42, ty, 1, 180); model(F, 'imperial/chair', tx-42, ty+6, 1, 0); model(F, 'nar_shaddar/cup', tx+4, ty+6, 44, 0, 1.6); light(F, tx, ty, 120, 90)
    for cx, cy in ((50, -70), (50, 100), (-210, 120)): cyl(F, 14, 12, 0, h, 'dv/plaster2_round', 12, None, cx, cy)
    quad(F.at(0, d/2-th-1, 0, 0), (70, 0, 30), (240, 0, 30), (240, 0, 115), (70, 0, 115), 'nar_streets/bar_bottles' if False else 'dv/rug', (0, 1), (1, 0))
    light(F, -90, -50, 140, 230, '1 .8 .55'); light(F, -90, 120, 140, 200, '1 .8 .55'); light(F, -210, 0, 130, 170, '1 .76 .5'); light(F, -90, 30, 60, 110, '.4 .7 1'); light(F, 130, 20, 140, 230, '1 .74 .46'); ent('target_speaker', F, (60, 20, 120), noise='sound/ambience/narshaddaa/cantina_1.mp3', spawnflags=1); 
    patch(F, [[(10+u*46, -40+j*30, 2, u*.5+.5, j/4) for j in range(5)] for u in (-1, 0, 1)], 'dv/rug')
    return F
def plaza():
    F = W0; A = ngon(430, 32); frustum(F, A, A, -30, 2, 'dv/stone', 'dv/cobble'); ring(F, ngon(446, 32), A, -30, 5, 'dv/stone')
    C = F; ring(C, ngon(118, 24), ngon(98, 24), -10, 26, 'dv/plaster2_round', 'dv/stone'); ring(C, ngon(124, 24), ngon(92, 24), 26, 32, 'dv/stone'); cyl(C, 98, 98, -10, 14, 'dv/dark', 24, 'dv/ground'); cyl(C, 48, 38, 0, 40, 'dv/plaster_round', 16); block(F, 236, 236, 4)
    model(C, 'desert/evaporator', 0, 0, 38, 30, 1.25); cyl(C, 20, 18, 40, 350, SOLID, 8)
    for i in range(4): t = rad(45+90*i); model(C, 'roof_top/lamp_ground', 300*cos(t), 300*sin(t), 3, 45+90*i+180, clip=((-10, -10, 0), (10, 10, 130))); q = (300-58)*cos(t), (300-58)*sin(t); light(C, q[0], q[1], 116, 110)
def wall_run(pts, h=128, t=30):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.dist((x0, y0), (x1, y1)); a = math.degrees(math.atan2(y1-y0, x1-x0)); F = Frame((x0+x1)/2, (y0+y1)/2, 0, a); hh = h+R.uniform(-10, 14); q = lambda v, k: [(-L/2, -v), (L/2, -v), (L/2, v), (-L/2, v)]
        frustum(F, q(t*.72, 0), q(t*.5, 0), -60, hh, 'dv/adobe'); frustum(F, q(t*.72, 0), q(t*.62, 0), hh, hh+9, 'dv/plaster2'); block(F, L, t*1.5, 6); add_drift(F, L, t, 34, 90)
        for s in (0, 180):
            G = F.at(0, 0, 0, s).at(0, -t*.72+.0); k = max(1, round(L/170)); m = lambda z: (z+60)/(hh+60)*t*.22-.8; quad(G, (-L/2, m(0), 0), (L/2, m(0), 0), (L/2, m(90), 90), (-L/2, m(90), 90), 'dv/grime_low', (0, k))
        for u in range(int(-L/2+90), int(L/2-60), 170): box(F, (u-11, -t*.85, -40), (u+11, t*.85, hh*.62), 'dv/adobe', 'dv/plaster2')
    for x, y in pts: F = Frame(x, y); cyl(F, 40, 31, -60, h+22, 'dv/plaster_round', 16); cyl(F, 36, 36, h+22, h+30, 'dv/plaster2_round', 16); dome(F, 31, 24, 'dv/plaster_round', 16, 5, z=h+30); block(F, 80, 80)
def rubble(x, y, n=9, r=80):
    for i in range(n):
        px, py = x+R.uniform(-r, r), y+R.uniform(-r, r); k = R.uniform(7, 24); F = Frame(px, py, height(px, py), R.uniform(0, 360)); A = [(k*cos(rad(b))*R.uniform(.7, 1), k*sin(rad(b))*R.uniform(.7, 1)) for b in (0, 72, 144, 216, 288)]; frustum(F, A, [(u*.55, v*.55) for u, v in A], -8, k*R.uniform(.5, .9), R.choice(['dv/adobe', 'dv/plaster2', 'dv/stone']))
def gate(x, y, a=0, w=230):
    F = Frame(x, y, 0, a); r1, r2 = w/2+6, w/2+52
    for s in (-1, 1): C = F.at(s*(w/2+34), 0); cyl(C, 66, 52, -60, 176, 'dv/plaster_round', 20); cyl(C, 60, 60, 176, 188, 'dv/plaster2_round', 20); dome(C, 52, 44, 'dv/plaster_round', 20, 6, z=188); block(C, 132, 132, 4); add_drift(C, 120, 120); model(C, 'desert/wall_light', 0, -60, 112, -90); light(C, 0, -86, 114, 90); cyl(C, 5, 2, 230, 262, 'dv/metal', 8)
    n = 14; zc = 96
    for i in range(n):
        t0, t1 = pi*i/n, pi*(i+1)/n; q = lambda r, t: (r*cos(t), zc+r*.62*sin(t)); P = [q(r1, t0), q(r2, t0), q(r2, t1), q(r1, t1)]; lo, hi = [(u, -24, v) for u, v in P], [(u, 24, v) for u, v in P]; tx = 'dv/stone' if i % 2 else 'dv/plaster2'
        hull(F, [(lo, tx), (hi, tx)] + [([lo[k], lo[(k+1) % 4], hi[(k+1) % 4], hi[k]], tx) for k in range(4)])
def pad(x, y):
    z = 1; F = Frame(x, y, z); cyl(F, 545, 520, -60, 8, 'dv/stone', 36, 'desert/concrete_floor_dark'); ring(F, ngon(520, 36), ngon(488, 36), 8, 12, 'dv/metal'); ring(F, ngon(300, 36), ngon(286, 36), 8, 8.6, 'dv/rust'); block(F, 760, 720)
    for i in range(18): t = rad(i*20); model(F, 'desert/landing_light', 504*cos(t), 504*sin(t), 12, i*20); 
    for i in range(0, 18, 3): t = rad(i*20); light(F, 480*cos(t), 480*sin(t), 60, 100, '1 .75 .45')
    model(F, 'ships/falcon2', 0, 0, 8+110, 205); cyl(F.at(0, 0, 0, 205), 335, 335, 78, 190, SOLID, 20)
    for sx, sy in ((-150, -140), (-150, 140), (190, 0)): G = F.at(0, 0, 0, 205); cyl(G, 11, 9, 8, 84, 'dv/metal_round', 10, None, sx, sy); cyl(G, 32, 26, 8, 15, 'dv/metal', 10, None, sx, sy)
    for px, py, n in ((-430, -200, 0), (-400, 260, 0), (330, 330, 0)): crate(F, px, py, 8, 20, 'factory/s_crate_01'); crate(F, px+66, py+20, 8, 50, 'factory/s_crate_03'); crate(F, px+10, py+66, 8, 5, 'cairn/barrels')
    model(F, 'desert/crane', 360, -300, 8, 130, clip=((-60, -60, 0), (60, 60, 60))); model(F, 'ships/ore_cart', -330, -330, 8, 35, clip=((-90, -50, 0), (110, 50, 70)))
    for px, py in ((-470, 330), (-470, -330)): model(F, 'factory/light_post', px, py, -4, 90, clip=((-8, -8, 0), (8, 8, 190)))
    ent('fx_runner', F, (-120, 100, 40), fxFile='volumetric/steam', delay=700)
# --- the village -------------------------------------------------------------
plaza()
CA = cantina(-60, 690, 2)
TW = tower(640, 470, -8)
house(-690, 170, 330, 300, 168, 8, 'plaster', (('e', -30, 0),), (('e', 80, 66, 1), ('s', -60, 66), ('s', 70, 66, 1)), pip=('s', 120), awn=('e', -30, 130, 90, 'dv/cloth_red'), stair=('n', 90, -1), vig='es')
dome_hut(-610, -330, 150, 96, 60); dome_hut(-835, -450, 118, 84, 20, 'plaster2'); dome_hut(-690, -585, 96, 74, 100, 'plaster')
house(500, -430, 380, 290, 176, -6, 'plaster2', (('n', 60, 0), ('w', 0, 0)), (('n', -90, 72, 1), ('w', 90, 72)), awn=('n', 60, 150, 96, 'dv/cloth_blue'), stair=('s', 60, -1), pip=('e', 60), tier=(170, 150, 104, 90, 40), vig='nw')
house(-270, -880, 310, 270, 150, 4, 'plaster', (('e', 0, 0),), (('e', 90, 60, 1), ('n', -70, 60), ('n', 60, 60, 1)), dm=(96, 62, 0, 0), pip=('n', 110), vig='en')
house(330, -910, 330, 280, 188, -4, 'adobe', (('w', 10, 0),), (('w', -90, 74, 1), ('n', 0, 74), ('w', 100, 74)), awn=('w', 10, 120, 80, 'dv/cloth_green'), tier=(180, 160, 92, 40, 20), pip=('n', -110), vig='wn')
house(960, -60, 340, 430, 200, 3, 'plaster', (('w', 40, 1),), (('w', -110, 86, 1), ('s', 0, 86), ('w', 160, 86)), pip=('w', -170), kit=5, vig='ws')
house(1080, 560, 300, 340, 160, -10, 'plaster2', (('s', 0, 0),), (('s', 90, 64), ('w', -40, 64, 1), ('w', 80, 64)), dm=(100, 66, 0, -20), awn=('s', 0, 130, 84, 'dv/cloth_ochre'), vig='sw')
house(-1090, 60, 290, 380, 196, 0, 'adobe', (('e', 30, 0),), (('e', -80, 80, 1), ('e', 120, 80), ('s', 0, 80)), tier=(180, 190, 100, -20, 40), pip=('e', -140), vig='es')
house(-760, 660, 320, 280, 158, -14, 'plaster2', (('s', 40, 0),), (('s', -80, 62, 1), ('e', 0, 62)), awn=('s', 40, 130, 88, 'dv/cloth_blue'), dm=(88, 58, -30, 10), vig='se')
house(330, 1080, 380, 250, 172, 6, 'plaster', (('s', -40, 0),), (('s', 80, 68, 1), ('w', 0, 68), ('s', -130, 68)), kit=4, pip=('s', 150), vig='sw')
house(-520, 1130, 320, 260, 204, -5, 'plaster', (('s', 0, 0),), (('s', 100, 88, 1), ('s', -100, 88), ('e', 0, 88, 1)), vig='se', kit=3)
house(900, -900, 330, 300, 164, 14, 'plaster', (('n', 0, 0),), (('n', -100, 66, 1), ('w', 0, 66)), dm=(92, 60, 20, 0), vig='nw')
dome_hut(820, 1010, 130, 92, -30); dome_hut(-1130, -560, 128, 88, 75, 'plaster2'); dome_hut(700, -760, 84, 70, -60, 'plaster2')
# walls with a south gate, an east gate to the pad and a broken gap in the north-west
gate(0, -1330, 0); gate(1440, 90, 90)
wall_run([(-150, -1335), (-520, -1300), (-900, -1130), (-1240, -860), (-1400, -480), (-1420, -40), (-1380, 380), (-1220, 720)]); wall_run([(-900, 1090), (-780, 1310), (-420, 1420), (40, 1430), (480, 1390), (900, 1270), (1230, 960), (1420, 560), (1445, 240)]); wall_run([(1445, -60), (1420, -420), (1290, -800), (1080, -1110), (680, -1290), (150, -1335)])
rubble(-1130, 860, 22, 120); rubble(-980, 1000, 18, 90); rocks(-1240, 960, 4)
# market west of the plaza and down the south street
for i, (x, y, a, t) in enumerate([(-330, 330, 40, 'red'), (-430, 60, 90, 'blue'), (-385, -190, 122, 'ochre'), (150, -560, -90, 'red'), (150, -730, -92, 'green'), (-120, -620, 90, 'blue'), (-105, -1060, 88, 'ochre'), (330, 330, -42, 'green'), (420, 60, -88, 'plain')]): stall(x, y, a, 'dv/cloth_'+t, i % 3)
for x, y, n in ((-470, 440, 4), (250, 690, 5), (760, 130, 5), (760, -230, 4), (640, 250, 3), (-880, -120, 5), (-420, -720, 4), (90, -1130, 4), (1180, 180, 5), (1180, -330, 4), (-250, 1000, 5), (600, 830, 4), (-1010, 380, 4), (130, -300, 3), (-240, -430, 4), (1090, -620, 5), (520, -1120, 4), (-560, 900, 3)): pile(W0, x, y, n)
for x, y in ((700, 30), (-180, 440), (300, -640), (-540, -80), (-450, -480), (950, 330), (-930, -260), (60, 1130), (-640, 940), (-60, -780), (860, -560)):
    for k in range(R.randint(3, 6)): px, py = x+R.uniform(-34, 34), y+R.uniform(-34, 34); pot(Frame(px, py, height(px, py)-2), 0, 0, 0, R.uniform(.7, 1.25))
for x, y, s in ((780, 750, .9), (-330, 910, .85), (-1180, 420, 1), (1240, 330, .95), (-930, 880, .9), (1130, -270, .9), (640, -1080, .85), (-1080, -330, .9)): evaporator(x, y, s)
# bunting and power lines
for a, b, s, f in (((-560, 230, 176), (-150, 520, 190), 46, 1), ((-520, 60, 172), (-60, 500, 182), 50, 1), ((20, -790, 178), (190, -860, 178), 22, 1), ((-130, -930, 146), (180, -960, 184), 30, 1), ((-125, -800, 146), (310, -580, 172), 44, 1), ((330, 560, 190), (540, 400, 330), 40, 1), ((620, 360, 420), (820, 100, 212), 60, 0), ((620, 366, 414), (816, 96, 205), 66, 0), ((210, 780, 214), (560, 560, 420), 60, 0), ((-340, 560, 214), (-650, 560, 176), 36, 0), ((-840, 60, 180), (-960, 40, 212), 16, 0), ((810, -160, 212), (660, -330, 200), 24, 0)): cable(a, b, s, flags=bool(f))
# rugs on walls and washing lines
for F, w, d, s, u, z in ((Frame(330, -910, 0, -4), 330, 280, 'n', 90, 150), (Frame(-690, 170, 0, 8), 330, 300, 's', 0, 150), (Frame(-520, 1130, 0, -5), 320, 260, 's', 50, 180)):
    G = side(F, w, d, s); patch(G, [[(u+26*k, TAPER*(z-j*24)-3-(j % 2)*1.5, z-j*24, k*.5+.5, j/4) for j in range(5)] for k in (-1, 0, 1)], 'dv/rug'); beam(G.p((u-32, TAPER*z-3, z+1)), G.p((u+32, TAPER*z-3, z+1)), 2, 'dv/wood')
for (x0, y0), (x1, y1) in (((-820, -230), (-560, -190)), ((600, 960), (460, 950)), ((760, -650), (640, -600))):
    z = height((x0+x1)/2, (y0+y1)/2); 
    for x, y in ((x0, y0), (x1, y1)): beam((x, y, height(x, y)-12), (x, y, z+92), 3, 'dv/wood')
    cable((x0, y0, z+88), (x1, y1, z+88), 9); L = math.dist((x0, y0), (x1, y1)); 
    for k in range(4):
        t = .14+.2*k; cx, cy = x0+(x1-x0)*t, y0+(y1-y0)*t; dx, dy = (x1-x0)/L, (y1-y0)/L; sg = 9*(1-(2*t-1)**2); hgt = R.uniform(32, 54); c = R.choice(['cloth_plain', 'cloth_ochre', 'hessian_cloth', 'cloth_blue', 'cloth_red']); w = R.uniform(15, 21)
        patch(W0, [[(cx+dx*w*i-dy*(j % 2)*3, cy+dy*w*i+dx*(j % 2)*3, z+87-sg-j*hgt/4, i*.18+.3, j*.12) for j in range(5)] for i in (-1, 0, 1)], 'dv/'+c)
# workshop yard, junk, droids
for m, x, y, z, a in (('desert/crawler_junk1', 740, -120, 0, 40), ('desert/crawler_junk2', 760, -40, 0, 190), ('desert/crawler_junk3', 720, 60, 0, 90), ('imperial/r5destroyed', 700, -70, 2, 200), ('imperial/gonkdestroyed', 735, -190, 2, 20), ('roof_top/junkpile3', 1190, -120, 0, 10), ('desert/crawler_junk5', -950, -170, 6, 0), ('roof_top/podbod', 690, -210, 6, 115), ('roof_top/junkpile1', -1010, 560, 0, 60), ('imp_mine/ion_cannon_damage', 1180, -480, 2, 30)): model(Frame(x, y, height(x, y)), m, 0, 0, z, a)
G = side(Frame(960, -60, 0, 3), 340, 430, 'w'); model(G, 'desert/wall_generator', 150, -8, 0, -90); model(G, 'desert/wall_tanks', -60, -10, 40, -90); model(G, 'desert/wall_tanks02', -190, -6, 10, -90)
G = side(Frame(500, -430, 0, -6), 380, 290, 'w'); model(G, 'desert/transformer', -90, -2, 70, -90); model(G, 'desert/wall_tanks', 70, -10, 20, -90)
G = side(Frame(330, 1080, 0, 6), 380, 250, 's'); model(G, 'desert/wall_generator', -90, -8, 0, -90)
# outside: pad, moisture farm, wreck, dunes, cliffs
pad(*PAD)
dome_hut(FARM[0], FARM[1], 170, 60, 60); dome_hut(FARM[0]-300, FARM[1]+190, 100, 50, 0, 'plaster2')
for i in range(5):
    for j in range(3): x, y = FARM[0]+430+i*-290+R.uniform(-60, 60), FARM[1]-430-j*300+R.uniform(-40, 40); evaporator(x, y, R.uniform(.85, 1.1))
for x, y in ((-1750, 260), (-1720, 900), (1700, -700), (250, -1800), (-420, -2050), (1650, 900), (-300, 1900)): evaporator(x, y, R.uniform(.9, 1.15))
x, y = 980, -1880; model(Frame(x, y, height(x, y)), 'ships/tie_fighter_broke1', 0, 0, -26, 200); ent('fx_runner', Frame(x, y, height(x, y)), (0, 20, 60), fxFile='volumetric/black_smoke', delay=400); rubble(x, y, 10, 220)
for x, y in ((-700, -1700), (1750, 1350), (-1500, 1500)): model(Frame(x, y, height(x, y)), 'rocky_ruins/bone_pile', 0, 0, 0, R.uniform(0, 360), 2)
for i in range(26):
    t = rad(i*360/26+R.uniform(-5, 5)); r = R.uniform(1750, 2700); n, s = R.randint(1, 4), R.uniform(.6, 1.7); q = (r*cos(t), r*sin(t))
    if math.dist(q, PAD) > 760 and math.dist(q, FARM) > 420: rocks(*q, n, s)
for i in range(15): t = rad(20+i*10); r = 3350+R.uniform(-160, 220); x, y = r*cos(t), r*sin(t); model(Frame(x, y, min(height(x+a*cos(b), y+a*sin(b)) for a in (0, 220, 480) for b in (0, .8, 1.6, 2.4, 3.1, 3.9, 4.7, 5.5))), 'desert/t_swall_new_50' if i % 2 else 'desert/t_swall_50', 0, 0, -40, math.degrees(t)+180+R.uniform(-14, 14), round(R.uniform(1.0, 1.7), 2))
# --- terrain mesh ------------------------------------------------------------
E = 4480; inner = list(range(-1600, 1601, 64)); far = [1680, 1760, 1840, 1930, 2020, 2110, 2200, 2300, 2400, 2500, 2610, 2720, 2840, 2960, 3090, 3230, 3380, 3540, 3710, 3890, 4080, 4280, E]; G = [-v for v in far[::-1]] + inner + far; Z = {}
for i, x in enumerate(G):
    for j, y in enumerate(G): Z[i, j] = height(x, y)
for i in range(len(G)-1):
    for j in range(len(G)-1):
        p = [(G[a], G[b], Z[a, b]) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]; cx, cy = (G[i]+G[i+1])/2, (G[j]+G[j+1])/2; r = math.hypot(cx, cy)
        tex = 'dv/ground_terrain' if r+vn(cx/160, cy/160, 7)*420 < 1500 or math.dist((cx, cy), PAD) < 640 else 'dv/sand_terrain' if r+vn(cx/300, cy/300, 8)*700 < 2350 else 'dv/ripple_terrain'
        tri = ((0, 1, 2), (0, 2, 3)) if (i+j) % 2 else ((0, 1, 3), (1, 2, 3))
        for t in tri:
            T = [p[k] for k in t]; lo = min(v[2] for v in T)-24; b = [(v[0], v[1], lo) for v in T]; hull(W0, [(T, tex), (b, CAULK)] + [([T[k], T[(k+1) % 3], b[(k+1) % 3], b[k]], CAULK) for k in range(3)])
# sealed sky box and the edge of the playable area
TOP, BOT = 2600, -300
def shell(a, b, t): x0, y0, z0 = a; x1, y1, z1 = b; q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; n = 4; lo = [(x, y, z0) for x, y in q]; hi = [(x, y, z1) for x, y in q]; hull(W0, [(lo, t), (hi, t)] + [([lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]], t) for i in range(4)], detail=False)
shell((-E, -E, BOT-16), (E, E, BOT), CAULK); shell((-E, -E, TOP), (E, E, TOP+16), SKY)
for a, b in (((-E-16, -E, BOT), (-E, E, TOP)), ((E, -E, BOT), (E+16, E, TOP)), ((-E, -E-16, BOT), (E, -E, TOP)), ((-E, E, BOT), (E, E+16, TOP))): shell(a, b, SKY)
ring(W0, ngon(2920, 24), ngon(2880, 24), BOT, TOP-100, CLIP)
# --- people and sound ---------------------------------------------------------
def npc(c, x, y, a=0, z=None, **k): ent(c, W0, (x, y, (height(x, y) if z is None else z)+30), angle=a, **k)
for i, (x, y, a) in enumerate([(60, -480, 270), (-20, -500, 270), (250, 200, 200), (-250, -260, 40), (720, 240, 180), (-560, 420, 300), (560, 750, 220), (-900, 330, 0), (1250, 60, 90), (840, -470, 180), (-420, -980, 0), (100, 980, 270)]): npc('NPC_Stormtrooper', x, y, a, spawnscript='common/wander', spawnflags=1 if i in (2, 8) else 0)
for x, y, a in ((1640, 200, 180), (1640, 20, 180), (1960, -390, 250), (60, -1240, 270), (-60, -1240, 270)): npc('NPC_Stormtrooper', x, y, a)
for x, y in ((-470, -30), (-300, 250), (700, 0), (20, -640), (-520, 330)): npc('NPC_Jawa', x, y, R.randint(0, 359), spawnscript='common/wander')
npc('NPC_Droid_Gonk', -160, -300, 40, spawnscript='common/wander'); npc('NPC_Droid_R2D2', 180, 420, 200, spawnscript='common/wander'); npc('NPC_Droid_R5D2', 640, -40, 100)
ent('info_player_start', W0, (0, -1760, height(0, -1760)+34), angle=90)
for c, x, y in (('weapon_disruptor', -60, -1640), ('ammo_powercell', -90, -1640), ('ammo_powercell', -110, -1620), ('weapon_blaster', 60, -1640), ('ammo_blaster', 90, -1640), ('ammo_blaster', 110, -1620), ('item_medpak_instant', 300, -300), ('item_shield_sm_instant', -240, 470), ('ammo_powercell', 440, 600)): ent(c, W0, (x, y, height(x, y)+16))
NAV = []
for x in range(-1330, 1331, 150):
    for y in range(-1270, 1331, 150):
        px, py = x+R.uniform(-20, 20), y+R.uniform(-20, 20)
        if math.hypot(px, py) < 1330 and not inside(px, py, 34): NAV.append((px, py))
NAV += [(0, y) for y in range(-1160, -1900, -110)] + [(x, 90) for x in (1230, 1340, 1540)]
def clear(a, b): return not any(inside(a[0]+(b[0]-a[0])*k/12, a[1]+(b[1]-a[1])*k/12, 20) for k in range(13))
links, deg = {}, {}
for i, a in enumerate(NAV):
    near = sorted((math.dist(a, b), j) for j, b in enumerate(NAV) if j != i and math.dist(a, b) < 330 and i not in links.get(j, []) and clear(a, b))
    links[i] = [j for _, j in near[:4]]
    for j in links[i]: deg[i] = deg.get(i, 0)+1; deg[j] = deg.get(j, 0)+1
nw = len(NAV)
for i, (px, py) in enumerate(NAV):
    k = {('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d' % j for n, j in enumerate(links[i])}
    ent('waypoint', W0, (px, py, max(height(px, py), 2 if math.hypot(px, py) < 440 else -99)+30), spawnflags=2, targetname='nav_%d' % i, **k)
print('waypoint links', sum(map(len, links.values())), 'unlinked', sum(1 for i in range(nw) if not deg.get(i)))
for x, y, r in ((0, -1500, 0), (0, 200, 0), (-500, -200, 0), (600, 100, 0), (-300, 1000, 0), (900, -600, 0), (-1000, 900, 0), (1700, 300, 0), (-1700, -300, 0), (200, -1900, 0), (1200, -1500, 0), (-900, -1500, 0)): ent('fx_runner', W0, (x, y, height(x, y)+6), fxFile='dv/drift', delay=900, random=400)
for x, y in ((0, -1500), (-900, 700), (900, 700), (0, 200), (1900, 100), (-1700, -400)): ent('target_speaker', W0, (x, y, 200), noise='sound/ambience/outdoor/desert%d_lp.wav' % R.randint(1, 3), spawnflags=1)
world = dict(classname='worldspawn', message='Desert Village', _keepLights=1, gridsize='96 96 128', _color='1 .86 .70', _minlight=8, _lightmapscale=1, music='music/t1_sour/dealsour_explore.mp3', _foghull='dv/sky', fog='textures/dv/haze', _blocksize='1024 1024 0')
with open(sys.argv[1], 'w') as f:
    f.write('{\n' + ''.join('"%s" "%s"\n' % kv for kv in world.items()) + '\n'.join(brushes + patches) + '\n}\n')
    for e in ents: f.write('{\n' + ''.join('"%s" "%s"\n' % kv for kv in e.items()) + '}\n')
print(len(brushes), 'brushes', len(patches), 'patches', len(ents), 'entities', nw, 'waypoints')
