"""Generates village.map: the village and the Mon Mothma rescue mission. Usage: python3 make_village.py out.map [test]"""
import os
sys_path = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, sys_path)
from kit import *
TEST = len(sys.argv) > 2 and sys.argv[2] == 'test'
def prison(x, y, a):
    F = Frame(x, y, 0, a); w, d, h, th = 340, 300, 160, 18; block(F, w, d, 14); add_drift(F, w, d)
    hollow(F, w, d, h, th, 'plaster2', dict(s=[(-90, 26, 78, 112), (40, 64, -30, 110)], e=[(60, 26, 84, 114)], w=[(-60, 26, 78, 112)], n=[(-60, 26, 88, 114)]))
    box(F, (-w/2+th, -d/2+th, -30), (w/2-th, d/2-th, 2), 'dv/stone'); box(F, (-w/2, -d/2, h), (w/2, d/2, h+14), 'dv/plaster2', 'dv/adobe'); ring(F, rrect(w+10, d+10, 16), rrect(w-26, d-26, 8), h+14, h+38, 'dv/plaster2'); ring(F, rrect(w+18, d+18, 18), rrect(w-32, d-32, 6), h+38, h+44, 'dv/plaster')
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(F.at(sx*(w/2-4), sy*(d/2-4)), 34, 26, -40, h+48, 'dv/plaster2_round', 14); dome(F.at(sx*(w/2-4), sy*(d/2-4)), 28, 24, 'dv/plaster_round', 14, 4, z=h+48)
    cyl(F, 92, 90, h+12, h+30, 'dv/plaster2_round', 24, None, -30, 10); dome(F, 86, 56, 'dv/plaster_round', 24, 7, -30, 10, h+30)
    box(F, (0, -d/2-46, -20), (80, -d/2+th, 2), 'dv/stone')                                   # door step
    for s in (-1, 1): cyl(F, 12, 9, -30, 126, 'dv/plaster_round', 10, None, 40+s*44, -d/2-2)
    frustum(F, rrect(128, 34, 10, 3, 40, -d/2), rrect(114, 28, 10, 3, 40, -d/2), 114, 134, 'dv/plaster_round'); model(F, 'desert/wall_light', 116, -d/2-3, 88, -90, .7); light(F, 116, -d/2-28, 90, 70, '1 .4 .3')
    y0 = 18
    box(F, (-w/2+th, y0, 2), (-90, y0+14, h), 'dv/stone'); box(F, (-30, y0, 2), (w/2-th, y0+14, h), 'dv/stone'); box(F, (-90, y0, 106), (-30, y0+14, h), 'dv/stone')
    def bars():
        for z in (2, 52, 100): box(F, (-89, y0+4, z), (-31, y0+10, z+5), 'dv/metal')
        for i in range(7): box(F, (-88+i*9, y0+5, 2), (-85+i*9, y0+9, 104), 'dv/rust')
    bent('func_door', bars, angle=-2, speed=70, wait=-1, lip=2, spawnflags=32, targetname='cell_door', target='mothma_go', dmg=0)
    zone(F, (-115, -60, 0), (-5, 17, 110), 'trigger_multiple', targetname='cell_zone', target='cell_door', spawnflags=1, wait=2); ent('target_deactivate', F, (-60, 60, 60), targetname='mothma_go', target='cell_zone')
    def outer():
        y = -d/2; box(F, (8, y+6, 2), (72, y+12, 110), 'dv/dark'); quad(F, (9, y+5, 2), (71, y+5, 2), (71, y+5, 109), (9, y+5, 109), 'desert/mos_eisley_door'); quad(F, (71, y+13, 2), (9, y+13, 2), (9, y+13, 109), (71, y+13, 109), 'desert/mos_eisley_door')
    bent('func_door', outer, angle=-2, speed=110, wait=-1, lip=2, dmg=0)
    model(F, 'imperial/bunk_new', 90, 104, 22, 90, 1.0); box(F, (70, 82, 2), (112, 128, 22), 'dv/planks'); crate(F, -130, -100, 2, 10); crate(F, 120, -110, 2, 30, 'imperial/crate_banded'); model(F, 'nar_shaddar/table01', 110, -20, 2, 0); model(F, 'imperial/chair', 75, -20, 2, 0); model(F, 'desert/switch_locked', -20, y0-1, 60, -90)
    light(F, 20, -70, 130, 190, '1 .72 .45'); light(F, -40, 90, 130, 170, '.75 .85 1'); quad(F, (-20, y0-1, 70), (40, y0-1, 70), (40, y0-1, 100), (-20, y0-1, 100), 'desert/panel_monitor_on')
    return F
