"""Second half: fits the parts of take.py to the skeleton of the game, gives them weights and writes game/base/models/players/nara.
Usage: venv/bin/python nara/make_nara.py <work dir> [mothma | dougal]"""
import sys, os, math, json, pickle, shutil, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../empire']
from glm import *; from scipy.spatial import cKDTree; from scipy.interpolate import PchipInterpolator; from PIL import Image, ImageFilter
WD = sys.argv[1]; BASE_ = os.environ.get('NARA_BASE') or HERE+'/../../game/base'; WHO = ([w for w in ('mothma', 'dougal') if w in sys.argv[2:]]+['nara'])[0]; FIG = 'nara' if WHO == 'nara' else 'dv_'+WHO; OUT_ = BASE_+'/models/players/'+FIG; os.makedirs(OUT_, exist_ok=True); D = HERE+'/sources/mh/makehuman/data'
d = pickle.load(open(WD+'/parts.pkl', 'rb')); J = d['joints']; kind = lambda n: n.split('.')[0]; ss = lambda t: (lambda t: t*t*(3-2*t))(np.clip(t, 0, 1)); un = lambda v: np.asarray(v, float)/np.linalg.norm(v)
S = 3.75
# ---- the game's skeleton: base pose
sk = Skeleton(); BO = {n: i for i, n in enumerate(sk.name)}; BP = np.array([np.array(struct.unpack('<12f', sk.d[o+72:o+120])).reshape(3, 4) for o in [100+struct.unpack('<i', sk.d[100+4*i:104+4*i])[0] for i in range(sk.nb)]]); bp = lambda n: BP[BO[n]][:, 3]; bx = lambda n: un(BP[BO[n]][:, 0])
# ---- weights of the skin, joined to regions
mh = json.load(open(D+'/rigs/default.mhskel'))['bones']; W_ = json.load(open(D+'/rigs/default_weights.mhw'))['weights']; REG = ['torso', 'neck', 'head', 'jaw', 'lid']+[a+s for s in 'lr' for a in ('clav', 'arm', 'fore', 'hand', 'f1a', 'f1b', 'f2a', 'f2b', 'f4a', 'f4b', 'leg', 'shin', 'foot')]; RI = {r: i for i, r in enumerate(REG)}
def region(b):
    s = 'l' if b.endswith('.L') else 'r'; q = b.split('.')[0]; c = b
    while c: 
        if c == 'jaw': return 'jaw'
        if c.startswith('orbicularis03'): return 'lid'          # upper lid, it blinks (dv_face.cpp)
        c = mh.get(c, {}).get('parent')
    if q.startswith('finger'): a, k = int(q[6]), int(q.split('-')[1][0]); return ('f1' if a == 1 else 'f2' if a == 2 else 'f4')+('a' if k == 1 else 'b')+s
    for pre, r in (('metacarpal', 'hand'), ('wrist', 'hand'), ('lowerarm', 'fore'), ('upperarm', 'arm'), ('shoulder', 'clav'), ('clavicle', 'clav'), ('upperleg', 'leg'), ('lowerleg', 'shin'), ('foot', 'foot'), ('toe', 'foot')):
        if q.startswith(pre): return r+s
    return 'neck' if q.startswith('neck') else 'torso' if q.startswith(('spine', 'root', 'pelvis', 'breast')) else 'head'
WM = np.zeros((len(d['V']), len(REG)))
for b, L in W_.items():
    for v, x in L: WM[int(v), RI[region(b)]] += x
WM = WM[d['body']]; WM /= np.maximum(WM.sum(1, keepdims=True), 1e-9); KT = cKDTree(d['V'][d['body']])
def weights(V):
    e, i = KT.query(V, 8); w = 1/(e+.02)**2; w /= w.sum(1, keepdims=True); return (WM[i]*w[..., None]).sum(1)
