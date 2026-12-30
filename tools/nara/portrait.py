"""Portraits of Nara Rafferty to judge the face. Usage: venv/bin/python nara/portrait.py <output dir> [variant ...]"""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']
from human import *; import bpy; from mathutils import Vector; from PIL import Image, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); r = np.random.default_rng(4)
YF = 'macrodetails/universal-female-young-'; BASE = {'macrodetails/caucasian-female-young': 1, YF+'averagemuscle-averageweight': .45, YF+'maxmuscle-averageweight': .30, YF+'averagemuscle-minweight': .25, 'macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions': .55, 'macrodetails/caucasian-female-old': .0}
FACES = {   # what makes the three different
 'a_sharp': {'head/head-oval': .5, 'cheek/*-cheek-bones-incr': .55, 'cheek/*-cheek-volume-decr': .35, 'chin/chin-triangle': .45, 'chin/chin-width-decr': .25, 'eyes/*-eye-corner1-up': .35, 'eyes/*-eye-scale-incr': .22, 'nose/nose-scale-horiz-decr': .35, 'nose/nose-point-up': .25, 'nose/nose-hump-incr': .12, 'mouth/mouth-lowerlip-volume-incr': .35, 'mouth/mouth-upperlip-volume-incr': .25, 'eyebrows/eyebrows-angle-up': .15, 'eyes/*-eye-height2-incr': .15},
 'b_cheeky': {'head/head-round': .35, 'head/head-scale-vert-decr': .15, 'cheek/*-cheek-volume-incr': .15, 'cheek/*-cheek-bones-incr': .35, 'chin/chin-height-decr': .2, 'chin/chin-prominent-incr': .2, 'eyes/*-eye-scale-incr': .42, 'nose/nose-point-up': .55, 'nose/nose-scale-vert-decr': .3, 'nose/nose-scale-horiz-decr': .2, 'mouth/mouth-scale-horiz-incr': .3, 'mouth/mouth-angles-up': .4, 'mouth/mouth-dimples-in': .5, 'mouth/mouth-lowerlip-volume-incr': .45, 'mouth/mouth-upperlip-volume-incr': .45, 'mouth/mouth-upperlip-height-incr': .25, 'eyebrows/eyebrows-angle-up': .55, 'eyebrows/eyebrows-trans-up': .4, 'eyes/*-eye-height2-incr': .3, 'cheek/*-cheek-trans-up': .2},
 'c_tough': {'head/head-diamond': .5, 'head/head-square': .15, 'cheek/*-cheek-bones-incr': .75, 'cheek/*-cheek-volume-decr': .5, 'chin/chin-jaw-drop-decr': .15, 'chin/chin-bones-incr': .3, 'chin/chin-prominent-incr': .25, 'eyes/*-eye-height2-decr': .25, 'eyes/*-eye-scale-incr': .12, 'nose/nose-hump-incr': .3, 'nose/nose-width1-incr': .15, 'nose/nose-scale-horiz-decr': .2, 'mouth/mouth-upperlip-volume-incr': .3, 'mouth/mouth-lowerlip-volume-incr': .35, 'mouth/mouth-upperlip-height-incr': .2, 'eyebrows/eyebrows-trans-down': .15}}
# second round: the profile of 'cheeky', a softer front. Small steps: strong ones look operated on
SOFT = {'nose/nose-point-up': .42, 'nose/nose-scale-vert-decr': .22, 'nose/nose-scale-horiz-decr': .32, 'nose/nose-point-width-decr': .20, 'nose/nose-nostrils-width-decr': .15, 'nose/nose-width2-decr': .12,
 'eyes/*-eye-scale-incr': .42, 'eyes/*-eye-height2-incr': .30, 'eyes/*-eye-push1-out': .22, 'eyes/*-eye-bag-decr': .4, 'eyes/*-eye-corner1-up': .10, 'eyebrows/eyebrows-trans-up': .30, 'eyebrows/eyebrows-trans-backward': .35,
 'mouth/mouth-upperlip-volume-incr': .22, 'mouth/mouth-lowerlip-volume-incr': .25, 'mouth/mouth-upperlip-height-incr': .14, 'mouth/mouth-angles-up': .12, 'chin/chin-height-decr': .20, 'head/head-scale-horiz-decr': .22, 'neck/neck-scale-horiz-decr': .25, 'forehead/forehead-temple-decr': .2}
