"""Views of the levels for the journal, made of our own material only. Blender builds them from the compiled level and draws nothing but surfaces whose texture is in our git; whatever comes from the bought game is left out and listed. Archives of the game are never opened.
Usage: tools/venv/bin/python tools/ui/own_view.py <view> [--fast]      -> tools/ui/sources/own_<view>.png, then make_book.py [map]
Views are in VIEWS: map, place of the eye, point it looks at, angle of view, sun (direction, strength, colour), light of the sky, brightness; the views from above have a half width instead."""
import sys, os, re, struct, subprocess, math, numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BASE = 'game/base/'
OURS = set(subprocess.run(['git', '-C', ROOT, 'ls-files', BASE], capture_output=True, text=True, check=True).stdout.split('\n'))
DAY, NIGHT, RAIN = ((-.55, -.62, .42), 4.2, (1, .86, .66)), ((.5, .5, .7), .25, (.55, .70, 1)), ((.2, -.1, 1), .5, (.8, .88, 1))
VIEWS = dict(
    village=dict(map='village', eye=(-300, -560, 250), at=(200, 300, 110), fov=70, sun=DAY, sky=(.55, .66, .85), amb=.55, env='textures/dv/env/dune', lamps=0),
    giants=dict(map='giants', eye=(60, 250, 95), at=(60, 800, 170), fov=80, sun=NIGHT, sky=(.10, .16, .26), amb=1.6, exp=1.1, env='textures/gt/env/night', lamps=3, samples=500),
    empire=dict(map='empire', eye=(-1500, -200, 420), at=(1500, 60, 330), fov=62, sun=RAIN, sky=(.62, .68, .78), amb=1.6, exp=.8, glow=.5, env='textures/em/env/storm', lamps=0),
    rain=dict(map='payday2', eye=(-30, -1010, 250), at=(110, -60, 150), fov=70, sun=((-.3938, -.3546, .62), 4.0, (1, .93, .82)), sky=(.72, .78, .90), amb=1.5, exp=-.35, env='textures/pd/env/two', lamps=0),
    top_rain=dict(map='payday2', half=2700, sun=((-1, 1, 1.15), 2.3, (1, 1, 1)), sky=(1, 1, 1), amb=.6),
    top_village=dict(map='village', half=2700, sun=((-1, 1, 1.15), 2.3, (1, 1, 1)), sky=(1, 1, 1), amb=.6), top_giants=dict(map='giants', half=2560, sun=((-1, 1, 1.15), 2.3, (1, 1, 1)), sky=(1, 1, 1), amb=.6))
NAME = sys.argv[1]; K = VIEWS[NAME]; FAST = '--fast' in sys.argv; TOP = 'half' in K
for a in sys.argv[2:]:
    if '=' in a: k, v = a.split('=', 1); K[k] = eval(v)          # to try something: eye=(0,0,100)
# --- which picture belongs to a surface: our shader files, else the name itself -----------------------------------------------------
SHADER = {}
for f in ('dv', 'gt', 'em', 'is', 'pd'):
    assert BASE+'shaders/%s.shader' % f in OURS
    for m in re.finditer(r'^([\w/]+)[ \t]*\n\{(.*?)^\}', open(ROOT+'/'+BASE+'shaders/%s.shader' % f).read(), re.S | re.M):
        maps = [x for x in re.findall(r'^\s*(?:clamp)?map\s+(\S+)', m[2], re.M | re.I) if not x.startswith('$') and 'grain' not in x and 'sheen' not in x and 'glow' not in x]
        if maps: SHADER[m[1].lower()] = maps[0]
def picture(n):
    n = re.sub(r'\.(jpg|png|tga)$', '', SHADER.get(n, n))
    return next((ROOT+'/'+BASE+n+e for e in ('.png', '.jpg', '.tga') if BASE+n+e in OURS), None)