# ---- where every region goes
z0 = np.array([J['l-upper-leg'][2], 2.44, J['l-shoulder'][2], 5.75, J['l-eye'][2], 9.0]); zt = np.array([35.59, 45.3, 54.51, 62.58+S*(5.75-J['l-eye'][2]), 62.58, 62.58+S*(9-J['l-eye'][2])]); zmap = PchipInterpolator(z0, zt); ymap = PchipInterpolator(z0, [.42, 1.2, 1.13-S*J['l-shoulder'][1], 1.33, -2.85-S*J['l-eye'][1], -2.85-S*J['l-eye'][1]])
def m_torso(P): z = P[:, 2]; low = z < z0[0]; return np.c_[P[:, 0]*S, P[:, 1]*S+ymap(np.clip(z, z0[0], 9)), np.where(low, 35.59+4*(z-z0[0]), zmap(np.clip(z, z0[0], 9)))]
def turn(a, b):
    """smallest rotation from direction a to b"""
    a, b = un(a), un(b); v = np.cross(a, b); c = a@b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
def seg(a, b, a2, b2, s=S):
    """the limb from a to b becomes the one from a2 to b2: stretched along, scaled across"""
    u = un(b-a); k = np.linalg.norm(b2-a2)/np.linalg.norm(b-a); R = turn(b-a, b2-a2); A = R@(s*np.eye(3)+(k-s)*np.outer(u, u)); return lambda P: (P-a)@A.T+a2
def frame(x, y): x = un(x); z = un(np.cross(x, y)); return np.array([x, np.cross(z, x), z]).T
MAP = {}
for s, g in (('l', 'l'), ('r', 'r')):
    j = lambda n: J[s+'-'+n]; b = lambda n: bp(s+n); fb = lambda n: bp(s+'_'+n)
    MAP['arm'+s] = seg(j('shoulder'), j('elbow'), b('humerus'), b('radius')); MAP['fore'+s] = seg(j('elbow'), j('hand'), b('radius'), b('hand'))
    A = frame(b('d4_j1' if 0 else 'hand')*0+(fb('d4_j1')+fb('d2_j1'))/2-b('hand'), fb('d2_j1')-fb('d4_j1'))@frame((j('finger-2-1')+j('finger-4-1'))/2-j('hand'), j('finger-2-1')-j('finger-4-1')).T*S*.97; h0, h1 = j('hand'), b('hand'); MAP['hand'+s] = (lambda A, h0, h1: lambda P: (P-h0)@A.T+h1)(A, h0, h1)
    for f, k in (('f1', 1), ('f2', 2), ('f4', 4)):
        q = [j('finger-%d-%d' % (k, i)) for i in (1, 2, 3, 4)]; bn = s+'_d'+f[1]; o = 1 if k == 1 else 0; d1 = bx(bn+'_j1'); d2 = bx(bn+'_j2'); a, c = MAP['hand'+s](q[0][None])[0], q[1]
        Ra = turn(A@(q[1]-q[0]), d1)@A; Rb = turn(A@(q[3]-q[1]), d2)@A; c2 = (c-q[0])@Ra.T+a
        MAP[f+'a'+s] = (lambda R, p, t: lambda P: (P-p)@R.T+t)(Ra, q[0], a); MAP[f+'b'+s] = (lambda R, p, t: lambda P: (P-p)@R.T+t)(Rb, c, c2)
    MAP['leg'+s] = seg(j('upper-leg'), j('knee'), b('femurYZ'), b('tibia')); MAP['shin'+s] = seg(j('knee'), j('ankle'), b('tibia'), b('talus'))
    yaw = math.atan2(*(b('talus')-b('femurYZ'))[:2]); sg = 1 if s == 'l' else -1; pit = math.radians(0); Rx = np.array([[1, 0, 0], [0, math.cos(pit), -math.sin(pit)], [0, math.sin(pit), math.cos(pit)]]); Rz = turn(np.array([0, -1, 0]), np.array([.06*sg, -1, 0])); a0, a1 = j('ankle'), b('talus'); MAP['foot'+s] = (lambda A, a0, a1: lambda P: (P-a0)@A.T+a1)(Rz@Rx@np.diag([S, S, S*1.1]), a0, a1)
def place(P, w):
    q = m_torso(P)*w[:, [RI[r] for r in ('torso', 'neck', 'head', 'jaw', 'lid', 'clavl', 'clavr')]].sum(1)[:, None]
    for r, f in MAP.items():
        i = np.where(w[:, RI[r]] > 1e-5)[0]
        if len(i): q[i] += f(P[i])*w[i, RI[r]][:, None]
    return q
