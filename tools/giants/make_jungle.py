"""Trees, palms, plants, spirit house, ground picture, night sky and all shaders of the giants map.
Usage: venv/bin/python giants/make_jungle.py <game/base> <texture sources> <plant sources> [preview dir]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gtlib import *
BASE, SRC, MOD = sys.argv[1:4]; PREV = sys.argv[4] if len(sys.argv) > 4 else None
MD = BASE+'/models/map_objects/gt/'; TX = BASE+'/textures/gt/'; PI = math.pi; M = {}; R = np.random.default_rng(9)
def src(n, k='d', s=1024, mode='RGB'): return np.asarray(Image.open('%s/%s_%s.jpg' % (SRC, n, k)).convert(mode).resize((s, s), Image.LANCZOS), float)/255
def tex(n, tint=(1, 1, 1), s=1024, relief=.6, ao=.6, gain=1.0): d = src(n, 'd', s); A = src(n, 'a', s, 'L')[..., None]; nr = src(n, 'n', s); return np.clip(d*(1-ao+ao*A)*(1+relief*((nr[..., :1]-.5)+(nr[..., 1:2]-.5)))*np.array(tint)*gain, 0, 1)
# --- bark and trees -----------------------------------------------------------------------------------------
b = tex('japanese_sycamore', (.92, .95, .86)); ms = sm(.47, .66, fbm(1024, 1024, 4, 4, 5, .55, 5))[..., None]*.55; save_img(b*(1-ms)+np.array([74, 92, 40])/255*(.5+fbm(1024, 1024, 60, 60, 3, .6, 6))[..., None]*ms, MD+'bark')
save_img(tex('palm_bark', (.9, .88, .82), 512), MD+'palmbark'); save_img(tex('thatch_roof_angled', (.82, .74, .6)), MD+'thatch'); save_img(tex('bark_brown_02', (.7, .62, .55), 512), MD+'wood')
def leaf(im, x, y, ang, L, W, col, rib=True):
    d = ImageDraw.Draw(im); t = np.linspace(0, 1, 12); w = W*np.sin(PI*t**.8)**.8; ca, sa = math.cos(ang), math.sin(ang); f = lambda u, v: (x+ca*u-sa*v, y+sa*u+ca*v)
    a = [f(L*q, k) for q, k in zip(t, w)]; bb = [f(L*q, -k) for q, k in zip(t, w)]; c2 = tuple(int(v*.78) for v in col); d.polygon(a+[f(L, 0), f(0, 0)], fill=col+(255,)); d.polygon(bb+[f(L, 0), f(0, 0)], fill=c2+(255,))
    if rib: d.line([f(0, 0), f(L*.93, 0)], fill=tuple(min(255, int(v*1.4)) for v in col)+(255,), width=max(1, int(W*.16)))
def bleed(im, path, fill):
    a = np.asarray(im, float)/255; al = a[..., 3:] > .5; rgb = np.where(al, a[..., :3], 0); w = al.astype(float); B = nd.gaussian_filter(rgb, (9, 9, 0))/np.maximum(nd.gaussian_filter(w, (9, 9, 0)), 1e-3); rgb = np.where(al, rgb, np.where(nd.gaussian_filter(w, (9, 9, 0)) > .002, B, np.array(fill)/255)); save_img(np.dstack([rgb, a[..., 3]]), path)
def green(k=1.0): h = R.random(); return tuple(int(v*k*R.uniform(.75, 1.15)) for v in ((62+40*h), (88+14*h), (38-8*h)))
im = Image.new('RGBA', (1024, 1024)); 
for lay in range(3):
    for i in range(26):
        x, y = 512+R.normal(0, 40), 512+R.normal(0, 40); a = R.uniform(0, 2*PI); n = R.integers(9, 15); st = 34
        for k in range(n):
            x2, y2 = x+math.cos(a)*st, y+math.sin(a)*st
            if not (50 < x2 < 974 and 50 < y2 < 974): break
            ImageDraw.Draw(im).line([(x, y), (x2, y2)], fill=(58, 46, 32, 255), width=max(2, 7-k//2)); x, y = x2, y2; a += R.normal(0, .16)
            if k > 1:
                for s in (-1, 1): leaf(im, x, y, a+s*R.uniform(.6, 1.1), R.uniform(48, 78), R.uniform(10, 16), green(.62+.2*lay))
        leaf(im, x, y, a, 66, 14, green(.62+.2*lay))
bleed(im, MD+'canopy', (50, 66, 30))
def frond(n, L, W, path, drop=.12):
    im = Image.new('RGBA', (512, 1024)); d = ImageDraw.Draw(im)
    for i in range(n):
        t = i/(n-1); y = 1000-t*930; l = L*min(1, .35+t*2.2)*(1-.75*max(0, t-.55)/.45)
        for s in (-1, 1): leaf(im, 256, y, (-PI/2)+s*(1.25-.75*t+R.normal(0, .04)), l*R.uniform(.92, 1.05), W, green(.95), rib=W > 5)
    d.line([(256, 1023), (256, 60)], fill=(104, 96, 54, 255), width=9); bleed(im, path, (60, 80, 34))
frond(46, 268, 9, MD+'frond'); frond(74, 230, 6.5, MD+'tfrond')
y, x = np.mgrid[0:1024, 0:256]; dx = np.abs(x-127.5)/127.5; vein = .5+.5*np.sin((y*1.0-dx*90)*.42); shp = dx < np.clip(np.sin(PI*np.clip(y/1023, 0, 1)**.75)**.55, 0, 1)*.97; slit = (fbm(1024, 256, 1, 40, 3, .6, 8) > .60) & (dx > .3); g = (np.array([84, 122, 46])/255)*(.75+.3*vein)[..., None]*(1.1-.3*dx)[..., None]+np.exp(-(dx/.035)**2)[..., None]*np.array([.35, .34, .16]); save_img(np.dstack([g*(.8+.4*fbm(1024, 256, 6, 16, 4, .5, 9))[..., None], (shp & ~slit).astype(float)]), MD+'banana')
def card(m, t, c, u, v, n):
    c, u, v = map(np.array, (c, u, v)); G = np.array([[c-u-v, c-v, c+u-v], [c-u, c+np.array(n)*np.linalg.norm(u)*.18, c+u], [c-u+v, c+v, c+u+v]]); I = np.arange(9).reshape(3, 3); T = [q for i in range(2) for j in range(2) for q in ((I[i, j], I[i, j+1], I[i+1, j+1]), (I[i, j], I[i+1, j+1], I[i+1, j]))]; U, V = np.meshgrid((0, .5, 1), (1, .5, 0)); m.add(t, G.reshape(-1, 3), np.stack([U.ravel(), V.ravel()], 1), T, N=np.repeat([np.array(n, float)/np.linalg.norm(n)], 9, 0))
def tree(seed, H=660, r0=25, k=.4, far=False):
    r = np.random.default_rng(seed); m = Mesh(); n = 12 if far else 34; z = np.linspace(-30, H, 6) if far else np.r_[np.linspace(-30, 170, 8), np.linspace(230, H, 5)]; a = np.linspace(-PI, PI, n+1); A, Z = np.meshgrid(a, z); q = r0*(1-.42*np.clip(Z, 0, H)/H); nf = r.integers(5, 8)
    for i in range(nf): c = 2*PI*i/nf+r.uniform(-.3, .3); d = (A-c+PI) % (2*PI)-PI; tw = d+Z*.0012; q = q+r.uniform(55, 105)*np.exp(-np.clip(Z+30, 0, None)/r.uniform(48, 78))*np.exp(-(tw/.17)**2)+2.6*np.exp(-(tw/.3)**2)
    lx, ly = r.normal(0, 30, 2); bx, by = lx*(Z/H)**2, ly*(Z/H)**2; q[:, -1] = q[:, 0]; P = np.stack([np.cos(A)*q+bx, np.sin(A)*q+by, Z], -1); U, V = np.meshgrid(np.linspace(0, 3, n+1), z/170); m.grid('bark', P, U, V); top = np.array([lx, ly, H-6])
    for i in range(6):
        c = 2*PI*i/6+r.uniform(-.4, .4); L = r.uniform(190, 330); s = np.array([math.cos(c), math.sin(c), 0]); b0 = top-(0, 0, r.uniform(0, 130)); p1 = b0+s*L*.45+(0, 0, L*.36); p2 = b0+s*L+(0, 0, L*r.uniform(.4, .7)); m.tube('bark', [b0, p1, p2], [r0*.42, r0*.26, 3], 7, 1, .006, 8) if not far else None
        for f in ((.6, 1.0) if far else (.45, .7, .9, 1.05)):
            o = b0+(p2-b0)*f+r.normal(0, 26, 3); w = r.uniform(120, 175); ax = r.uniform(0, 2*PI); u = np.array([math.cos(ax), math.sin(ax), r.normal(0, .25)])*w; v = np.array([-math.sin(ax), math.cos(ax), r.normal(0, .3)])*w; card(m, 'canopy', o, u*(1.35 if far else 1), v*(1.35 if far else 1), (0, 0, 1)); card(m, 'canopy', o+(0, 0, -20), u*.8, np.array([0, 0, w*.62]), (s[0]*.6, s[1]*.6, .5))
        if i % 2 == 0 and not far: e = b0+(p2-b0)*r.uniform(.4, .8); zz = r.uniform(40, 330); m.tube('wood', [e, (e[0]+r.normal(0, 22), e[1]+r.normal(0, 22), (e[2]+zz)/2), (e[0]+r.normal(0, 26), e[1]+r.normal(0, 26), zz)], [2.4, 1.8, 1.0], 5, 1, .02, 9)
    return m.scaled(k)
for i in range(4): M['tree%d' % (i+1)] = tree(100+i, 600+i*50, 23+i*3); M['ftree%d' % (i+1)] = tree(100+i, 600+i*50, 27+i*3, far=True)
def fan(m, t, top, n, L, W, rise, droop, seed, seg=8, fold=.22):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = 2*PI*i/n*1.0+r.uniform(-.25, .25)+(i % 2)*.2; l = L*r.uniform(.8, 1.1); up = rise*r.uniform(.3, 1.15); u = np.linspace(0, 1, seg+1); c = np.stack([np.cos(a)*l*u*(1-.12*u), np.sin(a)*l*u*(1-.12*u), up*np.sin(u*PI*.62)*l-droop*l*u**2.3], 1)+np.array(top); s = np.array([-math.sin(a), math.cos(a), 0]); G = np.stack([c+s*W-np.array([0, 0, fold*W]), c, c-s*W-np.array([0, 0, fold*W])], 1); U, V = np.meshgrid((0, .5, 1), 1-u); m.grid(t, G, U, V)
def fronded(kind, seed):
    r = np.random.default_rng(seed); m = Mesh(); H = dict(palm=300, fern=150)[kind]*r.uniform(.8, 1.15); lean = r.normal(0, 34, 2); top = (lean[0], lean[1], H); m.tube('palmbark', [(0, 0, -12), (lean[0]*.1, lean[1]*.1, H*.35), (lean[0]*.5, lean[1]*.5, H*.72), top], [9, 6.4, 5.6, 5.2] if kind == 'palm' else [9, 7, 6, 7], 11, 2, .022, 16)
    if kind == 'palm': fan(m, 'frond', top, 15, 165, 40, .55, .75, seed)
    else: fan(m, 'tfrond', top, 17, 120, 27, .5, .62, seed)
    return m
for i in (1, 2): M['palm%d' % i] = fronded('palm', 200+i); M['treefern%d' % i] = fronded('fern', 210+i)
def banana(seed):
    r = np.random.default_rng(seed); m = Mesh(); m.tube('palmbark', [(0, 0, -8), (2, 1, 40), (4, 2, 72)], [9, 6.5, 4.5], 9, 1, .02, 8); fan(m, 'banana', (4, 2, 66), 8, 110, 17, 1.05, .8, seed, 8, .3); return m
M['banana1'], M['banana2'] = banana(301), banana(302)
# --- scanned plants and rocks -----------------------------------------------------------------------------------
import bpy
def scan(name, out, picks, scale, texn, tint=(1, 1, 1)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='%s/%s/%s.gltf' % (MOD, name, name)); d = '%s/%s/textures/%s_diff_1k.jpg' % (MOD, name, name); save_img(np.asarray(Image.open(d).convert('RGB'), float)/255*np.array(tint), MD+texn)
    for i, (sub, tris) in enumerate(picks):
        o = [q for q in bpy.data.objects if q.type == 'MESH' and q.name.endswith(sub)][0]; o.data.transform(o.matrix_world); o.matrix_world.identity(); nt = sum(len(p.vertices)-2 for p in o.data.polygons)
        if nt > tris: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tris/nt
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); uv = me.uv_layers.active.data; key = {}; V, UV, T, N = [], [], [], []
        for t in me.loop_triangles:
            q = []
            for li in t.loops:
                vi = me.loops[li].vertex_index; u = tuple(round(v, 4) for v in uv[li].uv)
                if (vi, u) not in key: key[vi, u] = len(V); V.append(tuple(me.vertices[vi].co)); UV.append((u[0], 1-u[1])); N.append(tuple(me.vertices[vi].normal))
                q.append(key[vi, u])
            T.append(q)
        V = np.array(V); V[:, :2] -= (V[:, :2].min(0)+V[:, :2].max(0))/2; V[:, 2] -= V[:, 2].min(); N = np.array(N)
        if texn != 'rock': N = N*np.array([1, 1, .3])+np.array([0, 0, .9]); N /= np.linalg.norm(N, axis=1, keepdims=True)
        m = Mesh(); m.add(texn, V*scale, UV, T, N=N); M['%s%d' % (out, i+1)] = m
scan('fern_02', 'fern', (('_a', 420), ('_b', 700), ('_c', 650), ('_d', 420)), 52, 'fern', (.92, 1.02, .8)); scan('anthurium_botany_01', 'anth', (('_a', 560), ('_b', 520)), 62, 'anth', (1.25, 1.35, 1.1)); scan('calathea_orbifolia_01', 'cala', (('_a', 520), ('_b', 380)), 70, 'cala', (1.1, 1.2, 1)); scan('rock_moss_set_01', 'rock', (('rock01', 420), ('rock02', 420), ('rock04', 420)), 26, 'rock', (.8, .82, .78))
# --- the spirit house: a steep roof like a bow, its painted front leans over the place ------------------------------
def house():
    m = Mesh(); X = np.linspace(0, 1, 15); n = 15; W = 170; ridge = lambda x: 300+190*(1-x)**1.7
    for s in (-1, 1):
        G, N = np.zeros((15, n, 3)), None
        for i, x in enumerate(X):
            for j, t in enumerate(np.linspace(0, 1, n)): h = ridge(x); w = W*(1-.22*x); G[i, j] = (70*(1-t)**1.2*(1-x)-430*x-0, s*w*(t**1.35), h-(h-34)*t**.86)
        U, V = np.meshgrid(np.linspace(0, 3.2, n), np.linspace(0, 4, 15)); m.grid('thatch', G, V, U); m.grid('thatch', G*np.array([1, .95, 1])-np.array([6, 0, 7]), V, U, True); m.tube('thatch', [G[0, j] for j in (0, 3, 6, 9, 12, 14)], [9, 9, 8, 8, 8, 7], 8, 1, .02, 14)
    m.tube('thatch', [(76-506*x, 0, ridge(x)+4) for x in X[::2]], 9, 8, 1, .02, 20)
    def halfw(z, rx): h = ridge(rx); t = np.clip((h-z)/(h-34), 0, 1)**(1/.86); return W*.97*t**1.35*(1 if rx < .5 else .80)
    door = lambda z: 36.0 if z < 58 else 36*math.sqrt(max(0, 1-((z-58)/32)**2))          # half width of the opening
    def wall(x0, tx, rx, inner, hole):
        """gable wall in two halves, so that the door stays open; inner looks into the room"""
        zs = np.r_[np.linspace(-14, 58, 5), np.linspace(64, 90, 6), np.linspace(110, ridge(rx)-8, 9)]
        for s in (-1, 1):
            G = np.zeros((len(zs), 9, 3)); U = np.zeros(G.shape[:2]); Vv = np.zeros(G.shape[:2])
            for i, z in enumerate(zs):
                v = max(0, (z-26)/(ridge(rx)-42)); w = halfw(max(z, 34), rx); a = door(z) if hole else 0
                for j, u in enumerate(np.linspace(0, 1, 9)): y = s*(a+(max(w, a)-a)*u); G[i, j] = (x0+(42*v**1.3 if hole else 0)+inner*3, y, z); U[i, j] = .5+y/(2*W); Vv[i, j] = 1-min(v, 1)*.98-.005
            m.grid(tx, G, U, Vv, (s > 0) != (inner != 0), weld=False)
    wall(-34, 'facade', .07, 0, True); wall(-34, 'wood', .07, -1, True); wall(-396, 'wood', .92, 0, False); wall(-396, 'wood', .92, 1, False)
    for s in (-1, 1):       # low side walls under the eaves, outside and inside
        for o in (0, 1): G = np.array([[(x, s*(W*(1-.22*(-x/430))*.97-o*3), z) for x in np.linspace(-30, -398, 8)] for z in (-14, 14, 44)]); m.grid('wood', G, *np.meshgrid(np.linspace(0, 3, 8), (1, .85, .7)), (s > 0) != (o > 0), weld=False)
        for x in (-110, -205, -300): r_ = ridge(-x/430); t_ = (70/(W*(1-.22*(-x/430))))**(1/1.35); top = r_-(r_-34)*t_**.86; m.tube('wood', [(x, s*70, -14), (x+1, s*70, top*.5), (x, s*70, top+4)], [7, 6], 9, 1, .01, 6); m.tube('wood', [(x, s*70, top-14), (x, 0, top-8)], 4.5, 7, 1, .01, 4)
    for y in (-150, -75, 75, 150): m.tube('wood', [(-24, y, -30), (-22, y, 60)], [8, 7], 9, 1, .01, 5)
    for s in (-1, 1): m.tube('wood', [(-20, s*186, 30), (-17, s*110, 33), (-18, s*46, 34)], 7, 9, 1, .01, 8)
    for z in (0, 1): m.tube('wood', [(-30+z*2, -42, -8), (-28, -40, 62), (-28, 0, 97), (-28, 40, 62), (-30+z*2, 42, -8)], 6-z*3, 8, 1, .02, 14)
    return m.scaled(.5)
M['house'] = house(); save_img(np.zeros((16, 16, 3))+.02, MD+'black')
import shutil; shutil.copy(TX+'facade.jpg', MD+'facade.jpg')
# --- wood for the fire ----------------------------------------------------------------------------------------------
def pyre():
    m = Mesh(); r = np.random.default_rng(4)
    for i in range(15): a = 2*PI*i/15+r.uniform(-.1, .1); d = r.uniform(44, 62); q = r.uniform(4.5, 8); m.tube('wood', [(d*math.cos(a), d*math.sin(a), -4), (6*math.cos(a+.6), 6*math.sin(a+.6), r.uniform(66, 104))], [q, q*.6], 8, 1, .012, 6)
    return m
M['pyre'] = pyre()
# --- ground pictures ---------------------------------------------------------------------------------------------------
f = tex('forest_leaves_03', (.78, .74, .62)); g = tex('forest_floor', (.7, .76, .56)); mk = sm(.42, .6, fbm(1024, 1024, 4, 4, 5, .55, 14))[..., None]; save_img(f*(1-mk)+g*mk, TX+'floor')
S = 2048; e = tex('mud_forest', (1.0, .86, .7), 1024); e = np.tile(e, (4, 4, 1))[::2, ::2]; e2 = np.tile(tex('brown_mud_leaves_01', (.95, .85, .7), 1024), (4, 4, 1))[::2, ::2]; y, x = np.mgrid[0:S, 0:S]; X, Y = (x-S/2)/S*1500, (S/2-y)/S*1500; r = np.hypot(X, Y); n1 = fbm(S, S, 6, 6, 6, .55, 15); n2 = fbm(S, S, 20, 20, 4, .5, 16)
k = sm(.42, .58, n2)[..., None]; e = e*1.25; img = e*(1-k*.7)+e2*k*.7; ring = np.exp(-((r-(230+40*(n1-.5)*4))/60)**2)[..., None]; img = img*(1+.35*ring)+np.array([.10, .07, .045])*ring; ash = (1-sm(70, 150+120*(n2-.4), r))[..., None]; img = img*2.7; img = img*(1-ash)+(np.array([.10, .095, .09])*(.5+1.3*fbm(S, S, 90, 90, 3, .6, 17))[..., None])*ash
al = 1-sm(430, 660, r+(n1-.5)*620+(n2-.5)*160); path = (1-sm(34, 74, np.abs(X-70*np.sin(Y/190))+(n2-.5)*90))*(Y < 0)*(1-sm(690, 745, r)); al = np.maximum(al, path)*(1-sm(690, 748, np.maximum(np.abs(X), np.abs(Y)))); save_img(np.dstack([img, al]), MD+'clearing')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from giants_land import height
ga = np.linspace(-748, 748, 45); m = Mesh(); m.grid('clearing', np.array([[(x, y, height(x, y)+1.6) for x in ga] for y in ga]), *np.meshgrid((ga+750)/1500, (750-ga)/1500)); M['clearing'] = m.scaled(.5)
# --- the border: a strip of pebbles like a dry creek bed, 160 wide with soft edges -------------------------
import giants_land as land
pb = tex('pebble_ground_01')[:512]*.6+tex('rocks_ground_02')[:512]*.4; g1 = pb.mean(2, keepdims=True); pb = np.clip((pb/pb.mean())**1.35*.50, 0, 1); n1, n2, n3 = fbm(512, 1024, 8, 3, 5, .6, 61), fbm(512, 1024, 40, 20, 3, .6, 62), fbm(512, 1024, 14, 7, 4, .6, 63); v = np.abs(np.linspace(-1, 1, 512))[:, None]
al = np.clip(1-sm(.30, 1.0, v+(n1-.5)*.9+(n2-.5)*.45), 0, 1)*(1-sm(.80, 1, v)); stones = sm(.46, .60, nd.gaussian_filter(g1[..., 0]/g1.mean()*.5, 1.2))        # single stones in loose groups, leaves between them: chosen by the user from four versions (shore_variants.py)
save_img(np.dstack([pb*np.array([.95, .97, .92]), al*(.12+.88*sm(.44, .60, n3))*(.25+.75*stones)*.8]), MD+'shore')
nA, rows = 420, []
for w in np.linspace(-1, 1, 7): rows.append([(math.cos(a)*(land.shore(a)+w*95), math.sin(a)*(land.shore(a)+w*95)) for a in np.linspace(0, 2*PI, nA+1)])
Gs = np.array([[(x, y, land.floor_z(x, y)+2.6) for x, y in q] for q in rows]); Us, Vs = np.meshgrid(np.linspace(0, 38, nA+1), np.linspace(0, 1, 7)); I = np.arange(7*(nA+1)).reshape(7, nA+1); T = []
for k in range(nA):
    x, y = Gs[3, k, :2]
    if abs(x-land.stream(y)) < 105: continue          # not under the water
    for r in range(6): a, b, c2, d2 = I[r, k], I[r, k+1], I[r+1, k+1], I[r+1, k]; T += [(a, b, c2), (a, c2, d2)]
m = Mesh(); m.add('shore', Gs.reshape(-1, 3), np.stack([Us.ravel(), Vs.ravel()], 1), T); [p.__setitem__(2, np.where(p[2][:, 2:] < 0, -p[2], p[2])) for p in m.parts]; M['shore'] = m.scaled(.2)
# --- night sky -----------------------------------------------------------------------------------------------------------
D = lambda yaw, el: np.array([np.cos(np.radians(yaw))*np.cos(np.radians(el)), np.sin(np.radians(yaw))*np.cos(np.radians(el)), np.sin(np.radians(el))]); MOON = D(62, 40); S = 1024; c = (np.arange(S)+.5)/S*2-1; s, t = np.meshgrid(c, -c); o = np.ones_like(s); F = dict(rt=(o, -s, t), lf=(-o, s, t), bk=(s, o, t), ft=(-s, -o, t), up=(-t, -s, o), dn=(t, -s, -o)); ME1 = np.cross(MOON, (0, 0, 1)); ME1 /= np.linalg.norm(ME1); ME2 = np.cross(ME1, MOON)
def moon_face():
    """one picture for the whole disc: it lies on the edge of two sky pictures, so it must not be made for each of them"""
    y, x = np.mgrid[0:512, 0:512]; u, v = x/255.5-1, 1-y/255.5; r2 = u*u+v*v; q = np.random.default_rng(14); w = (fbm(512, 512, 5, 5, 5, .55, 85)-.5)*.34; f = np.ones((512, 512))*.94+.10*(fbm(512, 512, 22, 22, 4, .6, 86)-.5)
    wa, wb = (fbm(512, 512, 4, 4, 5, .55, 88)-.5)*.75, (fbm(512, 512, 4, 4, 5, .55, 89)-.5)*.75; sea = np.zeros((512, 512))
    for a, b, s in ((-.36, .44, .30), (-.62, .14, .28), (-.46, -.12, .26), (-.18, -.34, .22), (.10, .42, .20), (.32, .24, .24), (.54, .02, .20), (.36, -.12, .16), (.70, .36, .12)): sea += np.exp(-(np.hypot(u+wa-a, v+wb-b)/s)**2)
    f -= .34*sm(.34, .80, sea+w*.9)*(.80+.5*(fbm(512, 512, 12, 12, 4, .6, 90)-.3))            # the dark seas flow into each other
    for i in range(46):
        a, b = q.uniform(-.85, .85, 2); s = .012+.05*q.random()**3; e = np.hypot(u-a, v-b)/s; f += .10*np.exp(-((e-1)/.28)**2)-.07*(e < .8)
    e = np.hypot(u+.12, v+.66); f += .16*np.exp(-(e/.07)**2)+.05*np.exp(-(e/.4)**2)*(fbm(512, 512, 40, 40, 2, .5, 87) > .52); return np.clip(f, .3, 1.1)*(.80+.20*np.sqrt(np.clip(1-r2, 0, 1)))
MTEX = moon_face(); cl = fbm(2048, 2048, 6, 9, 8, .55, seed=81); rr = np.random.default_rng(3); st = rr.normal(size=(5200, 3)); st /= np.linalg.norm(st, axis=1, keepdims=True); mag = rr.pareto(2.2, 5200)*.16+.08; hue = rr.random(5200)
gal = np.array([.35, .72, .6]); gal /= np.linalg.norm(gal); os.makedirs(TX+'env', exist_ok=True)
for kf, v3 in F.items():
    d = np.stack(v3, -1); L = np.linalg.norm(d, axis=-1, keepdims=True); d = d/L; el = d[..., 2]; h = np.exp(-np.clip(el, 0, 1)*4.5)[..., None]; img = np.array([.020, .032, .062])*(1-h)+np.array([.075, .115, .135])*h; z = np.maximum(el, .05); ix, iy = ((d[..., 0]/z*170) % 2048).astype(int), ((d[..., 1]/z*170) % 2048).astype(int); q = cl[iy, ix]; mw = np.exp(-((d@gal)/.2)**2)*np.clip((q-.36)*3, 0, 1); img = img+mw[..., None]*np.array([.075, .085, .115])*np.clip(el*3, 0, 1)[..., None]
    base = [np.array(a) for a in v3]; fw = np.array([a[S//2, S//2] for a in base]).round(); star = np.zeros((S, S, 3)); inv = st@fw
    ax = {'rt': (lambda p: (-p[1], p[2])), 'lf': (lambda p: (p[1], p[2])), 'bk': (lambda p: (p[0], p[2])), 'ft': (lambda p: (-p[0], p[2])), 'up': (lambda p: (-p[1], -p[0])), 'dn': (lambda p: (-p[1], p[0]))}[kf]
    for p, w, m0, hu in zip(st, inv, mag, hue):
        if w < .5 or p[2] < .04: continue
        a, bb = ax(p/w)
        if abs(a) < .995 and abs(bb) < .995: i, j = int((1-bb)/2*S), int((a+1)/2*S); cc = np.array([1, .9, .78])*hu+np.array([.75, .86, 1])*(1-hu); star[i, j] += cc*min(1.0, m0*2.0); 
    img += np.minimum(nd.gaussian_filter(star, (.55, .55, 0))*2.4, 1); an = np.degrees(np.arccos(np.clip(d@MOON, -1, 1)))[..., None]; cm = (sm(.5, .7, q)*np.clip(el*4, 0, 1))[..., None]; img = img*(1-cm*.75)+np.array([.10, .13, .17])*cm*(.35+1.7*np.exp(-an/22)); img += np.array([.40, .47, .55])*(.42*np.exp(-an/4.5)+.20*np.exp(-an/17)); disc = np.clip((3.0-an)*7, 0, 1); mu, mv = (d@ME1)/math.sin(math.radians(3.0)), (d@ME2)/math.sin(math.radians(3.0)); img = img*(1-disc)+nd.map_coordinates(MTEX, [np.clip((1-mv)*255.5, 0, 511), np.clip((mu+1)*255.5, 0, 511)], order=1)[..., None]*np.array([.98, .97, .91])*disc
    save_img(img+(rr.random(img.shape)-.5)/255*1.5, TX+'env/night_'+kf, 95)
# --- energy field of the cages, water ---------------------------------------------------------------------------
y, x = np.mgrid[0:256, 0:256]; ln = np.exp(-(((y % 32)-16)/1.6)**2)*.55+np.exp(-(((x % 128)-64)/2.0)**2)*.35+.10*fbm(256, 256, 8, 8, 4, .6, 41); save_img(ln[..., None]*np.array([1.0, .24, .12]), TX+'field')
wv = fbm(512, 512, 10, 10, 5, .5, 43)-fbm(512, 512, 10, 10, 5, .5, 44); wv = np.exp(-(wv/.05)**2); save_img(wv[..., None]*np.array([.30, .40, .46])*.5+np.array([.02, .035, .04]), TX+'water')
# --- moonlight in the mist: a soft glow that dv_giants.cpp hangs in the north-east, behind the near trunks -------
y, x = np.mgrid[0:256, 0:256]; r = np.hypot((x-127.5)/127.5, (y-127.5)/127.5); gl = np.clip(1-r, 0, 1)**2.2*(.80+.4*fbm(256, 256, 4, 3, 4, .55, 71)); save_img(np.repeat(gl[..., None], 3, 2), TX+'moonglow')
# --- shaders ---------------------------------------------------------------------------------------------------------------
ALPHA = {'gt_leaves', 'post_wing', 'canopy', 'frond', 'tfrond', 'banana'}; FIG = 'gt_skin gt_rope gt_eye gt_tongue gt_leaves giant1_body giant1_head giant2_body giant2_head great_head spirit1 spirit2 post post_wing drum sitter_mask elder'.split(); BAKED = 'bark palmbark wood thatch black facade canopy frond tfrond banana fern anth cala rock'.split(); o = []
for n in FIG+BAKED: o.append('models/map_objects/gt/%s\n{\n%s\tcull\ttwosided\n%s\t{\n\t\tmap models/map_objects/gt/%s\n%s\t\trgbGen %s\n%s\t}\n}\n' % (n, '\tqer_editorimage\tmodels/map_objects/gt/%s\n' % n, '\tsurfaceparm\tnonsolid\n\tsurfaceparm\ttrans\n\tsurfaceparm\talphashadow\n\tsurfaceparm\tnomarks\n' if n in ALPHA else '', n, '\t\talphaFunc GE128\n' if n in ALPHA else '', 'lightingDiffuse' if n in FIG else 'exactVertex', '\t\tdepthWrite\n' if n in ALPHA else ''))
for i, n in enumerate(FIG+BAKED):
    if n in FIG or n in ('facade', 'thatch'):
        k = o[i].rstrip().rstrip('}').rstrip(); o[i] = k+'\n\t{\n\t\tmap models/map_objects/gt/%s\n\t\tblendFunc GL_ONE GL_ONE\n\t\tdepthFunc equal\n\t\trgbGen %s\n%s\t}\n}\n' % (n, 'lightingDiffuse' if n in FIG else 'exactVertex', '\t\talphaFunc GE128\n' if n in ALPHA else '')
e = FIG.index('gt_eye'); o[e] = o[e].rstrip().rstrip('}').rstrip()+'\n\t{\n\t\tmap models/map_objects/gt/gt_eye\n\t\tblendFunc GL_ONE GL_ONE\n\t\trgbGen const ( 0.20 0.18 0.13 )\n\t}\n}\n'       # eyes shine a little in the dark
o.append('''models/map_objects/gt/clearing
{
	qer_editorimage	models/map_objects/gt/clearing
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	q3map_lightmapSampleSize	12
	{
		map models/map_objects/gt/clearing
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen exactVertex
	}
}
models/map_objects/gt/shore
{
	qer_editorimage	models/map_objects/gt/shore
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/map_objects/gt/shore
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen exactVertex
	}
	{
		map models/map_objects/gt/shore
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen const ( 0.12 0.15 0.17 )
	}
}
textures/gt/floor_terrain
{
	qer_editorimage	textures/gt/floor
	q3map_nonplanar
	q3map_shadeAngle	110
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	12
	{
		map $lightmap
	}
	{
		map textures/gt/floor
		blendFunc GL_DST_COLOR GL_ZERO
	}
}
textures/gt/pole
{
	qer_editorimage	models/map_objects/gt/wood
	{
		map $lightmap
	}
	{
		map models/map_objects/gt/wood
		blendFunc GL_DST_COLOR GL_ZERO
	}
}
textures/gt/field
{
	qer_editorimage	textures/gt/field
	surfaceparm	nomarks
	surfaceparm	trans
	surfaceparm	nonopaque
	q3map_nolightmap
	cull	twosided
	{
		map textures/gt/field
		blendFunc GL_ONE GL_ONE
		rgbGen wave sin 0.5 0.12 0 0.7
		tcMod scroll 0 0.22
	}
	{
		map textures/gt/field
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.25 0.25 0.25 )
		tcMod scale 0.5 0.5
		tcMod scroll 0.05 -0.13
	}
}
textures/gt/water
{
	qer_editorimage	textures/gt/water
	surfaceparm	water
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nonopaque
	surfaceparm	nomarks
	q3map_nolightmap
	cull	twosided
	{
		map textures/gt/water
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.30 0.42 0.50 )
		alphaGen const 0.72
		tcMod scale 0.5 0.5
		tcMod scroll 0.006 0.045
	}
	{
		map textures/gt/water
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.55 0.62 0.70 )
		tcMod scale 0.31 0.31
		tcMod scroll -0.012 0.03
	}
}
textures/gt/waterside
{
	surfaceparm	water
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nonopaque
	surfaceparm	nodraw
	surfaceparm	nomarks
	q3map_nolightmap
}
textures/gt/moonglow
{
	cull	twosided
	{
		clampmap textures/gt/moonglow
		blendFunc GL_ONE GL_ONE
		rgbGen entity
	}
}
textures/gt/haze
{
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	fog
	surfaceparm	trans
	q3map_nolightmap
	fogparms	( 0.050 0.082 0.095 ) 3600.0
}
textures/gt/sky
{
	qer_editorimage	textures/gt/env/night_ft
	surfaceparm	sky
	surfaceparm	noimpact
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_sunExt	0.62 0.78 1.0 190 62 48 1 4
	q3map_skyLight	110 3
	q3map_lightRGB	0.55 0.75 1.0
	notc
	skyParms	textures/gt/env/night 512 -
}
'''); open(BASE+'/shaders/gt.shader', 'w').write('\n'.join(o))
sl = BASE+'/shaders/shaderlist.txt'; q = open(sl).read(); open(sl, 'w').write(q if 'gt' in q.split() else q.rstrip()+'\ngt\n')
for k, m in M.items(): print(k, m.md3(MD+k+'.md3'))
if PREV:
    from preview import shot
    os.makedirs(PREV, exist_ok=True)
    for k in ('tree1', 'tree3', 'palm1', 'treefern1', 'banana1', 'house', 'fern2', 'anth1', 'cala1', 'pyre'): shot(M[k], MD, PREV+'/'+k+'.png', (700, 700), (1, -.5, .3))