# --- the village -------------------------------------------------------------
plaza()
CA = cantina(-60, 690, 2)
TW = tower(640, 470, -8)
house(-690, 170, 330, 300, 168, 8, 'plaster', (('e', -30, 0),), (('e', 80, 66, 1), ('s', -60, 66), ('s', 70, 66, 1)), pip=('s', 120), awn=('e', -30, 130, 90, 'dv/cloth_red'), stair=('n', 132, -1), vig='es')
dome_hut(-610, -330, 150, 96, 60); dome_hut(-835, -450, 118, 84, 20, 'plaster2'); dome_hut(-690, -585, 96, 74, 100, 'plaster')
house(500, -430, 380, 290, 176, -6, 'plaster2', (('n', 60, 0), ('w', 0, 0)), (('n', -90, 72, 1), ('w', 90, 72)), awn=('n', 60, 150, 96, 'dv/cloth_blue'), stair=('s', 60, -1), pip=('e', 60), tier=(170, 150, 104, 90, 40), vig='nw')
house(-270, -880, 310, 270, 150, 4, 'plaster', (('e', 0, 0),), (('e', 90, 60, 1), ('n', -70, 60), ('n', 60, 60, 1)), dm=(96, 62, 0, 0), pip=('n', 110), vig='en')
house(330, -910, 330, 280, 188, -4, 'adobe', (('w', 10, 0),), (('w', -90, 74, 1), ('n', 0, 74), ('w', 100, 74)), awn=('w', 10, 120, 80, 'dv/cloth_green'), tier=(180, 160, 92, 40, 20), pip=('n', -110), vig='wn')
house(960, -60, 340, 430, 200, 3, 'plaster', (('w', 40, 1),), (('w', -110, 86, 1), ('s', 0, 86), ('w', 160, 86)), pip=('w', -170), kit=5, vig='ws')
house(1080, 560, 300, 340, 160, -10, 'plaster2', (('s', 0, 0),), (('s', 90, 64), ('w', -40, 64, 1), ('w', 80, 64)), dm=(100, 66, 0, -20), awn=('s', 0, 130, 84, 'dv/cloth_ochre'), vig='sw')
house(-1090, 60, 290, 380, 196, 0, 'adobe', (('e', 30, 0),), (('e', -80, 80, 1), ('e', 120, 80), ('s', 0, 80)), tier=(180, 190, 100, -20, 40), pip=('e', -140), vig='es')
PRISON = prison(-760, 660, -14)
house(330, 1080, 380, 250, 172, 6, 'plaster', (('s', -40, 0),), (('s', 80, 68, 1), ('w', 0, 68), ('s', -130, 68)), kit=4, pip=('s', 150), vig='sw')
house(-520, 1130, 320, 260, 204, -5, 'plaster', (('s', 0, 0),), (('s', 100, 88, 1), ('s', -100, 88), ('e', 0, 88, 1)), vig='se', kit=3)
house(900, -900, 330, 300, 164, 14, 'plaster', (('n', 0, 0),), (('n', -100, 66, 1), ('w', 0, 66)), dm=(92, 60, 20, 0), vig='nw')
dome_hut(820, 1010, 130, 92, -30); dome_hut(-1130, -560, 128, 88, 75, 'plaster2'); dome_hut(700, -760, 84, 70, -60, 'plaster2')
# walls with a south gate, an east gate to the pad and a broken gap in the north-west
gate(0, -1330, 0); gate(1440, 90, 90)
wall_run([(-150, -1335), (-520, -1300), (-900, -1130), (-1240, -860), (-1400, -480), (-1420, -40), (-1380, 380), (-1220, 720)]); wall_run([(-900, 1090), (-780, 1310), (-420, 1420), (40, 1430), (480, 1390), (900, 1270), (1230, 960), (1420, 560), (1445, 240)]); wall_run([(1445, -60), (1420, -420), (1290, -800), (1080, -1110), (680, -1290), (150, -1335)])
rubble(-1130, 860, 22, 120); rubble(-980, 1000, 18, 90); rocks(-1240, 960, 4)
# market west of the plaza and down the south street
for i, (x, y, a, t) in enumerate([(-262, 318, 32, 'red'), (-430, 60, 90, 'blue'), (-385, -190, 122, 'ochre'), (150, -560, -90, 'red'), (150, -730, -92, 'green'), (-120, -620, 90, 'blue'), (-105, -1060, 88, 'ochre'), (330, 330, -42, 'green'), (420, 60, -88, 'plain')]): stall(x, y, a, 'dv/cloth_'+t, i % 3)
for x, y, n in ((-1180, 560, 4), (250, 690, 5), (760, 130, 5), (760, -230, 4), (1330, 760, 3), (-880, -120, 5), (-420, -720, 4), (90, -1130, 4), (1300, 360, 4), (1180, -330, 4), (-250, 1000, 5), (600, 830, 4), (-1010, 380, 4), (130, -300, 3), (-240, -430, 4), (1090, -620, 5), (520, -1120, 4), (-560, 900, 3)): pile(W0, x, y, n)
for x, y in ((700, 30), (-180, 440), (300, -640), (-540, -80), (-450, -480), (950, 330), (-930, -260), (60, 1130), (-640, 940), (-60, -780), (860, -560)):
    for k in range(R.randint(3, 6)): px, py = x+R.uniform(-34, 34), y+R.uniform(-34, 34); loose_pot(px, py, R.uniform(.7, 1.25))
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
shell((-E, -E, BOT-16), (E, E, BOT), CAULK); shell((-E, -E, TOP), (E, E, TOP+16), SKY)
for a, b in (((-E-16, -E, BOT), (-E, E, TOP)), ((E, -E, BOT), (E+16, E, TOP)), ((-E, -E-16, BOT), (E, -E, TOP)), ((-E, E, BOT), (E, E+16, TOP))): shell(a, b, SKY)
ring(W0, ngon(2920, 24), ngon(2880, 24), BOT, TOP-100, CLIP)
# --- people and sound ---------------------------------------------------------
WAND = dict(spawnscript='common/wander'); CIV = dict(spawnscript='dv/civil'); CIVW = dict(spawnscript='dv/civil_wander')
for i, (x, y, a) in enumerate([(60, -480, 270), (-20, -500, 270), (250, 200, 200), (-250, -260, 40), (720, 240, 180), (-560, 420, 300), (560, 750, 220), (-900, 330, 0), (1250, 60, 90), (840, -470, 180), (-420, -980, 0), (100, 980, 270)]): npc('NPC_Stormtrooper', x, y, a, spawnflags=1 if i in (2, 8) else 0, **WAND)
for x, y, a in ((60, -1240, 270), (-60, -1240, 270)): npc('NPC_Stormtrooper', x, y, a)
for x, y in ((-470, -30), (-300, 250), (700, 0), (20, -640), (-520, 330)): npc('NPC_Jawa', x, y, R.randint(0, 359), **CIVW)
npc('NPC_Droid_Gonk', -160, -300, 40, **CIVW); npc('NPC_Droid_R2D2', 180, 420, 200, **CIVW); npc('NPC_Droid_R5D2', 640, -40, 100, **CIV)
# the commander carries the key to the cell
npc('NPC_Imperial', 210, -190, 120, spawnflags=2 + (32 if TEST else 0), message='goodie', NPC_targetname='commander', health=60, **({} if TEST else WAND))
# snipers and look-outs on the roofs
for (F, h), x, y, a, c, fl in (((Frame(-60, 690, 0, 2), 186), 110, -160, 270, 'NPC_Rodian', 0), ((Frame(330, -910, 0, -4), 188), -120, 95, 130, 'NPC_Rodian', 0), ((Frame(-520, 1130, 0, -5), 204), 20, -90, 270, 'NPC_Rodian', 0), ((Frame(-690, 170, 0, 8), 168), 100, -80, 330, 'NPC_Stormtrooper', 0), ((Frame(640, 470, 0, -8), 448), -40, -60, 230, 'NPC_Stormtrooper', 1)):
    q = on(F, x, y); npc(c, q[0], q[1], a, h, spawnflags=fl)