def bones(P, w):
    """regions to bones of the game. P: place in the picture's pose"""
    n = len(P); O = np.zeros((n, sk.nb)); z = P[:, 2]; g = zmap(np.clip(z, z0[0], 9)); lv = [38.5, 43.9, 49.0, 54.2+9]; sp = [bp(x)[2] for x in ('lower_lumbar', 'upper_lumbar', 'thoracic')]; t = w[:, RI['torso']]; a, b_, c = [ss((g-(h-1.8))/3.6) for h in (sp[0]-.8, sp[1], sp[2])]
    O[:, BO['pelvis']] += t*(1-a); O[:, BO['lower_lumbar']] += t*(a-b_); O[:, BO['upper_lumbar']] += t*(b_-c); O[:, BO['thoracic']] += t*c; nk = ss((z-J['neck'][2]+.25)/.8); O[:, BO['thoracic']] += w[:, RI['neck']]*(1-nk); up = ss((z-6.0)/.6); O[:, BO['cervical']] += w[:, RI['neck']]*nk*(1-up); O[:, BO['cranium']] += w[:, RI['neck']]*nk*up+w[:, RI['head']]; O[:, BO['ceyebrow']] += w[:, RI['lid']]; O[:, BO['jaw']] += w[:, RI['jaw']]*.85; O[:, BO['cranium']] += w[:, RI['jaw']]*.15
    for s in 'lr':
        j = lambda m: J[s+'-'+m]; al = lambda a, b: ((P-a)@(b-a))/((b-a)@(b-a)); O[:, BO[s+'clavical']] += w[:, RI['clav'+s]]*.75; O[:, BO['thoracic']] += w[:, RI['clav'+s]]*.25
        for r, a, b, k in (('arm', 'shoulder', 'elbow', 'humerus'), ('fore', 'elbow', 'hand', 'radius'), ('leg', 'upper-leg', 'knee', 'femurYZ')): x = ss((al(j(a), j(b))-.2)/.6); k2 = k[:-2]+'X' if k == 'femurYZ' else k+'X'; O[:, BO[s+k]] += w[:, RI[r+s]]*(1-x); O[:, BO[s+k2]] += w[:, RI[r+s]]*x
        for r, k in (('hand', 'hand'), ('f1a', '_d1_j1'), ('f1b', '_d1_j2'), ('f2a', '_d2_j1'), ('f2b', '_d2_j2'), ('f4a', '_d4_j1'), ('f4b', '_d4_j2'), ('shin', 'tibia'), ('foot', 'talus')): O[:, BO[s+k]] += w[:, RI[r+s]]
    return O
