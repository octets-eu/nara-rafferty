"""Draws the island from above, north is up, from the same data as the level: maps/island.png for players (no books, no guards), maps/island-debug.png with books, guards, supplies,
coordinates and the way of the last game longer than a minute. Usage: venv/bin/python island/draw_island.py [diary.log]"""
import sys, os, re, glob, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BASE = ROOT+'/game/base'; OUT = ROOT+'/maps'; sys.path.insert(0, HERE); import land
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
Image.MAX_IMAGE_PIXELS = None; W, H = 2800, 2050; MX = land.HX+900; S = W/(2*MX); MY = H/S/2; px = lambda x, y: ((x+MX)*S, (MY-y)*S)
gx, gy = np.meshgrid((np.arange(W)+.5)/S-MX, MY-(np.arange(H)+.5)/S); Z = land.height(gx, gy)
# --- the ground: the picture that lies on the land, light from the north-west, sea by depth, a line every 10 m of height
t = np.asarray(Image.open(BASE+'/textures/is/land.jpg').convert('RGB')); n = t.shape[0]; t = np.roll(t, (n//2, n//2), (0, 1))[::-1]; w2, h2 = int(land.W*S), int(land.H*S); t = np.asarray(Image.fromarray(t).resize((w2, h2), Image.LANCZOS), float)/255; t = t[np.clip(((land.HY-gy)*S).astype(int), 0, h2-1), (lambda i: np.clip(np.where(i >= w2, 2*w2-1-i, np.abs(i)), 0, w2-1))(((gx+land.HX)*S).astype(int))]
dy, dx = np.gradient(blur(Z, 1.6), 1/S)
nx, ny, nz = -dx, dy, 1/np.sqrt(1+dx*dx+dy*dy); light = np.clip((nx*-.58+ny*.58+.60)*nz, 0, 1.3)*.80+.50
c = np.clip(t*1.12*light[..., None], 0, 1); lum = c.mean(2, keepdims=True); c = np.clip(lum+(c-lum)*.92, 0, 1)
for step, a in ((360, .16), (1800, .22)): k = np.floor(Z/step); e = ((k != np.roll(k, 1, 0)) | (k != np.roll(k, 1, 1))) & (Z > 30); c = np.where(blur(e.astype(float), .5)[..., None] > .25, c*(1-a), c)
d = np.clip(-Z/260, 0, 1)[..., None]; sea = np.array([.36, .52, .53])*(1-d)+np.array([.13, .24, .30])*d; w = np.clip((4-Z)/8, 0, 1)[..., None]; c = c*(1-w)+(sea*.86+c*.14)*w
foam = np.exp(-((Z+5)/5.)**2)[..., None]*.45*(Z < 12)[..., None]; c = c*(1-foam)+foam*.93; base = Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8'))
F = lambda s: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s); INK = (24, 26, 24)
def text(g, p, s, size=34, fill=(250, 246, 232), anchor='mm'): g.text(p, s, fill=fill, font=F(size), anchor=anchor, stroke_width=max(2, size//10), stroke_fill=INK)
def turned(x, y, a, pts): a = math.radians(a); return [px(x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a)) for u, v in pts]
E = []
for e in re.findall(r'\{\n("classname[^{}]*)', open(BASE+'/maps/island.map').read()):
    k = dict(re.findall(r'"([^"]+)" "([^"]*)"', e))
    if 'origin' in k: E.append((k['classname'], *map(float, k['origin'].split()), k))
def things(im):
    g = ImageDraw.Draw(im)
    for p in land.ROADP: g.line([px(*q) for q in p], fill=(150, 128, 96), width=9, joint='curve')
    for p in land.dykes(): g.line([px(*q) for q in p], fill=(38, 38, 36), width=5, joint='curve'); g.line([px(*q) for q in p], fill=(176, 174, 164), width=3, joint='curve')
    for q, (x, y, k, a) in enumerate(land.HOUSES):
        a0, b0 = px(x, y); r = 13
        door = turned(x, y, a, [(90, -34), (190, -34), (190, 34), (90, 34)])
        if k == 'b': g.ellipse([a0-r+3, b0-r+4, a0+r+3, b0+r+4], fill=(20, 22, 20)); g.polygon(door, fill=(120, 118, 110)); g.ellipse([a0-r, b0-r, a0+r, b0+r], fill=(186, 183, 172), outline=INK, width=2); g.ellipse([a0-5, b0-6, a0+3, b0+2], fill=(222, 219, 208))
        else: b = [(-165, -112), (165, -112), (165, 112), (-165, 112)]; g.polygon([(u+3, v+4) for u, v in turned(x, y, a, b)], fill=(20, 22, 20)); g.polygon(turned(x, y, a, b), fill=(186, 183, 172), outline=INK); g.line(turned(x, y, a, [(-165, 0), (165, 0)]), fill=(226, 223, 212), width=3)
    for c_, x, y, z, k in E:
        if 'moai' in k.get('model', ''): a, b = px(x, y); g.polygon([(a-5, b+8), (a-6, b-5), (a-3, b-10), (a+3, b-10), (a+6, b-5), (a+5, b+8)], fill=(92, 90, 84), outline=(12, 12, 12))
    return g
def frame(g):
    x, y = W-120, 150; g.polygon([(x, y-72), (x-22, y+22), (x, y+6), (x+22, y+22)], fill=(250, 246, 232), outline=INK); text(g, (x, y-98), 'N', 44); s = 3600*S; g.line([(70, H-70), (70+s, H-70)], fill=(250, 246, 232), width=7); text(g, (70+s/2, H-100), '100 m', 32)
im = base.copy(); g = things(im); frame(g); text(g, (W/2, 62), 'THE LAST BOOKS', 60)
for (x, y), s in (((700, -9650), 'LANDING BAY'), ((700, 1000), 'QUARRY'), ((-11750, 700), 'WEST PLATFORM'), ((10600, -2050), 'EAST PLATFORM'), ((-900, -4000), 'THE GLEN')): text(g, px(x, y), s, 36)
a, b = 70, H-190; g.polygon([(a+10, b+8), (a+9, b-5), (a+12, b-10), (a+18, b-10), (a+21, b-5), (a+20, b+8)], fill=(92, 90, 84), outline=(12, 12, 12)); text(g, (a+40, b), 'stone figure', 28, anchor='lm'); im.save(OUT+'/island.png')
# --- with everything
im = base.point(lambda v: int(v*.82)); g = things(im); frame(g)
for k in range(-14000, 14001, 2000):
    a, _ = px(k, 0); g.line([(a, 0), (a, H)], fill=(95, 98, 96), width=1); text(g, (a+4, 16), str(k), 22, anchor='lm'); _, b = px(0, k)
    if 0 < b < H: g.line([(0, b), (W, b)], fill=(95, 98, 96), width=1); text(g, (6, b-13), str(k), 22, anchor='lm')
def dot(x, y, col, r=9, s=None, size=21): a, b = px(x, y); g.ellipse([a-r, b-r, a+r, b+r], fill=col, outline=(0, 0, 0), width=2); s and text(g, (a+r+5, b), s, size, col, 'lm')
NAMES = ['Stones, and How to Talk to Them', 'Nine Ways to Carry a Giant', 'A Short History of Long Walks', 'The Tide Comes Back', 'What the Fire Forgot']
for c_, x, y, z, k in E:
    tn = k.get('targetname', '')
    if c_.startswith('NPC') and not tn.startswith(('is_r', 'is_bike')): v = c_ == 'NPC_Vehicle'; dot(x, y, (150, 230, 150) if v else (255, 80, 60), 9 if v else 6, 'speeder' if v else {'NPC_Rodian': 'sniper', 'NPC_Imperial': 'officer'}.get(c_))
    elif c_.startswith(('item', 'ammo', 'weapon')): dot(x, y, (90, 220, 255), 5, re.sub('item_|ammo_|weapon_|_sm|_instant', '', c_), 17)
    elif tn == 'is_tie': dot(x, y, (255, 190, 60), 12, 'HANGAR, TIE FIGHTER', 28)
for c_, x, y, z, k in E:
    m = re.match(r'is_book(\d)$', k.get('targetname', ''))
    if m: a, b = px(x, y); g.rectangle([a-11, b-8, a+11, b+8], fill=(200, 60, 40), outline=(255, 235, 170), width=3); text(g, (a, b-46), NAMES[int(m[1])], 26, (255, 225, 140))
long_ = lambda s: re.search(r'map island,', s) and max([int(m) for m in re.findall(r'end of map: (\d+):', s)]+[0]) >= 1
logs = sys.argv[1:2] or [f for f in sorted(glob.glob(ROOT+'/logs/*.log'))[::-1] if long_(open(f).read())][:1]; note = 'no diary'
if logs:
    note = os.path.basename(logs[0]); runs = [r for r in re.split(r'\n(?==== )', open(logs[0]).read()) if long_(r)]
    for r in runs[-1:]:
        Q = [(int(m[1])*60+float(m[2]), int(m[3]), int(m[4]), m[5], m[6]) for m in re.finditer(r'^(\d+):(\d+\.\d)\s+\((-?\d+) (-?\d+) -?\d+\)\s+(\w+)\s*(.*)', r, re.M)]; Q.sort(key=lambda q: q[0]); g.line([px(q[1], q[2]) for q in Q], fill=(255, 255, 90), width=4, joint='curve'); last = -60
        for t_, x, y, w_, s in Q:
            if t_-last >= 60: last = t_; dot(x, y, (255, 255, 90), 6, '%d min' % round(t_/60))
            if w_ == 'KILL': dot(x, y, (255, 255, 255), 4)
            if w_ == 'DEAD': dot(x, y, (255, 60, 255), 12, 'DEAD', 28)
text(g, (W/2, H-28), 'yellow: way of the last game (%s), white: her place at a kill   red: guards   blue: supplies   green: speeders' % note, 26); im.save(OUT+'/island-debug.png'); print('ok', note)
