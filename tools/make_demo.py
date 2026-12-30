"""Generates demo.map, a row of rooms in which Nara Rafferty trains (from north to south, user, 2026-12-29).
Room 1: the stage with good light, a mirror on the west wall, a corner in the rain, no weapons but the saber. Room 2: a blaster, simple soldiers, the power to heal, a red plate in the floor that brings three more soldiers.
Room 3: heavy weapons, heavy soldiers and rocket troopers, the power to protect, a plate that brings two more. Nobody but the player can pass the doors (system/blocknpc), and nobody hears through them (DM_OtherRoom).
The camera, the movements, the powers and the hints are in dv_demo.cpp (ROOM2 and ROOM3 there are the walls between the rooms).
Usage: python3 make_demo.py out.map"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
kit.scale = lambda t: .5 if t.startswith('em/') else .25
light_ = light; light = lambda F, x, y, z, i, c: light_(F, x, y, z, int(i*3.2), c)
F = W0; ST, FL, ME, SKY, OUTS = 'dv/stone', 'dv/cobble', 'dv/metal', 'em/sky', 'em/outside'; X, Y0, Y1, H = 700, -420, 700, 480; S0, S1 = -1452, Y0-32; T0, T1 = -2484, S0-32; DW, DH = 64, 132; RX, RY = 220, 180          # rain: x > RX and y > RY
E, ES, EW = 1100, 2700, 2300
for a, b in (((-EW, -ES, 1300), (E, E, 1316)), ((-EW-16, -ES, -300), (-EW, E, 1300)), ((E, -ES, -300), (E+16, E, 1300)), ((-EW, -ES-16, -300), (E, -ES, 1300)), ((-EW, E, -300), (E, E+16, 1300))): shell(a, b, SKY)
shell((-EW, -ES, -316), (E, E, -300), CAULK)
box(F, (-X-32, Y0-32, -24), (X+32, Y1+32, 0), ST, ST)
MY, MH = 250, 270          # the mirror: half its width, its upper edge
for a, b in (((Y0-32, 0), (-MY, H)), ((MY, 0), (Y1+32, H)), ((-MY, 0), (MY, 8)), ((-MY, MH), (MY, H))): box(F, (-X-32,)+a, (-X,)+b, ST)          # the west wall, open behind the mirror
[box(F, a, b, ST) for a, b in (((-X, Y0-32, 0), (-DW, Y0, H)), ((DW, Y0-32, 0), (X, Y0, H)), ((-DW, Y0-32, DH), (DW, Y0, H)))]; box(F, (X, Y0-32, 0), (X+32, RY, H), ST); box(F, (X, RY, 0), (X+32, Y1+32, 300), ST); box(F, (-X, Y1, 0), (RX, Y1+32, H), ST); box(F, (RX, Y1, 0), (X, Y1+32, 300), ST)
box(F, (-X-32, Y0-32, H), (RX, Y1+32, H+24), ST); box(F, (RX, Y0-32, H), (X+32, RY, H+24), ST)
for x in range(-600, 201, 200): box(F, (x-10, Y0, H-34), (x+10, Y1, H), ME)          # beams
for y in range(-300, 701, 200):          # pillars of the walls
    if abs(y) > MY+30: box(F, (-X, y-22, 0), (-X+20, y+22, H-34), ST)
    if y < RY: box(F, (X-20, y-22, 0), (X, y+22, H-34), ST)
for x in (RX, X-6): cyl(Frame(x, RY), 20, 20, 0, H, ST, 14)
cyl(Frame(RX, Y1-30), 20, 20, 0, H, ST, 14)
cyl(F, 176, 176, 0, 7, ST, 36, ST); cyl(F, 150, 150, 7, 14, 'dv/plaster2', 36, 'dv/plaster2'); cyl(F, 156, 156, 7, 10, 'em/red', 36)
for x in (-250, 0, 250): patch(F, [[(x-90+45*i, Y1-16-(i%2)*8, 440-390*j/6, i/4, j/6) for j in range(7)] for i in range(5)], 'dv/cloth_ochre') if x < RX else None
# the mirror on the west wall, with a frame. The engine draws one mirror at a time
quad_ = lambda t: hull(F, [([(-X, -MY, 8), (-X, MY, 8), (-X, MY, MH), (-X, -MY, MH)], CAULK), ([(-X+4, MY, 8), (-X+4, -MY, 8), (-X+4, -MY, MH), (-X+4, MY, MH)], t), ([(-X, -MY, 8), (-X+4, -MY, 8), (-X+4, MY, 8), (-X, MY, 8)], CAULK), ([(-X, -MY, MH), (-X, MY, MH), (-X+4, MY, MH), (-X+4, -MY, MH)], CAULK), ([(-X, -MY, 8), (-X, -MY, MH), (-X+4, -MY, MH), (-X+4, -MY, 8)], CAULK), ([(-X, MY, 8), (-X+4, MY, 8), (-X+4, MY, MH), (-X, MY, MH)], CAULK)])
bent('func_group', lambda: (quad_('dv/mirror'), box(F, (-X-32, -MY, 8), (-X, MY, MH), CAULK)), _castshadows=0, _cs=0)
# the mirror throws light back: behind it lies a dark chamber with a twin of every lamp of the room, at its mirrored place. Only the opening of the mirror lets that light through (twins are made at the end of this file)
CX = -2*(X-4)-X-60
for a, b in (((CX-16, Y0-32, -40), (-X-32, Y1+32, -24)), ((CX-16, Y0-32, H+24), (-X-32, Y1+32, H+40)), ((CX-16, Y0-32, -24), (CX, Y1+32, H+24)), ((CX, Y0-48, -24), (-X-32, Y0-32, H+24)), ((CX, Y1+32, -24), (-X-32, Y1+48, H+24))): box(F, a, b, ST)
ent('misc_portal_surface', F, (-X+20, 0, 130))
for a, b in (((-X, -MY-12, 0), (-X+12, -MY, MH+12)), ((-X, MY, 0), (-X+12, MY+12, MH+12)), ((-X, -MY, 0), (-X+12, MY, 8)), ((-X, -MY, MH), (-X+12, MY, MH+12))): box(F, a, b, ME)
# --- room 2 ---------------------------------------------------------------------------------------------------------------
box(F, (-X-32, S0-32, -24), (X+32, S1, 0), FL, FL); box(F, (-X-32, S0-32, H), (X+32, S1, H+24), ST)
box(F, (-X-32, S0-32, 0), (-X, S1, H), ST); box(F, (X, S0-32, 0), (X+32, S1, H), ST); [box(F, a, b, ST) for a, b in (((-X, S0-32, 0), (-DW, S0, H)), ((DW, S0-32, 0), (X, S0, H)), ((-DW, S0-32, DH), (DW, S0, H)))]
for x in range(-600, 601, 200): box(F, (x-10, S0, H-34), (x+10, S1, H), ME)
for y in range(-1352, S1, 200):
    for s in (-1, 1): box(F, (min(s*X, s*(X-20)), y-22, 0), (max(s*X, s*(X-20)), y+22, H-34), ST)
for x, y in ((-330, -1000), (330, -1000)): cyl(Frame(x, y), 34, 34, 0, H, ST, 18)
for x, y, w in ((-300, -800, 70), (300, -800, 70), (0, -1010, 90), (-430, -1200, 70), (430, -1200, 70)): box(F, (x-w, y-12, 0), (x+w, y+12, 44), ST, ME)
for x, y in ((-560, -1330), (560, -1300), (120, -1330), (520, -640), (-540, -620)): crate(F, x, y, 0, 15)
# the plate: a red ring in the floor, inside a round plate that sinks
PY = -690; cyl(Frame(0, PY), 66, 62, 0, 2, ME, 28, ME); cyl(Frame(0, PY), 58, 56, 2, 3, 'em/red', 28, 'em/red')
SPOTS1 = ((-260, -1290), (20, -1240), (290, -1310)); SPOTS2 = ((-520, -1080), (0, -1390), (520, -1080), (-160, -1130), (600, -1390), (-600, -900), (170, -1160), (-600, -1240), (600, -900), (-380, -1390), (390, -1390), (0, -1090))          # more than three: DM_Plate in dv_demo.cpp takes the next free ones
box(F, (-190, -560, 0), (-130, -520, 7), ST, ME); ent('weapon_blaster', F, (-160, -540, 24), angle=90)
# --- room 3 ---------------------------------------------------------------------------------------------------------------
box(F, (-X-32, T0-32, -24), (X+32, T1, 0), ST, ST); box(F, (-X-32, T0-32, H), (X+32, T1, H+24), ST)
box(F, (-X-32, T0-32, 0), (-X, T1, H), ST); box(F, (X, T0-32, 0), (X+32, T1, H), ST); box(F, (-X, T0-32, 0), (X, T0, H), ST)
for x in range(-600, 601, 200): box(F, (x-10, T0, H-34), (x+10, T1, H), ME)
for y in range(-2384, T1, 200):
    for s in (-1, 1): box(F, (min(s*X, s*(X-20)), y-22, 0), (max(s*X, s*(X-20)), y+22, H-34), ST)
for x, y in ((-380, -1900), (380, -1900), (-200, -2200), (200, -2200)): cyl(Frame(x, y), 40, 40, 0, H, ST, 18)
for x, y, w in ((0, -1765, 100), (-430, -1720, 80), (430, -1720, 80), (0, -2060, 90), (-520, -2130, 70), (520, -2130, 70)): box(F, (x-w, y-16, 0), (x+w, y+16, 44), ST, ME)
for x, y in ((-600, -2380), (600, -2360), (-610, -1840), (600, -1980)): crate(F, x, y, 0, 15)
for s, L in ((1, ('disruptor', 'bowcaster', 'repeater', 'flechette')), (-1, ('rocket_launcher', 'concussion_rifle', 'thermal'))):          # on flat tables on both sides of the door
    box(F, (min(s*140, s*400), -1560, 0), (max(s*140, s*400), -1510, 7), ST, ME)
    for i, w in enumerate(L): ent('weapon_'+w, F, (s*(175+i*62), -1535, 24), angle=90)
PZ = -1870; cyl(Frame(0, PZ), 66, 62, 0, 2, ME, 28, ME); cyl(Frame(0, PZ), 58, 56, 2, 3, 'em/red', 28, 'em/red')
HEAVY1 = ((-330, -2330), (330, -2330)); ROCKET1 = ((0, -2400),); SPOTS3 = (('Hazard', -560, -2280), ('Hazard', 560, -2240), ('Rocket', -100, -2340), ('Hazard', 80, -2420), ('Hazard', -420, -2420), ('Rocket', 440, -2420), ('Hazard', -40, -2170), ('Hazard', 420, -2060))
# ways for the soldiers, before doors and plates are built: a net of its own in every room, none leads through a door
def net(name, pts, reach=215):
    P = [p for p in pts if not solid_at(p[0], p[1], 0, 24)]; free = lambda a, b: all(not solid_at(a[0]+(b[0]-a[0])*k/12, a[1]+(b[1]-a[1])*k/12, 0, 20) for k in range(13))
    links = {i: [j for j in range(len(P)) if j != i and math.dist(P[i], P[j]) < reach and free(P[i], P[j])] for i in range(len(P))}
    o = max(links, key=lambda i: len(links[i])); seen, todo = {o}, [o]
    while todo:
        for j in links[todo.pop()]:
            if j not in seen: seen.add(j); todo.append(j)
    lost = [P[i] for i in range(len(P)) if i not in seen]; assert len(lost) < 6, ('ways not connected', name, lost)          # a corner behind crates may be left out
    for i, (x, y) in enumerate(P):
        if i in seen: ent('waypoint', W0, (x, y, 28), spawnflags=0, targetname='%s_%d' % (name, i), **{('target' if n == 0 else 'target%d' % (n+1)): '%s_%d' % (name, j) for n, j in enumerate(sorted(links[i], key=lambda j: math.dist(P[i], P[j]))[:4])})
    print(name, len(seen), 'waypoints,', len(lost), 'left out')
net('nav', [(x, y) for y in range(-1390, -500, 145) for x in range(-600, 601, 150)]); net('navc', [(x, y) for y in range(-2420, -1580, 135) for x in range(-600, 601, 150)])
# the doors go up when she comes near, nobody else opens or passes them; the first soldiers of a room are there before
for n, y in (('door2', Y0), ('door3', S0)):
    bent('func_door', lambda: box(F, (-DW, y-22, 0), (DW, y-10, DH), 'imperial/e_door1'), targetname=n, angle=-1, speed=190, lip=0, wait=3, dmg=0, soundset='door_large1')
    zone(F, (-DW-20, y-150, 0), (DW+20, y+110, 100), 'trigger_multiple', target=n, spawnflags=1, wait=1); box(F, (-DW, y-32, 0), (DW, y, DH), 'system/blocknpc')
zone(F, (-X, S0+60, 0), (X, S0+190, 200), 'trigger_once', target='squad3', spawnflags=1)
for x, y in HEAVY1: npc('NPC_HazardTrooper', x, y, 90, 0, targetname='squad3', count=1)
for x, y in ROCKET1: npc('NPC_RocketTrooper', x, y, 90, 0, targetname='squad3', count=1, health=125)
bent('func_door', lambda: cyl(Frame(0, PZ), 50, 50, -3, 5, ME, 28, 'em/red'), targetname='wave3', angle=-2, speed=60, lip=4, wait=1, dmg=0)
ent('info_notnull', F, (0, PZ, 10), targetname='dm_plate3'); ent('target_speaker', F, (0, PZ, 20), targetname='wave3', noise='sound/movers/switches/switch2.mp3')
for i, (k, x, y) in enumerate(SPOTS3):
    npc('NPC_%sTrooper' % k, x, y, 90, 0, targetname='dm_heavy%d' % i, count=-1, **(dict(health=125) if k == 'Rocket' else {})); ent('fx_runner', F, (x, y, 8), targetname='dm_heavy%d' % i, fxFile='mp/spawn', spawnflags=3); ent('target_speaker', F, (x, y, 40), targetname='dm_heavy%d' % i, noise='sound/effects/hologram_on.mp3')
for x in (-450, 0, 450): light(F, x, -1620, 330, 260, '1 .74 .5')
for x, y in ((-450, -2000), (450, -2000), (0, -2130), (-450, -2380), (450, -2380)): light(F, x, y, 350, 260, '1 .66 .5')
for x, y in ((-270, -2320), (270, -2320), (-560, -1800), (560, -1800), (0, -1780)): light(F, x, y, 420, 380, '.9 .92 1')
light(F, 0, PZ, 60, 40, '1 .25 .15')
zone(F, (-X, -330, 0), (X, -190, 200), 'trigger_once', target='squad', spawnflags=1)
for i, (x, y) in enumerate(SPOTS1): npc('NPC_Stormtrooper', x, y, 90, 0, targetname='squad', count=1)
bent('func_door', lambda: cyl(Frame(0, PY), 50, 50, -3, 5, ME, 28, 'em/red'), targetname='wave', angle=-2, speed=60, lip=4, wait=1, dmg=0)
ent('info_notnull', F, (0, PY, 10), targetname='dm_plate')          # DM_Plate: whoever steps on it sets off 'wave' and three of the spots
ent('target_speaker', F, (0, PY, 20), targetname='wave', noise='sound/movers/switches/switch2.mp3')
for i, (x, y) in enumerate(SPOTS2):
    npc('NPC_Stormtrooper', x, y, 90, 0, targetname='dm_spot%d' % i, count=-1); ent('fx_runner', F, (x, y, 8), targetname='dm_spot%d' % i, fxFile='mp/spawn', spawnflags=3); ent('target_speaker', F, (x, y, 40), targetname='dm_spot%d' % i, noise='sound/effects/hologram_on.mp3')
for x in (-450, 0, 450): light(F, x, -640, 330, 260, '1 .82 .6')
for x, y in ((-450, -930), (450, -930), (0, -1120), (-450, -1330), (450, -1330)): light(F, x, y, 340, 250, '.78 .88 1')
for x, y in ((-230, -1180), (230, -1180), (-560, -760), (560, -760)): light(F, x, y, 420, 380, '.9 .94 1')
light(F, 0, PY, 60, 40, '1 .25 .15')
# rain in the open corner
bent('misc_weather_zone', lambda: box(F, (RX+6, RY+6, -8), (X-6, Y1-6, 1290), 'system/trigger')); box(F, (RX+16, RY+16, 1), (X-10, Y1-10, 1280), OUTS); ent('fx_rain', F, (460, 440, 900), spawnflags=4); ent('target_speaker', F, (460, 440, 200), noise='sound/ambience/outdoor/rainy_lp.wav', spawnflags=1)
light(F, 460, 440, 420, 260, '.62 .76 1'); light(F, 640, 640, 240, 150, '.5 .7 1')
# the light on the stage: a warm one from the front, a cold one from behind, a little from the side
light(F, -170, -250, 130, 900, '1 .94 .86'); light(F, 210, -170, 120, 300, '.84 .91 1'); light(F, 170, 250, 230, 420, '.62 .78 1'); light(F, -230, 220, 250, 200, '1 .68 .42'); light(F, 0, 0, 400, 60, '1 .96 .9')
for x in (-450, 0, 450): light(F, x, -340, 300, 300, '1 .86 .68')
light(F, -560, 380, 380, 230, '1 .84 .62'); light(F, -560, -420, 330, 200, '1 .84 .62'); light(F, 520, -120, 330, 220, '1 .88 .7')
npc_type('dv_mothma_hall', -290, 250, 320, 0, spawnscript='dv/mothma_wait')          # Mon Mothma watches
ent('info_player_start', F, (0, 0, 44), angle=180)          # she looks into the mirror
for e in [e for e in ents if e['classname'] == 'light']:          # the twins behind the mirror, five times as strong as a real reflection, else one hardly sees it
    x, y, z = map(float, e['origin'].split())
    if y > Y0: ents.append(dict(e, origin='%g %g %g' % (-2*(X-4)-x, y, z), light=str(int(float(e['light'])*5))))
save(sys.argv[1], dict(classname='worldspawn', message='Nara Rafferty', _color='1 .95 .9', _minlight=26, gridsize='32 32 48', gridscale='2.2', ambientscale='1.5'))
print(len(brushes), 'brushes', len(ents), 'entities')