def one(**k): w = np.zeros(len(REG)); [w.__setitem__(RI[a], b) for a, b in k.items()]; return w
SOFT = float(os.environ.get('NARA_SOFT', dict(nara=.8, mothma=.75, dougal=.5)[WHO])); un_all = lambda a: a/np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
RIGID = ('Cube', 'rod', 'Sphere'); HEAD = ('mhair', 'hairs', 'fcap', 'cap', 'wisp', 'lash', 'brow', 'eyes', 'band', 'Sphere'); CLS = dict(body='skin', eyes='eye', lash='lash', brow='brow', cap='hair', wisp='hair', braid='hair', mhair='mhair', beard='hair', hairs='hair'); groups = {}; hits = [[], [], [], 0]; EYE = HERE+'/sources/assets/eyes/materials/%s_eye.png' % dict(nara='green', mothma='grey', dougal='brownlight')[WHO]; eyeimg = np.asarray(Image.open(EYE).convert('RGBA'))
for n, V, T, U in d['parts']:
    k = kind(n)
    if k in ('braid', 'wrap'): continue          # make_braids.py
    V = np.asarray(V, float); w = weights(V); c = V.mean(0)
    if k in HEAD: w = np.where(((k == 'lash') & (V[:, 2] > J['l-eye'][2]-.012))[:, None], one(lid=1), one(head=1))          # only the upper lashes go along when she blinks
    elif k in ('braid', 'wrap'): h = ss((V[:, 2]-(J['l-shoulder'][2]+.5))/1.0) if k == 'braid' else np.full(len(V), float(ss((c[2]-(J['l-shoulder'][2]+.5))/1.0))); w = h[:, None]*one(head=1)+(1-h[:, None])*one(torso=1)
    elif k in RIGID: w = np.tile(weights(c[None])[0], (len(V), 1))
    elif k in ('skirt', 'panel'):          # the long robe: hips above, the legs move it below
        top = V[:, 2].max(); h = ss((top-V[:, 2]-.3)/4.2)*.80; sh_ = ss((top-V[:, 2]-3.6)/4.5)*.45; x = ss(V[:, 0]/2.6+.5); w = (1-h)[:, None]*one(torso=1)+(h*(1-sh_)*x)[:, None]*one(legl=1)+(h*(1-sh_)*(1-x))[:, None]*one(legr=1)+(h*sh_*x)[:, None]*one(shinl=1)+(h*sh_*(1-x))[:, None]*one(shinr=1)
    elif k == 'sleeve':
        s = 'l' if c[0] > 0 else 'r'; el_, ha__ = J[s+'-elbow'], J[s+'-hand']; t_ = ss(((V-el_)@(ha__-el_))/((ha__-el_)@(ha__-el_))*2.2+.5); w = t_[:, None]*one(**{'fore'+s: 1})+(1-t_)[:, None]*one(**{'arm'+s: 1})
    elif k in ('chain', 'medal', 'sash'): w = np.tile(one(torso=1), (len(V), 1))
    elif k == 'cloak':
        top = V[:, 2].max(); h = ss((top-V[:, 2])/3.5)*.62; x = ss(V[:, 0]/1.6+.5); w = (1-h)[:, None]*one(torso=1)+(h*x)[:, None]*one(legl=1)+(h*(1-x))[:, None]*one(legr=1)
    if k in ('trousers', 'belt', 'belt2', 'vest', 'hem', 'body', 'strap', 'seam'):       # no crossing over between the legs and between arms and chest
        for a in ('leg', 'shin', 'foot'): i, j_ = RI[a+'l'], RI[a+'r']; t = w[:, i]+w[:, j_]; x = ss(V[:, 0]/.30+.5); w[:, i], w[:, j_] = t*x, t*(1-x)
    Q = m_torso(V) if k == 'cloak' else place(V, w); O = bones(np.tile(c, (len(V), 1)) if k in RIGID else V, w)
    if k == 'cloak': O = O*0; O[:, BO['pelvis']] = 1-h; O[:, BO['lfemurYZ']] = h*x; O[:, BO['rfemurYZ']] = h*(1-x)
    if k == 'eyes':
        O = O*0; O[V[:, 0] > 0, BO['leye']] = 1; O[V[:, 0] <= 0, BO['reye']] = 1
        uv = U.mean(1) % 1; H_, W__ = eyeimg.shape[:2]; al = eyeimg[((1-uv[:, 1])*(H_-1)).astype(int), (uv[:, 0]*(W__-1)).astype(int), 3]; T, U = T[al > 60], U[al > 60]
    if k not in ('cloak', 'wisp', 'lash', 'brow', 'eyes', 'Cube', 'rod', 'Sphere'): hits[0].append(Q); hits[1].append(O); hits[2].append(T+hits[3]); hits[3] += len(Q)
    # corners: one for every place and picture place
    co, inv = np.unique(np.c_[T.ravel(), np.round(U.reshape(-1, 2)*8192)].astype(int), axis=0, return_inverse=True); first = np.zeros(len(co), int); inv = inv.ravel(); first[inv] = np.arange(len(inv)); uv = U.reshape(-1, 2)[first]; uv = np.c_[uv[:, 0], 1-uv[:, 1]]
    key = np.unique(np.round(Q, 3), axis=0, return_inverse=True)[1].ravel(); fn = np.cross(Q[T[:, 1]]-Q[T[:, 0]], Q[T[:, 2]]-Q[T[:, 0]]); N = np.zeros((key.max()+1, 3)); [np.add.at(N, key[T[:, i]], fn) for i in range(3)]; N = N[key]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    if SOFT and k in ('body', 'lash', 'brow', 'eyes', 'wisp', 'beard', 'hairs'):          # the light of the game comes steeply from above and made the upright face grey: it takes the light like a softer surface that looks a little upwards, the planes of the face are painted
        m = SOFT*(.30 if k == 'eyes' else 1)*ss((Q[:, 2]-55.5)/4)[:, None]; o = un_all((Q-[0, .6, 61.2])/[3.2, 4.2, 5.2]); N = un_all(N*(1-.62*m)+o*.62*m+np.array([0, -.10, .42])*m)
    g = groups.setdefault('saber' if k == 'rod' else CLS.get(k, 'gear'), [[], [], [], [], [], 0]); g[0].append(Q[co[:, 0]]); g[1].append(N[co[:, 0]]); g[2].append(uv); g[3].append(inv.reshape(-1, 3)+g[5]); g[4].append(O[co[:, 0]]); g[5] += len(co)