for x, y, a in ((1560, -1180, 140), (-1650, 1180, 320)): npc('NPC_Tusken', x, y, a, spawnflags=1)
# landing pad guards
for x, y, a in ((1640, 260, 180), (1640, -40, 180), (1960, -390, 250)): npc('NPC_Stormtrooper', x, y, a, 14)
npc('NPC_HazardTrooper', 1740, 330, 200, 14); npc('NPC_HazardTrooper', 1740, -170, 160, 14)
# friends and traders
q = on(CA, 130, 20); npc_type('dv_dougal', q[0], q[1], 200, 3, spawnflags=32, NPC_targetname='dougal', **CIV)
q = on(CA, -90, 72); npc('NPC_Bartender', q[0], q[1], 270, 3, spawnflags=32, **CIV)
for i in (0, 1, 3, 5, 7): F, _ = STALLS[i]; q = on(F, 0, 18); npc('NPC_Merchant', q[0], q[1], F.a - 90, spawnflags=32, **CIV)
# --- the mission ---------------------------------------------------------------
MOTHMA = 'dv_mothma'
q = on(PRISON, -60, 92); npc_type(MOTHMA, q[0], q[1], PRISON.a - 90, 3, NPC_targetname='mothma', health=300, NPC_target='mothma_dead', spawnscript='dv/mothma_wait')
q = on(PRISON, 100, -40); npc('NPC_Stormtrooper', q[0], q[1], PRISON.a + 200, 3)
zone(W0, (-160, -1900, -60), (160, -1700, 160), targetname='intro_zone', target='intro', spawnflags=1, delay=1); say('intro', 'Mon Mothma is held in the village.\nAsk Old Dougal in the cantina where she is.', 0, -1700)
zone(CA, (40, -90, 0), (220, 110, 120), 'trigger_multiple', target='dougal_says', spawnflags=1, wait=25); say('dougal_says', 'Dougal: The lady is in the domed house in the north-west.\nThe Imperial commander at the plaza has the key.')
ent('target_scriptrunner', W0, (-760, 660, 60), targetname='mothma_go', Usescript='dv/mothma_follow'); say('mothma_go', 'Mon Mothma: Let us get out of here!\nChewbacca is on his way with the Falcon.'); ent('target_autosave', W0, (-760, 700, 60), targetname='mothma_go')
ent('target_speaker', W0, (0, 0, 300), targetname='alarm', noise='sound/effects/mpalarm.wav', spawnflags=2 + 4); ent('target_relay', W0, (0, 0, 320), targetname='mothma_go', target='alarm'); ent('target_delay', W0, (0, 0, 340), targetname='mothma_go', target='alarm', wait=14)
for x, y in ((1180, 300), (1200, -150)): npc('NPC_RocketTrooper', x, y, 180, targetname='mothma_go', spawnscript='dv/hunt')
for x, y, a in ((1130, 60, 180), (1130, 130, 180), (-300, 930, 200), (-420, 760, 180), (-960, 560, 20)): npc('NPC_Stormtrooper', x, y, a, targetname='mothma_go', spawnscript='dv/hunt')
npc('NPC_Chewbacca', 1700, 100, 180, 14, targetname='falcon_down')
ent('target_activate', W0, (1200, 90, 60), targetname='mothma_go', target='boba_zone'); ent('target_activate', W0, (1200, 120, 60), targetname='falcon_down', target='mothma_zone')
zone(W0, (1080, -60, -20), (1330, 240, 200), targetname='boba_zone', target='boba_go', spawnflags=1+128); npc('NPC_BobaFett', 1560, 430, 200, 14, targetname='boba_go', health=220, spawnscript='dv/hunt'); say('boba_go', 'Boba Fett!')
zone(W0, (1600, -120, 0), (1960, 330, 160), targetname='mothma_zone', target='mothma_aboard', NPC_targetname='mothma', spawnflags=16+128); ent('target_activate', W0, (1700, 90, 60), targetname='mothma_aboard', target='win_zone')
zone(W0, (1540, -200, 0), (2100, 420, 160), targetname='win_zone', target='win', spawnflags=1+128); say('win', 'Mon Mothma is safe aboard the Falcon.\nWell done!'); ent('target_delay', W0, (1700, 120, 60), targetname='win', target='ending', wait=10); ent('target_level_change', W0, (1700, 150, 60), targetname='ending', mapname='village_end', spawnflags=2)
ent('target_delay', W0, (-700, 700, 60), targetname='mothma_dead', target='retry', wait=4); ent('target_level_change', W0, (-700, 720, 60), targetname='retry', mapname='village', spawnflags=2)
# --- things to shoot and use ---------------------------------------------------
for x, y in ((150, -330), (-210, 270), (250, 250), (-500, -110), (40, -690), (-20, -930), (800, 90), (760, 640), (1230, -90), (-840, 380), (570, -190), (-330, 900), (900, -640), (-960, -60)):
    if not inside(x, y, 26): ent('misc_exploding_crate', W0, (x, y, height(x, y)), splashRadius=170, splashDamage=90, health=15, angle=R.randint(0, 359)); block(Frame(x, y), 48, 48)
