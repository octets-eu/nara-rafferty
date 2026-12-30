"""Draws a level from above, north is up, straight from the compiled map, so that it is always right.
Usage: venv/bin/python draw_map.py <map name> [diary.log]      -> maps/<map>.png for players, maps/<map>-debug.png with guards, supplies, coordinates and the way of the last game"""
import sys, os, re, io, struct, math, glob, zipfile, numpy as np, bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BASE = ROOT+'/game/base'; NAME = sys.argv[1]; OUT = ROOT+'/maps'; os.makedirs(OUT, exist_ok=True)
if NAME == 'island': import runpy; sys.argv[1:] = sys.argv[2:]; runpy.run_path(HERE+'/island/draw_island.py', run_name='__main__'); sys.exit()
SIZE = 2048; HALF = dict(giants=2560, village=2700)[NAME]; TITLE = dict(giants='THE NIGHT OF THE GIANTS', village='DESERT VILLAGE')[NAME]
# --- the level as a mesh, one flat colour per surface ----------------------------------------------------
d = open(f'{BASE}/maps/{NAME}.bsp', 'rb').read(); L = [struct.unpack('<2i', d[8+8*i:16+8*i]) for i in range(18)]
sh = [d[o:o+64].split(b'\0')[0].decode().lower() for o in range(L[1][0], L[1][0]+L[1][1], 72)]
V = np.frombuffer(d, '<f4', L[10][1]//4, L[10][0]).reshape(-1, 20)[:, :3]; I = np.frombuffer(d, '<i4', L[11][1]//4, L[11][0]); S = np.frombuffer(d, '<i4', L[13][1]//4, L[13][0]).reshape(-1, 37)
packs = [zipfile.ZipFile(p) for p in sorted(glob.glob(BASE+'/*.pk3'))[::-1]]; names = [{n.lower(): n for n in z.namelist()} for z in packs]
FIX = {'textures/gt/water': (.16, .30, .36), 'textures/gt/floor_terrain': (.30, .25, .15), 'models/map_objects/gt/thatch': (.55, .42, .24), 'textures/gt/field': (.8, .16, .08), 'models/map_objects/gt/bark': (.20, .26, .16)}
def colour(n):
    if n in FIX: return FIX[n]
    n = re.sub('_(terrain|round)$', '', n)
    for e in ('.jpg', '.png', '.tga'):
        try:
            if os.path.exists(f'{BASE}/{n}{e}'): im = Image.open(f'{BASE}/{n}{e}')
            else:
                k = next((i for i, m in enumerate(names) if n+e in m), None)
                if k is None: continue
                im = Image.open(io.BytesIO(packs[k].read(names[k][n+e])))
            return tuple((np.asarray(im.convert('RGB').resize((16, 16)), float)/255).mean((0, 1))**2.2)
        except Exception: pass
    return (.35, .33, .30)
SKIP = re.compile('gt/clearing|gt/shore|sky|haze|canopy|frond|system/|trigger|fogs/|grime|flare'); by = {}
for s in S:
    n = sh[s[0]]
    if SKIP.search(n) or s[4] == 0: continue
    v = V[s[3]:s[3]+s[4]]
    if NAME == 'giants' and 'bark' in n and 'palm' not in n: pass
    if s[2] == 2: w, h = s[35], s[36]; g = np.arange(w*h).reshape(h, w); a, b, c, e = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, 1:].ravel(), g[1:, :-1].ravel(); t = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    else: t = I[s[5]:s[5]+s[6]].reshape(-1, 3)
    if not len(t): continue
    if NAME == 'giants' and n.endswith('/bark'): keep = (v[t][:, :, 2].min(1) < v[:, 2].min()+150) & (np.hypot(v[t][:, :, 0], v[t][:, :, 1]).max(1) < 2420); t = t[keep]
    if len(t): by.setdefault(n, []).append((v, t))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for n, P in by.items():
    vs = np.vstack([p[0] for p in P]); o = np.cumsum([0]+[len(p[0]) for p in P[:-1]]); ts = np.vstack([p[1]+k for p, k in zip(P, o)]); me = bpy.data.meshes.new('m'); me.vertices.add(len(vs)); me.vertices.foreach_set('co', vs.ravel()); me.loops.add(len(ts)*3); me.loops.foreach_set('vertex_index', ts.ravel().astype('i4')); me.polygons.add(len(ts)); me.polygons.foreach_set('loop_start', np.arange(0, len(ts)*3, 3)); me.polygons.foreach_set('loop_total', np.full(len(ts), 3)); me.update(calc_edges=True)
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*colour(n), 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('o', me))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2*HALF; cam.data.clip_end = 9000; cam.location = (0, 0, 4000)
l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.3; l.angle = .15; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = Vector((-1, 1, 1.15)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.max_bounces = 2; sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = f'{OUT}/.{NAME}.png'; bpy.ops.render.render(write_still=True)
# --- what stands in it -----------------------------------------------------------------------------------------
E = []
for e in re.findall(r'\{\n("classname[^{}]*)', open(f'{BASE}/maps/{NAME}.map').read()):
    k = dict(re.findall(r'"([^"]+)" "([^"]*)"', e))
    if 'origin' in k: E.append((k['classname'], *map(float, k['origin'].split()), k))
px = lambda x, y: ((x+HALF)/(2*HALF)*SIZE, (HALF-y)/(2*HALF)*SIZE); F = lambda s: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s)
def base():
    im = Image.open(f'{OUT}/.{NAME}.png').convert('RGB'); a = np.asarray(im, float)/255
    if NAME == 'giants':        # beyond the invisible wall the map fades out
        y, x = np.mgrid[0:SIZE, 0:SIZE]; r = np.hypot(x-SIZE/2, y-SIZE/2)*2*HALF/SIZE; t = np.clip((r-2320)/160, 0, 1)[..., None]*.86; a = a*(1-t)+np.array([.10, .09, .08])*t
    return Image.fromarray((a*255).astype('uint8'))