def pieces(T, V, I, most=940):
    """cuts a list of faces until every piece fits into one surface"""
    if len(np.unique(T)) <= most and len(np.unique(I[np.unique(T)][:, :])) <= 30: return [T]
    c = V[T].mean(1); a = np.argmax(c.max(0)-c.min(0)); o = np.argsort(c[:, a], kind='stable'); h = len(o)//2; return pieces(T[o[:h]], V, I, most)+pieces(T[o[h:]], V, I, most)
new, skin, stat = [], [], {}
TEX = dict(skin='skin', eye='eye', lash='lash', brow='brow', hair='hair', gear='gear', saber='gear', mhair='hair')
for k, (V, N, U, T, O, _) in groups.items():
    V, N, U, T, O = map(np.concatenate, (V, N, U, T, O)); I = np.argsort(-O, axis=1)[:, :4]; W = np.take_along_axis(O, I, 1); W[W < .02] = 0; W /= W.sum(1, keepdims=True); I = np.where(W > 0, I, I[:, :1]); T = T[:, ::-1]
    for i, t in enumerate(pieces(T, V, I)): ids, inv = np.unique(t, return_inverse=True); nm = 'n_%s%d' % (k, i); new.append((nm, pack(V[ids], N[ids], U[ids], inv.reshape(-1, 3), I[ids], W[ids]))); skin.append('%s,models/players/%s/%s' % (nm, FIG, TEX[k]))
    stat[k] = (len(T), len(V), i+1)
# ---- the simple body for hits: her own shape on a coarse grid, cut into the parts of the body the game knows
HQ, HO, HT_ = map(np.concatenate, hits[:3]); cell, inv = np.unique(np.round(HQ/(1.5 if WHO == 'nara' else 2.1)).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); cn = np.bincount(inv)[:, None]; HV = np.zeros((len(cell), 3)); HW = np.zeros((len(cell), sk.nb)); np.add.at(HV, inv, HQ); np.add.at(HW, inv, HO); HV /= cn; HW /= cn; t = inv[HT_]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; t = t[np.unique(np.sort(t, axis=1), axis=0, return_index=True)[1]]
own = lambda *n: [BO[x] for x in n]; PARTS = dict(hips=(None, own('pelvis', 'lower_lumbar', 'lfemurYZ', 'lfemurX', 'rfemurYZ', 'rfemurX')), torso=('hips', own('upper_lumbar', 'thoracic', 'lclavical', 'rclavical')), head=('torso', own('cervical', 'cranium', 'jaw', 'ceyebrow', 'leye', 'reye')))
for s in 'rl': PARTS[s+'_arm'] = ('torso', own(s+'humerus', s+'humerusX', s+'radius', s+'radiusX')); PARTS[s+'_hand'] = (s+'_arm', own(s+'hand', *[s+'_d%d_j%d' % (a, b) for a in (1, 2, 4) for b in (1, 2)])); PARTS[s+'_leg'] = ('hips', own(s+'tibia', s+'talus'))
part = np.array([np.argmax([HW[f][:, b].sum() for _, b in PARTS.values()]) for f in t]); hitbody = {}
for i, (n, (par, _)) in enumerate(PARTS.items()):
    f = t[part == i][:, ::-1]; f = f if len(f) else t[:1]
    for c_, f_ in enumerate(pieces(f, HV, np.argsort(-HW, axis=1)[:, :4], 400)):          # the shadows need small surfaces; the game knows a part by the beginning of its name
        ids, iv = np.unique(f_, return_inverse=True); v = HV[ids]; I = np.argsort(-HW[ids], axis=1)[:, :4]; w = np.take_along_axis(HW[ids], I, 1); w[w < .05] = 0; w /= w.sum(1, keepdims=True); I = np.where(w > 0, I, I[:, :1]); hitbody[n+('_%d' % (c_+1) if c_ else '')] = (n if c_ else par, pack(v, np.tile([0, 0, 1.], (len(v), 1)), np.zeros((len(v), 2)), iv.reshape(-1, 3), I, w))
