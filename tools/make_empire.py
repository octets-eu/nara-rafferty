"""Generates empire.map: the street of the parade and the house of the mission, six floors and a roof. Usage: python3 make_empire.py out.map
The parade itself is drawn by dv_parade.cpp, which also runs the mission; pictures and models come from tools/empire (run with tools/venv)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
STREET, SKY, OUTS = 'em/street', 'em/sky', 'em/outside'; L, HW = 6600, 820; TOP = 4300; PIT = -1500
kit.TILE.update({}); kit.scale = lambda t: .5 if t.startswith('em/') else .25
F = W0
shell((-L, -2600, TOP), (L, 2600, TOP+16), SKY); shell((-L, -2600, PIT-16), (L, 2600, PIT), CAULK)
for a, b in (((-L-16, -2600, PIT), (-L, 2600, TOP)), ((L, -2600, PIT), (L+16, 2600, TOP)), ((-L, -2616, PIT), (L, -2600, TOP)), ((-L, 2600, PIT), (L, 2616, TOP))): shell(a, b, SKY)
for x in range(-L, L, 1100): box(F, (x, -HW-4, -8), (x+1100, HW+4, 0), CAULK, STREET)
for s in (-1, 1): box(F, (-L, s*HW if s > 0 else -2600, -60), (L, 2600 if s > 0 else -HW, 0), CAULK, 'em/stone')
for y in (-520, 520): box(F, (-L, y-4, 0), (L, y+4, .6), 'em/line')
H0 = (-480, 480)        # the player's house
GAP = 470               # no crowd in front of it
def tower(x0, x1, s, h, tex, d0=0, depth=620):
    """one house; s is the side of the street"""
    y0 = HW+d0; f = lambda a, b, z0, z1, t, tp='em/stone': box(F, (a, min(s*b[0], s*b[1]), z0), (a_ if False else b[2], max(s*b[0], s*b[1]), z1), t, tp)
    B = lambda xa, xb, ya, yb, z0, z1, t: box(F, (xa, min(s*ya, s*yb), z0), (xb, max(s*ya, s*yb), z1), t, 'em/stone')
    B(x0, x1, y0-14, y0+depth, 0, 150, 'em/stone'); z = 150; w0, w1 = x0, x1; b = y0; k = 0
    while z < h:
        dz = min(h-z, R.uniform(700, 1300)); B(w0, w1, b, b+depth*(1-.12*k), z, z+dz, tex); B(w0-8, w1+8, b-10, b+depth*(1-.12*k)+8, z+dz-26, z+dz, 'em/stone'); z += dz; q = (w1-w0)*R.uniform(.06, .16); w0 += q; w1 -= q; b += R.uniform(20, 70); k += 1
        if w1-w0 < 150: break
    m = (w0+w1)/2; cyl(Frame(m, s*(b+120)), 14, 3, z, z+R.uniform(160, 420), 'em/stone', 6)
    for x in (x0+10, x1-10): B(x-13, x+13, y0-26, y0, 0, min(h, 1150), 'em/stone')
    n = max(1, round((x1-x0)/512)); mz = min(1200, h)          # its image in the wet street
    quad(F, (x0, s*y0, -mz), (x1, s*y0, -mz), (x1, s*y0, -1), (x0, s*y0, -1), tex+'_mir', (x0/512, x1/512), (0, mz/512))
def flag(x, s, z1, w=150, h=700, off=34):
    y = s*(HW-off)
    for sg, t in ((1, 'em/banner'), (-1, 'em/banner_mir')): patch(F, [[(x-w/2+w*i/4, y, sg*(z1-h*j/8), i/4, j/8) for j in range(9)] for i in range(5)], t)
    beam((x-w/2-8, y, z1+3), (x+w/2+8, y, z1+3), 4, 'em/stone', 5)
for s in (-1, 1):
    x = -L+20
    while x < L-420:
        w = R.uniform(440, 780)
        if s < 0 and x < H0[1] and x+w > H0[0]-60:
            if x < H0[0]-240: w = H0[0]-x
            else: x = H0[1]; continue
        h = R.choice([1100, 1500, 1900, 2300, 2700, 3200])*R.uniform(.9, 1.1); tower(x, x+w, s, h, R.choice(['em/house_a', 'em/house_b', 'em/house_c']), R.choice([0, 0, 24]))
        if R.random() < .62: flag(x+w/2, s, min(h-120, R.choice([1000, 1150, 1300])))
        x += w
    for x in range(-L+500, L-400, 900): h = R.uniform(2300, 4000); cyl(Frame(x+R.uniform(-200, 200), s*R.uniform(1900, 2200)), R.uniform(160, 260), R.uniform(60, 130), 0, h, R.choice(['em/house_b', 'em/house_c']), 8)          # spires behind
    for k, (y, z) in enumerate(((632, 14), (690, 42), (748, 70))):          # the crowd on three steps
        for x0, x1 in ((-L, -GAP), (GAP, L)) if s < 0 else ((-L, L),): box(F, (x0, min(s*(y-26), s*(y+34)), 0), (x1, max(s*(y-26), s*(y+34)), z), 'em/stone')
        for x in range(-L+40, L-40, 512):
            for a, b in ((x, min(x+512, -GAP)), (max(x, GAP), x+512)) if s < 0 else ((x, x+512),):
                if b-a > 2: quad(F, (a, s*y, z), (b, s*y, z), (b, s*y, z+92), (a, s*y, z+92), 'em/crowd%d' % (1+(x//512+k) % 2), (k*.37+(a-x)/512, k*.37+(b-x)/512), (1, 0))
            if k == 0: quad(F, (x, s*y, -z-92), (x+512, s*y, -z-92), (x+512, s*y, -z), (x, s*y, -z), 'em/crowd%d' % (1+(x//512+k) % 2), (0, 1), (0, 1))
    for x in range(-L+300, L, 220): beam((x, s*592, 0), (x, s*592, 44), 3, 'em/stone', 5)
    box(F, (-L, s*592-1.5, 34), (L, s*592+1.5, 42), 'em/red')
    for x in range(-5600, 5601, 1600):          # flag towers at the edge of the street
        if s < 0 and abs(x) < 500: continue
        box(F, (x-26, min(s*560, s*586), 0), (x+26, max(s*560, s*586), 820), 'em/stone'); patch(F, [[(x-70+35*i, s*552, 800-600*j/8, i/4, j/8) for j in range(9)] for i in range(5)], 'em/banner'); patch(F, [[(x-70+35*i, s*552, -800+600*j/8, i/4, j/8) for j in range(9)] for i in range(5)], 'em/banner_mir'); beam((x-80, s*554, 803), (x+80, s*554, 803), 4, 'em/stone', 5); light(F, x, s*520, 330, 260, '.75 .85 1')
# --- the house of the player ------------------------------------------------------------------------------------------
# Floor k lies at z = 208*k. The stairs change sides: west from the even floors, east from the odd ones, always from the back to the front.
FH, NF = 208, 6; ROOF = FH*NF; Y0, Y1 = -HW, -HW-760; YI, YJ = Y0-24, Y1+24; XI, XM = 456, 320; ST0, ST1 = -1400, -1088; YP = -1208        # ST: stairs, YP: wall between front and back rooms
a, b = H0
def wall(x0, x1, y0, y1, z0, z1, t, holes=(), along='x'):
    """straight wall with openings (from, to, sill, head), all heights over z0"""
    c = x0 if along == 'x' else y0; e = x1 if along == 'x' else y1; f = lambda p, q, u, v: box(F, (p, y0, u), (q, y1, v), t) if along == 'x' else box(F, (x0, p, u), (x1, q, v), t)
    for p, q, s0, s1 in sorted(holes):
        if p > c: f(c, p, z0, z1)
        if s0 > 0: f(p, q, z0, z0+s0)
        if z0+s1 < z1: f(p, q, z0+s1, z1)
        c = q
    if c < e: f(c, e, z0, z1)
IN = {0: ('byss/byss_ghall_wall', 'rooftop/office_floor2'), 1: ('imperial/wall_1', 'imperial/floor'), 2: ('byss/byss_basicwall', 'imperial/floor'), 3: ('imperial/wall_set2_e', 'rooftop/office_floor1'), 4: ('rooftop/office_wall2', 'rooftop/office_floor_carpet2'), 5: ('byss/byss_ghall_wall', 'rooftop/office_floor2')}
WARM, COLDL, WHITE = '1 .76 .48', '.68 .82 1', '.86 .92 1'
def slab(k):
    z = FH*k; low = k-1; sx = -1 if low % 2 == 0 else 1; t = IN[k][1] if k < NF else 'rooftop/landing_pad'; c = 'imperial/ceiling'; p = lambda x0, x1, y0, y1: box(F, (x0, y0, z-16), (x1, y1, z), 'em/stone', t, c)
    p(-XM, XM, Y1, Y0-1); p(*sorted((-sx*XM, -sx*(480-1))), Y1, Y0-1); p(*sorted((sx*XM, sx*(480-1))), Y1, ST0); p(*sorted((sx*XM, sx*(480-1))), ST1, Y0-1)
def stairs_up(k):
    z = FH*k; sx = -1 if k % 2 == 0 else 1; x0, x1 = sorted((sx*(XM+16), sx*XI)); n = 26; d = (ST1-ST0)/n
    for i in range(n): box(F, (x0, ST0+i*d, max(z, z+(i+1)*8-40) if i > 4 else z), (x1, ST0+(i+1)*d, z+(i+1)*8), 'imperial/basic', 'imperial/floor')
    for q in (sx*(XM+18), sx*(XI-2)): beam((q, ST0-4, z+40), (q, ST1, z+FH+40), 1.6, 'imperial/beam_plain', 6)
    light(F, sx*388, (ST0+ST1)/2, z+190, 480, WHITE); light(F, sx*388, -1480, z+130, 330, WHITE)
for k in range(1, NF+1): slab(k)
for k in range(NF): stairs_up(k)
box(F, (-479, Y1+1, 0), (479, Y0-1, 1), 'rooftop/office_floor2')
# front, sides, back; windows: 1 and 2 are closed with glass, from 3 on they are open (invisible border keeps people in)
def front(k):
    z = FH*k
    if k == 0: return [(-64, 64, 0, 132), (-440, -350, 60, 150), (350, 440, 60, 150), (-270, -170, 50, 150), (170, 270, 50, 150)]
    if k in (1, 2): return [(x-22, x+22, 40, 160) for x in (-400, -240, -120, 0, 120, 240, 400)]
    return [(x0, x1, 20, 156) for x0, x1 in ((-446, -346), (-304, -164), (-140, -10), (10, 140), (164, 304), (346, 446))]
for k in range(NF):
    z = FH*k; wall(a, b, Y0-24, Y0, z, z+FH, 'em/house_a', front(k)); box(F, (a-4, Y0, z+FH-14), (b+4, Y0+7, z+FH), 'em/stone')
    for p, q, s0, s1 in front(k):
        if k == 0 and s0 == 0: continue
        for m in range(1, max(2, round((q-p)/60)) if k < 3 else 1): box(F, (p+(q-p)*m/max(2, round((q-p)/60))-1.5, Y0-14, z+s0), (p+(q-p)*m/max(2, round((q-p)/60))+1.5, Y0-10, z+s1), 'imperial/beam_plain')
        if k < 3: box(F, (p, Y0-13, z+s0), (q, Y0-11, z+s1), 'common/env_glass_security' if False else 'factory/env_glass')
        else: box(F, (p, Y0-6, z+s0), (q, Y0-2, z+s1), CLIP); box(F, (p-3, Y0-27, z+s0-4), (q+3, Y0+4, z+s0), 'em/stone')
    wall(a, a+24, Y1, Y0-24, z, z+FH, 'em/stone', along='y'); wall(b-24, b, Y1, Y0-24, z, z+FH, 'em/stone', along='y'); wall(a+24, b-24, Y1, Y1+24, z, z+FH, 'em/stone')
    # inner faces in the look of the floor
    t = IN[k][0]; h = z+FH-16
    wall(-XI, XI, YI-3, YI, z, h, t, front(k)); wall(-XI, XI, YJ, YJ+3, z, h, t)
    up = -1 if k % 2 == 0 else 1            # side of the stairs up; on the other side one arrives (not on the ground floor)
    for sx in (-1, 1):
        x0, x1 = sorted((sx*XM, sx*(XM+16))); goes = sx == up; holes = [(-1530, -1440, 0, 124)] if goes else [(-1050, -950, 0, 124)] if k else []
        wall(x0, x1, YJ+3, YI-3, z, h, t, holes, 'y')
        for p, q, _, s1 in holes:
            for y in (p, q): box(F, (min(sx*(XM-5), sx*(XM+21)), y-5, z), (max(sx*(XM-5), sx*(XM+21)), y+5, z+s1+8), 'imperial/beam_plain')
            box(F, (min(sx*(XM-5), sx*(XM+21)), p-5, z+s1), (max(sx*(XM-5), sx*(XM+21)), q+5, z+s1+10), 'imperial/beam_plain')
        x0, x1 = sorted((sx*(XM+16), sx*XI))
        if k and not goes: box(F, (x0, ST0-14, z), (x1, ST0, h), t)          # behind the hole of the stairs
        elif not goes: box(F, (x0, -1080, z), (x1, -1064, h), t)
    light(F, -up*388, -960, z+140, 360, WHITE)
    # the wall between the rooms: its door lies on the side of the arrival, so that one has to cross both rooms
    holes = {0: [(-250, -130, 0, 140), (130, 250, 0, 140)], 1: [(-280, -180, 0, 128), (30, 130, 0, 128)], 2: [(180, 280, 0, 128), (-60, 40, 0, 128)], 3: [(-290, -190, 0, 128)], 4: [(-20, 90, 0, 128), (200, 290, 0, 128)], 5: [(-260, -110, 0, 150), (110, 260, 0, 150)]}[k]
    wall(-XM, XM, YP-8, YP+8, z, h, t, holes)
    for p, q, _, s1 in holes:
        for x in (p, q): box(F, (x-5, YP-13, z), (x+5, YP+13, z+s1+8), 'imperial/beam_plain')
        box(F, (p-5, YP-13, z+s1), (q+5, YP+13, z+s1+10), 'imperial/beam_plain')
def lamp(x, y, k, i=230, c=WHITE, w=44, d=14):
    z = FH*(k+1)-16; box(F, (x-w, y-d, z-5), (x+w, y+d, z), 'imperial/beam_plain', None, 'kejim/lightpanel'); light(F, x, y, z-40, i*3.2, c)
def rm(m, x, y, k, a=0, s=1.0, clip=None, dz=0, **q): model(Frame(x, y, FH*k+dz), m, 0, 0, 0, a, s, clip, **q)
BX = {'imperial/crate_02': ((-17,-16,0),(16,17,45)), 'imperial/crate_01': ((-16,-15,0),(16,16,42)), 'imperial/crate_banded': ((-13,-12,0),(12,12,33)), 'imp_mine/crate': ((-22,-41,0),(22,40,54)), 'imperial/cargo_big': ((-23,-38,0),(21,37,92)), 'imperial/locker': ((-21,-42,0),(21,42,85)), 'imperial/bunk': ((-39,-64,0),(39,64,64)), 'imperial/control_panel': ((-21,-29,0),(19,29,54)), 'imperial/con1': ((-13,-16,0),(17,18,59)), 'imperial/projector': ((-56,-56,0),(56,56,35)), 'roof_top/storage_rack': ((-21,-42,0),(21,42,96)), 'nar_shaddar/reelosdesk': ((-24,-47,0),(25,45,40)), 'roof_top/office_chair': ((-15,-15,0),(15,15,40)), 'kejim/weaponsrack': ((-6,-16,0),(7,16,47)), 'nar_shaddar/table01': ((-21,-20,0),(20,20,44)), 'hoth/med_console': ((-28,-47,0),(28,46,65)), 'imperial/generator_big': ((-84,-85,0),(84,84,157)), 'imperial/antenna': ((-24,-24,0),(24,24,200)), 'roof_top/mech2': None, 'imperial/airpurifier': None, 'imperial/heater': ((-27,-26,0),(27,24,46)), 'imperial/chair': None, 'factory/vent': None}
def put(m, x, y, k, a=0, s=1.0): rm(m, x, y, k, a, s, BX.get(m))
def pillar(x, y, k, r=15, t='rooftop/office_supports'): z = FH*k; box(F, (x-r, y-r, z), (x+r, y+r, z+FH-16), t); box(F, (x-r-5, y-r-5, z), (x+r+5, y+r+5, z+12), 'imperial/beam_plain'); box(F, (x-r-5, y-r-5, z+FH-32), (x+r+5, y+r+5, z+FH-16), 'imperial/beam_plain')
def cloth(x, y, k, face=1, w=66, h=130): z = FH*k; y += 12*face; quad(F, (x-w/2*face, y, z+180-h), (x+w/2*face, y, z+180-h), (x+w/2*face, y, z+180), (x-w/2*face, y, z+180), 'em/banner')
# 0: the hall
for x in (-200, 200):
    for y in (-960, -1090): pillar(x, y, 0)
box(F, (-95, -1130, 0), (95, -1100, 42), 'byss/isd_trim' if False else 'rooftop/office_supports', 'rooftop/office_floor2'); box(F, (-100, -1135, 42), (100, -1095, 47), 'imperial/beam_plain'); put('roof_top/office_chair', 0, -1160, 0, 90)
for x in (-75, 0, 75): cloth(x, YP+10, 0, 1)
put('imperial/con1', -290, -1520, 0, 90); put('imp_mine/crate', 280, -1500, 0, 0); put('imperial/crate_02', 230, -1520, 0, 20); put('imperial/crate_01', 60, -1525, 0, 5); put('imperial/crate_02', 20, -1520, 0, 40)
for x in (-200, 0, 200): lamp(x, -1030, 0, 250, WARM)
for x in (-180, 160): lamp(x, -1380, 0, 210)
# 1: the store
for x, y, m, r in ((-150, -930, 'imp_mine/crate', 90), (-150, -1010, 'imperial/crate_02', 10), (-60, -950, 'imperial/cargo_big', 0), (60, -1090, 'imperial/crate_01', 30), (20, -1090, 'imperial/crate_02', 0), (180, -960, 'imp_mine/crate', 0), (180, -1050, 'imperial/crate_banded', 15), (270, -900, 'imperial/cargo_big', 90), (-250, -1330, 'imperial/crate_02', 0), (-205, -1340, 'imperial/crate_01', 25), (-60, -1380, 'imp_mine/crate', 0), (60, -1480, 'imperial/cargo_big', 0), (200, -1330, 'imp_mine/crate', 90), (-200, -1500, 'imperial/cargo_big', 90)): put(m, x, y, 1, r)
for y in (-1300, -1390): put('roof_top/storage_rack', -296, y, 1, 0)
for x, y in ((-180, -1010), (130, -1000), (-140, -1400), (180, -1430)): lamp(x, y, 1, 220, WHITE)
# 2: quarters of the guards
for x in (-130, -30, 70): put('imperial/bunk', x, -1485, 2, 0)
for x in (170, 262): put('imperial/locker', x, -1532, 2, 90)
put('nar_shaddar/table01', 60, -1000, 2); put('nar_shaddar/table01', -110, -1040, 2)
for x, y, r in ((20, -1000, 0), (104, -996, 180), (-150, -1044, 0), (-68, -1040, 180)): put('imperial/chair', x, y, 2, r)
pillar(-215, -1060, 2); pillar(180, -1080, 2); put('imperial/heater', -290, -900, 2); put('imperial/crate_02', 280, -1300, 2, 12)
for x, y in ((-180, -960), (120, -960), (-150, -1360), (180, -1390)): lamp(x, y, 2, 210, WARM)
# 3: the armoury with the rifle, first good view
for y in (-1270, -1320, -1370): put('kejim/weaponsrack', 306, y, 3, 180)
for x in (-60, 30): put('imperial/locker', x, -1532, 3, 90)
box(F, (90, -1450, FH*3), (210, -1386, FH*3+4), 'imperial/crate_panels', 'imperial/floor'); box(F, (86, -1454, FH*3+4), (214, -1382, FH*3+7), 'imperial/beam_plain'); light(F, 150, -1418, FH*3+100, 150, '1 .5 .4')
pillar(-90, -1040, 3); pillar(90, -1040, 3); put('imperial/crate_02', -20, -870, 3, 0); put('imperial/crate_01', 200, -1130, 3, 20); put('imp_mine/crate', 40, -1160, 3, 90)
for x, y, i in ((-190, -1010, 150), (180, -1010, 150), (-180, -1400, 210), (120, -1330, 190)): lamp(x, y, 3, i, COLDL)
# 4: rooms of the officers
put('nar_shaddar/reelosdesk', -200, -1080, 4, 90); put('roof_top/office_chair', -200, -1130, 4, 90); put('nar_shaddar/reelosdesk', 160, -1080, 4, 90); put('roof_top/office_chair', 160, -1130, 4, 90)
put('nar_shaddar/table01', -60, -1390, 4); put('imperial/chair', -104, -1390, 4, 0); put('imperial/chair', -16, -1390, 4, 180); put('roof_top/storage_rack', 100, -1532, 4, 90); put('roof_top/storage_rack', 200, -1532, 4, 90); put('nar_shaddar/plant', -290, -880, 4); put('nar_shaddar/plant', -290, -1240, 4)
cloth(-160, YP+10, 4); pillar(-20, -1020, 4, 13, 'rooftop/office_pillar')
for x, y, i in ((-190, -1040, 150), (170, -1040, 150), (-150, -1390, 210), (170, -1390, 200)): lamp(x, y, 4, i, WARM)
# 5: the command post
rm('imperial/projector', 0, -1040, 5, clip=((-56, -56, 0), (56, 56, 35))); quad(F, (-46, -1040, FH*5+52), (46, -1040, FH*5+52), (46, -1040, FH*5+112), (-46, -1040, FH*5+112), 'imperial/mapd1'); light(F, 0, -1040, FH*5+90, 130, '1 .4 .2')
for x in (-60, 0, 60): put('imperial/control_panel', x, -1520, 5, 90)
quad(F, (-110, YJ+4, FH*5+70), (110, YJ+4, FH*5+70), (110, YJ+4, FH*5+170), (-110, YJ+4, FH*5+170), 'imperial/control_panel1', (0, 2)); light(F, 0, -1480, FH*5+110, 130, '.4 .6 1')
for x in (-190, 190): pillar(x, -950, 5); pillar(x, -1340, 5); 
put('imperial/con1', -300, -1300, 5, 0); put('imperial/con1', 300, -1240, 5, 180); cloth(0, YP+10, 5, 1, 90, 150)
for x, y, i in ((-200, -1060, 140), (200, -1060, 140), (-190, -1450, 190), (190, -1450, 190)): lamp(x, y, 5, i, COLDL)
# roof
z = ROOF
for x0, x1, y0, y1 in ((a, b, Y0-16, Y0), (a, b, Y1, Y1+16), (a, a+16, Y1+16, Y0-16), (b-16, b, Y1+16, Y0-16)): box(F, (x0, y0, z), (x1, y1, z+38), 'em/stone'); box(F, (x0, y0, z+38), (x1, y1, z+500), CLIP)
wall(XM, XM+16, ST0-14, Y0-60, z, z+150, 'em/stone', [(-1050, -950, 0, 124)], 'y'); box(F, (XM+16, ST0-14, z), (b-16, ST0, z+150), 'em/stone'); box(F, (XM+16, Y0-76, z), (b-16, Y0-60, z+150), 'em/stone'); box(F, (XM-8, ST0-22, z+150), (b-10, Y0-52, z+162), 'em/stone', 'rooftop/roof_basewall' if False else 'em/stone'); light(F, 388, -960, z+130, 170, WARM); light(F, XM-30, -1000, z+110, 190, WARM)
PAD0 = Frame(-90, -1200, z); ring(PAD0, ngon(236, 28), ngon(222, 28), 0, 1.6, 'em/line')
for i in range(8): t = rad(i*45+22); light(PAD0, 214*cos(t), 214*sin(t), 30, 110, '1 .5 .3'); model(PAD0, 'desert/landing_light', 246*cos(t), 246*sin(t), 1, i*45)
for m, x, y, r in (('imperial/antenna', -430, -880, 0), ('imperial/antenna', 440, -1540, 0), ('imperial/airpurifier', 240, -1520, 0), ('imperial/crate_02', 270, -900, 10), ('imp_mine/crate', 215, -880, 90), ('imperial/crate_01', -420, -1500, 0), ('imp_mine/crate', -400, -1440, 0), ('factory/vent', 390, -1480, 0)): put(m, x, y, NF, r)
# in front of the door
for sx in (-1, 1):
    box(F, (min(sx*GAP, sx*(GAP+24)), -HW, 0), (max(sx*GAP, sx*(GAP+24)), -600, 176), 'em/stone'); box(F, (min(sx*74, sx*100), Y0, 0), (max(sx*74, sx*100), Y0+22, 170), 'em/stone'); light(F, sx*120, Y0+50, 130, 230, WARM); flag(sx*180, -1, 636, 104, 400, 14)
box(F, (-110, Y0, 140), (110, Y0+34, 158), 'em/stone'); box(F, (-GAP, -604, 0), (GAP, -600, 1200), CLIP); light(F, 0, Y0+90, 210, 260, COLDL)
quad(F, (a, Y0, -1200), (b, Y0, -1200), (b, Y0, -1), (a, Y0, -1), 'em/house_a_mir', (0, 1.9), (0, 2.3)); flag(-600, -1, 1150)
# the door closes for good behind the player (dv_parade.cpp fires em_shut)
bent('func_door', lambda: box(F, (-64, Y0-20, 134), (64, Y0-6, 266), 'imperial/e_door1'), targetname='em_shut', angle=-2, speed=170, lip=0, wait=-1, spawnflags=0, soundset='door_large1')
box(F, (-66, Y0-24, 266), (66, Y0-4, 268), 'imperial/beam_plain')
# houses behind, seen from the roof
for i, x in enumerate(range(-3000, 3001, 520)): w = R.uniform(400, 500); h = R.uniform(700, 2300) if abs(x) > 500 else R.uniform(500, 900); box(F, (x, -2560, 0), (x+w, R.uniform(-2100, -1960), h), R.choice(['em/house_a', 'em/house_b', 'em/house_c']), 'em/stone')
# --- people and things ---------------------------------------------------------------------------------------------------
def man(c, x, y, k, ang=0, **q):
    for r in range(0, 200, 10):
        for j in range(12 if r else 1):
            u, v = x+r*cos(j*pi/6), y+r*sin(j*pi/6)
            if not solid_at(u, v, FH*k+1, 20, 6, 70): return npc(c, u, v, ang, FH*k, **q)
    raise SystemExit('no place for %s at %d %d floor %d' % (c, x, y, k))
TRO = 'NPC_Stormtrooper'; W_ = dict(spawnscript='common/wander')
for k, x, y, r, w in ((0, -120, -1040, 80, 0), (0, 130, -1050, 100, 0), (0, -60, -1400, 60, 1), (1, 120, -1130, 180, 0), (1, -230, -1080, 200, 1), (1, 120, -1400, 90, 1), (2, -20, -930, 0, 0), (2, 130, -1050, 0, 1), (2, 20, -1380, 60, 0), (2, -240, -1370, 0, 1), (3, 0, -940, 90, 0), (3, 240, -960, 150, 0), (3, -100, -1400, 100, 1), (4, 230, -940, 0, 0), (4, -110, -960, 90, 1), (4, 20, -1300, 20, 1), (4, -240, -1440, 0, 0), (5, -120, -900, 90, 0), (5, 120, -1130, 200, 1), (5, -80, -1420, 90, 0), (5, 220, -1300, 90, 1), (6, -300, -950, 0, 1), (6, 180, -1420, 60, 0)): man(TRO, x, y, k, r, health=55, **(W_ if w else {}))
for k, x, y, r in ((2, 230, -1440, 120), (4, 60, -1470, 60), (5, 0, -960, 0), (6, -60, -1480, 60), (6, 180, -1180, 0)): man('NPC_HazardTrooper', x, y, k, r)          # heavy soldiers, one guards the way to each important place
for n, L_ in enumerate((((-180, -1020), (20, -1330)), ((-60, -1330), (100, -930), (230, -1290)), ((-180, -1020), (0, -1330), (120, -930)))):          # patrols that come for the stolen rifle: from below, from above, from below
    for x, y in L_: man(TRO, x, y, (2, 4, 2)[n], 0, health=55, targetname='em_patrol%d' % (n+1))
man('NPC_Imperial', -120, -1150, 4, 90); man('NPC_Imperial', 0, -1460, 5, 270)
for k, L_ in ((4, ((-60, -960), (100, -960), (-160, -1300))), (5, ((-60, -930), (60, -1460), (-240, -1440))), (6, ((-350, -1400), (200, -1300), (-350, -930), (0, -920), (260, -1080))), (2, ((-200, -960), (0, -1400), (240, -1450)))):          # they come with the alarm, but never on the floor of the player
    for x, y in L_: man(TRO, x, y, k, 0, health=55, targetname='em_alarm%d' % k)
ent('weapon_disruptor', F, (150, -1418, FH*3+25)); q = (-296, -1420, FH*3)
for x in (-24, 24): ent('ammo_powercell', F, (150+x*1.5, -1418, FH*3+25))
for x, y, k in ((286, -1450, 3), (286, -1480, 3), (-270, -1090, 4)): ent('ammo_powercell', F, (x, y, FH*k+18))
for x, y, k in ((-250, -900, 0), (250, -1440, 0), (-20, -1300, 1), (260, -1450, 2), (290, -1090, 2), (-270, -1460, 3), (290, -930, 4), (-290, -1160, 5), (290, -1500, 5), (250, -960, 6)): ent('ammo_blaster', F, (x, y, FH*k+18))
box(F, (-318, -1444, FH*3), (-274, -1396, FH*3+40), 'imperial/basic', 'imperial/floor'); ent('misc_shield_floor_unit', F, (-296, -1420, FH*3+42), angle=0)          # the only shield, like in the other levels
# --- walking network: every floor a grid, the stairs connect them -----------------------------------------------------------
NAV, links = [], {}
def free(x, y, k): return not solid_at(x, y, FH*k+1, 24, 8, 93)
def clear(p, q):
    n = int(math.dist(p[:2], q[:2])/10)+1; return all(not solid_at(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n, p[2]+1, 18, 8, 80) for i in range(n+1))
def add(x, y, z): NAV.append((x, y, z)); links[len(NAV)-1] = []; return len(NAV)-1
def join(i, j):
    if j in links[i] or i in links[j] or i == j: return
    if len(links[i]) >= 4: i, j = j, i
    if len(links[i]) < 4: links[i].append(j)
for k in range(NF+1):
    ids = []; up = -1 if k % 2 == 0 else 1; must = []
    if k < NF: must += [(up*380, -1484), (up*300, -1484)]
    if k: must += [(-up*388, -1000), (-up*290, -1000)]
    must += [((p+q)/2, y) for p, q in {0: [(-250, -130), (130, 250)], 1: [(-280, -180), (30, 130)], 2: [(180, 280), (-60, 40)], 3: [(-290, -190)], 4: [(-20, 90), (200, 290)], 5: [(-260, -110), (110, 260)], 6: []}[k] for y in (YP-50, YP+50)]
    for x, y in must:
        for d in range(0, 40, 6):
            c = [(x+u, y+v) for u in (-d, 0, d) for v in (-d, 0, d) if free(x+u, y+v, k)]
            if c: ids.append(add(*c[0], FH*k)); break
        else: raise SystemExit('way point blocked: floor %d at %d %d' % (k, x, y))
    for y in range(-1500, -860, 90):
        for x in range(-290 if k < NF else -420, 291, 95):
            u, v = x+R.uniform(-14, 14), y+R.uniform(-14, 14)
            if free(u, v, k) and all(math.dist((u, v), NAV[i][:2]) > 72 for i in ids): ids.append(add(u, v, FH*k))
    for i in ids:
        for _, j in sorted((math.dist(NAV[i][:2], NAV[j][:2]), j) for j in ids if j != i and math.dist(NAV[i][:2], NAV[j][:2]) < 190)[:7]:
            if clear(NAV[i], NAV[j]): join(i, j)
at = lambda x, y, k: min((i for i in range(len(NAV)) if NAV[i][2] == FH*k), key=lambda i: math.dist(NAV[i][:2], (x, y)))
for k in range(NF):
    sx = -1 if k % 2 == 0 else 1; last = at(sx*380, -1484, k)
    for y, z in ((ST0-24, FH*k), (ST0+100, FH*k+66), (ST0+210, FH*k+140), (ST1+26, FH*(k+1))): i = add(sx*396, y, z); links[i].append(last); last = i
    j = at(sx*388, -1000, k+1); links[last].append(j)
adj = {i: set() for i in links}
for i, l in links.items():
    for j in l: adj[i].add(j); adj[j].add(i)
seen, todo = {0}, [0]
while todo:
    for j in adj[todo.pop()]-seen: seen.add(j); todo.append(j)
print('walking network: %d of %d points connected; per floor' % (len(seen), len(NAV)), [sum(NAV[i][2] == FH*k for i in seen) for k in range(NF+1)])
if any(at(x, -1000, k) not in seen for k in range(1, NF+1) for x in ((388 if k % 2 == 0 else -388),)): raise SystemExit('stairs not connected')
for i in sorted(seen): x, y, z = NAV[i]; ent('waypoint', W0, (x, y, z+30), spawnflags=0, targetname='nav_%d' % i, **{('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d' % j for n, j in enumerate(links[i])})
cov = 0
for k in range(NF+1):
    got = []
    for _ in range(400):
        x, y = R.uniform(-300, 300), R.uniform(-1530, -870)
        if free(x, y, k) and any(solid_at(x+u, y+v, FH*k+1, 12, 10, 40) for u, v in ((34, 0), (-34, 0), (0, 34), (0, -34))) and all(math.dist((x, y), g) > 130 for g in got) and len(got) < 9: got.append((x, y)); ent('point_combat', W0, (x, y, FH*k+30)); cov += 1
print('cover points', cov)
bent('misc_weather_zone', lambda: box(F, (-L+64, -HW-780, -8), (L-64, HW+60, 3000), 'system/trigger')); box(F, (-L+80, -HW, 1), (L-80, HW, 2900), OUTS); box(F, (H0[0]+17, Y1+17, ROOF+170), (H0[1]-17, -HW, 2900), OUTS); box(F, (H0[0]+17, Y1+17, ROOF+1), (XM-10, Y0-17, ROOF+170), OUTS)
ent('fx_rain', F, (0, 0, 1500), spawnflags=4)
for x in (-2600, -900, 0, 900, 2600): ent('target_speaker', F, (x, 0, 120), noise='sound/ambience/em_march.wav', spawnflags=1, targetname='em_music')
for z in (120, 700, 1300): ent('target_speaker', F, (0, -HW+80, z), noise='sound/ambience/outdoor/rainy_lp.wav', spawnflags=1)
for k in range(7): ent('target_speaker', F, (0, -1208, 208*k+150), noise='sound/effects/mpalarm.wav', spawnflags=2, targetname='em_siren')
ent('target_level_change', F, (0, -700, 300), targetname='em_end', mapname='disconnect', spawnflags=2)
ent('info_player_start', F, (-350, -665, 30), angle=325)
save(sys.argv[1], dict(classname='worldspawn', message='Empire Day', _color='.8 .88 1', _minlight=44, gridsize='128 128 160', _foghull=SKY, fog='textures/em/haze', _blocksize='2048 2048 0'))
print(len(brushes), 'brushes', len(patches), 'patches', len(ents), 'entities')
