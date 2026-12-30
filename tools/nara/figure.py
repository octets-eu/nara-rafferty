"""The whole figure of Nara Rafferty with her outfit. Usage: venv/bin/python nara/figure.py <output dir> [view ...]"""
import sys, os, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from portrait import *; import portrait
W_ = json.load(open(D+'/rigs/default_weights.mhw'))['weights']; UNB = lambda V: np.c_[V[:, 0], V[:, 2], -V[:, 1]]
GROUPS = dict(arm=('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger'), upper=('upperarm',), fore=('lowerarm',), hand=('wrist', 'metacarpal'), fing=('finger',), leg=('upperleg',), shin=('lowerleg',), foot=('foot', 'toe'), head=('head', 'jaw', 'neck', 'oris', 'orbic', 'levator', 'risor', 'oculi', 'eye', 'special', 'tongue'), clav=('clavicle', 'shoulder'), f1=('finger1',), f2=('finger2', 'metacarpal1'), f3=('finger3', 'finger4', 'finger5'), jaw=('jaw',))
def cloth(name, col, rough=.6, spec=.4, scale=9, bump=.25, col2=None, metal=0):
    """material with a grain that needs no picture"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal
    c = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8; l.new(c.outputs['Object'], t.inputs['Vector']); r_ = n.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position = .32; r_.color_ramp.elements[1].position = .70; r_.color_ramp.elements[0].color = (*[x*.55 for x in col], 1); r_.color_ramp.elements[1].color = (*(col2 or [min(1, x*1.5) for x in col]), 1); l.new(t.outputs['Fac'], r_.inputs['Fac']); l.new(r_.outputs['Color'], b.inputs['Base Color']); q = n.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .03; l.new(t.outputs['Fac'], q.inputs['Height']); l.new(q.outputs['Normal'], b.inputs['Normal']); return m
class Dense:
    """the skin with finer faces and the weights of its limbs, in the pose of the picture"""
    def __init__(s, H, down=27):
        F = [H.F[i] for i in H.body]; me = bpy.data.meshes.new('d'); me.from_pydata(H.V.tolist(), [], [list(map(int, f)) for f in F]); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o)
        for g, pre in GROUPS.items():
            w = np.zeros(len(H.V))
            for b, L in W_.items():
                if b.startswith(pre):
                    for v, x in L: w[int(v)] += x
            a = me.attributes.new(g, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(w, 0, 1))
        m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); s.V = np.array([v.co[:] for v in e.vertices]); s.W = {g: np.array([x.value for x in e.attributes[g].data]) for g in GROUPS}; s.F = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o)
        used = np.unique(np.concatenate(s.F)); mask = np.zeros(len(s.V), bool); mask[used] = True; s.used = mask; s.N = normals(s.V, s.F)
def joint(H, n): return H.V[[v for i, g in enumerate(H.G) if g == 'joint-'+n for v in H.F[i]]].mean(0)
def pose(H, V, arm, sh, down):
    """lowers the arms"""
    V = V.copy()
    for s in (-1, 1):
        c = sh[s]; a = math.radians(down)*-s; R_ = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); w = arm*(V[:, 0]*s > .5); q = (V-c)@R_.T+c; V = V*(1-w[:, None])+q*w[:, None]
    return V
def clip(Dn, f, off):
    """the part of the skin with f > 0, cut exactly, pushed out by off"""
    P = Dn.V+Dn.N*(off if np.isscalar(off) else off[:, None]); V, F, key = [], [], {}
    def vert(a, b=None):
        k = (a,) if b is None else (min(a, b), max(a, b))
        if k not in key: key[k] = len(V); V.append(P[a] if b is None else P[a]+(P[b]-P[a])*(f[a]/(f[a]-f[b])))
        return key[k]
    for q in Dn.F:
        if all(f[v] <= 0 for v in q): continue
        o = []
        for a, b in zip(q, q[1:]+q[:1]):
            if f[a] > 0: o.append(vert(a))
            if (f[a] > 0) != (f[b] > 0): o.append(vert(a, b))
        if len(o) >= 3: F.append(o)
    return np.array(V), F
def garment(name, Dn, f, off, m, thick=.05, sub=1, smooth=6):
    V, F = clip(Dn, f, off); o = add(name, V, np.zeros((len(V), 2)), F, F, m, 0); w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .012
    if smooth: k = o.modifiers.new('k', 'SMOOTH'); k.factor = .5; k.iterations = smooth
    t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = thick; t.offset = 1; t.use_even_offset = False
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(.02, thick*.35); b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 1.0
    return o
def box(c, size, m, rot=(0, 0, 0), bevel=.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=B(np.array([c]))[0], rotation=rot); o = bpy.context.object; o.scale = (size[0], size[2], size[1]); bpy.ops.object.transform_apply(location=False, rotation=False); b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def rod(a, b, r_, m, n=20): V, U, F, FT = tube([a, np.asarray(a)+(np.asarray(b)-a)*.5, b], [r_]*3, n=n); o = add('rod', V, U, F, FT, m, 0); o.modifiers.new('t', 'SOLIDIFY').thickness = .02; return o
def dress(H):
    sh = {1: joint(H, 'l-shoulder'), -1: joint(H, 'r-shoulder')}; Dn = Dense(H); aw = np.zeros(len(H.V))
    for b, L in W_.items():
        if b.startswith(GROUPS['arm']):
            for v, x in L: aw[int(v)] += x
    DOWN = 24; J = {k: joint(H, k) for k in ('neck', 'pelvis', 'spine-2', 'spine-1', 'l-knee', 'r-knee', 'l-ankle', 'r-ankle', 'l-elbow', 'r-elbow', 'l-hand', 'r-hand')}
    H.V = pose(H, H.V, np.clip(aw, 0, 1), sh, DOWN); Dn.V = pose(H, Dn.V, Dn.W['arm'], sh, DOWN); Dn.N = normals(Dn.V, Dn.F); me = H.skin_object.data; me.vertices.foreach_set('co', B(H.V).ravel()); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); cut_ = joint(H, 'pelvis')[1]+.35; bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < cut_ and max(abs(v.co.x) for v in f.verts) < 2.05-.0*cut_ and not any(aw[v.index] > .3 for v in f.verts)], context='FACES'); bm.to_mesh(me)        # nothing of the skin is needed below the belt
    x, y, z = Dn.V.T; ax = abs(x); W = Dn.W; nk, pv = J['neck'], J['pelvis']; el = {1: joint(H, 'l-elbow'), -1: joint(H, 'r-elbow')}; ha = {1: joint(H, 'l-hand'), -1: joint(H, 'r-hand')}; kn = {1: joint(H, 'l-knee'), -1: joint(H, 'r-knee')}; an = {1: joint(H, 'l-ankle'), -1: joint(H, 'r-ankle')}; sx = sh[1][0]; sy = sh[1][1]; big = 9.
    lea = cloth('lea', (.052, .031, .021), .34, .62, 13, .34); dark = cloth('dark', (.020, .021, .024), .50, .45, 12, .28); clo = cloth('clo', (.034, .036, .038), .80, .22, 6, .22); moss = cloth('moss', (.026, .034, .030), .82, .22, 5, .20, (.055, .062, .050)); brass = H.mats['brass']; steel = cloth('steel', (.30, .31, .33), .34, .5, 5, .06, metal=1); wrap = cloth('wrap', (.30, .255, .20), .9, .15, 30, .4)
    waist = pv[1]+1.18; top = pv[1]+.62
    front = z > nk[2]-.35; neckl = np.where(front, nk[1]-1.18+.95*np.maximum(0, ax-.42)-.20*np.maximum(0, .42-ax), nk[1]-.72+.25*ax); body = np.minimum(1-2.0*W['arm'], .9-W['head']*1.6)
    arm = sx*.80-ax+2.4*np.maximum(0, sy-.30-y)**1.5; vest = np.minimum.reduce([neckl-y, y-(waist-.16*np.cos(np.clip(x, -1.5, 1.5)*2)), body, arm]); garment('vest', Dn, vest, .055, lea, .05)
    garment('seam', Dn, np.minimum(vest, .028-abs(ax-.62-.10*(y-waist))), .085, dark, .03)          # seams on the front and back
    garment('hem', Dn, np.minimum(vest, .10-vest), .085, dark, .035)
    leg = np.minimum(1-2*W['arm'], np.minimum(top-y, y-(kn[1][1]-1.5))); garment('trousers', Dn, leg, .055, clo, .04)
    garment('belt', Dn, np.minimum(np.minimum(top+.10-y, y-(top-.26)), 1-2*W['arm']), .13, lea, .08); garment('belt2', Dn, np.minimum(np.minimum(top-.18+.32*x-y, y-(top-.40+.32*x)), 1-2*W['arm']), .19, dark, .07)
    for s in (-1, 1):
        d = lambda p: np.linalg.norm(Dn.V-p, axis=1); side = x*s > 0; no = np.where(side, big, -big); kf = kn[s]+np.array([0, .05, .45])
        # boots: shaft from the skin, foot as one smooth form without toes
        garment('shaft', Dn, np.minimum.reduce([no, (kn[s][1]-.72+.28*np.clip((z-kn[s][2])/.6, -1, 1))-y, y-(an[s][1]-.25)]), .11, lea, .07); pts = Dn.V[Dn.used & side & (y < an[s][1]+.22)]
        import bmesh; bm = bmesh.new(); [bm.verts.new(p) for p in B(pts+(pts-pts.mean(0))*np.array([.24, .16, .13]))]; bmesh.ops.convex_hull(bm, input=bm.verts); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; mm = bpy.data.meshes.new('foot'); bm.to_mesh(mm); o = bpy.data.objects.new('foot', mm); bpy.context.scene.collection.objects.link(o); mm.materials.append(lea); rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .07; rm.use_smooth_shade = True; k = o.modifiers.new('k', 'SMOOTH'); k.factor = .6; k.iterations = 14
        low = pts[:, 1].min(); bm = bmesh.new(); [bm.verts.new(p) for y_ in (low-.10, low+.10) for p in B(np.c_[pts[pts[:, 1] < low+.5][:, 0], np.full((pts[:, 1] < low+.5).sum(), y_), pts[pts[:, 1] < low+.5][:, 2]]+0)]; bmesh.ops.convex_hull(bm, input=bm.verts); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; mm = bpy.data.meshes.new('sole'); bm.to_mesh(mm); o = bpy.data.objects.new('sole', mm); bpy.context.scene.collection.objects.link(o); mm.materials.append(dark); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .03; b_.segments = 2
        for q in (.35, 1.15, 1.95): garment('strap', Dn, np.minimum(no, .075-abs(y-(an[s][1]+q)-.05*(z-an[s][2]))), .19, dark, .05); box((an[s][0]+s*.50, an[s][1]+q, an[s][2]+.05), (.05, .15, .13), brass, bevel=.02)
        garment('knee', Dn, np.minimum(no, .50-np.linalg.norm((Dn.V-kf)*np.array([1.05, .78, .8]), axis=1)), .15, dark, .09); garment('knee2', Dn, np.minimum(no, .28-np.linalg.norm((Dn.V-kf-np.array([0, .05, .05]))*np.array([1, .8, .8]), axis=1)), .25, steel, .05)
        # forearms, hands
        u = ha[s]-el[s]; L_ = np.linalg.norm(u); u /= L_; t = ((Dn.V-el[s])@u)/L_; fa = np.minimum(np.where(W['arm'] > .5, big, -big), no); garment('bracer', Dn, np.minimum(fa, np.minimum(t-.30, .93-t)*L_), .065, lea, .055)
        for q in (.38, .61, .84): garment('cuff', Dn, np.minimum(fa, .045-abs(t-q)*L_), .115, dark, .035)
        garment('glove', Dn, np.minimum(np.minimum(fa, (t-.90)*L_), .62-W['fing']*1.0), .035, dark, .025)
        v = el[s]-sh[s]; M_ = np.linalg.norm(v); v /= M_; t2 = ((Dn.V-sh[s])@v)/M_
        if s < 0:
            for q in (.50, .57, .64): garment('bandage', Dn, np.minimum(fa, .075-abs((t2-q)*M_+.10*z)), .03+.012*(q > .55), wrap, .022)
        else:                       # one shoulder with armour, it carries the strap of the rifle
            c = sh[s]+np.array([.10, .22, 0]); garment('pad', Dn, np.minimum(no, .98-np.linalg.norm((Dn.V-c)*np.array([.9, 1.05, 1]), axis=1)), .13, lea, .08); garment('pad2', Dn, np.minimum(no, .62-np.linalg.norm((Dn.V-c-np.array([.12, .06, 0]))*np.array([.9, 1.05, 1]), axis=1)), .25, steel, .05); garment('armband', Dn, np.minimum(fa, .06-abs(t2-.42)*M_), .06, dark, .04)
    n_ = np.array([-(sh[1][1]-pv[1]-.4), 1.9*sx, 0]); n_ = n_/np.linalg.norm(n_); p_ = np.array([sx*.62, sy+.1, 0]); garment('strap', Dn, np.minimum.reduce([.13-abs((Dn.V-p_)@n_), y-(top-.1), nk[1]+.35-y, body]), .125, dark, .05); q_ = Dn.V[(abs((Dn.V-p_)@n_) < .06) & (z > nk[2]) & (abs(y-(pv[1]+2.6)) < .10) & (W['arm'] < .3)]; 
    if len(q_): c = q_.mean(0); box(c+np.array([0, 0, .22]), (.30, .24, .07), brass, bevel=.03)
    # belt: buckle, pouches, the saber, a holster at the thigh
    ring_ = Dn.V[(abs(y-(top-.08)) < .10) & (W['arm'] < .3)]; at = lambda a, e=.0: (lambda d_: np.array([0, top-.08, 0])+d_*(np.percentile((ring_@d_)[abs(ring_[:, 0]*d_[2]-ring_[:, 2]*d_[0]) < .2], 95)+e))(np.array([math.sin(a), 0, math.cos(a)]))
    box(at(0, .20), (.42, .30, .07), brass, bevel=.04); box(at(0, .24), (.26, .16, .05), dark, bevel=.03)
    for a in (.75, 1.25, -.80, 2.2, -2.2): p = at(a, .26); box(p+np.array([0, -.12, 0]), (.40, .46, .20), lea, (0, 0, a), .06); box(p+np.array([0, .04, 0])+.07*np.array([math.sin(a), 0, math.cos(a)]), (.42, .20, .12), dark, (0, 0, a), .04)
    p = at(-1.45, .30); rod(p+np.array([0, .25, .10]), p+np.array([-.08, -1.15, .0]), .105, steel); rod(p+np.array([0, .10, .09]), p+np.array([-.03, -.35, .05]), .135, dark); rod(p+np.array([-.05, -.72, .02]), p+np.array([-.07, -.98, .01]), .13, brass)
    th = (pv+kn[1])/2; f_ = np.minimum(np.where(x > 0, big, -big), .09-abs(y-(th[1]+.35))); garment('hol', Dn, np.minimum(f_, 1-2*W['arm']), .10, dark, .05); q_ = Dn.V[(abs(y-(th[1]+.2)) < .15) & (W['arm'] < .3)]; xo = q_[:, 0].max(); box((xo+.14, th[1]+.15, th[2]+.05), (.24, 1.05, .52), lea, bevel=.07); box((xo+.16, th[1]+.78, th[2]+.0), (.15, .50, .24), dark, bevel=.05)
    # torn half cloak from the belt, open at the front so that the legs are free
    rr = np.random.default_rng(9); na, nh = 97, 34; G_ = np.zeros((na, nh, 3)); tear = np.interp(np.linspace(0, 1, na), np.linspace(0, 1, 17), rr.uniform(-.5, .5, 17))+rr.normal(0, .10, na)
    for i in range(na):
        a = math.pi-2.15+4.30*i/(na-1); b0 = at(a, .24); d_ = np.array([math.sin(a), 0, math.cos(a)]); e_ = abs(i/(na-1)-.5)*2; ln = (4.7-2.3*e_**2.0)+tear[i]*1.3
        for j in range(nh): h_ = j/(nh-1); wv = (.10+.30*h_)*h_*math.sin(a*9+.6*math.sin(a*3)); G_[i, j] = b0+np.array([0, -.02-ln*h_, 0])+d_*(.10+.62*h_**1.25+wv)
    GV = G_.reshape(-1, 3); GF = [[i*nh+j, (i+1)*nh+j, (i+1)*nh+j+1, i*nh+j+1] for i in range(na-1) for j in range(nh-1)]; o = add('cloak', GV, np.zeros((len(GV), 2)), GF, GF, moss, 1); o.modifiers.new('t', 'SOLIDIFY').thickness = .03
    return Dn
def stage(H, path, yaw, res=(800, 1300), lift=.4, dist=62, lens=105, at=None):
    sc = bpy.context.scene; ys = H.V[[v for i in H.body for v in H.F[i]]][:, 1]; mid = (ys.max()+ys.min())/2+.35 if at is None else at; fl = ys.min()-.10; bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, fl)); bpy.context.object.data.materials.append(mat('floor', None, .22, (.045, .05, .058)))
    t = Vector((0, 0, mid)); cd = bpy.data.cameras.new('c'); cd.lens = lens; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); co.location = t+Vector((math.sin(yaw)*dist, -math.cos(yaw)*dist, lift*dist*.2)); co.rotation_euler = (t-co.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    f = lambda v: Vector((v[0]*math.cos(yaw)-v[1]*math.sin(yaw), v[0]*math.sin(yaw)+v[1]*math.cos(yaw), v[2]))
    for loc, e, size, col in (((-18, -36, 18), 15500, 22, (1, .95, .90)), ((26, -28, 4), 6000, 22, (.80, .88, 1)), ((20, 30, 22), 30000, 9, (.70, .84, 1)), ((-24, 26, 12), 15000, 9, (1, .60, .40))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = t+f(loc); o.rotation_euler = (t-o.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .08, 1); sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
VIEWS = dict(front=(.32, {}), back=(math.pi-.45, {}), side=(1.5, {}), bust=(.30, dict(res=(800, 900), dist=30, lens=105)))
if __name__ == '__main__':
    for v in (sys.argv[2:] or VIEWS):
        bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build(FACES['nara'], suit=False); dress(H); yaw, k = VIEWS[v]; k = dict(k)
        if v == 'bust': k['at'] = ey[1]-1.6
        stage(H, f'{OUT}/fig_{v}.png', yaw, **k)