# ---- marks: where the game finds hands, eyes, elbows ... a and b are the directions it expects there
X, Y, Z = np.eye(3); MARK = {}
def skin_at(c, d, bones):
    """the point of her surface that lies from c in the direction d"""
    d = un(d); q = HV[HW[:, own(*bones)].sum(1) > .4]-np.asarray(c, float); o = q@d; near = np.linalg.norm(q-o[:, None]*d, axis=1); q = o[(near < 2.2) & (o > 0)]; return np.asarray(c, float)+d*(q.max() if len(q) else 1.5)
s_x = lambda s: 1 if s == 'l' else -1
def mark(n, par, p, a, b, *bones): MARK['*'+n] = (par, tag(p, a, b, own(*bones)))
for s, g in (('l', 1), ('r', -1)):
    B_ = lambda n: bp(s+n); sh_, el_, ha_ = B_('humerus'), B_('radius'), B_('hand'); kn_, an_ = B_('tibia'), B_('talus'); up_, fo_, le_ = un(el_-sh_), un(ha_-el_), un(an_-kn_); hang = BP[BO[s+'hang_tag_bone']]; hb = max((g2*hang[:, c] for c in (1, 2) for g2 in (1, -1)), key=lambda v: v[2])
    mark(s+'_hand', 'torso', hang[:, 3], hang[:, 0], hb, s+'hang_tag_bone')
    c = el_+(ha_-el_)*.6; mark(s+'_hand_cap_'+s+'_arm', 'torso', c, -g*Y, fo_, s+'radiusX'); mark(s+'_arm_cap_'+s+'_hand', 'torso', c, g*Y, -fo_, s+'radiusX')
    c = sh_+(el_-sh_)*.45; mark(s+'_arm_cap_torso', 'torso', c, -g*Y, up_, s+'humerus'); mark('torso_cap_%s_arm' % s, 'torso', c, g*Y, -up_, s+'humerus')
    mark(s+'_arm_elbow', 'torso', skin_at(el_, Y, (s+'humerusX', s+'radius')), -g*up_, -Y, s+'humerusX', s+'radius')
    mark('shldr_'+s, 'torso', skin_at((g*4.6, 0, 54.8), -Y, (s+'clavical', 'thoracic', s+'humerus')), X, Y, s+'clavical'); mark('uchest_'+s, 'torso', skin_at((g*3, 0, 51.5), -Y, ('thoracic', s+'clavical')), X, Y, 'thoracic', s+'clavical'); mark('lchest_'+s, 'torso', skin_at((g*2.4, 0, 47.4), -Y, ('upper_lumbar', 'thoracic')), X, Y, 'upper_lumbar')
    H_ = ('pelvis', 'lower_lumbar'); mark('hip_'+s, 'torso', skin_at((0, -.5, 41.5), g*X, H_), g*Y, -g*X, *H_); mark('hip_f'+s, 'torso', skin_at((g*3, 0, 41.8), -Y, H_), X, Y, *H_); mark('hip_b'+s, 'torso', skin_at((g*3.2, 0, 42.3), Y, H_), -X, -Y, *H_)
    c = kn_+(an_-kn_)*.14; mark('hips_cap_%s_leg' % s, 'hips', c, X, -le_, s+'tibia'); mark(s+'_leg_cap_hips', 'hips', c, -X, le_, s+'tibia')
    mark('hips_%s_knee' % s, 'hips', skin_at(kn_, -Y, (s+'femurX', s+'tibia')), X, Y, s+'femurX', s+'tibia'); mark(s+'_leg_calf', 'hips', skin_at(kn_+(an_-kn_)*.28, Y, (s+'tibia',)), g*Y, -Y-.4*g*X, s+'tibia'); mark(s+'_leg_foot', 'hips', an_+np.array([s_x(s)*1.0, -2.5, -3.9]), X, Z, s+'talus')