SKIP = re.compile('sky|haze|fog|system/|trigger|grime|flare|gt/shore|gt/clearing|moonglow|pd/skid|pd/scorch|pd/foot|pd/keepout|models/pd/foot'+('|canopy|frond|pd/tuft|pd/patch|pd/street|pd/stones|pd/drift|pd/furrow|pd/flowers' if TOP else ''))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; LEFT = {}; USED = set()
def material(n, path, glow=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path, check_existing=True); t.links.new(i.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    if i.image.depth == 32: t.links.new(i.outputs['Alpha'], b.inputs['Alpha'])
    if glow: t.links.new(i.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    USED.add(os.path.relpath(path, ROOT)); return m
FLAT = {'textures/gt/water': (.16, .30, .36), 'textures/gt/floor_terrain': (.42, .35, .20), 'models/map_objects/gt/thatch': (.55, .42, .24)}
def flat(n):          # one calm colour for a map, only cloth keeps its stripes
    m = bpy.data.materials.new(n); m.use_nodes = True; p = picture(n); i = bpy.data.images.load(p, check_existing=True); a = np.array(i.pixels[:]).reshape(-1, i.channels); k = a[:, 3] > .5 if i.channels == 4 else slice(None); USED.add(os.path.relpath(p, ROOT)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*(FLAT.get(n) or tuple(a[k][::7, :3].mean(0)**2.2)), 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; return m
def mesh(n, vs, ts, uv, mat, smooth=True):
    me = bpy.data.meshes.new(n); me.vertices.add(len(vs)); me.vertices.foreach_set('co', np.asarray(vs, 'f4').ravel()); me.loops.add(len(ts)*3); me.loops.foreach_set('vertex_index', ts.ravel().astype('i4')); me.polygons.add(len(ts)); me.polygons.foreach_set('loop_start', np.arange(0, len(ts)*3, 3)); me.polygons.foreach_set('loop_total', np.full(len(ts), 3))
    if uv is not None: l = me.uv_layers.new(); l.data.foreach_set('uv', np.asarray(uv, 'f4')[ts.ravel()].ravel())
    me.update(calc_edges=True); me.materials.append(mat); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
# --- the level --------------------------------------------------------------------------------------------------------------------------------
d = open(ROOT+'/'+BASE+'maps/%s.bsp' % K['map'], 'rb').read(); L = [struct.unpack('<2i', d[8+8*i:16+8*i]) for i in range(18)]
sh = [d[o:o+64].split(b'\0')[0].decode().lower() for o in range(L[1][0], L[1][0]+L[1][1], 72)]
V = np.frombuffer(d, '<f4', L[10][1]//4, L[10][0]).reshape(-1, 20); I = np.frombuffer(d, '<i4', L[11][1]//4, L[11][0]); S = np.frombuffer(d, '<i4', L[13][1]//4, L[13][0]).reshape(-1, 37); by = {}
HIDDEN = set()          # payday: the torn vault on the map, the closed one in the picture
if K['map'] == 'payday2':
    for x in re.findall(r'\{([^{}]*)\}', d[L[0][0]:L[0][0]+L[0][1]].decode('latin1')):
        k = dict(re.findall(r'"([^"]+)" "([^"]*)"', x))
        if k.get('targetname') == ('mn_open' if TOP else 'mn_vault'): q = struct.unpack_from('<6f4i', d, L[7][0]+40*int(k['model'][1:])); HIDDEN |= set(range(q[6], q[6]+q[7]))
for si, s in enumerate(S):
    if si in HIDDEN: continue
    n = sh[s[0]]
    if SKIP.search(n) or s[4] == 0: continue
    v = V[s[3]:s[3]+s[4]]
    if s[2] == 2: w, h = s[35], s[36]; g = np.arange(w*h).reshape(h, w); a, b, c, e = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, 1:].ravel(), g[1:, :-1].ravel(); t = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    else: t = I[s[5]:s[5]+s[6]].reshape(-1, 3)
    if TOP and K['map'] == 'giants' and len(t) and n.endswith('/bark'): t = t[(v[t][:, :, 2].min(1) < v[:, 2].min()+150) & (np.hypot(v[t][:, :, 0], v[t][:, :, 1]).max(1) < 2420)]
    if K['map'] == 'empire' and v[:, 2].max() < -2: continue          # the mirror image under the street
    if not len(t): continue
    if picture(n) is None: LEFT[n] = LEFT.get(n, 0)+1; continue
    by.setdefault(n, []).append((v, t))
for n, P in by.items():
    o = np.cumsum([0]+[len(p[0]) for p in P[:-1]]); vs = np.vstack([p[0] for p in P]); mesh(n, vs[:, :3], np.vstack([p[1]+k for p, k in zip(P, o)]), np.stack([vs[:, 3], 1-vs[:, 4]], 1), flat(n) if TOP and 'cloth' not in n else material(n, picture(n), 4 if K['map'] == 'payday2' and n == 'models/pd/inner' else .5 if n == 'models/pd/hull' else K.get('glow', 0)))          # the burnt ship would be a black hole
# --- models the game puts there while it runs, if they are ours ------------------------------------------------------------------------------------
def md3(p):
    d = open(p, 'rb').read(); ns, of = struct.unpack_from('<i', d, 84)[0], struct.unpack_from('<i', d, 100)[0]
    for _ in range(ns):
        nf, nsh, nv, nt, ot, osh, ost, ov, oe = struct.unpack_from('<9i', d, of+72); n = d[of+osh:of+osh+64].split(b'\0')[0].decode().lower(); q = np.frombuffer(d, '<i2', nv*4, of+ov).reshape(-1, 4)[:, :3]/64.
        yield n, q, np.frombuffer(d, '<i4', nt*3, of+ot).reshape(-1, 3), np.frombuffer(d, '<f4', nv*2, of+ost).reshape(-1, 2)*[1, -1]+[0, 1]; of += oe
if not TOP:
    for x in re.findall(r'\{\n("classname" "misc_model_static"[^{}]*)', open(ROOT+'/'+BASE+'maps/%s.map' % K['map']).read()):
        k = dict(re.findall(r'"([^"]+)" "([^"]*)"', x)); f = k.get('model', '')
        if BASE+f not in OURS: LEFT[f] = LEFT.get(f, 0)+1; continue
        a = math.radians(float(k.get('angles', '0 0 0').split()[1]) if 'angles' in k else float(k.get('angle', 0))); z = float(k.get('modelscale', 1)); M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])*z
        for n, v, t, uv in md3(ROOT+'/'+BASE+f):
            n = re.sub(r'\.\w+$', '', n)
            if picture(n) and not SKIP.search(n): mesh(n, v@M.T+np.array(list(map(float, k['origin'].split()))), t, uv, material(n, picture(n)))
# --- the parade: little figures of our own, a few bars and balls -------------------------------------------------------------------------------
def plain(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .8; return m
def ball(c, r, k=10):
    a, b = np.meshgrid(np.linspace(0, 2*math.pi, k, endpoint=False), np.linspace(-math.pi/2, math.pi/2, 7)); v = np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], -1).reshape(-1, 3)*r+c; g = np.arange(7*k).reshape(7, k); q = np.roll(g, -1, 1); return v, np.vstack([np.stack([g[:-1].ravel(), q[:-1].ravel(), q[1:].ravel()], 1), np.stack([g[:-1].ravel(), q[1:].ravel(), g[1:].ravel()], 1)])
