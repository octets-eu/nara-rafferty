"""Mon Mothma on the same body as Nara Rafferty: older face, short hair turning grey, long white robe. An invented face, no likeness of any actress.
Usage: venv/bin/python nara/mothma.py <output dir> [face front back side bust]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from figure import *; import portrait, glob
YO = lambda y, o: {'macrodetails/caucasian-female-young': y, 'macrodetails/caucasian-female-old': o, 'macrodetails/universal-female-young-averagemuscle-averageweight': y, 'macrodetails/universal-female-old-averagemuscle-averageweight': o*.6, 'macrodetails/universal-female-old-averagemuscle-minweight': o*.4, 'macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions': .4}
MOTHMA = {**YO(.38, .62), 'head/head-oval': .35, 'head/head-scale-horiz-decr': .18, 'cheek/*-cheek-bones-incr': .40, 'cheek/*-cheek-volume-decr': .12, 'nose/nose-scale-horiz-decr': .25, 'nose/nose-hump-incr': .10, 'nose/nose-scale-vert-incr': .10, 'nose/nose-nostrils-width-decr': .15, 'eyes/*-eye-scale-incr': .34, 'eyes/*-eye-height2-incr': -.12, 'eyes/*-eye-bag-decr': .30, 'eyes/*-eye-push1-out': .15, 'eyes/*-eye-trans-out': .15, 'eyebrows/eyebrows-trans-up': .20, 'mouth/mouth-lowerlip-volume-incr': .15, 'mouth/mouth-upperlip-volume-incr': .10, 'mouth/mouth-angles-up': .15, 'chin/chin-width-decr': .20, 'chin/chin-jaw-drop-decr': .20, 'neck/neck-scale-horiz-decr': .25, 'neck/neck-double-decr': .30, 'expression/units/caucasian/mouth-corner-puller': .16, 'expression/units/caucasian/eyebrows-left-inner-up': .14, 'expression/units/caucasian/eyebrows-right-inner-up': .14}
def mskin():
    im = np.asarray(Image.open(A+'/skins/middleage_caucasian_female/'+[f for f in os.listdir(A+'/skins/middleage_caucasian_female') if 'diffuse' in f][0]).convert('RGB'), float)/255; y = np.asarray(Image.open(A+'/skins/young_caucasian_female/young_lightskinned_female_diffuse.png').convert('RGB').resize(im.shape[1::-1]), float)/255; im = .75*im+.25*y; p = OUT+'/skin.png'; Image.fromarray((np.clip(im*np.array([1.03, 1, .98]), 0, 1)*255).astype('uint8')).save(p); return p
def mhair():
    im = np.asarray(Image.open(A+'/hair/bob01/bob01_diffuse.png' if HAIR == 'bob01' else A+'/hair/%s/%s_diffuse.png' % (HAIR, HAIR)).convert('RGBA'), float)/255; l = im[..., :3].mean(2); l = l/max(np.percentile(l[im[..., 3] > .3], 85), .02); rr = np.random.default_rng(5); g = np.repeat(rr.random((1, im.shape[1])), im.shape[0], 0); g = np.asarray(Image.fromarray((g*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0)), float)/255; grey = np.clip((g-.50)*5, 0, 1)[..., None]*.80; c = np.array([.50, .235, .125])*(1-grey)+np.array([.62, .56, .50])*grey; im[..., :3] = np.clip(c*np.clip(l, 0, 1.5)[..., None], 0, 1); p = OUT+'/hair.png'; Image.fromarray((im*255).astype('uint8')).save(p); return p
HAIR = os.environ.get('HAIR', 'short02')
def build_m():
    H = Human(MOTHMA); H.V *= 1.0; ey = H.V[[v for i, g in enumerate(H.G) if g == 'joint-l-eye' for v in H.F[i]]].mean(0); sk = mat('skin', mskin(), .50, sss=.14, spec=.38, bump=.10); H.skin_object = add('body', H.V, H.U, [H.F[i] for i in H.body], [H.FT[i] for i in H.body], sk, 2)
    add('eyes', *H.fit(A+'/eyes/high-poly/high-poly.mhclo'), mat('eye', A+'/eyes/materials/grey_eye.png', .10, spec=.12, alpha=True), 1); add('lash', *H.fit(A+'/eyelashes/eyelashes02/eyelashes02.mhclo'), mat('lash', tint(A+'/eyelashes/eyelashes02/eyelashes02.png', OUT+'/lash.png', (.10, .06, .04)), .6, alpha=True), 0)
    bv, bu, bf, bt = H.fit(glob.glob(A+'/eyebrows/eyebrow012/*.mhclo')[0]); k_ = [i for i, f in enumerate(bf) if bv[f][:, 0].mean() < 0]; n_ = len(bv); bv = np.vstack([bv, bv*np.array([-1, 1, 1])]); bf, bt = [bf[i] for i in k_]+[[v+n_ for v in bf[i]][::-1] for i in k_], [bt[i] for i in k_]+[bt[i][::-1] for i in k_]; add('brow', bv, bu, bf, bt, mat('brow', tint(glob.glob(A+'/eyebrows/eyebrow012/*.png')[0], OUT+'/brow.png', (.42, .20, .11), 1.0), .7, alpha=True), 0)
    add('mhair', *H.fit(A+'/hair/%s/%s.mhclo' % (HAIR, HAIR)), mat('mhair', mhair(), .42, spec=.5, alpha=True), 0); H.mats = dict(brass=mat('brass', None, .28, (.55, .36, .14), metal=1)); H.eye = ey; return H, ey
def dress_m(H):
    sh = {1: joint(H, 'l-shoulder'), -1: joint(H, 'r-shoulder')}; Dn = Dense(H); aw = np.zeros(len(H.V))
    for b, L in W_.items():
        if b.startswith(GROUPS['arm']):
            for v, x in L: aw[int(v)] += x
    H.V = pose(H, H.V, np.clip(aw, 0, 1), sh, 24); Dn.V = pose(H, Dn.V, Dn.W['arm'], sh, 24); Dn.N = normals(Dn.V, Dn.F); me = H.skin_object.data; me.vertices.foreach_set('co', B(H.V).ravel()); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); cut_ = joint(H, 'pelvis')[1]+2.2; bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < cut_ and not any(aw[v.index] > .3 for v in f.verts)], context='FACES'); bm.to_mesh(me)
    x, y, z = Dn.V.T; ax = abs(x); W = Dn.W; nk, pv = joint(H, 'neck'), joint(H, 'pelvis'); sy, sx = sh[1][1], sh[1][0]; el = {1: joint(H, 'l-elbow'), -1: joint(H, 'r-elbow')}; ha = {1: joint(H, 'l-hand'), -1: joint(H, 'r-hand')}; an = joint(H, 'l-ankle'); big = 9.
    robe = cloth('robe', (.62, .60, .56), .85, .18, 5, .16, (.80, .78, .73)); mant = cloth('mantle', (.72, .71, .69), .80, .20, 3, .10, (.88, .87, .84)); brass = H.mats['brass']; sash = cloth('sash', (.44, .42, .38), .7, .25, 8, .2, (.60, .58, .53))
    for m, a, b in ((robe, (.50, .485, .45), (.60, .585, .54)), (mant, (.66, .65, .62), (.74, .73, .70)), (sash, (.36, .34, .30), (.46, .44, .39))): e = [n for n in m.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements; e[0].color = (*a, 1); e[1].color = (*b, 1)
    # cloth does not follow the body: it bridges the middle of the chest and falls straight from there to the waist
    import copy; from scipy import ndimage as nd_; Dc = copy.copy(Dn); wy = pv[1]+1.05; tor = (W['arm'] < .3) & (z > nk[2]-.1); X_, Y_ = np.linspace(-1.7, 1.7, 69), np.arange(wy-.1, nk[1]-.3, .05); Zg = np.full((len(Y_), len(X_)), np.nan)
    xi, yi = np.round((x-X_[0])/.05).astype(int), np.round((y-Y_[0])/.05).astype(int); ok = tor & (xi >= 0) & (xi < 69) & (yi >= 0) & (yi < len(Y_))
    for a_, b_, c_ in zip(yi[ok], xi[ok], z[ok]): Zg[a_, b_] = np.nanmax([Zg[a_, b_], c_])
    i_ = nd_.distance_transform_edt(np.isnan(Zg), return_distances=False, return_indices=True); Zg = nd_.median_filter(Zg[tuple(i_)], 3); T_ = Zg.copy(); m_ = 34
    for q_ in (1, -1): side_ = Zg[:, m_:] if q_ > 0 else Zg[:, m_::-1]; env = np.maximum.accumulate(side_[:, ::-1], 1)[:, ::-1]; T_[:, m_:] = np.maximum(T_[:, m_:], env) if q_ > 0 else T_[:, m_:]; T_[:, m_::-1] = np.maximum(T_[:, m_::-1], env) if q_ < 0 else T_[:, m_::-1]
    top_ = int(np.argmax(T_[:, m_-12:m_+13].max(1))); f_ = np.clip(np.arange(len(Y_))/max(top_, 1), 0, 1)[:, None]; T_ = np.maximum(T_, np.where(f_ < 1, T_[0]*(1-f_)+T_[top_]*f_, -9)); Tg = nd_.gaussian_filter(T_, (4.5, 6.5), mode='nearest'); r_ = slice(3, len(Y_)-9); T_ = Tg+max(0, float((Zg[r_, 10:59]-Tg[r_, 10:59]).max()))*np.clip(np.arange(len(Y_))/9, 0, 1)[:, None]*np.clip((len(Y_)-np.arange(len(Y_)))/12, 0, 1)[:, None]; up_ = nd_.map_coordinates(T_, [(y-Y_[0])/.05, (x-X_[0])/.05], order=1, mode='nearest')
    fr_ = tor & (y > wy-.1) & (y < Y_[-1]) & (Dn.N[:, 2] > -.3) & (z > nd_.map_coordinates(Zg, [(y-Y_[0])/.05, (x-X_[0])/.05], order=1, mode='nearest')-.55); w_ = np.clip((1.45-ax)/.45, 0, 1)*np.clip((Y_[-1]-y)/.5, 0, 1); Dc.V = Dn.V.copy(); Dc.V[fr_, 2] = (z+(up_-z)*w_)[fr_]; Dc.N = normals(Dc.V, Dc.F); print('cloth falls, chest at', round(float(Y_[top_]-wy), 2), 'over the waist, furthest', round(float((Dc.V-Dn.V)[:, 2].max()), 2))
    waist = pv[1]+1.05; neckl = nk[1]+.02-.55*np.maximum(0, .55-ax)*(z > nk[2])+.10*ax; body = 1-1.2*W['arm']; garment('dress', Dc, np.minimum.reduce([neckl-y, y-(waist-.1), body, .9-W['head']*1.5]), .075, robe, .05)
    # the belt: a clean ring around the cape, not a cut-out of the body
    rq = Dc.V[(abs(y-(waist+.18)) < .30) & (W['arm'] < .3)][:, [0, 2]]; cq = np.array([0, (rq[:, 1].max()+rq[:, 1].min())/2]); qa = np.linspace(0, 2*np.pi, 180, endpoint=False); hq = ((rq-cq)@np.array([np.sin(qa), np.cos(qa)])).max(0); na_ = 72; SV = []
    for i in range(na_):
        p = 2*np.pi*i/na_; cc = np.cos(qa-p); rr_ = (hq[cc > .2]/cc[cc > .2]).min()
        for yy, o_ in ((waist-.06, .26), (waist+.05, .30), (waist+.31, .30), (waist+.42, .26)): SV.append((np.sin(p)*(rr_+o_), yy, cq[1]+np.cos(p)*(rr_+o_)))
    SF = [[i*4+j, ((i+1) % na_)*4+j, ((i+1) % na_)*4+j+1, i*4+j+1] for i in range(na_) for j in range(3)]; o = add('sash', np.array(SV), np.zeros((len(SV), 2)), SF, SF, sash, 0); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .10; t.offset = 0
    for s in (-1, 1):
        no = np.where(x*s > 0, big, -big); fa = np.minimum(np.where(W['arm'] > .4, big, -big), no); u = el[s]-sh[s]; M_ = np.linalg.norm(u); u /= M_; t2 = ((Dn.V-sh[s])@u)/M_; garment('upper', Dn, np.minimum(np.minimum(np.where(W['arm'] > .05, big, -big), no), (1.05-t2)*M_), .10, robe, .05)
        a, b = el[s]-.12*u, ha[s]; d = b-a; L_ = np.linalg.norm(d); d /= L_; dn = np.array([0, -1., 0]); dn = dn-d*(dn@d); dn /= np.linalg.norm(dn); e2 = np.cross(d, dn); V, F = [], []; na, nh = 40, 16
        for j in range(nh):
            h = j/(nh-1)
            for i in range(na): p = 2*math.pi*i/na; low = max(0, math.cos(p)); r_ = .40+.18*h+low*.95*h**1.6+.035*math.sin(p*6)*h; V.append(a+d*L_*(h*(.93+.0*low))+(math.cos(p)*dn+math.sin(p)*e2*(1-.25*h))*r_+dn*low*.15*h)
        F = [[j*na+i, j*na+(i+1) % na, (j+1)*na+(i+1) % na, (j+1)*na+i] for j in range(nh-1) for i in range(na)]; F = F if s < 0 else [f[::-1] for f in F]; o = add('sleeve', np.array(V), np.zeros((len(V), 2)), F, F, robe, 0); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .035; t.offset = 0
    # the mantle: a wide soft collar over the shoulders, a panel down the front and the back
    garment('mantle', Dc, np.minimum.reduce([nk[1]-.10-.62*np.maximum(0, .62-ax)*(z > nk[2])+.05*ax-y, y-(lambda t_: (waist+.12)*(1-t_)+(sy-1.07)*t_)((lambda q: q*q*(3-2*q))(np.clip((W['arm']-.10)/.5, 0, 1))), .9-W['head']*1.5, (sx+.95)-ax]), .20, mant, .07, smooth=12)
    ring_ = lambda yy: Dn.V[(abs(y-yy) < .12) & (W['arm'] < .3)]; hip = ring_(waist+.1); fl = an[1]-.50; na, nh = 96, 30; G_ = np.zeros((na, nh, 3)); mid = np.array([0, 0, (hip[:, 2].max()+hip[:, 2].min())/2]); hx, hz = hip[:, 0].max()+.13, (hip[:, 2].max()-hip[:, 2].min())/2+.13; hp = ring_(pv[1]+.1); gx = hp[:, 0].max()+.22
    for i in range(na):
        p = 2*math.pi*i/na; c, s_ = math.cos(p), math.sin(p)
        for j in range(nh): h = j/(nh-1); yy = waist+.1+(fl-waist-.1)*h; g = min(1, h/.17); fold = (.02+.13*h)*math.sin(p*13+.7*math.sin(p*3))*min(1, h*3)*min(1, (abs(s_)/.42)**3); rx = hx+(gx-hx)*math.sin(g*math.pi/2)+.62*h**1.3; rz = hz+.30*math.sin(g*math.pi/2)+.80*h**1.3; G_[i, j] = (s_*(rx+fold), yy, mid[2]+c*(rz+fold)-.10*h)
    GV = G_.reshape(-1, 3); GF = [[i*nh+j, ((i+1) % na)*nh+j, ((i+1) % na)*nh+j+1, i*nh+j+1] for i in range(na) for j in range(nh-1)]; o = add('skirt', GV, np.zeros((len(GV), 2)), GF, GF, robe, 0); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .03; t.offset = 0
    for f_ in (1, -1):          # the long panels lie on the skirt
        P_ = [];  wd = .52
        for j in range(26):
            h = j/25; yy = waist+.15+(fl+.35-waist-.15)*h
            for i in range(9): q = -1+i/4; g = min(1, h/.17); rz = hz+.30*math.sin(g*math.pi/2)+.80*h**1.3; xx = q*(wd+.16*h); P_.append((xx, yy, mid[2]-.10*h+f_*(rz*math.sqrt(max(0, 1-(xx/(hx+.8*h+.4))**2))+.21+.03*math.sin(q*5)*h)))
        PF = [[j*9+i, j*9+i+1, (j+1)*9+i+1, (j+1)*9+i][::-f_] for j in range(25) for i in range(8)]; o = add('panel', np.array(P_), np.zeros((len(P_), 2)), PF, PF, mant, 0); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .05
    # chain and medal
    fr = lambda xx, yy: (lambda q: (q[:, 2].max() if len(q) else nk[2]+.6))(Dc.V[(abs(x-xx) < .10) & (abs(y-yy) < .10) & (W['arm'] < .3)]); pts = []
    for i in range(33): q = i/16-1; xx = .74*q; yy = nk[1]-.10-1.65*(1-abs(q)**1.8); pts.append((xx, yy, fr(xx, yy)+(.33 if abs(q) < .85 else .20)))
    pts = np.array(pts); [pts.__setitem__(slice(1, -1), .25*pts[:-2]+.5*pts[1:-1]+.25*pts[2:]) for _ in range(3)]; o = add('chain', *tube(pts, [.035]*33, n=6), brass, 0); bpy.ops.mesh.primitive_cylinder_add(radius=.17, depth=.06, location=B(pts[16][None]+np.array([[0, -.14, .03]]))[0], rotation=(math.pi/2-.15, 0, 0), vertices=28); o = bpy.context.object; o.name = 'medal'; o.data.materials.append(brass); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .02
    return Dn
if __name__ == '__main__':
    for v in sys.argv[2:]:
        bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build_m(); dress_m(H)
        if v == 'face': scene(ey, f'{OUT}/m_face.png', .30, 17, -.35, 105)
        else: yaw, k = VIEWS[v]; k = dict(k); k.update(dict(at=ey[1]-1.6) if v == 'bust' else {}); stage(H, f'{OUT}/m_{v}.png', yaw, **k)