def plus(*ds): o = {}; [o.__setitem__(k, o.get(k, 0)+v) for d in ds for k, v in d.items()]; return o
FACES['d_round'] = plus(SOFT, {'head/head-round': .30, 'cheek/*-cheek-volume-incr': .22, 'cheek/*-cheek-bones-incr': .15, 'chin/chin-width-decr': .15, 'mouth/mouth-dimples-in': .3})
FACES['e_heart'] = plus(SOFT, {'head/head-oval': .25, 'chin/chin-triangle': .30, 'chin/chin-width-decr': .30, 'cheek/*-cheek-bones-incr': .32, 'cheek/*-cheek-trans-up': .15})
FACES['f_fine'] = plus(SOFT, {'head/head-oval': .45, 'head/head-fat-decr': .20, 'chin/chin-width-decr': .20, 'cheek/*-cheek-bones-incr': .25, 'eyes/*-eye-scale-incr': .10})
FACES['g_strong'] = plus(SOFT, {'head/head-oval': .15, 'chin/chin-bones-incr': .12, 'cheek/*-cheek-bones-incr': .38, 'cheek/*-cheek-volume-decr': .15, 'mouth/mouth-scale-horiz-incr': .15, 'nose/nose-scale-vert-decr': -.10, 'eyebrows/eyebrows-trans-up': -.12})
# third round: 'heart' with more distance between the eyes, a smaller chin and a clever look: lids that touch the iris, one brow a little higher
CLEVER = plus(FACES['e_heart'], {'eyes/*-eye-height2-incr': -.30, 'eyes/*-eye-height2-decr': .10, 'eyes/*-eye-corner1-up': .16, 'eyes/*-eye-scale-incr': .06, 'chin/chin-height-decr': .18, 'chin/chin-width-decr': .15, 'chin/chin-prominent-decr': .12, 'cheek/*-cheek-inner-decr': .12, 'expression/units/caucasian/eyebrows-left-extern-up': .16, 'expression/units/caucasian/eye-left-slit': .10, 'expression/units/caucasian/eye-right-slit': .16})
FACES['h1'] = plus(CLEVER, {'eyes/*-eye-trans-out': .18})
FACES['h2'] = plus(CLEVER, {'eyes/*-eye-trans-out': .34, 'chin/chin-height-decr': .12, 'chin/chin-width-decr': .12})
FACES['h3'] = plus(CLEVER, {'eyes/*-eye-trans-out': .34, 'chin/chin-height-decr': .30, 'chin/chin-width-decr': .25, 'chin/chin-jaw-drop-decr': .25, 'head/head-fat-decr': .15})
FACES['h4'] = plus(CLEVER, {'eyes/*-eye-trans-out': .26, 'chin/chin-height-decr': .22, 'chin/chin-width-decr': .20, 'head/head-fat-decr': .30, 'cheek/*-cheek-bones-incr': .15, 'nose/nose-scale-horiz-decr': .12, 'mouth/mouth-scale-horiz-decr': .10, 'head/head-scale-vert-incr': .10})
# fourth round (user: "face needs work", 2026-12-28): the same person, clearer from far away. Shape in steps of one direction, and STYLE says how much is painted: planes, lid line, brows, lips, strands before the band
CLEAR = {'eyes/*-eye-scale-incr': .95, 'eyes/*-eye-height2-decr': .12, 'eyes/*-eye-corner1-up': .16, 'expression/units/caucasian/eye-left-slit': .08, 'expression/units/caucasian/eye-right-slit': .08, 'eyes/*-eye-trans-out': .12, 'head/head-oval': .30, 'head/head-fat-decr': .30, 'head/head-scale-horiz-decr': .10, 'cheek/*-cheek-bones-incr': .30, 'cheek/*-cheek-volume-decr': .28, 'chin/chin-triangle': .30, 'chin/chin-width-decr': .15,
 'nose/nose-point-width-decr': .25, 'nose/nose-width2-decr': .20, 'nose/nose-width3-decr': .20, 'nose/nose-scale-vert-decr': .28, 'nose/nose-point-up': .18, 'mouth/mouth-upperlip-volume-incr': .14, 'mouth/mouth-lowerlip-volume-incr': .12, 'mouth/mouth-upperlip-height-incr': .10, 'mouth/mouth-angles-up': .22, 'mouth/mouth-scale-horiz-incr': .12, 'eyebrows/eyebrows-angle-up': -.05, 'eyebrows/eyebrows-trans-up': .38, 'expression/units/caucasian/eyebrows-left-inner-up': .14, 'expression/units/caucasian/eyebrows-right-inner-up': .12}
