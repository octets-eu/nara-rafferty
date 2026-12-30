"""Generates payday.map (work name): the rich round place of a town in white and grey marble with wood, red and green cloth and dark grey paving (wishes of the user, 2026-12-29).
North: the bank. Middle: a park with a round temple, water and flowers. A small transport came in over the avenue in the east, slid through a fountain and into the park and burst; its front half lies there, the vault beside it.
Code of vault and coins: dv_money.cpp. Pictures and models: payday/make_art.py, payday/make_models.py.
Usage: python3 make_payday.py out.map, then ../build.sh payday final"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
SC = dict(paving=.17, tiles=.1875, lawn=.25, wood=.12); old = kit.scale
kit.scale = lambda t: SC.get(t[3:].replace('_round', ''), .25) if t.startswith('pd/') else old(t)
PEOPLE = ('NPC_Merchant', 'NPC_Jawa', 'NPC_Merchant', 'NPC_Ugnaught', 'NPC_Merchant', 'NPC_Bartender')*3
F = W0; M, MW, MG, WD, PV, SKY = 'pd/marble', 'pd/marble_wall', 'pd/marble_grey', 'pd/wood', 'pd/paving', 'pd/sky'; RED, GRN = 'pd/cloth_red', 'pd/cloth_green'; IR, ST, TI, LA = 'pd/iron', 'pd/steel', 'pd/tiles', 'pd/lawn'
E, H = 3700, 2000; RP, RB, RK = 1300, 1500, 800          # half of the world, the place, the border, the park
AV, AX = 180, 2560          # the avenue in the east: half its width, its end
for a, b in (((-E, -E, H), (E, E, H+16)), ((-E-16, -E, -64), (-E, E, H)), ((E, -E, -64), (E+16, E, H)), ((-E, -E-16, -64), (E, -E, H)), ((-E, E, -64), (E, E+16, H))): shell(a, b, SKY)
shell((-E, -E, -80), (E, E, -64), CAULK); shell((-E, -E, -64), (E, E, 0), PV)
def P(r, a): return (r*cos(rad(a)), r*sin(rad(a)))
def sector(r0, r1, a0, a1, z0, z1, side, top, n=6, F=F):          # piece of a ring
    for i in range(n):
        b0, b1 = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; q = [P(r0, b0), P(r1, b0), P(r1, b1), P(r0, b1)]; frustum(F, q, q, z0, z1, side, top)
def flat(F, pts, tex, u=1, v=1): quad(F, pts[0], pts[1], pts[2], pts[3], tex, (0, u), (v, 0))
def cloth(G, w, d, z0, z1, tex, sag=12, clip=True):          # awning on wooden posts; an invisible plate below it carries the coins
    pts = [[(-w/2+w*i/4, -d*j/4, z1+(z0-z1)*j/4-sag*(1-(i/2-1)**2)*(.4+.6*j/4), i/4, j/4*d/w*1.0) for j in range(5)] for i in range(5)]; patch(G, pts, tex)
    patch(G, [[(-w/2+w*i/8, -d, z0-sag*(1-(i/4-1)**2)-(0, 7, 14)[j], i/8, .05*j) for j in range(3)] for i in range(9)], tex)
    for s in (-1, 1): box(G, (s*(w/2-4)-3, -d, 0), (s*(w/2-4)+3, -d+6, z0+6), WD)
    box(G, (-w/2, -d, z0-2), (w/2, -d+5, z0+4), WD); box(G, (-w/2, -5, z1-2), (w/2, 0, z1+4), WD)
    if clip:
        lo = [(-w/2, -d), (w/2, -d), (w/2, -2), (-w/2, -2)]; hull(G, [([(x, y, (z0 if y < -9 else z1)-sag*.8-2) for x, y in lo], CLIP), ([(x, y, (z0 if y < -9 else z1)-sag*.8) for x, y in lo], CLIP)]+[([(*lo[i], (z0 if lo[i][1] < -9 else z1)-sag*.8-2), (*lo[(i+1) % 4], (z0 if lo[(i+1) % 4][1] < -9 else z1)-sag*.8-2), (*lo[(i+1) % 4], (z0 if lo[(i+1) % 4][1] < -9 else z1)-sag*.8), (*lo[i], (z0 if lo[i][1] < -9 else z1)-sag*.8)], CLIP) for i in range(4)])
def win(G, u, z, w=34, h=52, shut=0):          # frame of grey marble, wooden shutters
    box(G, (u-w/2, -1, z), (u+w/2, 1, z+h), 'dv/dark')
    for a, b in (((u-w/2-6, -4, z-6), (u-w/2, 2, z+h+6)), ((u+w/2, -4, z-6), (u+w/2+6, 2, z+h+6)), ((u-w/2-9, -7, z-10), (u+w/2+9, 2, z-5)), ((u-w/2-8, -6, z+h), (u+w/2+8, 2, z+h+7))): box(G, a, b, MG)
    for s in (-1, 1):
        if shut: box(G, (min(u, u+s*w/2), -3, z), (max(u, u+s*w/2), -1, z+h), WD)
        else: box(G, (min(u+s*(w/2+7), u+s*(w+3)), -4, z-2), (max(u+s*(w/2+7), u+s*(w+3)), -1, z+h+2), WD)
def dor(G, u, w=58, h=108):
    box(G, (u-w/2, -2, 0), (u+w/2, 1, h), WD); box(G, (u-1, -3, 0), (u+1, -2, h), 'dv/dark')
    for z in (18, 58, 92): box(G, (u-w/2, -3, z), (u+w/2, -2, z+5), 'dv/metal')
    for a, b in (((u-w/2-10, -8, 0), (u-w/2, 2, h+4)), ((u+w/2, -8, 0), (u+w/2+10, 2, h+4)), ((u-w/2-16, -11, h+4), (u+w/2+16, 2, h+16))): box(G, a, b, MG)
    box(G, (u-w/2-20, -30, 0), (u+w/2+20, 0, 6), MG)
def column(G, x, y, z0, z1, r=9): cyl(G, r+5, r+5, z0, z0+6, MG, 8, None, x, y); cyl(G, r+1, r-1.5, z0+6, z1-9, 'pd/marble_round', 14, None, x, y); cyl(G, r, r+5, z1-9, z1-3, MG, 14, None, x, y); box(G, (x-r-6, y-r-6, z1-3), (x+r+6, y+r+6, z1+1), MG)

def pedi(G, u, z, w, round_=False):          # small gable over a window
    y0, y1 = -11, 2; pts = [(u-w/2, z), (u+w/2, z), (u, z+w*.24)] if not round_ else [(u-w/2, z), (u+w/2, z), (u+w*.36, z+w*.13), (u+w*.16, z+w*.21), (u-w*.16, z+w*.21), (u-w*.36, z+w*.13)]; n = len(pts)
    lo, hi = [(a, y0, b) for a, b in pts], [(a, y1, b) for a, b in pts]; hull(G, [(lo, MG), (hi, MG)]+[([lo[i], lo[(i+1) % n], hi[(i+1) % n], hi[i]], MG) for i in range(n)])
def bigwin(G, u, z, w=46, h=88, gable=None, shut=True, bars=False):
    box(G, (u-w/2, -1, z), (u+w/2, 1, z+h), 'dv/dark'); box(G, (u-1.5, -2.5, z), (u+1.5, -1, z+h), WD); box(G, (u-w/2, -2.5, z+h*.66), (u+w/2, -1, z+h*.66+3), WD)
    for a, b in (((u-w/2-8, -5, z-6), (u-w/2, 2, z+h+7)), ((u+w/2, -5, z-6), (u+w/2+8, 2, z+h+7)), ((u-w/2-13, -10, z-12), (u+w/2+13, 2, z-5)), ((u-w/2-12, -9, z+h+7), (u+w/2+12, 2, z+h+13))): box(G, a, b, MG)
    if gable is not None: pedi(G, u, z+h+13, w+26, gable)
    if bars:
        for i in range(5): x = u-w/2+w*(i+.5)/5; box(G, (x-1.2, -6, z), (x+1.2, -3.6, z+h), IR)
        for q in (.2, .5, .8): box(G, (u-w/2, -6.5, z+h*q), (u+w/2, -3.4, z+h*q+2.4), IR)
    elif shut:
        for s in (-1, 1): box(G, (min(u+s*(w/2+9), u+s*(w+4)), -4, z-3), (max(u+s*(w/2+9), u+s*(w+4)), -1, z+h+3), WD)
def rail(G, x0, x1, y, z, h=36, posts=True):          # balustrade along x
    L = x1-x0; box(G, (x0, y-6, z+h-7), (x1, y+6, z+h), M); box(G, (x0, y-5, z), (x1, y+5, z+5), MG); n = max(1, int(L/22))
    for i in range(n): u = x0+L*(i+.5)/n; cyl(G, 4.6, 2.8, z+5, z+h*.45, 'pd/marble_round', 6, None, u, y); cyl(G, 2.8, 4.2, z+h*.45, z+h-7, 'pd/marble_round', 6, None, u, y)
    if posts: [box(G, (u-8, y-8, z), (u+8, y+8, z+h+4), M) for u in (x0, x1)]
def arch(G, u, w, z0, zs, y0, y1, top, tex=M, n=8):          # opening of width w between two pillars, springs at zs; the wall above it reaches to top
    r = w/2; dz = min(r, top-zs-10)
    for i in range(n):
        t0, t1 = pi*i/n, pi*(i+1)/n; a, b = (u+r*cos(t0), zs+dz*sin(t0)), (u+r*cos(t1), zs+dz*sin(t1)); lo = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0, top), (a[0], y0, top)]; hi = [(p[0], y1, p[2]) for p in lo]; hull(G, [(lo, tex), (hi, tex)]+[([lo[k], lo[(k+1) % 4], hi[(k+1) % 4], hi[k]], tex) for k in range(4)])
    t = .13; a, b = r*sin(t), dz; lo = [(u-a-2, y0-4, zs+dz-4), (u+a+2, y0-4, zs+dz-4), (u+a+6, y0-4, zs+dz+16), (u-a-6, y0-4, zs+dz+16)]; hi = [(p[0], y0, p[2]) for p in lo]; hull(G, [(lo, MG), (hi, MG)]+[([lo[k], lo[(k+1) % 4], hi[(k+1) % 4], hi[k]], MG) for k in range(4)])
def cornice(G, w, d, z, dent=True):          # with small blocks below
    box(G, (-w/2-6, -d/2-6, z), (w/2+6, d/2+6, z+10), MG); box(G, (-w/2-14, -d/2-14, z+18), (w/2+14, d/2+14, z+28), M); box(G, (-w/2-6, -d/2-6, z+10), (w/2+6, d/2+6, z+18), M)
    if dent:
        n = int(w/26)
        for i in range(n): u = -w/2+w*(i+.5)/n; box(G, (u-5, -d/2-13, z+10), (u+5, -d/2-6, z+18), MG)
def pergola(G, w, d, z, tex):
    for sx in (-1, 1):
        for sy in (-1, 1): box(G, (sx*w/2-6, sy*d/2-6, z), (sx*w/2+6, sy*d/2+6, z+110), WD)
    for sy in (-1, 1): box(G, (-w/2-20, sy*d/2-5, z+110), (w/2+20, sy*d/2+5, z+120), WD)
    n = int(w/40)
    for i in range(n+1): u = -w/2+w*i/n; box(G, (u-3, -d/2-22, z+120), (u+3, d/2+22, z+128), WD)
    patch(G, [[(-w/2+w*i/8, -d/2+d*j/4, z+132-(i % 2)*7, i/8, j/4) for j in range(5)] for i in range(9)], tex); box(G, (-w/2, -d/2, z+126), (w/2, d/2, z+128), CLIP)
def banner(G, u, z1, w, h, tex, coin=False):
    beam(G.p((u-w/2-8, -15, z1+3)), G.p((u+w/2+8, -15, z1+3)), 3, WD); patch(G, [[(u-w/2+w*i/4, -15-(i % 2)*3, z1-h*j/6, i/4, j/6*h/w*.5) for j in range(7)] for i in range(5)], tex)
    if coin: c = w*.3; flat(G, ((u-c, -20, z1-h*.42-c), (u+c, -20, z1-h*.42-c), (u+c, -20, z1-h*.42+c), (u-c, -20, z1-h*.42+c)), 'pd/coin')
def cornice_ring(G, w, d, z, th):          # the same with a free middle
    I = rrect(w-2*th, d-2*th, 2, 1); [ring(G, rrect(w+2*o, d+2*o, 2, 1), I, a, b, t) for o, a, b, t in ((6, z, z+10, MG), (6, z+10, z+18, M), (14, z+18, z+28, M))]; n = int(w/26)
    for i in range(n): u = -w/2+w*(i+.5)/n; [box(G, (u-5, min(s*(d/2+13), s*(d/2+6)), z+10), (u+5, max(s*(d/2+13), s*(d/2+6)), z+18), MG) for s in (-1, 1)]
def walls(G, w, d, z0, z1, th, op):          # op: side -> [(u, width, from, to)]
    for s in 'sewn':
        T = side(G, w, d, s); L = w if s in 'sn' else d-2*th; cur = -L/2
        for u, ow, a, b in sorted(op.get(s, [])):
            box(T, (cur, 0, z0), (u-ow/2, th, z1), MW); cur = u+ow/2
            if a > z0: box(T, (u-ow/2, 0, z0), (cur, th, a), MW)
            if b < z1: box(T, (u-ow/2, 0, b), (cur, th, z1), MW)
        box(T, (cur, 0, z0), (L/2, th, z1), MW)
def frame(G, u, z, w, h, gable=None, shut=False):          # around an opening
    for a, b in (((u-w/2-8, -5, z-6), (u-w/2, 2, z+h+7)), ((u+w/2, -5, z-6), (u+w/2+8, 2, z+h+7)), ((u-w/2-12, -9, z+h+7), (u+w/2+12, 2, z+h+13)), ((u-w/2-13, -10, z-12), (u+w/2+13, 2, z-5))): box(G, a, b, MG)
    if gable is not None: pedi(G, u, z+h+13, w+26, gable)
    if shut: [box(G, (min(u+s*(w/2+9), u+s*(w+4)), -4, z-3), (max(u+s*(w/2+9), u+s*(w+4)), -1, z+h+3), WD) for s in (-1, 1)]
def wbal(T, u, z, w, tex=None):          # wooden balcony, good to jump on
    box(T, (u-w/2, -62, z-7), (u+w/2, 0, z), WD); n = max(2, int(w/50))
    for i in range(n+1): x = u-w/2+4+(w-8)*i/n; box(T, (x-3, -61, z), (x+3, -55, z+34), WD); beam(T.p((x, -54, z-7)), T.p((x, 0, z-52)), 3, WD)
    box(T, (u-w/2, -62, z+34), (u+w/2, -53, z+39), WD); [box(T, (min(u+s*w/2, u+s*(w/2-6)), -61, z+34), (max(u+s*w/2, u+s*(w/2-6)), 0, z+39), WD) for s in (-1, 1)]
    for i in range(int(w/16)): x = u-w/2+8+i*16; box(T, (x-1, -58, z), (x+1, -56, z+34), WD)
    if tex: patch(T, [[(u-26+13*i, -64-(i % 2)*1.5, z+38-14*j, i/4, j*.22) for j in range(5)] for i in range(5)], tex)
def furnish(G, k, xw, yw, z, q, col):          # everything of wood, cloth and clay, made here
    patch(G, [[(-70+70*i, -58+29*j, z+1, i/2, j/4) for j in range(5)] for i in range(3)], 'dv/rug')
    x = q.choice((-1, 1))*(q.uniform(40, 70)); box(G, (x-34, -24, z+30), (x+34, 24, z+34), WD); [box(G, (x+a-3, b-3, z), (x+a+3, b+3, z+30), WD) for a in (-28, 28) for b in (-18, 18)]; pot(G, x+8, 4, z+34, .45); pot(G, x-14, -6, z+34, .3)
    for s in (-1, 1): box(G, (x+s*54-10, -10, z), (x+s*54+10, 10, z+19), WD); box(G, (x+s*54-9, -9, z+19), (x+s*54+9, 9, z+22), col)
    if k:          # a bed or a shelf at the back wall
        b = -x*1.6; box(G, (b-52, yw-50, z), (b+52, yw-6, z+14), WD); box(G, (b-50, yw-48, z+14), (b+50, yw-8, z+20), 'dv/cloth_plain'); box(G, (b-20, yw-49, z+20), (b+50, yw-7, z+22), col); box(G, (b-56, yw-52, z), (b-52, yw-4, z+34), WD)
    else:
        for s in (-1, 1):
            b = s*(xw*.52); box(G, (b-44, yw-22, z), (b-40, yw-2, z+96), WD); box(G, (b+40, yw-22, z), (b+44, yw-2, z+96), WD); [(box(G, (b-40, yw-22, z+e), (b+40, yw-2, z+e+4), WD), [pot(G, b-28+19*i, yw-12, z+e+4, q.uniform(.3, .5)) for i in range(4)] if e < 90 else 0) for e in (4, 34, 64, 92)]
PAL = {}          # the houses of the first row: frame, size, floors
def palace(th, w, d, fl, col, r=RP, seed=0, arcade=True, top=True, G=None, inside_=False):
    """a rich house: arcade with a terrace on it, pillars, windows with gables, cornice, balustrade on the roof. inside_: hollow, back door open, stairs to the roof, windows to shoot from"""
    q = random.Random(seed); lo = 104 if arcade else 0
    if G is None: x, y = P(r+lo+d/2, th); G = Frame(x, y, 0, th-90)
    h0, hf = 196, 158; h = h0+hf*(fl-1); block(G, w, d+2*lo, 8); S, N = side(G, w, d, 's'), side(G, w, d, 'n'); n = int(w/118); n -= 1-n % 2; cw = w/n; TH = 16; Z = [4]+[h0+hf*k for k in range(fl-1)]+[h+28]; PAL[th] = (G, w, d, fl, lo, Z, inside_); hat = 1 if (fl-1) % 2 == 0 else -1
    if inside_:
        xw, yw = w/2-TH, d/2-TH; box(G, (-xw, -yw, 0), (xw, yw, 4), TI)
        for k in range(fl):
            z, z1 = Z[k], Z[k+1]; us = [-w/2+cw*(i+.5) for i in range(n)]; op = dict(s=[], n=[])
            if k:
                op['s'] = [(u, 60, z, z+112) if k == 1 and abs(u) < 5 else (u, 44, z+30, z+114) for u in us]; op['n'] = [(u, 60, z, z+112) if abs(u) < 5 else (u, 44, z+30, z+114) for u in us if abs(u) < w/2-100]
            else: op['n'] = [(0, 70, 4, 120)]
            walls(G, w, d, z-14 if k else 0, z1-14 if k < fl-1 else h, TH, op)
            # the stairs up to the next floor, in turn on the right and on the left
            s, m = (1 if k % 2 == 0 else -1), math.ceil((z1-z)/16.4); run = 18 if m > 10 else 20; ys = -yw+72; ye = ys+m*run; X = lambda a, b: (min(s*a, s*b), max(s*a, s*b)); a, b = X(xw-70, xw)
            for i in range(m): box(G, (a, ys+i*run, z), (b, ys+(i+1)*run, z+(z1-z)*(i+1)/m), WD, WD)
            c, e = X(-xw, xw-70); yh = ys-10; t0, tx, bt = z1-14, (TI if k < fl-1 else MG), WD
            box(G, (c, -yw, t0), (e, yw, z1), tx, tx, bt); box(G, (a, -yw, t0), (b, yh, z1), tx, tx, bt); box(G, (a, ye, t0), (b, yw, z1), tx, tx, bt)
            a, b = X(xw-75, xw-70); yr = ye-54; box(G, (a, yh, z1+30), (b, yr, z1+35), WD); [box(G, (a, yh+(yr-yh)*i/4-2, z1), (b, yh+(yr-yh)*i/4+2, z1+30), WD) for i in range(5)]; a, b = X(xw-75, xw); box(G, (a, yh-5, z1+30), (b, yh, z1+35), WD); [box(G, (s*(xw-70+35*i)-2, yh-5, z1), (s*(xw-70+35*i)+2, yh, z1+30), WD) for i in range(3)]
            for i in range(6): u = -xw+90+(2*xw-180)*i/5; box(G, (u-4, -yw, t0-9), (u+4, yw, t0), WD)
            furnish(G, k, xw, yw, z, q, col); [light(G, u, 0, z+104, 330, '1 .90 .74') for u in (-xw*.5, xw*.5)]
        cornice_ring(G, w, d, h, TH); ent('weapon_disruptor', G, (-40, -yw+34, Z[fl-1]+22)); [ent('ammo_powercell', G, (10+26*i, -yw+34, Z[fl-1]+22)) for i in range(2)]; ent('item_shield_sm_instant', G, (0, -20, h+52))
    else:
        box(G, (-w/2, -d/2, 0), (w/2, d/2, h), MW, M); cornice(G, w, d, h)
    for a, b, zz in ((6, 6, (0, 24)),)+tuple((5, 5, (Z[k]-8, Z[k])) for k in range(1, fl)):
        if inside_:
            I = rrect(w-4, d-4, 2, 1); O = rrect(w+2*a, d+2*b, 2, 1)
            if zz[0]: ring(G, O, I, zz[0], zz[1], MG)
            else: box(S, (-w/2-6, -6, 0), (w/2+6, 0, 24), MG); [box(side(G, w, d, s), (-d/2, -6, 0), (d/2, 0, 24), MG) for s in 'ew']; box(N, (-w/2-6, -6, 0), (-46, 0, 24), MG); box(N, (46, -6, 0), (w/2+6, 0, 24), MG)
        else: box(G, (-w/2-a, -d/2-b, zz[0]), (w/2+a, d/2+b, zz[1]), MG)
    for u in (-w/2+7, w/2-7): box(S, (u-13, -8, 24), (u+13, 0, h), M); box(N, (u-13, -8, 24), (u+13, 0, h), M)
    dor(S, 0, 78, 134)
    for i in range(n):
        u = -w/2+cw*(i+.5)
        if i != n//2: bigwin(S, u, 52, 50, 92, None, False, False)
        for k in range(1, fl):
            z = Z[k]; g = [False, True, None][(k-1) % 3] if k < 3 else None
            if inside_: frame(S, u, z if (i == n//2 and k == 1) else z+30, 60 if (i == n//2 and k == 1) else 44, 112 if (i == n//2 and k == 1) else 84, None if (i == n//2 and k == 1) else g, not (i == n//2 and k == 1) and q.random() < .8)
            elif i == n//2 and k == 1: dor(S.at(0, 0, z), 0, 60, 112)
            else: bigwin(S, u, z+30, 44, 84, g, q.random() < .8)
            if q.random() < .17: patch(S, [[(u-38+19*a, -3-34*b/2, z+118-34*(b/2)-(a % 2)*2, a/4, b/2*.5) for b in range(3)] for a in range(5)], col)
    # the back: simpler, with wooden balconies in every second place, in turn on the floors
    for i in range(n):
        u = -w/2+cw*(i+.5); mid = i == n//2
        if mid: frame(N, 0, 4, 70, 116) if inside_ else dor(N, 0, 66, 116)
        elif i % 2: bigwin(N, u, 60, 40, 70, None, False, True)
        for k in range(1, fl):
            z = Z[k]; real = inside_ and abs(u) < w/2-100
            if mid: (frame(N, u, z, 60, 112) if inside_ else dor(N.at(0, 0, z), 0, 56, 108))
            elif real: frame(N, u, z+30, 44, 84, None, q.random() < .7)
            else: bigwin(N, u, z+30, 40, 80, None, q.random() < .7)
            if (i+k+seed) % 2 == 0 or mid: wbal(N, u, z, cw*.86, q.choice((None, col, GRN if col == RED else RED)))
    for s in 'ew':
        T = side(G, w, d, s); m = max(1, int(d/150))
        for k in range(fl):
            for i in range(m): bigwin(T, -d/2+d*(i+.5)/m, 52 if k == 0 else Z[k]+30, 44, 84, None, q.random() < .6)
    for y in (-d/2+4, d/2-4): rail(G, -w/2+4, w/2-4, y, h+28)
    [box(G, (min(s*w/2, s*(w/2-14)), -d/2+12, h+28), (max(s*w/2, s*(w/2-14)), d/2-12, h+62), M) for s in (-1, 1)]
    for s in (-1, 1): pot(S, s*(w/2-4), 4, h+68, 1.3, 'pd/marble_round')
    if arcade:
        zt = h0-14; pw = 26
        for i in range(n+1): u = -w/2+cw*i; u = max(-w/2+pw/2, min(w/2-pw/2, u)); box(S, (u-pw/2, -lo, 0), (u+pw/2, -lo+pw, 124), M); box(S, (u-pw/2-4, -lo-4, 0), (u+pw/2+4, -lo+pw+4, 14), MG); box(S, (u-pw/2-4, -lo-4, 116), (u+pw/2+4, -lo+pw+4, 124), MG)
        for i in range(n):
            a, b = max(-w/2+pw, -w/2+cw*i+pw/2), min(w/2-pw, -w/2+cw*(i+1)-pw/2); arch(S, (a+b)/2, b-a, 0, 124, -lo, -lo+pw, zt)
        for i in range(n+1): u = max(-w/2+pw/2, min(w/2-pw/2, -w/2+cw*i)); box(S, (u-pw/2, -lo, 124), (u+pw/2, -lo+pw, zt), M)
        for s in (-1, 1): e = s*(w/2-pw/2); box(S, (e-pw/2, -lo+pw, 150), (e+pw/2, 0, zt), M)
        box(S, (-w/2-6, -lo-8, zt), (w/2+6, 0, h0), MG, TI); box(S, (-w/2, -lo+2, 0), (w/2, 0, 3), TI); rail(S, -w/2+4, w/2-4, -lo+4, h0)
        for s in (-1, 1): pot(S, s*(w/2-2), -lo+4, h0+40, 1.2, 'pd/marble_round'); cloth(S.at(s*w*.29, 0, h0), min(170, w*.26), 84, 92, 118, col if s < 0 else (GRN if col == RED else RED), 9)
        for i in range(0, n, 2): light(S, -w/2+cw*(i+.5), -lo/2, 130, 46, '1 .8 .55')
    else: cloth(S, 170, 96, 112, 146, col)
    if top: pergola(G.at((-hat*w*.10) if inside_ else w*.12*(-1)**seed, 0), w*.48, d*.5, h+28, col)
    if fl > 2 and seed % 2 and not inside_: box(G, (-w*.36, -d*.1, h+28), (-w*.12, d*.34, h+150), MW, M); box(G, (-w*.36-6, -d*.1-6, h+150), (-w*.12+6, d*.34+6, h+160), MG)
    return G, h
def simple(th, w, d, fl, col, r, seed=0, G=None):          # houses behind, seen from far away
    q = random.Random(seed)
    if G is None: x, y = P(r+d/2, th); G = Frame(x, y, 0, th-90)
    h = 150*fl+20; S = side(G, w, d, 's'); box(G, (-w/2, -d/2, 0), (w/2, d/2, h), MW, M); cornice(G, w, d, h, False); box(G, (-w/2, -d/2, h+28), (w/2, -d/2+12, h+56), M); n = int(w/105)
    for k in range(fl):
        for i in range(n):
            u, z = -w/2+w*(i+.5)/n, 150*k+50; box(S, (u-22, -2, z), (u+22, 1, z+74), 'dv/dark'); box(S, (u-29, -6, z+74), (u+29, 1, z+82), MG); box(S, (u-29, -8, z-8), (u+29, 1, z), MG)
            if q.random() < .7: [box(S, (min(u+s*22, u+s*44), -4, z-2), (max(u+s*22, u+s*44), 0, z+76), WD) for s in (-1, 1)]
    if col: pergola(G, w*.5, d*.5, h+28, col)
# --- the bank -------------------------------------------------------------------------------------------------------------
def bank(th=90):
    w, d, hp = 560, 520, 430; r = RP+130; x, y = P(r+d/2, th); G = Frame(x, y, 0, th-90); S = side(G, w, d, 's'); block(G, w+640, d+260); z0 = 48
    for k in range(6): box(G, (-w/2-70+11*k, -d/2-214+16*k, 8*k), (w/2+70-11*k, d/2, 8*k+8), M if k % 2 else MG)          # steps
    box(G, (-w/2, -d/2, z0), (w/2, d/2, hp), MW, M); box(G, (-w/2-8, -d/2-122, z0), (w/2+8, -d/2, z0+2), TI)
    CO = [s*u for s in (-1, 1) for u in (124, 170, 216, 262)]
    for u in CO: column(G, u, -d/2-104, z0, hp-40, 18)
    for s in (-1, 1): column(G, s*(w/2-14), -d/2-46, z0, hp-40, 19)
    for u in CO: box(S, (u-17, -7, z0), (u+17, 0, hp-40), M) if abs(u) > 130 else None
    box(G, (-w/2-22, -d/2-136, hp-40), (w/2+22, d/2+8, hp+8), MG); box(G, (-w/2-30, -d/2-146, hp+26), (w/2+30, d/2+14, hp+38), M); box(G, (-w/2-22, -d/2-136, hp+8), (w/2+22, d/2+8, hp+26), M)
    for i in range(30): u = -w/2-14+(w+28)*(i+.5)/30; box(G, (u-6, -d/2-145, hp+8), (u+6, -d/2-136, hp+26), MG)
    for i in range(7): u = -w/2+14+(w-28)*(i+.5)/7; box(G, (u-19, -d/2-139, hp-27), (u+19, -d/2-136, hp-3), 'dv/metal')          # bronze plates on the beam
    tri = [(-w/2-30, hp+38), (w/2+30, hp+38), (0, hp+162)]; lo, hi = [(u, -d/2-128, v) for u, v in tri], [(u, -d/2+60, v) for u, v in tri]; hull(G, [(lo, M), (hi, M)]+[([lo[i], lo[(i+1) % 3], hi[(i+1) % 3], hi[i]], MG) for i in range(3)])
    for s in (-1, 1):
        a, b = (s*(w/2+34), hp+38), (0, hp+160); q = [a, b, (0, hp+178), (s*(w/2+44), hp+44)]; lo, hi = [(u, -d/2-150, v) for u, v in q], [(u, -d/2+66, v) for u, v in q]; hull(G, [(lo, M), (hi, M)]+[([lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]], M) for i in range(4)])
    beam(G.p((0, -d/2-128, hp+84)), G.p((0, -d/2-140, hp+84)), 45, MG, 24); flat(G, ((-40, -d/2-141, hp+44), (40, -d/2-141, hp+44), (40, -d/2-141, hp+124), (-40, -d/2-141, hp+124)), 'pd/coin')
    for s in (-1, 1):
        for i in range(3): u = s*(96+48*i); k = 18-4*i; beam(G.p((u, -d/2-128, hp+62-2*i)), G.p((u, -d/2-134, hp+62-2*i)), k, 'dv/metal', 14); flat(G, ((u-k+2, -d/2-135, hp+64-2*i-k), (u+k-2, -d/2-135, hp+64-2*i-k), (u+k-2, -d/2-135, hp+60-2*i+k), (u-k+2, -d/2-135, hp+60-2*i+k)), 'pd/coin')
    # the door: round like that of a vault
    c = z0+92; T = lambda u, y_, z: G.p((u, -d/2+y_, z)); beam(T(0, -8, c), T(0, 4, c), 104, MG, 28); beam(T(0, -14, c), T(0, -8, c), 92, IR, 28); beam(T(0, -24, c), T(0, -14, c), 80, ST, 28); beam(T(0, -29, c), T(0, -24, c), 56, IR, 24); beam(T(0, -33, c), T(0, -29, c), 48, ST, 24)
    for i in range(12): a = rad(i*30); beam(T(68*cos(a), -30, c+68*sin(a)), T(68*cos(a), -23, c+68*sin(a)), 6, IR, 8)
    for i in range(5): a = rad(i*72+18); beam(T(0, -42, c), T(34*cos(a), -42, c+34*sin(a)), 2.6, 'dv/metal', 6); beam(T(34*cos(a), -42, c+34*sin(a)), T(34*cos(a+rad(72)), -42, c+34*sin(a+rad(72))), 2.6, 'dv/metal', 6)
    beam(T(0, -46, c), T(0, -33, c), 8, 'dv/metal', 12); box(S, (-60, -34, z0), (60, 0, z0+8), MG)
    for u in (-w/2+w*.16, w/2-w*.16): bigwin(S, u, z0+44, 62, 130, False, False, True)
    for u in (-w/2+w*.16, 0, w/2-w*.16): bigwin(S, u, z0+242, 58, 74, None, False, True)
    # wings with barred windows
    for s in (-1, 1):
        W = G.at(s*(w/2+150), 60); ww, wd, wh = 300, d-120, 330; box(W, (-ww/2, -wd/2, 0), (ww/2, wd/2, wh), MW, M); box(W, (-ww/2-6, -wd/2-6, 0), (ww/2+6, wd/2+6, 34), MG); cornice(W, ww, wd, wh); rail(W, -ww/2+4, ww/2-4, -wd/2+6, wh+28); X = side(W, ww, wd, 's')
        for u in (-90, 0, 90): bigwin(X, u, 66, 48, 92, False, False, True); bigwin(X, u, 214, 48, 76, None, False, True)
        for u in (-141, -45, 45, 141): box(X, (u-9, -7, 34), (u+9, 0, wh), M)
        for q in (-1, 1): pot(X, q*140, 6, wh+68, 1.5, 'pd/marble_round')
        Y = side(W, ww, wd, 'e' if s > 0 else 'w'); [bigwin(Y, u, z, 48, 88, None, False, True) for u in (-110, 0, 110) for z in (66, 210)]
        banner(X, -45, 322, 54, 200, GRN, True); banner(X, 45, 322, 54, 200, GRN, True)
        cyl(G, 30, 30, 0, 40, MG, 12, None, s*(w/2+36), -d/2-160); cyl(G, 26, 24, 40, 60, M, 12, None, s*(w/2+36), -d/2-160); [cyl(G, k*2.0+4, k*2.4+4, 60+(4-k)*0+i*6, 66+i*6, 'dv/metal', 12, None, s*(w/2+36), -d/2-160) for i, k in enumerate((9, 9, 8, 8, 7))]; light(G, s*(w/2+36), -d/2-190, 120, 60)
    # copper dome
    D = G.at(0, 60, hp+38); cyl(D, 196, 196, 0, 20, MG, 28); cyl(D, 172, 172, 20, 120, MW, 28)
    for i in range(14): a = i*360/14; column(D, 184*cos(rad(a)), 184*sin(rad(a)), 20, 118, 8)
    cyl(D, 198, 198, 120, 134, MG, 28); cyl(D, 186, 184, 134, 146, M, 28); dome(D, 178, 150, 'pd/copper_round', 28, 8, z=146); cyl(D, 30, 28, 288, 330, M, 12); cyl(D, 36, 36, 330, 336, MG, 12); dome(D, 30, 32, 'pd/copper_round', 12, 5, z=336); beam(D.p((0, 0, 366)), D.p((0, 0, 408)), 2.4, 'dv/metal')
    for u in (-288, -144, 0, 144, 288): light(G, u, -d/2-52, 300, 110, '1 .88 .68')
    light(G, 0, -d/2-150, 130, 120, '1 .93 .8')
    N = side(G, w, d, 'n'); dor(N, 0, 80, 130); [bigwin(N, u, z, 48, 88, None, False, True) for u in (-200, -100, 100, 200) for z in (90, 260)]
    for k in range(9):          # posts with a rail in front of the steps
        u = -320+80*k
        if abs(u) > 100: cyl(G, 7, 6, 0, 34, IR, 8, None, u, -d/2-262); dome(G, 7, 7, 'dv/metal', 8, 3, u, -d/2-262, 34)
bank()
palace(44, 640, 360, 4, RED, seed=1, inside_=True); palace(136, 640, 360, 3, GRN, seed=2, inside_=True);          # four houses can be entered from behind
palace(180, 860, 420, 4, RED, seed=3); palace(214, 600, 340, 3, GRN, seed=4, inside_=True); palace(243, 470, 320, 4, RED, seed=5); palace(297, 470, 320, 3, GRN, seed=6); palace(326, 600, 340, 4, RED, seed=7, inside_=True)
palace(19.5, 370, 300, 3, GRN, seed=8, arcade=False); palace(-14.5, 300, 300, 4, None or RED, seed=9, arcade=False)
# the avenue
for s in (-1, 1):
    for i, (x, w, fl) in enumerate(((2392, 440, 4),)): palace(0, w, 300, fl, (RED, GRN)[(i+(s > 0)) % 2], seed=10+i+(s > 0)*3, arcade=False, G=Frame(x, s*(AV+80+150), 0, 180 if s < 0 else 0))
simple(0, 700, 260, 5, RED, 2720, seed=1)
OUT = 2250          # the other side of the back street
for i in range(18): simple(24+18*i, 676, 280, 3+(i*5 % 3), (GRN, None, RED, None)[i % 4], OUT, seed=30+i)
# the south gate, where Nara comes in
G = F.at(0, -RP-60, 0, 180); [box(G, (min(s*92, s*170), -40, 0), (max(s*92, s*170), 40, 250), MW, M) for s in (-1, 1)]; arch(G, 0, 184, 0, 130, -40, 40, 250, MW, 12); cornice(G, 340, 80, 250); box(G, (-150, -36, 278), (150, 36, 300), M)
for s in (-1, 1): banner(G, s*131, 236, 46, 150, RED if s < 0 else GRN)
# hills behind the town
for i in range(48):
    a = i*7.5; h_ = 330+210*sin(i*.7)+120*sin(i*1.9+1); h2 = 330+210*sin((i+1)*.7)+120*sin((i+1)*1.9+1); q0, q1, q2, q3 = P(2950, a), P(3640, a), P(3640, a+7.5), P(2950, a+7.5); lo = [(*q0, -8), (*q1, -8), (*q2, -8), (*q3, -8)]; hi = [(*q1, h_), (*q2, h2)]
    if abs(((a+3.75+180) % 360)-180) > 6: hull(F, [([lo[0], lo[3], hi[1]], 'pd/hill'), ([lo[0], hi[1], hi[0]], 'pd/hill'), ([lo[1], lo[2], hi[1]], CAULK), ([lo[1], hi[1], hi[0]], CAULK), ([lo[0], lo[1], hi[0]], CAULK), ([lo[3], lo[2], hi[1]], CAULK), (lo, CAULK)])
# the border: a ring with an opening for the avenue, its sides and its end
for i in range(72):
    a = i*5
    if abs((a+2.5+180) % 360-180) > 5: q = [P(OUT+12, a), P(OUT+12, a+5), P(OUT+30, a+5), P(OUT+30, a)]; frustum(F, q, q, 0, 190, MW, MG); frustum(F, q, q, 190, 1100, CLIP)
for s in (-1, 1): box(F, (OUT-60, min(s*200, s*216), 0), (AX, max(s*200, s*216), 900), CLIP)
box(F, (AX, -216, 0), (AX+16, 216, 900), CLIP)
# --- the back street ---------------------------------------------------------------------------------------------------------------
BACK = {44: (640, 1764), 136: (640, 1764), 180: (860, 1824), 214: (600, 1744), 243: (470, 1724), 297: (470, 1724), 326: (600, 1744), 19.5: (370, 1600), 345.5: (300, 1600), 90: (1160, 1950)}
def back_at(a):          # the distance of the backs of the first row, None in a lane
    for th, (w, r) in BACK.items():
        t = (a-th+180) % 360-180
        if abs(math.degrees(math.atan(w/2/r)))+1 > abs(t): return r/cos(rad(t))
Q = random.Random(11)
def shed(a, w, d, h, tex):          # low houses on the outer side, their roofs lead to the balconies
    G = F.at(*P(OUT-d/2, a), 0, a-90); block(G, w, d, 6); box(G, (-w/2, -d/2, 0), (w/2, d/2+20, h), MW, WD); box(G, (-w/2-6, -d/2-10, h), (w/2+6, d/2, h+7), WD); S = side(G, w, d, 's'); dor(S, -w*.2, 50, 100); bigwin(S, w*.24, 46, 36, 50, None, True); 
    for i in range(int(w/36)+1): u = -w/2+w*i/int(w/36); beam(S.p((u, -18, h-6)), S.p((u, 4, h-6)), 4, WD)
    if tex: cloth(S.at(-w*.2, 0), w*.42, 60, 98, 118, tex, 6)
    crate(G, w/2+26, -d/2+30, 0, Q.uniform(0, 30), 'imperial/crate_banded'); box(G.at(w/2+30, d*.2, 0, 8), (-24, -24, 0), (24, 24, 46), WD); box(G.at(w/2+70, d*.24, 0, -5), (-16, -20, 0), (16, 20, 26), WD)          # chests as steps to the roof
def market(a, tex):
    G = F.at(*P(OUT-70, a), 0, a-90); block(G, 170, 110); cloth(G.at(0, 60), 160, 110, 88, 108, tex, 11); box(G, (-66, -38, 0), (66, -6, 32), WD); box(G, (-70, -42, 32), (70, -2, 36), WD)
    for i in range(6): (pot(G, -52+21*i, -22, 36, Q.uniform(.35, .6)) if i % 2 else (cyl(G, 9, 12, 36, 44, 'dv/hessian', 10, None, -52+21*i, -22), [dome(G, 4, 4, Q.choice(('dv/clay', 'dv/cloth_ochre')), 6, 2, -52+21*i+Q.uniform(-6, 6), -22+Q.uniform(-6, 6), 43) for _ in range(5)]))
def wash(a, r0, z):          # clothes on a line across the street
    p, q = P(r0, a), P(OUT, a+Q.uniform(-2, 2)); n = 8; L = math.dist(p, q); pt = lambda t: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t, z-34*(1-(2*t-1)**2)); cable((*p, z), (*q, z), 34); dx, dy = (q[0]-p[0])/L, (q[1]-p[1])/L; t = 40/L
    while t < 1-70/L:
        w, h = Q.uniform(26, 46), Q.uniform(38, 66); x = Q.choice((RED, GRN, 'dv/cloth_plain', 'dv/cloth_plain')); patch(W0, [[(pt(t+w*i/2/L)[0]+dy*(-1)**i*1.5*j, pt(t+w*i/2/L)[1]-dx*(-1)**i*1.5*j, pt(t+w*i/2/L)[2]-h*j/2, .2+i*.25, j*.4) for j in range(3)] for i in range(3)], x); t += (w+Q.uniform(10, 46))/L
for a, w, h, t in ((35, 210, 122, RED), (62, 170, 130, None), (117, 190, 126, GRN), (146, 220, 118, None), (171, 180, 130, RED), (205, 200, 122, GRN), (236, 180, 128, None), (254, 170, 120, RED), (287, 190, 126, None), (316, 210, 122, GRN), (337, 170, 128, RED)): shed(a, w, 120, h, t)
for a, t in ((51, GRN), (129, RED), (188, GRN), (222, RED), (303, GRN), (327, RED)): market(a, t)
for a in (31, 41, 56, 84, 97, 124, 133, 141, 165, 176, 192, 209, 218, 240, 249, 292, 300, 320, 331): r = back_at(a); wash(a, r, Q.uniform(236, 300)) if r else None
for a in range(30, 336, 12):          # lamps on the walls and small things at the backs
    r = back_at(a)
    if r:
        c = P(r+46, a); light(F, *c, 128, 120, '1 .82 .6')
        c = P(r+44, a+3)
        if not solid_at(*c, 0, 24): pot(Frame(*c), 0, 0, 0, Q.uniform(.9, 1.5)); c = P(r+40, a+4.2); (crate(F, *c, 0, Q.uniform(0, 80), 'imperial/crate_banded') if Q.random() < .5 and not solid_at(*c, 0, 24) else None)
for s, t in ((1, RED), (-1, GRN)): cloth(F.at(1880, s*(AV+150), 0, 0 if s > 0 else 180), 190, 110, 96, 124, t); box(F, (1810, min(s*(AV+90), s*(AV+120)), 0), (1950, max(s*(AV+90), s*(AV+120)), 38), WD)          # two stalls where the back street crosses the avenue
# cloth over the lanes
for th, t in ((62, RED), (118, GRN), (156, RED), (199.5, GRN), (229, RED), (311, GRN)):
    G = F.at(*P(RP+190, th), 0, th-90)
    for k in range(2): patch(G, [[(-130+65*i, -60+k*160+26*j, 226-30*(1-(i/2-1)**2)-k*18, i/4, j*.2) for j in range(5)] for i in range(5)], t if k else (GRN if t == RED else RED))
# --- the ground of the place ------------------------------------------------------------------------------------------------
sector(RP-30, RP-14, 0, 360, 0, 1, MG, MG, 60); sector(RK+110, RK+124, 0, 360, 0, 1, MG, MG, 48)
for i in range(24): G = F.at(0, 0, 0, i*15); box(G, (RK+124, -6, 0), (RP-30, 6, 1), MG)
# --- the park ----------------------------------------------------------------------------------------------------------------
sector(0.5, RK, 0, 360, 0, 2, TI, TI, 32)
def wreck(x, y, g=0): return 250-g < x and abs(y-10) < 170+g          # what the ship ploughed up
for i in range(8):          # eight lawns between the ways
    a0, a1 = i*45, i*45+45; da = lambda r, w: math.degrees(math.asin(w/r)); wa, wb = (74, 44) if i % 2 == 0 else (44, 74); n = 7
    for k in range(n):
        f0, f1 = k/n, (k+1)/n; A = lambda r, f: P(r, a0+da(r, wa)+(a1-a0-da(r, wa)-da(r, wb))*f); q = [A(352, f0), A(770, f0), A(770, f1), A(352, f1)]; frustum(F, q, q, 0, 8, MG, LA)
        q = [A(338, f0), A(352, f0), A(352, f1), A(338, f1)]; frustum(F, q, q, 0, 14, M); q = [A(770, f0), A(784, f0), A(784, f1), A(770, f1)]; frustum(F, q, q, 0, 14, M)
        m0 = A(735, (f0+f1)/2)
        if 0 < k < n-1 and not wreck(*m0, 30):          # hedge along the outer edge, cover for somebody who crouches
            q = [A(716, f0), A(752, f0), A(752, f1), A(716, f1)]; frustum(F, q, [A(720, f0), A(748, f0), A(748, f1), A(720, f1)], 8, 50, 'pd/leaf')
        for r_ in (380, 412):
            for j in (0, 1):
                c = A(r_, f0+(f1-f0)*(.25+.5*j))
                if not wreck(*c, 10): ent('misc_model', F, (*c, 8), model='models/pd/fl_%s.md3' % (('red', 'white', 'violet')[(i+(r_ > 400)) % 3]), angle=int(37*k+90*j) % 360, modelscale=1.15, _castshadows=0)
    for f in (0, 1):
        q = [A(352, f), A(770, f)]; u = P(1, a0+90 if f == 0 else a1-90); q += [(q[1][0]+u[0]*10, q[1][1]+u[1]*10), (q[0][0]+u[0]*10, q[0][1]+u[1]*10)]
        if not wreck(*P(600, a0 if f == 0 else a1), 0) : frustum(F, q, q, 0, 12, M)
    c = P(590, a0+22.5+(4 if i % 2 else -4))
    if not wreck(*c, 60): ent('misc_model', F, (*c, 6), model='models/pd/tree%d.md3' % (1+i % 2), angle=i*77 % 360, modelscale=1.1, _castshadows=1); cyl(F, 13, 11, 8, 170, SOLID, 8, None, *c); block(Frame(*c), 40, 40)
    for th in (a0+22.5,):
        B_ = F.at(*P(318, th), 2, th-90)
        if not wreck(*P(318, th), 20): box(B_, (-50, -11, 20), (50, 11, 27), M); [box(B_, (min(s*32, s*46), -9, 0), (max(s*32, s*46), 9, 20), MG) for s in (-1, 1)]; block(B_, 110, 30)
# round temple in the middle with a ring of water
for k, r in enumerate((176, 164, 152)): cyl(F, r, r, 2+8*k, 10+8*k, M if k % 2 else MG, 28, TI if k == 2 else None)
for i in range(10): column(F, *P(130, i*36+18), 26, 226, 13)
ring(F, ngon(152, 30), ngon(112, 30), 226, 248, MG); ring(F, ngon(162, 30), ngon(108, 30), 248, 258, M); ring(F, ngon(150, 30), ngon(110, 30), 258, 272, M); dome(F, 142, 92, 'pd/copper_round', 28, 8, z=270); cyl(F, 12, 8, 356, 384, M, 10); dome(F, 9, 12, 'dv/metal', 10, 4, z=384)
cyl(F, 142, 142, 266, 270, M, 28); cyl(F, 34, 30, 26, 34, MG, 14); cyl(F, 17, 13, 34, 70, 'pd/marble_round', 14); cyl(F, 14, 40, 70, 82, 'pd/marble_round', 16); ring(F, ngon(44, 16), ngon(37, 16), 82, 90, MG); cyl(F, 38, 38, 82, 84, 'dv/dark', 16)
patch(F, [[(38*q_*cos(rad(45*i)), 38*q_*sin(rad(45*i)), 88, .5+q_*cos(rad(45*i))*.4, .5+q_*sin(rad(45*i))*.4) for q_ in (0, .5, 1)] for i in range(9)], 'pd/water'); light(F, 0, 0, 200, 70, '1 .92 .8')
for i in range(4):          # four curved basins around it
    a0, a1 = i*90+20, i*90+70; [sector(r0, r1, a0, a1, 0, 26, M, MG, 6) for r0, r1 in ((206, 218), (276, 288))]; [box(F.at(*P(247, a), 0, a), (-41, -6, 0), (41, 6, 26), M, MG) for a in (a0, a1)]
    patch(F, [[(*P(218+29*j, a0+(a1-a0)*k/6), 19, k*.6, j*.5) for j in range(3)] for k in range(7)], 'pd/water')
    for a in (a0+12.5, a0+37.5): c = P(247, a); cyl(F, 7, 5, 2, 24, 'pd/marble_round', 8, None, *c); [patch(F.at(*c, 24, a+90*s), [[(x, 4*(u-1), z, u/2, z/50) for x, z in ((1, 0), (5, 20), (13, 27), (22, 18), (28, -5))] for u in range(3)], 'pd/stream') for s in (0, 1, 2, 3)]
# --- fountains, one on each way; the one in the east was in the way of the ship ----------------------------------------------------------
def fountain(x, y, k=1.0):
    G = F.at(x, y); block(G, 230*k, 230*k); cyl(G, 124*k, 124*k, 0, 6, MG, 20); ring(G, ngon(108*k, 20), ngon(94*k, 20), 6, 38, M); ring(G, ngon(113*k, 20), ngon(89*k, 20), 38, 45, MG); cyl(G, 94*k, 94*k, 6, 9, MG, 20)
    patch(G, [[(97*k*q_*cos(rad(45*i)), 97*k*q_*sin(rad(45*i)), 32, .5+q_*cos(rad(45*i)), .5+q_*sin(rad(45*i))) for q_ in (0, .5, 1)] for i in range(9)], 'pd/water'); column(G, 0, 0, 6, 88, 15); cyl(G, 16, 52, 88, 104, 'pd/marble_round', 18); ring(G, ngon(57, 18), ngon(48, 18), 104, 112, MG); cyl(G, 49, 49, 102, 104, M, 18); cyl(G, 10, 8, 104, 142, 'pd/marble_round', 12); cyl(G, 9, 26, 142, 150, 'pd/marble_round', 14); cyl(G, 6, 3, 150, 168, 'pd/marble_round', 10)
    for n_, r0, z1, z0, da_ in ((8, 55, 111, 31, 10), (6, 25, 150, 108, 0)):
        for i in range(n_):
            t = rad(i*360/n_+da_); c, s = cos(t), sin(t); h_ = z1-z0; patch(G, [[((r0+q_)*c-6*(u-1)*s, (r0+q_)*s+6*(u-1)*c, z0+h_*z, u/2, z*h_/80) for q_, z in ((0, 1), (8, .93), (12, .66), (15, .33), (16, 0))] for u in range(3)], 'pd/stream')
    ent('target_speaker', G, (0, 0, 60), noise='sound/ambience/yavin/small_waterfall_lp.wav', spawnflags=1)
for th in (90, 180, 270): x, y = P(570, th); cyl(F.at(x, y), 176, 176, 0, 9, MG, 28, TI); fountain(x, y)
G = F.at(1010, 0); cyl(G, 124, 124, 0, 5, MG, 20)          # the broken one: half of the rim stands, the bowl lies in the street
for i in range(20):
    if 5 <= i <= 14 or i in (2, 17): continue
    a0, a1 = i*18, i*18+18; q = [P(94, a0), P(108, a0), P(108, a1), P(94, a1)]; frustum(G, q, q, 5, 38 if i % 3 else 22, M)
cyl(G, 20, 17, 5, 30, 'pd/marble_round', 14); beam(G.p((-150, 66, 13)), G.p((-86, 92, 13)), 14, 'pd/marble_round', 12); patch(G, [[(20+(130+18*sin(i*2.1))*q_*cos(rad(45*i)), 40+(118+16*cos(i*1.7))*q_*sin(rad(45*i)), 5.8, .5+q_*cos(rad(45*i)), .5+q_*sin(rad(45*i))) for q_ in (0, .5, 1)] for i in range(9)], 'pd/water')
Z = random.Random(5)
def stones(x, y, r, n, big=20, tex=(M, MG)):
    for i in range(n):
        a, q = Z.uniform(0, 360), r*math.sqrt(Z.random()); k = Z.uniform(4, big)*(1-.4*q/r); C_ = Frame(x+q*cos(rad(a)), y+q*sin(rad(a)), 0, Z.uniform(0, 360)); A_ = [(k*cos(rad(b))*Z.uniform(.7, 1), k*sin(rad(b))*Z.uniform(.7, 1)) for b in (0, 72, 144, 216, 288)]; z = 8 if math.hypot(C_.x, C_.y) < 770 else 1; frustum(C_, A_, [(u*.6+Z.uniform(-1, 1), v*.6) for u, v in A_], z-1, z+k*Z.uniform(.5, .95), Z.choice(tex))
stones(960, 0, 230, 26); stones(1090, -70, 120, 10)
# --- the slide: marks from the end of the avenue to the wreck -------------------------------------------------------------------------------
def strip(x0, x1, y0, y1, w0, w1, tex, z, n=1, k=300):          # along x, a little curved
    L = x1-x0; m = max(1, round(abs(L)/k))
    for i in range(m):
        g = []
        for a in range(3):
            t = (i+a/2)/m; x = x0+L*t; y = y0+(y1-y0)*t*t; w = w0+(w1-w0)*t; g.append([(x, y-w/2+w*b/2, z, b/2, t*abs(L)/k) for b in range(3)])
        patch(F, g[::-1] if L < 0 else g, tex)
strip(2440, 806, -70, 6, 150, 250, 'pd/skid', 1.6); strip(806, 560, 6, 10, 250, 270, 'pd/skid', 2.8)
for s, y in ((1, 104), (-1, -86)): strip(790, 520, y, y+4, 96, 116, 'pd/furrow', 9.4, k=260)
for x, y, r, z in ((560, 10, 330, 9.9), (1990, -58, 120, 1.9), (1420, -30, 170, 1.9)): flat(F, ((x-r, y-r, z), (x+r, y-r, z), (x+r, y+r, z), (x-r, y+r, z)), 'pd/scorch')
for i in range(34): x = Z.uniform(520, 800); s = Z.choice((-1, 1)); C_ = Frame(x, 10+s*Z.uniform(140, 176), 7, Z.uniform(0, 360)); k = Z.uniform(9, 24); A_ = [(k*cos(rad(b)), k*sin(rad(b))*.7) for b in (0, 60, 120, 180, 240, 300)]; frustum(C_, A_, [(u*.45, v*.45) for u, v in A_], 0, k*.5, 'pd/earth')
def ship(x, y, z, a):          # front to -x: turned by 180
    ent('misc_model', F, (x, y, z), model='models/pd/ship.md3', angles='4 %g 7' % a, _castshadows=1); G = Frame(x, y, z, a); block(G, 420, 260)
    for a_, b_ in (((-90, 96, 4), (110, 116, 140)), ((-90, -116, 4), (110, -96, 140)), ((-90, -96, 4), (62, 96, 30)), ((-96, -84, 138), (110, 84, 150)), ((62, -96, 12), (112, 96, 138)), ((112, -84, 22), (172, 84, 112)), ((172, -46, 32), (226, 46, 82))): box(G, a_, b_, SOLID)
SX, SY = 470, 10; ship(SX, SY, -2, 180); stones(250, 10, 90, 12, 16); stones(SX+210, SY, 200, 16, 16, (M, MG, 'pd/earth'))
def piece(n, x, y, z=2, a=0, s=1.0, ang=None): ent('misc_model', F, (x, y, z), model='models/pd/%s.md3' % n, modelscale=s, _castshadows=1, **(dict(angles=ang) if ang else dict(angle=a)))
piece('engine', 905, 178, 44, ang='6 205 0'); box(Frame(905, 178, 0, 205), (-78, -44, 0), (66, 44, 88), SOLID); piece('fin', 760, -232, -14, ang='0 25 12'); box(Frame(760, -232, 0, 25), (-60, -5, 0), (40, 5, 120), SOLID); piece('engine', 1330, -236, 40, .0, .8, ang='-14 70 40'); box(Frame(1330, -236, 0, 70), (-62, -36, 0), (52, 36, 72), SOLID)
for i, (n, x, y, z, an) in enumerate((('plate1', 720, 90, 8, '8 40 4'), ('plate2', 660, -120, 14, '-12 110 6'), ('plate3', 850, -60, 6, '3 200 -7'), ('plate4', 800, 60, 4, '9 10 0'), ('plate1', 1150, 120, 5, '-5 300 5'), ('plate3', 1240, -110, 6, '6 80 9'), ('plate2', 1480, 70, 8, '10 250 -6'), ('plate4', 1600, -100, 4, '0 30 8'), ('plate4', 1100, -170, 4, '12 140 0'), ('plate2', 300, -330, 14, '-9 60 8'), ('plate4', 560, 300, 11, '4 220 6'), ('plate4', 400, 260, 11, '-7 100 0'), ('plate1', 1820, -20, 6, '5 170 4'), ('plate4', 240, -160, 6, '6 60 0'), ('plate4', 950, -230, 4, '3 310 9'))): piece(n, x, y, z, ang=an)
piece('rib', 700, 250, 4, ang='62 40 0', s=.8); piece('rib', 1010, -190, 6, ang='80 120 0', s=.8)
# --- the vault ------------------------------------------------------------------------------------------------------------
VX, VY, VA = 400, -232, -22; V = Frame(VX, VY, 8, VA); block(V, 190, 160); strip(620, 440, -150, -222, 90, 110, 'pd/furrow', 9.6)
box(V, (-80, -62, 0), (80, 62, 8), IR); [box(V, (-80, y-6, -2), (80, y+6, 0), IR) for y in (-40, 40)]
bent('func_wall', lambda: (box(V, (-64, -48, 8), (64, 48, 112), 'pd/steel'), [box(V, (x-6, -53, 8), (x+6, 53, 118), IR) for x in (-60, 60)], box(V, (-68, -53, 112), (68, 53, 120), IR), box(V, (-66, -52, 8), (66, 52, 16), IR), beam(V.p((0, -56, 62)), V.p((0, -48, 62)), 38, IR, 24), beam(V.p((0, -60, 62)), V.p((0, -56, 62)), 31, 'pd/steel', 24), [beam(V.p((25*cos(rad(q)), -63, 62+25*sin(rad(q)))), V.p((25*cos(rad(q)), -59, 62+25*sin(rad(q)))), 2.6, IR, 6) for q in range(0, 360, 45)], [beam(V.p((-16*cos(rad(q)), -65, 62-16*sin(rad(q)))), V.p((16*cos(rad(q)), -65, 62+16*sin(rad(q)))), 1.8, 'dv/metal', 6) for q in (0, 60, 120)], beam(V.p((0, -67, 62)), V.p((0, -58, 62)), 5, 'dv/metal', 10)), targetname='mn_vault')
ent('info_notnull', V, (0, 0, 122), targetname='mn_place')
for x, y, a in ((520, -262, 20), (300, -196, 50), (560, -196, 75)): crate(F, x, y, 8, a, 'imperial/crate_banded')
# --- fires and smoke ------------------------------------------------------------------------------------------------------------
fire = lambda x, y, z, big=False: (ent('fx_runner', F, (x, y, z), fxFile='env/fire' if big else 'env/small_fire', angles='-90 0 0', delay=200), light(F, x, y, z+30, 90 if big else 50, '1 .5 .2'))
for x, y, z, b in ((620, 60, 44, True), (640, -50, 12, True), (560, -20, 48, False), (905, 178, 84, True), (720, 96, 14, False), (1330, -236, 70, False), (850, -60, 12, False), (690, 240, 14, False), (1480, 70, 10, False), (770, -225, 14, False), (590, 130, 14, False), (1150, 124, 10, False)): fire(x, y, z, b)
for x, y, z in ((610, 10, 120), (905, 178, 90), (1330, -236, 78)): ent('fx_runner', F, (x, y, z), fxFile='volumetric/black_smoke', angles='-90 0 0', delay=250)
for x, y in ((600, 10), (905, 178)): ent('target_speaker', F, (x, y, 60), noise='sound/ambience/gt_fire.wav', spawnflags=1)
ent('fx_runner', F, (600, -90, 100), fxFile='sparks/spark_nosnd', angles='0 60 0', delay=2300, random=1700)
# --- few trees, lamps, jars ------------------------------------------------------------------------------------------------------------
def cypress(x, y, h):
    G = Frame(x, y); ring(G, ngon(40, 8), ngon(31, 8), 0, 28, M); cyl(G, 31, 31, 0, 24, 'pd/earth', 8); cyl(G, 5, 4, 24, 56, WD, 8); block(G, 70, 70)
    for (r0, z0), (r1, z1) in zip(((9, .10), (24, .22), (28, .42), (22, .66), (12, .86)), ((24, .22), (28, .42), (22, .66), (12, .86), (1.5, 1.0))): cyl(G, r0, r1, z0*h, z1*h, 'pd/leaf_round', 14)
for th, h in ((68, 360), (112, 360), (258, 320), (282, 320), (158, 300), (202, 300)): cypress(*P(RP-70, th), h)
for th in (24, 58, 78, 102, 122, 150, 195, 232, 252, 288, 308, 332):          # lamps
    c = P(RK+170, th)
    if wreck(*c, 60): continue
    G = Frame(*c); cyl(G, 11, 8, 0, 14, IR, 8); cyl(G, 3.5, 2.6, 14, 138, IR, 8); beam(G.p((-20, 0, 132)), G.p((20, 0, 132)), 2, IR); [(cyl(G, 8, 8, 128, 131, IR, 8, None, s*20, 0), dome(G, 8.5, 9, 'em/red' if False else 'pd/marble_round', 10, 4, s*20, 0, 131)) for s in (-1, 1)]; block(G, 30, 30)
for th in (35, 53, 127, 145, 172, 188, 208, 220, 238, 249, 291, 302, 320, 333): pot(Frame(*P(RP-34, th)), 0, 0, 0, Z.uniform(1.1, 1.6), Z.choice(('dv/clay_round', 'pd/marble_round')))
# --- people: the fight (dv_payday.cpp) ------------------------------------------------------------------------------------------------------------
def gz(x, y):          # the ground: lawns and ways of the park lie a little higher
    for z in (0, 2, 8):
        if not solid_at(x, y, z, 12, 1, 60): return z
    return 8
def free(x, y, z=None, hw=20): return not solid_at(x, y, gz(x, y) if z is None else z, hw, 16, 80)
def spot(x, y, hw=22):          # the nearest free place
    for r in range(0, 200, 8):
        for a in range(0, 360, 30):
            q = (x+r*cos(rad(a)), y+r*sin(rad(a)))
            if free(*q, None, hw): return q
    raise SystemExit('no free place at %d %d' % (x, y))
n_ = 0
def man(c, x, y, a=0, **k):
    global n_; x, y = spot(x, y); k.setdefault('NPC_targetname', 'pd_s%d' % n_); n_ += 1; npc(c, x, y, a, gz(x, y), **k)
ST_, WAND = 'NPC_Stormtrooper', dict(spawnscript='common/wander')
for x, y, a, w in ((300, -300, 200, 0), (480, -340, 280, 0), (560, -300, 320, 0), (250, -190, 180, 0), (690, 330, 60, 0), (330, 190, 120, 0), (850, -330, 300, 0), (1130, 230, 40, 0), (1190, -270, 330, 0), (60, 330, 110, 1), (-250, -120, 180, 1), (820, 420, 90, 1), (180, -640, 260, 1), (-430, 420, 150, 0)): man(ST_, x, y, a, **(WAND if w else {}))
man('NPC_Imperial', 330, -120, 150, health=60, NPC_targetname='commander'); man('NPC_Rodian', 300, 920, 250)
for x, y, a in ((180, 420, 90), (700, -520, 270)): x, y = spot(x, y, 30); npc_type('probe', x, y, a, 60, health=70)
x, y = spot(430, -330); npc_type('assassin_droid', x, y, 270, gz(x, y), health=110)
n_ = 0          # villagers on the terraces, behind the balustrade
for th, us in ((180, (-330, -110, 120, 330)), (243, (-60, 190)), (297, (-190, 70)), (44, (-230, 60)), (136, (-60, 230)), (214, (210,)), (326, (-210,))):
    G, w, d, fl, lo, Z_, _ = PAL[th]
    for u in us:
        for e in (0, 20, -20, 40, -40, 60, -60, 80, -80):
            x, y, z = side(G, w, d, 's').p((u+e, -lo+40, Z_[1]))
            if not solid_at(x, y, z, 18, 16, 70): break
        else: raise SystemExit('no free place on the terrace of %s' % th)
        npc_type('pd_man%d' % (1+n_*3 % 4), x, y, th+180, z, targetname='pd_post%d' % n_, NPC_targetname='pd_man%d' % n_, count=-1, spawnscript='dv/civil'); n_ += 1
print(n_, 'villagers with guns')
n_ = 0          # who comes running when all is over
for i, t in enumerate(PEOPLE):
    x, y = spot(*P(1890+70*(i // 6), (62, 118, 156, 229, 270, 311)[i % 6]+(i // 6-1)*1.5)); npc(t, x, y, (62, 118, 156, 229, 270, 311)[i % 6]+180, gz(x, y), targetname='pd_crowd%d' % i, NPC_targetname='mn_man%d' % i, spawnscript='dv/civil')
# --- walking points: place, lanes, back street and the four open houses up to the roof -------------------------------------------------------
WP, LK, FEET = [], {}, set()          # (x, y, z), links, points at the foot of stairs: a little higher, else the engine finds the steps in the way
def clear(a, b, hw=19):
    n = int(math.dist(a[:2], b[:2])/16)+1; last = None
    for k in range(n+1):
        x, y = a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n; z = gz(x, y) if a[2] < 10 and b[2] < 10 and a[3] is None else a[2]
        if solid_at(x, y, z, hw, 17, 80) or (last is not None and abs(z-last) > 15): return False
        last = z
    return True
def join(a, b): LK.setdefault(a, set()).add(b); LK.setdefault(b, set()).add(a)
RW = random.Random(3)
for k in range(9000):
    r, a = 2220*math.sqrt(RW.random()), RW.uniform(0, 360)
    if k < 40: r, a = (1690, 1500)[k % 2], (62, 118, 156, 199.5, 229, 270, 311, 0)[k//2 % 8]          # the lanes first
    x, y = P(r, a)
    if all(math.dist((x, y), p[:2]) > (125 if r < 900 else 150) for p in WP) and r < 2190 and not solid_at(x, y, gz(x, y), 28, 17, 80) and gz(x, y) < 9: WP.append((x, y, gz(x, y), None))
near = lambda i, far, n, lim: [j for _, j in sorted((math.dist(WP[i][:2], WP[j][:2]), j) for j in range(len(WP)) if j != i and WP[j][3] == WP[i][3] and math.dist(WP[i][:2], WP[j][:2]) < far)[:n]]
for i in range(len(WP)):
    for j in near(i, 330, 8, 4):
        if len(LK.get(i, ())) < 5 and j not in LK.get(i, ()) and clear(WP[i], WP[j]): join(i, j)
for th, (G, w, d, fl, lo, Z_, open_) in PAL.items():
    if not open_: continue
    xw, yw = w/2-16, d/2-16; N = side(G, w, d, 'n'); add = lambda u, v, z, t: (WP.append((*G.p((u, v, 0))[:2], z, t)), len(WP)-1)[1]; first = len(WP)
    out = add(0, d/2+62, 0, None); door = add(0, yw-34, 4, (th, 0)); mid = add(0, d/2+6, 4, (th, -1)); join(out, mid); join(mid, door); got = [j for j in near(out, 420, 8, 8) if clear(WP[out], WP[j])]; [join(out, j) for j in got[:4]]; top = None
    if not got: print('house', th, 'has no way to its back door')
    for k in range(fl+1):
        z = Z_[k]; ids = [door] if k == 0 else []; s, s_ = (1 if k % 2 == 0 else -1), (1 if k % 2 else -1); hole = lambda u, v: k > 0 and s_*u > xw-104 and v < 150 and v > -yw+20
        if k < fl: m_ = math.ceil((Z_[k+1]-z)/16.4); run = 18 if m_ > 10 else 20; ye = -yw+72+m_*run; foot = add(s*(xw-35), -yw+36, z, (th, k)); ids.append(foot); FEET.add(foot)
        if top is not None: ids.append(top)
        for u in range(int(-xw+30), int(xw-20), 52):
            for v in range(int(-yw+28), int(yw-20), 52):
                x, y, _ = G.p((u, v, 0))
                if hole(u, v) or (k < fl and s*u > xw-100) or solid_at(x, y, z, 21, 17, 80) or any(math.dist((x, y), WP[i][:2]) < 88 for i in ids): continue
                ids.append(add(u, v, z, (th, k)))
        for i in ids:
            for j in near(i, 260, 8, 4):
                if len(LK.get(i, ())) < 5 and j not in LK.get(i, ()) and clear(WP[i], WP[j], 18): join(i, j)
        if k < fl: up_ = add(s*(xw-35), ye-20, Z_[k+1], (th, 'stair')); top = add(s*(xw-106), ye-20, Z_[k+1], (th, k+1)); half = add(s*(xw-35), (-yw+72+ye)/2, (z+Z_[k+1])/2+32, (th, 'stair')); join(foot, half); join(half, up_); join(up_, top)          # she leaves the stairs sideways, the landing behind them is narrow
seen, todo = {0}, [0]
while todo:
    for j in LK.get(todo.pop(), ()): 
        if j not in seen: seen.add(j); todo.append(j)
roofs = [t for t in PAL if PAL[t][6] and not any(i in seen and WP[i][3] == (t, PAL[t][3]) for i in range(len(WP)))]
lost = {}
for i in range(len(WP)):
    if i not in seen: lost[WP[i][3]] = lost.get(WP[i][3], 0)+1
print(len(WP), 'walking points,', len(seen), 'joined; roofs out of reach:', roofs, 'lost', lost)
own = {i: [] for i in seen}          # a point names at most four others
for i in sorted(seen):
    for j in LK[i]:
        if j > i: a = min((i, j), key=lambda q: len(own[q])); own[a].append(j if a == i else i)
assert max(map(len, own.values())) <= 4
for i in sorted(seen):
    L_ = own[i]; ent('waypoint', W0, (WP[i][0], WP[i][1], WP[i][2]+31+(8 if i in FEET else 0)), spawnflags=0, targetname='nav_%d' % i, **{('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d' % j for n, j in enumerate(L_)})
for r, a in [(r, a) for r in (320, 520, 700, 960, 1180) for a in range(0, 360, 24)]:
    x, y = P(r, a)
    if free(x, y): ent('point_combat', W0, (x, y, gz(x, y)+27))
ent('info_player_start', F, (*spot(*P(2040, 246)), 44), angle=156)
save(sys.argv[1], dict(classname='worldspawn', message='Payday', _color='1 .95 .88', _minlight=46, gridsize='96 96 128', _lightmapscale=1, _blocksize='1024 1024 0'))
print(len(brushes), 'brushes', len(patches), 'patches', len(ents), 'entities')