if K['map'] == 'empire' and not TOP:
    white, dark = plain('white', (.80, .82, .85)), plain('dark', (.03, .03, .035)); rng = np.random.default_rng(3); proto = []
    for step in (1, -1):
        A = [ball((0, 0, 50), (6, 9, 14)), ball((-1, 0, 71), (6.4, 6, 7.4)), ball((9*step, 5, 20), (4.5, 4, 19)), ball((-9*step, -5, 20), (4.5, 4, 19)), ball((-6*step, 11.5, 46), (3.6, 3.2, 13)), ball((6*step, -11.5, 46), (3.6, 3.2, 13))]; B = [ball((5, 0, 72), (1.8, 4.6, 1.8)), ball((4, -7, 47), (14, 1.8, 2.4)), ball((0, 0, 36), (5.4, 8, 2.6))]
        for P, m in ((A, white), (B, dark)):
            o = np.cumsum([0]+[len(p[0]) for p in P[:-1]]); ob = mesh('p', np.vstack([p[0] for p in P]), np.vstack([p[1]+k for p, k in zip(P, o)]), None, m); sc.collection.objects.unlink(ob); proto.append((step, ob.data))
    for bx in range(-1050, 3600, 440):
        for by_ in (-350, 0, 350):
            for i in range(6):
                for j in range(9):
                    st = 1 if i % 2 else -1
                    for s_, me in proto:
                        if s_ == 1: o = bpy.data.objects.new('t', me); sc.collection.objects.link(o); o.location = (bx+i*40+rng.normal(0, 1.2), by_+(j-4)*30+rng.normal(0, 1), 0); o.rotation_euler = (0, 0, math.pi if K.get('back') else 0)