for x, y in ((1660, 330), (1640, -130), (2060, 420), (1900, -330)): ent('misc_exploding_crate', W0, (x, y, 10), splashRadius=190, splashDamage=110, health=15)
for x, y in ((735, 40), (745, 55), (760, -250), (775, -240), (-1010, 300), (610, 700)): ent('misc_gas_tank', W0, (x, y, height(x, y)+1), splashRadius=110, splashDamage=60)
q = TW.p((20, 72, 2)); ent('misc_ammo_floor_unit', W0, q, angle=262); q = TW.p((-40, 72, 2)); ent('misc_shield_floor_unit', W0, q, angle=262)
ent('info_player_start', W0, (0, -1760, height(0, -1760)+34), angle=90)
for c, x, y in (('weapon_disruptor', -60, -1640), ('ammo_powercell', -90, -1640), ('ammo_powercell', -110, -1620), ('weapon_blaster', 60, -1640), ('ammo_blaster', 90, -1640), ('ammo_blaster', 110, -1620), ('item_medpak_instant', 300, -300), ('item_shield_sm_instant', -240, 470), ('ammo_powercell', 440, 600)): ent(c, W0, (x, y, height(x, y)+16))
def settle(e):
    """move people, pickups and crates out of walls to the nearest free spot"""
    c = e['classname']; kind = 'npc' if c.startswith(('NPC', 'info')) else 'crate' if c.startswith('misc_exploding') else 'item'
    x, y, z = map(int, e['origin'].split()); lift, hw, up, tall = dict(npc=(30, 17, 12, 66), crate=(0, 25, 8, 62), item=(16, 15, 6, 26))[kind]
    f = z-lift; outdoor = abs(f-floor_at(x, y)) < 14
    ok = lambda u, v: not solid_at(u, v, floor_at(u, v) if outdoor else f, hw, up, tall)
    if ok(x, y): return 0
    for r in range(10, 260, 10):
        for k in range(24):
            u, v = x+r*cos(k*pi/12), y+r*sin(k*pi/12)
            if ok(u, v): e['origin'] = '%d %d %d' % (u, v, (floor_at(u, v) if outdoor else f)+lift); return 1
    print('  no free spot for', e.get('NPC_type', c), (x, y, z)); return 0