STYLE = {}; NOW = {'k': 0.}
for n_, k_, p_ in (('s1', .60, .55), ('s2', 1.0, .85), ('s3', 1.45, 1.15)): FACES[n_] = plus(FACES['h3'], {a: b*k_ for a, b in CLEAR.items()}); STYLE[n_] = p_
def places(H, h, w):
    """for every point of the skin picture its place on the head"""
    M = np.full((h, w, 3), 99.); top = H.V[[v for i in H.body for v in H.F[i]]][:, 1].max()
    for i in H.body:
        if H.V[H.F[i]][:, 1].min() < top-3.2: continue
        q, p = H.U[H.FT[i]]*[w, -h]+[0, h], H.V[H.F[i]]
        for t in ((0, 1, 2), (0, 2, 3))[:len(q)-2]:
            a, b, c = q[list(t)]; x0, y0 = np.floor(np.min([a, b, c], 0)).astype(int)-1; x1, y1 = np.ceil(np.max([a, b, c], 0)).astype(int)+2; x0, y0 = max(x0, 0), max(y0, 0); yy, xx = np.mgrid[y0:min(y1, h), x0:min(x1, w)]; D = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(D) < 1e-9 or not xx.size: continue
            u = ((xx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(yy-a[1]))/D; v = ((b[0]-a[0])*(yy-a[1])-(xx-a[0])*(b[1]-a[1]))/D; k = (u > -.06) & (v > -.06) & (u+v < 1.06); M[yy[k], xx[k]] = (1-u[k]-v[k])[:, None]*p[t[0]]+u[k][:, None]*p[t[1]]+v[k][:, None]*p[t[2]]
    return M
def near(M, box, L, R):
    """distance of the points of the picture to a line L, and how far along it the closest point is"""
    k = np.all(np.abs(M-box[0]) < box[1], axis=2); D = np.full(M.shape[:2], 9.); S = np.zeros(M.shape[:2]); L = np.asarray(L, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = 90; Q = np.array([np.interp(np.linspace(0, s[-1], n), s, L[:, j]) for j in range(3)]).T
    from scipy.spatial import cKDTree
    if k.any(): d, i = cKDTree(Q).query(M[k]); D[k] = d; S[k] = i/(n-1)
    return D, S
def paint(H, im, k):
    """light and shadow of the planes of the face, brows, lid line and lips, strong enough to be read from far away"""
    import glob; h, w = im.shape[:2]; M = places(H, h, w); X, Y, Z = np.abs(M[..., 0]), M[..., 1], M[..., 2]; J_ = lambda g: H.V[[v for i, q in enumerate(H.G) if q == g for v in H.F[i]]].mean(0); ey = J_('joint-l-eye'); ex = abs(ey[0]); front = np.clip((Z-(ey[2]-.75))/.5, 0, 1)*(Z < 50)
    bod = np.array(sorted({v for i in H.body for v in H.F[i]})); P = H.V[bod]; hd = P[P[:, 1] > ey[1]-2.0]; mid = hd[(abs(hd[:, 0]) < .05) & (hd[:, 2] > ey[2])]; nose = mid[np.argmax(mid[:, 2])]; chin = mid[(mid[:, 1] < ey[1]-1.1)]; chin = chin[np.argmax(chin[:, 2]-.0*chin[:, 1])] if len(chin) else nose-[0, 1, 0]; mo = np.mean([H.V[i[np.linalg.norm(d, axis=1) > .6*np.linalg.norm(d, axis=1).max()]].mean(0) for i, d in (target('mouth/mouth-upperlip-volume-incr'), target('mouth/mouth-lowerlip-volume-incr'))], 0)
    g = lambda x, y, sx, sy, rot=0.: np.exp(-(((X-x)*math.cos(rot)+(Y-y)*math.sin(rot))/sx)**2-((-(X-x)*math.sin(rot)+(Y-y)*math.cos(rot))/sy)**2)*front; e = ey[1]; U_ = nose[1]
    dark = .30*g(ex+.30, (U_+mo[1])/2-.02, .34, .11, .62)+.20*g(ex+.42, mo[1]-.10, .16, .34)+.16*g(.19, e+.05, .06, .13)+.06*g(.15, (e+U_)/2+.04, .03, .14)+.12*g(0, U_-.125, .10, .04)+.24*g(0, mo[1]-.235, .18, .04)+.24*g(ex, e+.16, .25, .06)
    lite = .30*g(ex+.20, U_+.13, .24, .085, .50)+.26*g(0, (e+U_)/2+.02, .035, .26)+.35*g(0, U_+.015, .06, .05)+.22*g(0, e+.45, .30, .16)+.26*g(0, mo[1]-.42, .14, .09)+.22*g(ex+.02, e+.285, .20, .03)
    im = im*(1-np.clip(k*dark, 0, .75)[..., None]*np.array([.40, .62, .70])); im = im+(1-im)*np.clip(k*lite, 0, .8)[..., None]*np.array([.42, .36, .30])
    blush = k*.17*g(ex+.20, U_+.10, .20, .11, .35); im = im*(1-blush[..., None]*np.array([.05, .55, .50]))
    lip = np.clip((im[..., 0]-im[..., 1]*1.0-.20)/.10, 0, 1)*np.exp(-(X/.40)**4-((Y-mo[1])/.15)**6)*front; im = im*(1-lip[..., None]*min(k, 1)*np.array([.12, .21, .19]))
    bv = H.fit(glob.glob(A+'/eyebrows/eyebrow012/*.mhclo')[0])[0]; bv = bv[bv[:, 0] < 0]; xs = np.linspace(np.percentile(bv[:, 0], 1), np.percentile(bv[:, 0], 99), 12); L = np.array([[x, *np.median(bv[np.abs(bv[:, 0]-x) < .05][:, 1:], 0)] for x in xs]); L[:, 1] = np.polyval(np.polyfit(L[:, 0], L[:, 1], 3), L[:, 0]); L = L[::-1]        # from the nose outwards, a calm curve
    LL = H.fit(A+'/eyelashes/eyelashes02/eyelashes02.mhclo')[0]
    for s in (-1, 1):
        q = L*np.array([-s, 1, 1]); D, S = near(M, (q.mean(0), .75), q, 0); th = (.030+.012*k)*np.interp(S, [0, .10, .16, .55, 1], [0, 0, .85, 1, .15]); a = np.clip((th-D)/.016, 0, 1)*min(.88, .30+.55*k); a = a*(.86+.14*np.sin(M[..., 0]*190+M[..., 1]*70)); im = im*(1-a[..., None])+np.array([.40, .15, .075])*a[..., None]
        l = LL[(LL[:, 0]*s > 0)]; up = l[l[:, 1] > np.median(l[:, 1])]; xs = np.linspace(up[:, 0].min()+.02, up[:, 0].max()-.02, 14); R_ = []
        for x in xs:
            c = up[np.abs(up[:, 0]-x) < .035]
            if len(c): R_.append(c[np.argmin(c[:, 2])])        # the root lies furthest back
        if len(R_) > 3: D, S = near(M, (np.mean(R_, 0), .55), R_, 0); a = np.clip((.030+.018*k-D)/.022, 0, 1)*min(.9, .35+.5*k); im = im*(1-a[..., None])+np.array([.13, .055, .04])*a[..., None]
    return im
SMIRK = {'expression/units/caucasian/mouth-corner-puller': .20, 'expression/units/caucasian/eyebrows-left-inner-up': .10, 'expression/units/caucasian/eyebrows-right-inner-up': .10}
B = lambda V: np.c_[V[:, 0], -V[:, 2], V[:, 1]]       # y up to z up
def mat(name, img=None, rough=.5, col=(1, 1, 1), alpha=False, sss=0, spec=.5, metal=0, bump=0, aniso=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal
    if img:
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); l.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha: l.new(t.outputs['Alpha'], b.inputs['Alpha'])
        if bump: q = n.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .02; l.new(t.outputs['Color'], q.inputs['Height']); l.new(q.outputs['Normal'], b.inputs['Normal'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.10, .035, .018); b.inputs['Subsurface Scale'].default_value = .5
    return m
def add(name, V, U, F, FT, m, sub=1):
    me = bpy.data.meshes.new(name); me.from_pydata(B(np.asarray(V)).tolist(), [], [list(map(int, f)) for f in F]); uv = me.uv_layers.new(); uv.data.foreach_set('uv', np.array([U[t] for f in FT for t in f], float).ravel()); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True]*len(F)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def skin(H):
    """young skin with freckles over nose and cheeks, a scar through the left brow, a little colour"""
    im = np.asarray(Image.open(A+'/skins/young_caucasian_female/young_lightskinned_female_diffuse.png').convert('RGB'), float)/255; h, w = im.shape[:2]; l = im.mean(2, keepdims=True); im = im*.95+l*.05; im = np.clip(im*np.array([1.05, .995, .97]), 0, 1)
    uv = {}          # where a corner of the body lies on the picture
    for i in H.body:
        for v, t in zip(H.F[i], H.FT[i]): uv.setdefault(v, H.U[t])
    ids = np.array(list(uv)); P = H.V[ids]; T = np.array([uv[v] for v in ids]); eye = H.V[[i for i, g in enumerate(H.G) if 0] or [14742]].mean(0); top = H.V[H.F[H.body[0]]]; head = P[:, 1] > H.V[ids][:, 1].max()-2.4
    ey = H.V[[v for i, g in enumerate(H.G) if g == 'joint-l-eye' for v in H.F[i]]].mean(0); nose = P[np.argmax(np.where(head & (abs(P[:, 0]) < .1), P[:, 2], -9))]; lay = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]
    F_ = [i for i in H.body if H.V[H.F[i][0]][1] > ey[1]-1.3 and H.V[H.F[i][0]][2] > ey[2]-.7]; dens = []
    for i in F_: c = H.V[H.F[i]].mean(0); d = math.exp(-((abs(c[0])-.30)/.42)**2-((c[1]-(ey[1]-.42))/.34)**2)+.12*math.exp(-((c[1]-ey[1]-.55)/.4)**2)+.05; dens.append(d*np.linalg.norm(np.cross(H.V[H.F[i][1]]-H.V[H.F[i][0]], H.V[H.F[i][2]]-H.V[H.F[i][0]])))
    dens = np.array(dens)/sum(dens)
    for i in r.choice(F_, 1700, p=dens):
        a, b = r.random(2); q = [H.U[t] for t in H.FT[i]]; q = q if len(q) == 4 else q+[q[2]]; p = (1-a)*(1-b)*q[0]+a*(1-b)*q[1]+a*b*q[2]+(1-a)*b*q[3]; x, y = p[0]*w, (1-p[1])*h; s = (r.uniform(.7, 1.5) if r.random() < .9 else r.uniform(1.5, 2.1))*(w/2048); x0, x1, y0, y1 = int(max(0, x-9)), int(min(w, x+9)), int(max(0, y-9)), int(min(h, y+9))
        lay[y0:y1, x0:x1] = np.maximum(lay[y0:y1, x0:x1], r.uniform(.12, .50)*np.exp(-(((xx[y0:y1, x0:x1]-x)/s)**2+((yy[y0:y1, x0:x1]-y)/(s*r.uniform(.75, 1.2)))**2)))
    im = im*(1-lay[..., None])+im*np.array([.70, .47, .33])*lay[..., None]
    if NOW['k']: im = paint(H, im, NOW['k'])
    # the scalp is painted in the colour of the hair, thin at the edge: a hairline instead of a wig
    A_ = np.zeros((h, w)); S_ = np.zeros((h, w))
    for i in H.body:
        c = H.V[H.F[i]].mean(0)
        if c[1] < ey[1]-1.2 or not hairline(c, ey, .10): continue
        q = [H.U[t] for t in H.FT[i]]; q = q if len(q) == 4 else q+[q[2]]; pc = [H.V[v] for v in H.F[i]]; pc = pc if len(pc) == 4 else pc+[pc[2]]
        for _ in range(60):
            a, b = r.random(2); u = ((1-a)*(1-b), a*(1-b), a*b, (1-a)*b); P3 = sum(k*z for k, z in zip(u, pc)); d = hairline(P3, ey, .0, True); al = min(1, max(0, (d+.10)/.16))
            if al <= 0: continue
            t = sum(k*z for k, z in zip(u, q)); x, y = t[0]*w, (1-t[1])*h; k = w/2048; x0, x1, y0, y1 = int(max(0, x-5*k)), int(min(w, x+5*k)+1), int(max(0, y-5*k)), int(min(h, y+5*k)+1); g = np.exp(-(((xx[y0:y1, x0:x1]-x)/(2.2*k))**2+((yy[y0:y1, x0:x1]-y)/(3.6*k))**2)); A_[y0:y1, x0:x1] = np.maximum(A_[y0:y1, x0:x1], g*al); S_[y0:y1, x0:x1] = np.where(g > .4, r.uniform(.5, 1.1), S_[y0:y1, x0:x1])
    A_ = np.asarray(Image.fromarray((np.clip(A_*1.3, 0, 1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2*w/2048)), float)/255; hc = np.array([.52, .20, .10])*np.maximum(S_, .6)[..., None]; A_ = A_*.66; im = im*(1-A_[..., None])+hc*A_[..., None]; p = OUT+'/skin.png'; Image.fromarray((np.clip(im, 0, 1)*255).astype('uint8')).save(p); return p
EAR = [0, 0, 0, 1, 1]
def hairline(p, ey, slack=0, dist=False):
    """is this point of the head under the hair? high at the forehead (below the band), down at the temples, in front of and around the ear, low at the nape"""
    z = ey[2]-p[2]; d = p[1]-(ey[1]+.62-1.55*min(.50, max(0, z-.10))-.55*min(.3, max(0, z-.62))-2.4*max(0, z-1.28)); d = min(d, p[1]-(ey[1]-1.05)); ear = math.hypot((p[2]-EAR[2])/EAR[3], (p[1]-EAR[1])/EAR[4])-1; d = min(d, ear*.30) if abs(p[0]) > .5 else d
    return d if dist else d > -slack
def tint(src, dst, col, gain=1.0):
    im = np.asarray(Image.open(src).convert('RGBA'), float)/255; l = im[..., :3].mean(2, keepdims=True); l = l/max(np.percentile(l[im[..., 3] > .3], 80), .02); im[..., :3] = np.clip(np.array(col)*l*gain, 0, 1); Image.fromarray((im*255).astype('uint8')).save(dst); return dst
def strands(dst, w=1024, h=1024, n=1500):
    """red hair, strands run along v"""
    y = np.linspace(0, 1, h)[:, None]; x = np.arange(w)[None]; L = np.zeros((h, w)); 
    base = np.zeros(w)
    for f, a in ((9, .30), (31, .25), (90, .25), (240, .35), (430, .3)): k = r.random(f); base += a*np.interp(np.arange(w)/w*f, np.arange(f+1), np.r_[k, k[0]])
    for i in range(h): L[i] = np.roll(base, int(9*math.sin(i/h*2*math.pi)+3*math.sin(i/h*6*math.pi+1)))
    L = (L-L.min())/(L.max()-L.min()); L = L**1.25; c0, c1, c2 = np.array([.17, .018, .006]), np.array([.62, .105, .022]), np.array([.98, .36, .10]); t = L[..., None]; im = np.where(t < .55, c0+(c1-c0)*t/.55, c1+(c2-c1)*(t-.55)/.45); Image.fromarray((np.clip(im, 0, 1)**(1/2.2)*255).astype('uint8')).save(dst); return dst
def tube(C, R, tex=(1, 1), n=10, flat=None):
    """a strand along points C with radii R"""
    C = np.asarray(C, float); m = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0., 0, 1]); V, U, F, FT = [], [], [], []; X = np.cross(T[0], up); X /= np.linalg.norm(X); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for i in range(m):
        X = X-T[i]*X.dot(T[i]); X /= np.linalg.norm(X); Y = np.cross(T[i], X)
        for k in range(n+1): a = 2*math.pi*k/n; V.append(C[i]+R[i]*(math.cos(a)*X+math.sin(a)*Y)); U.append((k/n*tex[0], s[i]*tex[1]))
    for i in range(m-1):
        for k in range(n): q = [i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k]; F.append(q); FT.append(q)
    return np.array(V), np.array(U), F, FT