if K['map'] == 'payday2' and not TOP:          # it rains money: round discs, larger than in the game, so that the brush does not eat them
    rng = np.random.default_rng(8); gold = plain('gold', (.86, .50, .08)); A = np.linspace(0, 2*math.pi, 13)[:-1]; P = []; T_ = []
    for i in range(K.get('coins', 900)):
        r = 640*rng.uniform(0, 1)**.6; a = rng.uniform(0, 2*math.pi); c = np.array([-60+r*math.cos(a), -470+r*math.sin(a), 20+rng.uniform(0, 1)**1.2*(560-.45*r)]); u, v = np.linalg.qr(rng.normal(size=(3, 2)))[0].T; s = rng.uniform(4.2, 6.6); T_.append(np.array([(0, j, j+1) for j in range(1, 11)])+12*i); P.append(np.array([c+s*(math.cos(q)*u+math.sin(q)*v) for q in A]))
    mesh('coins', np.vstack(P), np.vstack(T_), None, gold, False)
# --- light, sky, camera -------------------------------------------------------------------------------------------------------------------------------
dr, st, co = K['sun']; l = bpy.data.lights.new('s', 'SUN'); l.energy = st; l.color = co; l.angle = .05 if not TOP else .15; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = Vector(dr).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*K['sky'], 1); bg.inputs[1].default_value = K['amb']
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 90000
if TOP: cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2*K['half']; cam.location = (0, 0, 4000)
else:
    e = np.array(K['eye'], float); cam.location = e; cam.data.angle = math.radians(K['fov']); cam.rotation_euler = (Vector(K['at'])-Vector(K['eye'])).to_track_quat('-Z', 'Y').to_euler(); R = 30000
    for sfx, f, s in (('rt', (1, 0), (0, -1)), ('lf', (-1, 0), (0, 1)), ('bk', (0, 1), (1, 0)), ('ft', (0, -1), (-1, 0)), ('up', None, None)):          # our own sky as a box around it, seen by the camera only
        p = picture(K['env']+'_'+sfx); assert p, K['env']+'_'+sfx
        if f: q = [e+R*np.array([f[0]+s[0]*a, f[1]+s[1]*a, b]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        else: q = [e+R*np.array([b, -a, 1]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m = bpy.data.materials.new(sfx); m.use_nodes = True; t = m.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(p); i.extension = 'EXTEND'; em = t.nodes.new('ShaderNodeEmission'); t.links.new(i.outputs['Color'], em.inputs['Color']); t.links.new(em.outputs[0], t.nodes['Material Output'].inputs['Surface']); USED.add(os.path.relpath(p, ROOT))
        ob = mesh(sfx, q, np.array([[0, 1, 2], [0, 2, 3]]), [(0, 0), (1, 0), (1, 1), (0, 1)], m); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    if K['lamps']:
        for x in re.findall(r'\{\n("classname" "light"[^{}]*)', open(ROOT+'/'+BASE+'maps/%s.map' % K['map']).read()):
            k = dict(re.findall(r'"([^"]+)" "([^"]*)"', x)); p = np.array(list(map(float, k['origin'].split())))
            if np.linalg.norm(p-e) < 1500: l = bpy.data.lights.new('l', 'POINT'); l.energy = float(k.get('light', 300))*K['lamps']*900; l.color = tuple(map(float, k.get('_color', '1 1 1').split())); l.shadow_soft_size = 12; ob = bpy.data.objects.new('l', l); ob.location = p; sc.collection.objects.link(ob)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24 if FAST else K.get('samples', 96); sc.cycles.sample_clamp_direct = 6; sc.cycles.sample_clamp_indirect = 2; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = K.get('exp', 0)
sc.render.resolution_x, sc.render.resolution_y = (2048, 2048) if TOP else (1800, 920); sc.render.resolution_percentage = 40 if FAST else 100; sc.render.filepath = os.environ.get('OUT') or HERE+'/sources/own_%s.png' % NAME; bpy.ops.render.render(write_still=True)
bad = [u for u in USED if u not in OURS]; assert not bad, bad
print('OWN', NAME, len(USED), 'pictures, all in git; left out:', sum(LEFT.values()), 'surfaces of', len(LEFT), 'kinds:', ', '.join(sorted(LEFT, key=LEFT.get, reverse=True)[:12]))