wa, ne = (0, 0, 42.8), (0, .4, 58); mark('torso_cap_hips', 'torso', wa, -X, Z, 'upper_lumbar'); mark('hips_cap_torso', 'hips', wa, X, -Z, 'upper_lumbar'); mark('torso_cap_head', 'torso', ne, X, -Z, 'cervical'); mark('head_cap_torso', 'head', ne, -X, Z, 'cervical'); mark('chestg', 'torso', (0, 0, 50.3), X, Y, 'upper_lumbar'); mark('back', 'torso', skin_at((0, 0, 51.9), Y, ('thoracic',)), -X, -Y, 'thoracic')
C_ = ('cranium',); mc = (0, -.5, 62.7); mark('head_top', 'head', skin_at(mc, Z, C_), X, Y, *C_); mark('head_right', 'head', skin_at(mc, -X, C_), -Y, X, *C_); mark('head_left', 'head', skin_at(mc, X, C_), Y, -X, *C_); mark('head_back', 'head', skin_at(mc, Y, C_), -X, -Y, *C_); mark('head_eyes', 'head', (0, -3.3, 62.58), X, Y, *C_); mark('head_front', 'head', skin_at((0, -.5, 60.2), -Y, ('cranium', 'jaw')), X, Y, *C_)
print(stat); print('surfaces, corners, faces, faces for hits', write_glm(OUT_+'/model.glm', 'models/players/_humanoid/_humanoid', sk.nb, hitbody, MARK, new))
open(OUT_+'/model_default.skin', 'w').write('\n'.join(['%s,models/players/%s/gear' % (n, FIG) for n in hitbody]+skin)+'\n'); open(OUT_+'/sounds.cfg', 'w').write(dict(nara='jaden_fmle', mothma='jan', dougal='kyle')[WHO]+'\n')
# ---- pictures
b = np.load(WD+'/bake.npz'); L = un([0, -.45, .9]); rel = ((b['nb']-b['ng'])@L)[..., None]; ao = np.clip(b['ao'], 0, 1); col = np.clip(b['col'], 0, 1); mid = b['sh'][..., 0]
for g, keep, gain in ((.85, .30, .92), (.45, .4, 1), (1.0, .5, .62), (.75, .5, 1)): i = (abs(mid-g) < .012) & (col.sum(2) > .01); m_ = np.median(col[i], 0) if i.any() else 0; col[i] = (m_+(col[i]-m_)*keep)*gain          # quieter colours, darker steel
lum = ((.42+.58*ao) if WHO == 'nara' else (.74+.26*ao))*np.clip(1+1.5*rel, .4, 2.0); save = lambda a, n: Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(OUT_+'/'+n, quality=93) if n.endswith('jpg') else Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(OUT_+'/'+n)
save(col**.80*lum*1.1, 'gear.jpg'); gl = np.where(b['sh'] > .97, .5, np.clip(b['sh'], 0, 1))*(.35+.65*ao)*np.clip(.75+2.2*rel, .15, 1.6); gl = np.repeat(gl, 3, 2)*np.array([1, .96, .90]); lea = (abs(mid-.75) < .06)[..., None]; gl = np.where(lea, gl*.30*(.25+3.0*np.clip(col, 0, .5)), gl); save(gl, 'gear_g.jpg')          # brown leather shines a little and in its own colour, in strong sun it looked like pale skin
sk_ = Image.open(WD+'/skin.png').convert('RGB').resize((2048, 2048), Image.LANCZOS); a = Image.fromarray((np.clip(b['aos'][..., 0], 0, 1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)).resize((2048, 2048), Image.BICUBIC); a = np.asarray(a, float)[..., None]/255; a = np.where(a < .02, 1, a); im = np.asarray(sk_, float)/255*(1-(1-a)*np.array([.10, .21, .26] if WHO == 'nara' else [.26, .38, .44])); save(im**.92*np.array([1.11, 1.02, .95] if WHO == 'nara' else [1.09, 1.02, .97]), 'skin.jpg'); g = np.asarray(sk_.convert('L').filter(ImageFilter.GaussianBlur(1)), float)/255; save(np.repeat(np.clip((g-.4)*.22, 0, .14)[..., None], 3, 2)*a, 'skin_g.jpg')
h = Image.open(WD+'/hair.png')
if WHO == 'mothma': h.convert('RGBA').resize((1024, 1024), Image.LANCZOS).save(OUT_+'/hair.png')
h = h.convert('RGB'); h.save(OUT_+'/hair.jpg', quality=93) if WHO != 'mothma' else None; g = np.asarray(h.convert('L'), float)/255; save(g[..., None]*np.array([1, .62, .36])*.9, 'hair_g.jpg')
Image.open(EYE).convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT_+'/eye.jpg', quality=95); [Image.open(WD+'/%s.png' % n).convert('RGBA').resize((512, 512), Image.LANCZOS).save(OUT_+'/%s.png' % n) for n in ('lash', 'brow')]
p = 'models/players/%s/' % FIG; glo = lambda n, a='lightingSpecular': '\t{\n\t\tmap %s%s\n\t\tblendFunc GL_SRC_ALPHA GL_ONE\n\t\trgbGen lightingDiffuse\n\t\talphaGen %s\n\t}\n' % (p, n, a); base = lambda n, x='': '\t{\n\t\tmap %s%s\n%s\t\trgbGen lightingDiffuse\n\t}\n' % (p, n, x)
sh = ''.join('%s%s\n{\n%s}\n\n' % (p, n, body) for n, body in (('skin', base('skin.jpg')+glo('skin_g.jpg')), ('gear', '\tcull disable\n'+base('gear.jpg')+glo('gear_g.jpg')), ('hair', '\tcull disable\n'+base('hair.jpg')+glo('hair_g.jpg')), ('eye', base('eye.jpg')+glo('eye_g.jpg')), ('lash', '\tcull disable\n'+base('lash.png', '\t\tblendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA\n')), ('brow', '\tcull disable\n'+base('brow.png', '\t\tblendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA\n'))))
sh = sh.replace(base('hair.jpg')+glo('hair_g.jpg'), '\t{\n\t\tmap %shair.png\n\t\talphaFunc GE128\n\t\tdepthWrite\n\t\trgbGen lightingDiffuse\n\t}\n' % p) if WHO == 'mothma' else sh
save(np.full((16, 16, 3), .55), 'eye_g.jpg'); open(BASE_+'/shaders/%s.shader' % FIG, 'w').write(sh)
# ---- a look without the game: standing, in three views
if '--check' in sys.argv:
    st = sk.seq['BOTH_STAND1'][0]; M = sk.bones(st)
    M4 = M if M.shape[1] == 4 else np.concatenate([M, np.tile([[[0, 0, 0, 1]]], (len(M), 1, 1))], 1)
    for n in ('jan', None):
        if n: f = Figure(n); V, N = f.pose(M4); lo = f.V
        else: V = np.concatenate([np.einsum('ij,ijkl,il->ik', np.concatenate(g[4]), np.zeros(1) if 0 else M4[None].repeat(1, 0)[0][None].repeat(len(np.concatenate(g[4])), 0)[:, :, :3, :], np.c_[np.concatenate(g[0]), np.ones(g[5])]) for g in groups.values()])
        print(n or 'nara', 'standing from', V.min(0).round(2), 'to', V.max(0).round(2))
        for sd in (1, -1): q = V[(V[:, 0]*sd > 0)]; q = q[q[:, 2] < V[:, 2].min()+4]; print('  foot', [(round(float(a), 1), round(float(q[(q[:, 1] >= a) & (q[:, 1] < a+2)][:, 2].min()), 2)) for a in np.arange(q[:, 1].min(), q[:, 1].max(), 2) if ((q[:, 1] >= a) & (q[:, 1] < a+2)).any()])