PICK = ('NPC_', 'item_', 'weapon_', 'ammo_', 'info_player')
moved = sum(settle(e) for e in ents if e['classname'].startswith('misc_exploding'))
for e in ents:                                              # loose objects are obstacles too
    if e['classname'] in ('misc_exploding_crate', 'misc_gas_tank', 'misc_ammo_floor_unit', 'misc_shield_floor_unit') or (e['classname'] in ('NPC_Merchant', 'NPC_Bartender')):
        x, y, z = map(int, e['origin'].split()); w = dict(misc_exploding_crate=24, misc_gas_tank=6).get(e['classname'], 16); z -= 30 if e['classname'][0] == 'N' else 0
        if e['classname'][0] == 'N': continue
        add_solid([((1, 0, 0), x+w), ((-1, 0, 0), w-x), ((0, 1, 0), y+w), ((0, -1, 0), w-y), ((0, 0, 1), z+62), ((0, 0, -1), -z)], [(x-w, y-w, z), (x+w, y+w, z+62)])
moved += sum(settle(e) for e in ents if e['classname'].startswith(PICK))
print('moved out of walls:', moved)
NAV = []
def indoors(x, y): return any(abs((x-F.x)*F.c+(y-F.y)*F.s) < w/2+30 and abs(-(x-F.x)*F.s+(y-F.y)*F.c) < d/2+30 for F, w, d in FLOORS)
def node_ok(x, y): return not indoors(x, y) and not solid_at(x, y, floor_at(x, y), 20.6, 18, 93)
for x in range(-1330, 1331, 105):
    for y in range(-1270, 1331, 105):
        px, py = x+R.uniform(-20, 20), y+R.uniform(-20, 20)
        if math.hypot(px, py) < 1330 and node_ok(px, py): NAV.append((px, py))
