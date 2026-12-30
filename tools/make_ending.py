"""Generates village_end.map: a short ceremony in a Yavin temple hall. Usage: python3 make_ending.py out.map"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
W, L, H = 420, 1000, 420; ST, FL, TR = 'dv/stone', 'dv/cobble', 'dv/plaster2'
box(W0, (-W-40, -L-40, -16), (W+40, L+40, 0), FL); box(W0, (-W-40, -L-40, H), (W+40, L+40, H+24), ST)
box(W0, (W, -L, 0), (W+30, L, H), ST); box(W0, (-W, -L-30, 0), (W, -L, H), ST); box(W0, (-W, L, 0), (W, L+30, H), ST)
ys = list(range(-880, 881, 220)); e = [-L] + [v for y in ys for v in (y-46, y+46)] + [L]
box(W0, (-W-30, -L, 0), (-W, L, 130), ST); box(W0, (-W-30, -L, 370), (-W, L, H), ST)
for a, b in zip(e[::2], e[1::2]): box(W0, (-W-30, a, 130), (-W, b, 370), ST)
for y in range(-770, 771, 220):
    for x in (-300, 300): F = Frame(x, y); box(F, (-34, -34, 0), (34, 34, 26), TR); cyl(F, 26, 22, 26, 384, 'dv/plaster_round', 18); box(F, (-32, -32, 384), (32, 32, H), TR)
    for sx in (1,): patch(W0, [[(W-6-(j % 2)*3, y+34*k, 370-j*56, (k+1)/2, j/3) for j in range(5)] for k in (-1, 0, 1)], 'dv/cloth_red' if (y//220) % 2 else 'dv/cloth_ochre')
for i in range(6): box(W0, (-190+i*8, 520+i*26, 0), (190-i*8, 960, (i+1)*11), 'dv/plaster2', 'dv/stone')
box(W0, (-60, -900, 0), (60, 520, 1), 'dv/clay'); 
box(W0, (-120, 966, 66), (120, 992, 300), TR); quad(W0, (-90, 964, 100), (90, 964, 100), (90, 964, 280), (-90, 964, 280), 'dv/rug')
for y in range(-800, 601, 200):
    for x in (-150, 150): light(W0, x, y, 300, 330, '1 .86 .68')
light(W0, 0, 700, 300, 520, '1 .9 .76'); light(W0, 190, 640, 190, 330, '1 .84 .62'); light(W0, -190, 640, 190, 330, '1 .84 .62')
E = 900; EY = 1500
for a, b, t in (((-E-16, -EY, -300), (-E, EY, 900), SKY), ((E, -EY, -300), (E+16, EY, 900), SKY), ((-E, -EY-16, -300), (E, -EY, 900), SKY), ((-E, EY, -300), (E, EY+16, 900), SKY), ((-E, -EY, 900), (E, EY, 916), SKY), ((-E, -EY, -316), (E, EY, -300), CAULK)): shell(a, b, t)
def who(t, x, y, a, z=0): npc_type(t, x, y, a, z, spawnflags=32)
who('dv_mothma_hall', 0, 790, 270, 66); who('dv_dougal', 80, 800, 260, 66); npc('NPC_Chewbacca', -85, 800, 280, 66, spawnflags=32); npc('NPC_Droid_R2D2', 130, 740, 250, 66, spawnflags=32); npc('NPC_Luke', -140, 770, 290, 66, spawnflags=32)
for i in range(7):
    for x, a in ((-130, 0), (130, 180), (-190, 0), (190, 180)): npc('NPC_Rebel', x, -420+i*120+(30 if abs(x) > 150 else 0), a, 0, spawnflags=32)
ent('info_player_start', W0, (0, -860, 34), angle=90, spawnflags=64)
zone(W0, (-120, 420, 0), (120, 640, 200), target='thanks', spawnflags=1); say('thanks', 'Mon Mothma: You came all the way across the desert for me.\nThe Rebellion thanks you.'); ent('target_delay', W0, (0, 700, 200), targetname='thanks', target='bye', wait=14); ent('target_level_change', W0, (0, 720, 200), targetname='bye', mapname='disconnect', spawnflags=2)
save(sys.argv[1], dict(classname='worldspawn', message='The Rebellion', _color='1 .9 .78', _minlight=42, gridsize='64 64 96', music='music/endcredits.mp3'))
print(len(brushes), 'brushes', len(ents), 'entities')
