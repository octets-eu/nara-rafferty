"""Writes desert_test.map: a walled courtyard with a few houses and a tower."""
import sys
out = []
def box(a, b, tex, top=None):
    x1,y1,z1 = a; x2,y2,z2 = b
    faces = [([x1,y1,z1],[x1,y2,z1],[x1,y1,z2]), ([x2,y1,z1],[x2,y1,z2],[x2,y2,z1]),
             ([x1,y1,z1],[x1,y1,z2],[x2,y1,z1]), ([x1,y2,z1],[x2,y2,z1],[x1,y2,z2]),
             ([x1,y1,z1],[x2,y1,z1],[x1,y2,z1]), ([x1,y1,z2],[x1,y2,z2],[x2,y1,z2])]
    rows = ['{']
    for i, f in enumerate(faces):
        t = top if (top and i == 5) else tex
        rows.append(' '.join('( %g %g %g )' % tuple(p) for p in f) + ' %s 0 0 0 0.25 0.25 0 0 0' % t)
    out.append('\n'.join(rows + ['}']))
SAND, WALL, RIM, SKY, DOOR = 'desert/sandfloor2', 'desert/stucco_grime_top_bottom', 'desert/stucco', 'dv/sky', 'desert/mos_eisley_door'
R, H = 1200, 1000
box((-R,-R,-16),(R,R,0), SAND)
box((-R,-R,H),(R,R,H+16), SKY)
for a,b in [((-R-16,-R,0),(-R,R,H)), ((R,-R,0),(R+16,R,H)), ((-R,-R-16,0),(R,-R,H)), ((-R,R,0),(R,R+16,H))]:
    box(a, b, SKY)
W = 768
for a,b in [((-W-32,-W-32),(-W,W+32)), ((W,-W-32),(W+32,W+32)), ((-W,-W-32),(W,-W)), ((-W,W),(W,W+32))]:
    box((*a,0),(*b,160), WALL, RIM)
def house(x, y, w, d, h):
    box((x,y,0),(x+w,y+d,h), WALL, RIM)
    for a,b in [((x-8,y-8),(x+w+8,y+8)), ((x-8,y+d-8),(x+w+8,y+d+8)), ((x-8,y+8),(x+8,y+d-8)), ((x+w-8,y+8),(x+w+8,y+d-8))]:
        box((*a,h),(*b,h+24), RIM)
    cx = x + w/2
    box((cx-40,y-6,0),(cx+40,y,112), DOOR)
house(-640, 320, 320, 256, 176)
house(-160, 400, 288, 224, 224)
house(288, 256, 320, 320, 160)
house(-680, -200, 224, 288, 192)
house(420, -280, 160, 160, 480)
for x,y in [(-60,40),(0,60),(-20,120)]:
    box((x,y,0),(x+48,y+48,48), 'desert/crate1')
ents = [('info_player_start', -300, -620, 32, dict(angle=70)),
        ('weapon_disruptor', -260, -520, 16, {}), ('ammo_powercell', -200, -520, 16, {})]
ents += [('NPC_Stormtrooper', x, y, 32, dict(angle=a)) for x,y,a in [(-200,220,270),(180,180,225),(320,60,180)]]
with open(sys.argv[1], 'w') as f:
    f.write('{\n"classname" "worldspawn"\n"message" "Desert test"\n"_keepLights" "1"\n' + '\n'.join(out) + '\n}\n')
    for c,x,y,z,k in ents:
        f.write('{\n"classname" "%s"\n"origin" "%d %d %d"\n' % (c,x,y,z) + ''.join('"%s" "%s"\n' % kv for kv in k.items()) + '}\n')