NAV += [(0, y) for y in range(-1160, -1900, -110)] + [(x, 90) for x in (1230, 1340, 1540)]
def clear(a, b):
    n = int(math.dist(a[:2], b[:2])/12)+1
    return not any(solid_at(x, y, floor_at(x, y)) for x, y in ((a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(n+1)))
links, deg = {}, {}
for i, a in enumerate(NAV):
    near = sorted((math.dist(a, b), j) for j, b in enumerate(NAV) if j != i and math.dist(a, b) < 260 and i not in links.get(j, []) and clear(a, b))
    links[i] = [j for _, j in near[:4]]
    for j in links[i]: deg[i] = deg.get(i, 0)+1; deg[j] = deg.get(j, 0)+1
MANUAL = []
def chain(*pts, start=None):
    prev = start
    for p in pts:
        NAV.append(p); i = len(NAV)-1; links[i] = []; 
        if prev is not None: links[i].append(prev); deg[i] = deg.get(i, 0)+1; deg[prev] = deg.get(prev, 0)+1
        prev = i
    return prev
def nearest(x, y): return min(range(len(NAV)), key=lambda i: math.dist(NAV[i][:2], (x, y)) + (0 if len(NAV[i]) == 2 else 9999))
pp = lambda x, y: (*on(PRISON, x, y), 3)
a = on(PRISON, 40, -215); chain((a[0], a[1]), pp(40, -172), pp(40, -110), pp(-60, -34), pp(-60, 66), start=nearest(*a))
cc = lambda x, y: (*on(CA, x, y), 3); a = on(CA, 0, -270); chain((a[0], a[1]), cc(0, -205), cc(20, -130), cc(130, -30), start=nearest(*a))
gate_i = min(range(len(NAV)), key=lambda i: math.dist(NAV[i][:2], (1540, 90))); chain((1610, 100, 12), (1690, 100, 12), (1700, 230, 12), start=gate_i)
nw = len(NAV)
def groups():
    adj = {i: set() for i in range(len(NAV))}; out = []
    for i, l in links.items():
        for j in l: adj[i].add(j); adj[j].add(i)
    left = set(adj)
    while left:
        s = min(left); seen, todo = {s}, [s]
        while todo:
            for j in adj[todo.pop()]:
                if j not in seen: seen.add(j); todo.append(j)
        out.append(seen); left -= seen
    return sorted(out, key=len, reverse=True)
STEP = 12; free = {}
def walk_ok(c):
    if c not in free: x, y = c[0]*STEP, c[1]*STEP; free[c] = abs(x) < 1900 and abs(y) < 1900 and node_ok(x, y)
    return free[c]
def sees(a, b, g=18): return clear(a, b)
def bridge(small, big):
    """find a real walking route between two groups on a fine grid and add way points along it"""
    from collections import deque
    cell_of = lambda i: (round(NAV[i][0]/STEP), round(NAV[i][1]/STEP)); goal = {cell_of(i): i for i in big if len(NAV[i]) == 2}; prev = {}; dq = deque()
    for i in small:
        if len(NAV[i]) == 2: c = cell_of(i); prev[c] = None; dq.append(c)
    begin = {cell_of(i): i for i in small if len(NAV[i]) == 2}
    while dq:
        c = dq.popleft()
        if c in goal:
            path = [c]
            while prev[path[-1]] is not None: path.append(prev[path[-1]])
            pts = [(u*STEP, v*STEP) for u, v in path]; last = goal[path[0]]; k = 0; P0 = NAV[last][:2]
            while k < len(pts)-1:
                m = max((n for n in range(k+1, len(pts)) if math.dist(P0, pts[n]) < 240 and sees(P0, pts[n])), default=k+1); k = m
                if k == len(pts)-1: break
                NAV.append(pts[k]); i = len(NAV)-1; links[i] = [last]; deg[i] = deg.get(i, 0)+1; deg[last] = deg.get(last, 0)+1; last = i; P0 = pts[k]
            e = begin[path[-1]]; src, dst = (e, last) if len(links[e]) < 4 else (last, e); links[src].append(dst); deg[e] = deg.get(e, 0)+1; deg[last] = deg.get(last, 0)+1; return True
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0]+d[0], c[1]+d[1])
            if n not in prev and walk_ok(n): prev[n] = c; dq.append(n)
    return False
