"""Old Dougal, a smuggler who works for the Rebellion: he waits in the cantina of the village. Same method as Nara Rafferty and Mon Mothma, an invented face.
Usage: venv/bin/python nara/dougal.py <output dir> [face front back side bust]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from figure import *; import glob
MU = 'macrodetails/universal-male-'
DOUGAL = {'macrodetails/caucasian-male-young': .35, 'macrodetails/caucasian-male-old': .65, MU+'young-averagemuscle-averageweight': .35, MU+'old-averagemuscle-averageweight': .40, MU+'old-averagemuscle-maxweight': .25, 'head/head-square': .20, 'head/head-fat-incr': .15, 'cheek/*-cheek-bones-incr': .30, 'nose/nose-scale-horiz-incr': .35, 'nose/nose-hump-incr': .30, 'nose/nose-point-down': .20, 'nose/nose-scale-vert-incr': .15, 'eyes/*-eye-bag-incr': .25, 'eyes/*-eye-scale-incr': .10, 'eyes/*-eye-height2-decr': .15, 'eyebrows/eyebrows-trans-down': .15, 'mouth/mouth-angles-up': .20, 'expression/units/caucasian/mouth-corner-puller': .30, 'expression/units/caucasian/eyebrows-right-extern-up': .35}
def dskin():
    im = np.asarray(Image.open(glob.glob(A+'/skins/old_caucasian_male/*diffuse*')[0]).convert('RGB'), float)/255; m = np.asarray(Image.open(glob.glob(A+'/skins/middleage_caucasian_male/*diffuse*')[0]).convert('RGB').resize(im.shape[1::-1]), float)/255; im = (.7*im+.3*m)*np.array([.98, .90, .84]); p = OUT+'/skin.png'; Image.fromarray((np.clip(im, 0, 1)*255).astype('uint8')).save(p); return p
def dhair():
    portrait.r = np.random.default_rng(12); strands(OUT+'/hair.png'); im = np.asarray(Image.open(OUT+'/hair.png').convert('RGB'), float)/255; l = im.mean(2); l = (l-l.min())/(l.max()-l.min()); im = np.array([.20, .18, .165])+l[..., None]*np.array([.62, .61, .58]); Image.fromarray((np.clip(im, 0, 1)*255).astype('uint8')).save(OUT+'/hair.png'); return OUT+'/hair.png'
import portrait
def build_d():
    H = Human(DOUGAL); ey = joint(H, 'l-eye'); H.skin_object = add('body', H.V, H.U, [H.F[i] for i in H.body], [H.FT[i] for i in H.body], mat('skin', dskin(), .55, sss=.12, spec=.35, bump=.14), 2)
    add('eyes', *H.fit(A+'/eyes/high-poly/high-poly.mhclo'), mat('eye', A+'/eyes/materials/brownlight_eye.png', .10, spec=.12, alpha=True), 1); add('lash', *H.fit(A+'/eyelashes/eyelashes02/eyelashes02.mhclo'), mat('lash', tint(A+'/eyelashes/eyelashes02/eyelashes02.png', OUT+'/lash.png', (.20, .18, .16)), .6, alpha=True), 0)
    bv, bu, bf, bt = H.fit(glob.glob(A+'/eyebrows/eyebrow012/*.mhclo')[0]); k_ = [i for i, f in enumerate(bf) if bv[f][:, 0].mean() < 0]; n_ = len(bv); bv = np.vstack([bv, bv*np.array([-1, 1, 1])]); bf, bt = [bf[i] for i in k_]+[[v+n_ for v in bf[i]][::-1] for i in k_], [bt[i] for i in k_]+[bt[i][::-1] for i in k_]; add('brow', bv, bu, bf, bt, mat('brow', tint(glob.glob(A+'/eyebrows/eyebrow012/*.png')[0], OUT+'/brow.png', (.52, .50, .47), 1.1), .7, alpha=True), 0)
    H.mats = dict(brass=mat('brass', None, .28, (.55, .36, .14), metal=1), hair=mat('hair', dhair(), .6, spec=.3, bump=.6)); H.eye = ey; return H, ey
def dress_d(H):
    sh = {1: joint(H, 'l-shoulder'), -1: joint(H, 'r-shoulder')}; Dn = Dense(H); aw = np.zeros(len(H.V))
    for b, L in W_.items():
        if b.startswith(GROUPS['arm']):
            for v, x in L: aw[int(v)] += x
    H.V = pose(H, H.V, np.clip(aw, 0, 1), sh, 24); Dn.V = pose(H, Dn.V, Dn.W['arm'], sh, 24); Dn.N = normals(Dn.V, Dn.F); me = H.skin_object.data; me.vertices.foreach_set('co', B(H.V).ravel()); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); cut_ = joint(H, 'pelvis')[1]+2.2; bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < cut_ and not any(aw[v.index] > .3 for v in f.verts)], context='FACES'); bm.to_mesh(me)
    x, y, z = Dn.V.T; ax = abs(x); W = Dn.W; nk, pv = joint(H, 'neck'), joint(H, 'pelvis'); sy, sx = sh[1][1], sh[1][0]; el = {1: joint(H, 'l-elbow'), -1: joint(H, 'r-elbow')}; ha = {1: joint(H, 'l-hand'), -1: joint(H, 'r-hand')}; an = joint(H, 'l-ankle'); ey = H.eye; big = 9.
    tunic = cloth('robe', (.15, .175, .20), .9, .12, 7, .30, (.19, .215, .24)); coat = cloth('mantle', (.050, .056, .044), .55, .35, 5, .26, (.066, .073, .058)); red = cloth('sash', (.26, .07, .035), .9, .1, 9, .35, (.33, .10, .05)); tweed = cloth('moss', (.12, .10, .075), .95, .08, 26, .45, (.24, .21, .16)); belt = cloth('lea', (.06, .036, .022), .45, .5, 12, .3); dark = cloth('dark', (.03, .027, .025), .5, .4, 12, .3); brass = H.mats['brass']; hair = H.mats['hair']
    for m in (tunic, coat): e = [n for n in m.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements; e[0].color = tuple([c*1.45 for c in e[0].color[:3]]+[1])
    waist = pv[1]+1.0; body = 1-1.2*W['arm']; garment('dress', Dn, np.minimum.reduce([nk[1]-.05-.7*np.maximum(0, .5-ax)*(z > nk[2])-y, y-(waist-.1), body, .9-W['head']*1.5]), .08, tunic, .05); garment('sash', Dn, np.minimum.reduce([waist+.30-y, y-(waist-.10), 1-2*W['arm']]), .17, belt, .08)
    # coat: open at the front, over the shoulders
    opening = ax-(.42+.10*np.maximum(0, sy-y)); garment('mantle', Dn, np.minimum.reduce([nk[1]+.10-y, y-(waist+.02), body+.9, .9-W['head']*1.4, np.where(z > nk[2]-.6, opening, big), (sx+.75)-ax]), .20, coat, .08, smooth=10)
    for s in (-1, 1):
        no = np.where(x*s > 0, big, -big); u = el[s]-sh[s]; M_ = np.linalg.norm(u); u /= M_; t2 = ((Dn.V-sh[s])@u)/M_; garment('upper', Dn, np.minimum(np.minimum(np.where(W['arm'] > .05, big, -big), no), (1.05-t2)*M_), .15, coat, .06)
        a, b = el[s]-.12*u, ha[s]; d = b-a; L_ = np.linalg.norm(d); d /= L_; dn = np.array([0, -1., 0]); dn = dn-d*(dn@d); dn /= np.linalg.norm(dn); e2 = np.cross(d, dn); V, F = [], []; na, nh = 36, 14
        for j in range(nh):
            h = j/(nh-1)
            for i in range(na): p = 2*math.pi*i/na; low = max(0, math.cos(p)); r_ = .48+.10*h+low*.42*h**1.6+.03*math.sin(p*5)*h; V.append(a+d*L_*(h*.95)+(math.cos(p)*dn+math.sin(p)*e2*(1-.15*h))*r_)
        F = [[j*na+i, j*na+(i+1) % na, (j+1)*na+(i+1) % na, (j+1)*na+i] for j in range(nh-1) for i in range(na)]; F = F if s < 0 else [f[::-1] for f in F]; o = add('sleeve', np.array(V), np.zeros((len(V), 2)), F, F, coat, 0); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .05; t.offset = 0
    # skirt of the tunic and the coat over it, open at the front
    ring_ = lambda yy: Dn.V[(abs(y-yy) < .12) & (W['arm'] < .3)]; hip = ring_(waist+.1); fl = an[1]-.50; mid = np.array([0, 0, (hip[:, 2].max()+hip[:, 2].min())/2]); hx, hz = hip[:, 0].max()+.13, (hip[:, 2].max()-hip[:, 2].min())/2+.13; hp = ring_(pv[1]+.1); gx = hp[:, 0].max()+.18
    def flare(name, m, a0, a1, na, out, bottom, nh=24, seed=3):
        G_ = np.zeros((na, nh, 3)); full = a1-a0 > 6.28
        for i in range(na):
            p = a0+(a1-a0)*i/(na if full else na-1); c, s_ = math.cos(p), math.sin(p)
            for j in range(nh): h = j/(nh-1); yy = waist+.1+(bottom-waist-.1)*h; g = min(1, h/.17); fold = (.02+.10*h)*math.sin(p*9+seed+.7*math.sin(p*2))*min(1, h*3); rx = hx+(gx-hx)*math.sin(g*math.pi/2)+.40*h**1.3+out; rz = hz+.25*math.sin(g*math.pi/2)+.60*h**1.3+out; G_[i, j] = (s_*(rx+fold), yy, mid[2]+c*(rz+fold)-.06*h)
        F = [[i*nh+j, ((i+1) % na)*nh+j, ((i+1) % na)*nh+j+1, i*nh+j+1] for i in range(na if full else na-1) for j in range(nh-1)]; o = add(name, G_.reshape(-1, 3), np.zeros((na*nh, 2)), F, F, m, 0); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .05; t.offset = 0
    flare('skirt', tunic, 0, 2*math.pi+.001, 80, 0, fl+.15); flare('panel', coat, .36, 2*math.pi-.36, 76, .30, fl+.45, seed=3)
    ring2 = Dn.V[(abs(y-(waist+.1)) < .10) & (W['arm'] < .3)]; box((0, waist+.10, ring2[:, 2].max()+.27), (.36, .30, .07), brass, bevel=.04)
    for a in (.9, -1.0): d_ = np.array([math.sin(a), 0, math.cos(a)]); p = np.array([0, waist, 0])+d_*(np.percentile(ring2@d_, 97)+.30); box(p, (.44, .48, .22), belt, (0, 0, a), .06)
    # beard: the skin of chin and cheeks, pushed out; hair on the sides, a flat cap
    def combed(o):
        """picture places for hair that hangs down, and a frayed look"""
        me = o.data; uv = me.uv_layers.active.data
        for l in me.loops: q = me.vertices[l.vertex_index].co; uv[l.index].uv = (math.atan2(q.x, -q.y+(ey[2]-.9))*1.9, q.z*.42)
        t = bpy.data.textures.new('fray', 'CLOUDS'); t.noise_scale = .16; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .09; d.mid_level = .45; d.texture_coords = 'LOCAL'; return o
    jag = .045*np.sin(x*41+z*13)+.035*np.sin(x*83-z*31+1)
    cz = ey[2]-z; hd = np.where((y > nk[1]+.1) & (W['arm'] < .1), big, -big); lip = np.hypot(ax/.235, (y-(ey[1]-.655))/.075)-1; side = np.clip((ax-.30)/.40, 0, 1)
    combed(garment('beard', Dn, np.minimum.reduce([hd, (ey[1]-.47+jag*.7-.18*np.clip((ax-.12)/.18, 0, 1)+.62*side**1.6)-y, y-(ey[1]-1.42+jag*2), 1.12-cz, lip*.12]), .045+.15*np.clip((ey[1]-.72-y)/.35, 0, 1)*np.clip(1.2-cz, 0, 1), hair, .04, smooth=3))
    ear = np.hypot((z-(ey[2]-1.02))/.30, (y-(ey[1]-.22))/.36)-1
    combed(garment('hairs', Dn, np.minimum.reduce([hd, (ey[1]+.85)-y, y-(ey[1]-.95+.55*np.clip(1.6-cz, 0, 1)+jag*1.6), cz-.62, np.where(ax > .5, ear*.3, big)]), .055, hair, .04, smooth=2))
    capy = ey[1]+.52-.10*np.clip(cz-.3, 0, 2); garment('fcap', Dn, np.minimum(hd, y-capy), .13+.10*np.clip((y-capy)/.35, 0, 1), tweed, .06, smooth=8)
    fr_ = Dn.V[(abs(y-(ey[1]+.52)) < .10) & (hd > 0)]; V, F = [], []; n1 = 25
    for i in range(n1):          # the peak
        p = math.pi*(-.36+.72*i/(n1-1)); d_ = np.array([math.sin(p), 0, math.cos(p)]); c_ = np.array([0, 0, ey[2]-.9]); r0 = np.percentile((fr_-c_)[abs((fr_-c_)[:, 0]*d_[2]-(fr_-c_)[:, 2]*d_[0]) < .25]@d_, 90)+.13; q_ = math.cos(p*1.25)
        for j in range(6): h = j/5; V.append(c_*np.array([1, 0, 1])+d_*(r0-.10+(.10+.56*max(0, q_))*h)+np.array([0, ey[1]+.60-.16*h**1.4-.05*(1-q_), 0]))
    F = [[i*6+j, i*6+j+1, (i+1)*6+j+1, (i+1)*6+j] for i in range(n1-1) for j in range(5)]; o = add('fcap', np.array(V), np.zeros((len(V), 2)), F, F, tweed, 1); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .05; t.offset = 0
    garment('scarf', Dn, np.minimum.reduce([nk[1]+.42-.10*(z > nk[2])-y, y-(nk[1]-.30-.18*np.cos(np.clip(x, -1.5, 1.5))), 1-1.6*W['arm'], (sx-.55)-ax]), .26, red, .10, smooth=14)
    return Dn
if __name__ == '__main__':
    for v in sys.argv[2:]:
        bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build_d(); dress_d(H)
        if v == 'face': scene(ey, f'{OUT}/m_face.png', .30, 17, -.35, 105)
        else: yaw, k = VIEWS[v]; k = dict(k); k.update(dict(at=ey[1]-1.6) if v == 'bust' else {}); stage(H, f'{OUT}/m_{v}.png', yaw, **k)