def text(g, p, s, size=34, fill=(255, 246, 225), anchor='mm'): g.text(p, s, fill=fill, font=F(size), anchor=anchor, stroke_width=max(2, size//11), stroke_fill=(25, 18, 12))
def compass(g):
    x, y = SIZE-120, 140; g.polygon([(x, y-72), (x-22, y+22), (x, y+6), (x+22, y+22)], fill=(255, 240, 210), outline=(25, 18, 12)); text(g, (x, y-96), 'N', 44)
    s = 1800/50*50/5000*SIZE*5000/(2*HALF); s = 50*36/(2*HALF)*SIZE; g.line([(70, SIZE-70), (70+s, SIZE-70)], fill=(255, 246, 225), width=6); text(g, (70+s/2, SIZE-98), '50 m', 30)
PLACES = dict(giants=[((0, 0), 'GREAT FIRE', -70), ((60, 1030), 'SPIRIT HOUSE', 0), ((-1930, 330), 'RIVER CAMP', -92), ((1770, -610), 'HILL CAMP', -92), ((420, 1760), 'LANDING FIELD', 0), ((50, -2080), 'START', 46), ((-1215, -1150), 'STREAM', 0)],
              village=[((0, 0), 'PLAZA', -56), ((0, -1720), 'START', 56), ((2080, 120), 'LANDING PAD', 0), ((-760, 660), 'CELL', -50), ((-60, 690), 'CANTINA', 0)])[NAME]
im = base(); g = ImageDraw.Draw(im); text(g, (SIZE/2, 52), TITLE, 54); compass(g)
if NAME == 'giants':
    for x, y in ((-1525, 1000), (1060, -1230), (1130, 1330)): a, b = px(x, y); g.polygon([(a, b-17), (a-16, b+12), (a+16, b+12)], outline=(255, 220, 120), width=5)
    text(g, (SIZE-60, SIZE-70), 'triangle: good place for a rifle', 28, (255, 220, 120), 'rm')
if NAME == 'giants':        # the two things that show the way in the game
    a, b = px(2520*math.cos(math.radians(62))*1.0, 2520*math.sin(math.radians(62))); g.ellipse([a-34, b-34, a+34, b+34], fill=(190, 212, 240)); g.ellipse([a-14, b-42, a+50, b+22], fill=(26, 24, 22)); text(g, (a+8, b+58), 'moonlight', 28, (190, 212, 240))
    a, b = px(0, 0); text(g, (a, b+58), 'smoke', 28, (240, 170, 110))
for (x, y), s, off in PLACES: a, b = px(x, y); text(g, (a, b+off), s)
im.save(f'{OUT}/{NAME}.png')
# --- the same with everything one needs to find mistakes -----------------------------------------------------------
im = base().point(lambda v: int(v*.8)); g = ImageDraw.Draw(im); compass(g)
for k in range(-2500, 2501, 500):
    if abs(k) < HALF: a, _ = px(k, 0); _, b = px(0, k); g.line([(a, 0), (a, SIZE)], fill=(90, 90, 90), width=1); g.line([(0, b), (SIZE, b)], fill=(90, 90, 90), width=1); text(g, (a+4, 16), str(k), 20, anchor='lm'); text(g, (6, b-12), str(k), 20, anchor='lm')
def dot(x, y, c, r=9, s=None): a, b = px(x, y); g.ellipse([a-r, b-r, a+r, b+r], fill=c, outline=(0, 0, 0), width=2); s and text(g, (a+r+5, b), s, 19, c, 'lm')
for c, x, y, z, k in E:
    if c == 'waypoint': a, b = px(x, y); g.ellipse([a-2, b-2, a+2, b+2], fill=(120, 170, 255))
for c, x, y, z, k in E:
    t = k.get('NPC_type', '')
    if c.startswith('NPC'): n = (t or c[4:]); dot(x, y, (255, 80, 60) if re.search('Storm|Rodian|Imperial|Rocket|Hazard|Tusken|Boba', n) else (150, 220, 150), 8, None if n == 'Stormtrooper' else n)
    elif c.startswith(('item', 'weapon', 'ammo', 'misc_shield', 'misc_ammo')): dot(x, y, (90, 220, 255), 6, re.sub('item_|weapon_|misc_|_unit|_instant', '', c))
    elif c == 'fx_runner' and re.search('lamp|torch', k.get('fxFile', '')): dot(x, y, (255, 170, 40), 5)
    elif c == 'info_player_start': dot(x, y, (255, 255, 255), 10, 'start')
long_ = lambda s: re.search(r'map %s,' % NAME, s) and max([int(m) for m in re.findall(r'end of map: (\d+):', s)]+[0]) >= 1       # not only started and closed again
logs = sys.argv[2:3] or [f for f in sorted(glob.glob(ROOT+'/logs/*.log'))[::-1] if long_(open(f).read())][:1]; note = 'no diary'
if logs:
    runs = [r for r in re.split(r'\n(?==== )', open(logs[0]).read()) if re.search(r'map %s,' % NAME, r)]; note = os.path.basename(logs[0]); W = []
    for r in ([q for q in runs if long_(q)] or runs)[-1:]:
        for m in re.finditer(r'^(\d+):(\d+\.\d)\s+\((-?\d+) (-?\d+) (-?\d+)\)\s+(\w+)\s*(.*)', r, re.M): W.append((int(m[1])*60+float(m[2]), int(m[3]), int(m[4]), m[6], m[7]))
    W.sort(key=lambda q: q[0]); P = [px(q[1], q[2]) for q in W]
    if len(P) > 1: g.line(P, fill=(255, 255, 90), width=4, joint='curve')
    last = -60
    for (t, x, y, w_, s), p in zip(W, P):
        if t-last >= 60: last = t; dot(x, y, (255, 255, 90), 6, '%d min' % round(t/60))
        if w_ == 'STORY': dot(x, y, (120, 255, 120), 8)
        if w_ in ('DEAD', 'STUCK'): dot(x, y, (255, 60, 255), 11, w_)
text(g, (SIZE/2, SIZE-28), 'yellow: way of the last game (%s)   red: guards   blue: supplies   orange: fires   small dots: walking network' % note, 24); im.save(f'{OUT}/{NAME}-debug.png'); os.remove(f'{OUT}/.{NAME}.png'); print('ok', NAME, len(by), 'surfaces kinds', note)