stuck = 0
while True:
    g = groups()
    if len(g) <= 1+stuck: break
    if not bridge(g[1+stuck], set().union(*(x for k, x in enumerate(g) if k != 1+stuck))): stuck += 1; print('  isolated:', [tuple(int(v) for v in NAV[i][:2]) for i in list(g[stuck])[:3]])
# shortcuts: where two points are close but the network makes a long detour, add the real short way
import heapq
def graph():
    adj = {i: {} for i in range(len(NAV))}
    for i, l in links.items():
        for j in l: d = math.dist(NAV[i][:2], NAV[j][:2]); adj[i][j] = d; adj[j][i] = d
    return adj
def netdist(adj, s, limit):
    D = {s: 0}; h = [(0, s)]
    while h:
        d, i = heapq.heappop(h)
        if d > D[i] or d > limit: continue
        for j, w in adj[i].items():
            if d+w < D.get(j, 1e9): D[j] = d+w; heapq.heappush(h, (d+w, j))
    return D
def short_way(a, b, limit):
    A = (round(a[0]/24), round(a[1]/24)); B = (round(b[0]/24), round(b[1]/24)); D = {A: 0}; P = {}; h = [(0, A)]
    while h:
        d, c = heapq.heappop(h)
        if c == B:
            r = [c]
            while r[-1] != A: r.append(P[r[-1]])
            return [(u*24, v*24) for u, v in r[::-1]]
        if d*24 > limit: return None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (c[0]+dx, c[1]+dy); e = d+math.hypot(dx, dy)
                if (dx or dy) and e < D.get(n, 1e9) and (n == B or node_ok(n[0]*24, n[1]*24)): D[n] = e; P[n] = c; heapq.heappush(h, (e, n))