GAME = False       # fewer faces
def braid(P, R0, R1, turns):
    """three strands woven around the line P (points), returns three tubes"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, d[-1], (13 if GAME else 46)*max(3, int(turns))); C = np.array([np.interp(s, d, P[:, k]) for k in range(3)]).T; k = np.ones(9 if GAME else 31); k /= len(k); e_ = len(k)//2
    for _ in range(2): C = np.array([np.convolve(np.r_[[C[0, j]]*e_, C[:, j], [C[-1, j]]*e_], k, 'valid') for j in range(3)]).T
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(T, np.array([0, 0, 1.])); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(X, T); u = s/s[-1]; R = R0+(R1-R0)*u; out = []
    for j in range(3): a = 2*math.pi*(turns*u+j/3); c = C+X*(np.sin(a)*R*.78)[:, None]+Y*(np.sin(2*a)*R*.42)[:, None]; out.append(tube(c, R*.60*(1-.25*np.clip((u-.95)/.05, 0, 1)), (1, .55), 7 if GAME else 12))
    return out
def build(shape, expr=1, suit=True, lines=None):
    NOW['k'] = next((STYLE[n] for n in STYLE if FACES[n] is shape), 0.)
    H = Human({**BASE, **shape, **{k: v*expr for k, v in SMIRK.items()}}); top = H.V[[v for i in H.body for v in H.F[i]]][:, 1].max(); ey = H.V[[v for i, g in enumerate(H.G) if g == 'joint-l-eye' for v in H.F[i]]].mean(0); used = [i for i in H.body if H.V[H.F[i]][:, 1].min() > top-6.6]; full = used if suit else H.body
    e_, d_ = target('ears/l-ear-scale-incr'); q_ = H.V[e_]; EAR[:] = [0, *((q_.max(0)+q_.min(0))/2)[1:], (q_[:, 2].max()-q_[:, 2].min())/2*.92, (q_[:, 1].max()-q_[:, 1].min())/2*.90]
    N = normals(H.V, [H.F[i] for i in H.body]); sk = mat('skin', skin(H), .43, sss=.16, spec=.42, bump=.06); body = add('body', H.V, H.U, [H.F[i] for i in full], [H.FT[i] for i in full], sk, 2); H.skin_object = body
    ev, eu, ef, et = H.fit(A+'/eyes/high-poly/high-poly.mhclo'); eu = np.array(eu)
    for s in (-1, 1):       # irises a little larger
        c_ = ev[ev[:, 0]*s > 0].mean(0); ids_ = [t for f, tt in zip(ef, et) for v, t in zip(f, tt) if ev[v][0]*s > 0]; fr = sorted({t for f, tt in zip(ef, et) for v, t in zip(f, tt) if ev[v][0]*s > 0 and np.linalg.norm(ev[v][:2]-c_[:2]) < .035 and ev[v][2] > c_[2]}); m_ = eu[fr].mean(0); q = sorted(set(ids_)); d_ = eu[q]-m_; l_ = np.linalg.norm(d_, axis=1, keepdims=True); R_ = l_.max(); eu[q] = m_+d_*(.86+.14*np.clip(l_/(R_*.55), 0, 1)**2)
    if NOW['k']:          # the wider opening of the lids needs a larger ball, it grows backwards from its front
        k_ = 1+.115*NOW['k']/.85
        for s in (-1, 1): i_ = ev[:, 0]*s > 0; q = ev[i_]; c_ = np.array([*((q.max(0)+q.min(0))/2)[:2], q[:, 2].max()]); ev[i_] = c_+(q-c_)*k_+[0, 0, .004]
    add('eyes', ev, eu, ef, et, mat('eye', A+'/eyes/materials/green_eye.png', .10, spec=.12, alpha=True), 1)
    add('lash', *H.fit(A+'/eyelashes/eyelashes02/eyelashes02.mhclo'), mat('lash', tint(A+'/eyelashes/eyelashes02/eyelashes02.png', OUT+'/lash.png', (.13, .055, .03)), .6, alpha=True), 0)
    import glob; bv, bu, bf, bt = H.fit(glob.glob(A+'/eyebrows/eyebrow012/*.mhclo')[0]); k_ = [i for i, f in enumerate(bf) if bv[f][:, 0].mean() < 0]; n_ = len(bv); bv = np.vstack([bv, bv*np.array([-1, 1, 1])]); bf, bt = [bf[i] for i in k_]+[[v+n_ for v in bf[i]][::-1] for i in k_], [bt[i] for i in k_]+[bt[i][::-1] for i in k_]        # the left one of the pack is lopsided
    add('brow', bv, bu, bf, bt, mat('brow', tint(glob.glob(A+'/eyebrows/eyebrow012/*.png')[0], OUT+'/brow.png', (.64, .215, .085) if not NOW['k'] else (.46, .15, .065), 1.05), .7, alpha=True), 0)
    hair = mat('hair', strands(OUT+'/hair.png'), .36, spec=.6, bump=.5); leather = mat('leather', None, .48, (.028, .022, .020), spec=.5); brass = mat('brass', None, .28, (.55, .36, .14), metal=1)
    # hair on the head: the skin of the skull, pushed out; the band hides its edge
    c = np.array([0, ey[1]+.35, ey[2]-1.0]); hl = lambda p: hairline(p, ey, 0) and p[1] > ey[1]+.40-.10*max(0, ey[2]-p[2])-(.55 if ey[2]-p[2] > 1.55 else 0)      # undercut: long hair only on top and in the middle of the back
    capF = [i for i in H.body if all(hl(H.V[v]) for v in H.F[i])]; ids = sorted({v for i in capF for v in H.F[i]}); P = H.V.copy()
    for v in ids: q = P[v]-c; edge = min(1, max(0, (q[1]+.6)/1.0)); P[v] = P[v]+N[v]*((.035+.055*edge) if not NOW['k'] or P[v][1] > ey[1]+.80 or P[v][2] < ey[2]-1.0 else .004)
    m = {v: k for k, v in enumerate(ids)}; CV = P[ids]; ang = np.arctan2(CV[:, 0], CV[:, 1]-c[1]+.4); CU = np.c_[ang*.75, CV[:, 2]*.45]; F2 = [[m[v] for v in H.F[i]] for i in capF]; o = add('cap', CV, CU, F2, F2, hair, 2)
    # loose strands at the temples, thin and curly
    for s in (-1, 1):
        for j in range(9):
            z0 = ey[2]-.42-.05*j+r.normal(0, .015); g = H.V[ids]; g = g[(g[:, 0]*s > .3)]; q = g[np.argmin((g[:, 2]-z0)**2+(g[:, 1]-(ey[1]+.42))**2)]; L_ = r.uniform(.55, 1.35); tt = np.linspace(0, 1, 9 if GAME else 26); w0, ph = r.uniform(.02, .065), r.uniform(0, 6.3); body_ = H.V[[v for i in used for v in H.F[i]]]; C = []
            for t in tt:
                y = q[1]-.02-L_*t; z = q[2]+.10*math.sin(t*2.2)+w0*math.sin(t*11+ph)*t; b_ = body_[(body_[:, 0]*s > 0) & (abs(body_[:, 1]-y) < .10) & (abs(body_[:, 2]-z) < .10)]; x = (abs(b_[:, 0]).max() if len(b_) else abs(q[0]))+.035+.05*t+w0*.5*math.cos(t*11+ph)*t; C.append((s*x, y, z))
            C = np.array(C); C[1:-1] = .25*C[:-2]+.5*C[1:-1]+.25*C[2:]; add('wisp', *tube(C, np.linspace(.010 if GAME else .0055, .0015, len(tt)), (.3, .5), 3 if GAME else 5), hair, 0)
    # strands that fell out of the band, to both sides of the forehead
    if NOW['k']:
        for s, x0, L_, out_ in ((1, .20, .92, .50), (-1, .12, .60, .46), (-1, .22, 1.00, .50), (1, .30, .58, .36))[:2 if NOW['k'] < .6 else 4]:
            hd = H.V[[v for i in used for v in H.F[i]]]; hd = hd[(hd[:, 2] > ey[2]-.8)]; C = []
            for t in np.linspace(0, 1, 11 if GAME else 26): x = s*(x0+out_*t**.75); y = ey[1]+.63-(L_+.10)*t**1.15; q = hd[(abs(hd[:, 0]-x) < .10) & (abs(hd[:, 1]-y) < .10)]; C.append((x, y, (q[:, 2].max() if len(q) else C[-1][2] if C else ey[2])+.050+.02*math.sin(t*3.1)))
            C = np.array(C)
            for _ in range(3): C[1:-1] = .25*C[:-2]+.5*C[1:-1]+.25*C[2:]
            u = np.linspace(0, 1, len(C)); add('wisp', *tube(C, .017*(1-u)**.6*(.6+.9*u)+.002, (.5, .5), 4 if GAME else 7), hair, 0)
    # the band: a ring around the skull, wide at the front like the head wraps of the Twi'leks
    ring = []
    for a in np.linspace(0, 2*math.pi, 61)[:-1]:
        d = np.array([math.sin(a), 0, math.cos(a)]); f = (1+math.cos(a))/2; y0 = ey[1]+.52+.10*f-(1-f)*.16; best = []
        for y in (y0-.078, y0+.078+.01*f): sel = H.V[ids+[v for i in used for v in H.F[i]]]; sel = sel[abs(sel[:, 1]-y) < .17]; q = sel-np.array([0, 0, c[2]]); rad = q[:, 0]*d[0]+q[:, 2]*d[2]; side = abs(q[:, 0]*d[2]-q[:, 2]*d[0]); best.append((y, np.percentile(rad[side < .22], 96) if (side < .22).any() else 1))
        ring.append([np.array([0, y, c[2]])+d*(rr+e) for (y, rr), e in ((best[0], .03), (best[0], .125), (best[1], .165), (best[1], .06))])
    ring = np.array(ring); k = np.array([.25, .5, .25])
    for _ in range(3): ring = .25*np.roll(ring, 1, 0)+.5*ring+.25*np.roll(ring, -1, 0)
    RV = ring.reshape(-1, 3); RF = [[i*4+j, i*4+j+1, ((i+1) % 60)*4+j+1, ((i+1) % 60)*4+j] for i in range(60) for j in range(3)]; add('band', RV, np.zeros((len(RV), 2)), RF, RF, leather, 2)
    for a in (-.42, -.21, 0, .21, .42): i = int(round(a/(2*math.pi)*60)) % 60; p = (ring[i][1]+ring[i][2])/2; bpy.ops.mesh.primitive_uv_sphere_add(radius=.036 if a else .062, location=B(p[None])[0]); bpy.context.object.data.materials.append(brass); bpy.ops.object.shade_smooth()
    # the two braids: out of the band at the upper back of the head, over the shoulders to the front
    for s in (-1, 1):
        p0 = np.array([s*.38, ey[1]+.68, ey[2]-1.55]); sh = H.V[[v for i, g in enumerate(H.G) if g == ('joint-l-shoulder' if s > 0 else 'joint-r-shoulder') for v in H.F[i]]].mean(0); path = [p0, p0+(s*.16, .03, -.40), p0+(s*.40, -.32, -.52), p0+(s*.56, -1.0, -.42), (s*1.00, sh[1]+1.05, sh[2]-.02), (s*1.12, sh[1]+.52, sh[2]+.62), (s*1.04, sh[1]-.35, sh[2]+1.20), (s*.96, sh[1]-1.5, sh[2]+1.36), (s*.93, sh[1]-3.0, sh[2]+1.34), (s*.93, sh[1]-4.3, sh[2]+1.22)]
        for t in braid(path, .285, .15, 10): add('braid', *t, hair, 0)
        for u, rr in ((.085, .40), (.125, .40), (.50, .345), (.93, .245)): q = np.array(path); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at = np.array([np.interp(u*d[-1], d, q[:, j]) for j in range(3)]); at2 = np.array([np.interp((u+.035)*d[-1], d, q[:, j]) for j in range(3)]); add('wrap', *tube([at, at+(at2-at)*.33, at+(at2-at)*.66, at2], [rr*.92, rr, rr, rr*.92], n=20), leather if u != .10 else brass, 1)
    H.mats = dict(leather=leather, brass=brass, hair=hair); H.eye = ey
    if not suit: return H, ey
    # dark suit with a high collar
    nk = H.V[[v for i, g in enumerate(H.G) if g == 'joint-neck' for v in H.F[i]]].mean(0); lim = lambda p: p[1] < nk[1]-.02+.30*max(0, (nk[2]-p[2])) and p[1] > top-6.6
    sf = [i for i in used if all(lim(H.V[v]) for v in H.F[i])]; sid = sorted({v for i in sf for v in H.F[i]}); m = {v: k for k, v in enumerate(sid)}; SV = H.V[sid]+N[sid]*.075; F3 = [[m[v] for v in H.F[i]] for i in sf]; o = add('suit', SV, np.zeros((len(SV), 2)), F3, F3, leather, 2); so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .06; so.offset = 1
    # collar: two rings around the neck
    vv = np.array(sorted({v for i in used for v in H.F[i]})); nv = H.V[vv]; col = []
    for a in np.linspace(0, 2*math.pi, 49)[:-1]:
        d = np.array([math.sin(a), 0, math.cos(a)]); f = (1+math.cos(a))/2; q0 = nk+np.array([0, -.10-.18*f, 0]); q1 = nk+np.array([0, .62-.10*f, .10]); row = []
        for q, off in ((q0, .30), ((q0+q1)/2, .15), (q1, .16), (q1+np.array([0, .02, 0]), .07), ((q0+q1)/2, .05)):
            z = nv[abs(nv[:, 1]-q[1]) < .10]-q; rad = z[:, 0]*d[0]+z[:, 2]*d[2]; side = abs(z[:, 0]*d[2]-z[:, 2]*d[0]); g = rad[(side < .12) & (rad > .2) & (rad < 1.25)]; row.append(q+d*((np.median(g) if len(g) else .55)+off))
        col.append(row)
    col = np.array(col)
    for _ in range(4): col = .25*np.roll(col, 1, 0)+.5*col+.25*np.roll(col, -1, 0)
    CVv = col.reshape(-1, 3); CF = [[i*5+j, i*5+j+1, ((i+1) % 48)*5+j+1, ((i+1) % 48)*5+j] for i in range(48) for j in range(4)]; add('collar', CVv, np.zeros((len(CVv), 2)), CF, CF, leather, 2)
    return H, ey
def scene(ey, path, yaw, dist, look, fov, res=(760, 900)):
    sc = bpy.context.scene; cd = bpy.data.cameras.new('c'); cd.lens = fov; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); t = Vector(B(np.array([[0, ey[1]+look, ey[2]-.6]]))[0]); p = t+Vector((math.sin(yaw)*dist, -math.cos(yaw)*dist, .25+dist*.055)); co.location = p; co.rotation_euler = (t-p).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    for loc, e, size, col in (((-4, -11, 5), 900, 9, (1, .95, .90)), ((7, -9, 1), 420, 9, (.86, .92, 1)), ((0, -8, -5), 130, 7, (1, .86, .76)), ((5, 9, 7), 1300, 3, (.70, .84, 1)), ((-6, 8, 3), 500, 3, (1, .55, .35))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = t+Vector(loc); o.rotation_euler = (t-o.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.035, .045, .06, 1); sc.render.engine = 'CYCLES'; sc.cycles.samples = 72; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
FACES['nara'] = FACES['s2']          # chosen by the user on 2026-12-28 (number 11), before: h3 (number 8)
if os.environ.get('NARA_FACE'): FACES['nara'] = FACES[os.environ['NARA_FACE']]          # to try another face in the game, with NARA_BASE in make_nara.py
if __name__ == '__main__':
    for k in (sys.argv[2:] or FACES):
        for tag, yaw, dist, look, lens in (('front', .42, 14, -.40, 105), ('face', .06, 15, -.22, 135), ('far', -.62, 20, -1.5, 78), ('side', 1.35, 15, -.6, 85), ('back', 2.75, 22, -1.6, 78)):
            if os.environ.get('ONLY') and tag not in os.environ['ONLY']: continue
            bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build(FACES[k]); scene(ey, f'{OUT}/{k}_{tag}.png', yaw, dist, look, lens)