added = 0
for i in range(len(NAV)):
    if len(NAV[i]) != 2 or len(NAV) > 330: continue
    D = netdist(graph(), i, 1500)
    for j in sorted((j for j in range(len(NAV)) if j != i and len(NAV[j]) == 2 and math.dist(NAV[i], NAV[j]) < 420), key=lambda j: math.dist(NAV[i], NAV[j])):
        e = math.dist(NAV[i], NAV[j])
        if D.get(j, 1e9) > 2.2*e+160:
            r = short_way(NAV[i], NAV[j], 1.5*e+60)
            if not r: continue
            last, P0, k = i, NAV[i], 0
            while True:
                if sees(P0, NAV[j], 15) and math.dist(P0, NAV[j]) < 240: 
                    src, dst = (last, j) if len(links[last]) < 4 else (j, last)
                    if len(links[src]) < 4: links[src].append(dst); deg[last] = deg.get(last, 0)+1; deg[j] = deg.get(j, 0)+1
                    break
                k = max((n for n in range(k+1, len(r)) if math.dist(P0, r[n]) < 200 and sees(P0, r[n], 15)), default=k+1)
                if k >= len(r): break
                NAV.append(r[k]); n = len(NAV)-1; links[n] = [last]; deg[n] = 1; last = n; P0 = r[k]
            added += 1; D = netdist(graph(), i, 1500)
print('shortcuts added', added)
nw = len(NAV); comp = groups()[0]; near_to = lambda q: min(range(nw), key=lambda i: math.dist(NAV[i][:2], q))
print('walking network: %d of %d points connected | cell %s, cantina %s, south gate %s, falcon %s' % (len(comp), nw, *(near_to(q) in comp for q in (on(PRISON, -60, 66), on(CA, 130, -30), (0, -1700), (1700, 230)))))
for i, (px, py, *pz) in enumerate(NAV):
    k = {('target' if n == 0 else 'target%d' % (n+1)): 'nav_%d' % j for n, j in enumerate(links[i])}
    ent('waypoint', W0, (px, py, (pz[0] if pz else floor_at(px, py))+27), spawnflags=0, targetname='nav_%d' % i, **k)
cand, cover = [], 0
for bx, by, c, s, hw, hd in blocks:
    for u, v in ((-hw-34, -hd+20), (-hw-34, hd-20), (hw+34, -hd+20), (hw+34, hd-20), (-hw+20, -hd-34), (hw-20, -hd-34), (-hw+20, hd+34), (hw-20, hd+34)): cand.append((bx+u*c-v*s, by+u*s+v*c))
R.shuffle(cand); picked = []
for x, y in cand:
    if len(picked) < 90 and math.hypot(x, y) < 1330 and node_ok(x, y) and any(clear((x, y), q[:2]) for q in NAV if len(q) == 2 and math.dist((x, y), q) < 260) and all(math.dist((x, y), p) > 125 for p in picked): picked.append((x, y))
for x, y in picked: ent('point_combat', W0, (x, y, floor_at(x, y)+27)); cover += 1
print('waypoint links', sum(map(len, links.values())), 'unlinked', sum(1 for i in range(nw) if not deg.get(i)))
for x, y, r in ((0, -1500, 0), (0, 200, 0), (-500, -200, 0), (600, 100, 0), (-300, 1000, 0), (900, -600, 0), (-1000, 900, 0), (1700, 300, 0), (-1700, -300, 0), (200, -1900, 0), (1200, -1500, 0), (-900, -1500, 0)): ent('fx_runner', W0, (x, y, height(x, y)+6), fxFile='dv/drift', delay=900, random=400)
for x, y in ((0, -1500), (-900, 700), (900, 700), (0, 200), (1900, 100), (-1700, -400)): ent('target_speaker', W0, (x, y, 200), noise='sound/ambience/outdoor/desert%d_lp.wav' % R.randint(1, 3), spawnflags=1)
world = dict(classname='worldspawn', message='Desert Village', _keepLights=1, gridsize='96 96 128', _color='1 .86 .70', _minlight=8, _lightmapscale=1, music='music/t1_sour/dealsour_explore.mp3', _foghull='dv/sky', fog='textures/dv/haze', _blocksize='1024 1024 0')
save(sys.argv[1], world)
print(len(brushes), 'brushes', len(patches), 'patches', len(ents), 'entities', nw, 'waypoints', cover, 'cover points')
