"""The two swinging braids: a figure of its own with 17 joints for each braid, and the numbers the rope in dv_braids.cpp needs (dv_braids_data.h). Run after make_nara.py.
Usage: venv/bin/python nara/make_braids.py <work dir>"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
_p = print; print = lambda *a, **k: None
from make_nara import *; print = _p
import portrait; portrait.GAME = True
N = 17; ey = d['eye']; P = {}; sides = (1, -1)
for s in sides:          # the way of the braid as in portrait.build, moved into the pose of the game
    sh = np.array([J[('l' if s > 0 else 'r')+'-shoulder'][k] for k in (0, 2, 1)])*np.array([1, 1, -1]); aw = 0
    p0 = np.array([s*.38, ey[1]+.68, ey[2]-1.55]); path = np.array([p0, p0+(s*.16, .03, -.40), p0+(s*.40, -.32, -.52), p0+(s*.56, -1.0, -.42), (s*1.00, sh[1]+1.05, sh[2]-.02), (s*1.12, sh[1]+.52, sh[2]+.62), (s*1.04, sh[1]-.35, sh[2]+1.20), (s*.96, sh[1]-1.5, sh[2]+1.36), (s*.93, sh[1]-3.0, sh[2]+1.34), (s*.93, sh[1]-4.3, sh[2]+1.22)]); q = m_torso(np.c_[path[:, 0], -path[:, 2], path[:, 1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, l[-1], N); P[s] = np.array([np.interp(u, l, q[:, k]) for k in range(3)]).T; LEN = l[-1]
SEG = LEN/(N-1); L_ = LEN/S; parts = []; big = {}
for si, s in enumerate(sides):
    ln = [np.array([0, -L_*t, 0]) for t in np.linspace(0, 1, 12)]; obs = [('hair', t) for t in portrait.braid(ln, .285, .15, 10)]
    for a, rr in ((.085, .40), (.125, .40), (.50, .345), (.93, .245)): at = np.array([0, -L_*a, 0]); e = np.array([0, -L_*.035, 0]); obs.append(('ring', portrait.tube([at, at+e*.08, at+e*.5, at+e*.92, at+e], [rr*.80, rr*.97, rr, rr*.97, rr*.80], n=18)))
    for k, (V, U, F, _) in obs:
        V = np.c_[V[:, 0], -V[:, 2], V[:, 1]]*S; T = np.array([[f[0], f[i], f[i+1]] for f in F for i in (1, 2)]); fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); key = np.unique(np.round(V, 3), axis=0, return_inverse=True)[1].ravel(); Nn = np.zeros((key.max()+1, 3)); [np.add.at(Nn, key[T[:, i]], fn) for i in range(3)]; Nn = Nn[key]; Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)
        t = np.clip(-V[:, 2]/SEG, 0, N-1-1e-6); t = np.full(len(V), t.mean()) if k == 'ring' else t; i = t.astype(int); f = t-i; f = f*f*(3-2*f)*.5+f*.5; B_ = np.c_[1+si*N+i, 1+si*N+i+1]; W_2 = np.c_[1-f, f]; g = big.setdefault(k, [[], [], [], [], [], [], 0]); [g[a].append(b) for a, b in enumerate((V, Nn, np.asarray(U, float), T[:, ::-1]+g[6], B_, W_2))]; g[6] += len(V)
for k, g in big.items():
    V, Nn, U, T, B_, W2 = map(np.concatenate, g[:6]); c = np.c_[B_, B_]
    order = T[np.argsort(B_[T[:, 0], 0], kind='stable')]; i = 0; n = 0
    while i < len(order):          # along the braid until a surface is full
        j = i
        while j < len(order) and len(np.unique(order[i:j+60])) <= 470: j += 60
        t = order[i:max(j, i+1)]; ids, inv = np.unique(t, return_inverse=True); parts.append(('b_%s%d' % (k, n), 'models/players/nara/'+k, pack(V[ids], Nn[ids], U[ids], inv.reshape(-1, 3), B_[ids], W2[ids]))); i = max(j, i+1); n += 1
names = ['root']+['%s%d' % (a, i) for a in 'lr' for i in range(N)]; write_gla(OUT_+'/braids.gla', 'models/players/nara/braids', names); write_own(OUT_+'/braids.glm', 'models/players/nara/braids', 'braids', parts); print('braids:', len(parts), 'surfaces', sum(p[2]['nt'] for p in parts), 'faces, length', round(LEN, 1))
# leather of the rings
r = np.random.default_rng(3); im = Image.fromarray((r.random((256, 256))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.2)); a = np.asarray(im, float); a = (a-a.min())/(a.max()-a.min()); save((np.array([.20, .15, .12])*(.55+.9*a[..., None])), 'ring.jpg'); save(np.repeat((a[..., None]**2)*.55, 3, 2), 'ring_g.jpg')
sf = BASE_+'/shaders/nara.shader'; t = open(sf).read().split(p+'ring')[0]; open(sf, 'w').write(t+'%sring\n{\n\tcull disable\n%s}\n' % (p, base('ring.jpg')+glo('ring_g.jpg')))
# her body as rounded shapes, measured in slices: for every height a bar from side to side
Q = np.concatenate([np.concatenate(groups[k][0]) for k in ('skin', 'gear')]); O_ = np.concatenate([np.concatenate(groups[k][4]) for k in ('skin', 'gear')]); arm = O_[:, [BO[a+b] for a in 'lr' for b in ('humerus', 'humerusX', 'radius', 'radiusX', 'hand', 'femurX', 'tibia')]].sum(1); caps = []
BN = ['cranium', 'cervical', 'thoracic', 'upper_lumbar', 'lower_lumbar', 'pelvis', 'lhumerus', 'rhumerus', 'lhumerusX', 'rhumerusX']; bi = BN.index
for z, bn in ((37, 'pelvis'), (40, 'pelvis'), (43, 'lower_lumbar'), (46, 'upper_lumbar'), (49, 'thoracic'), (51.5, 'thoracic'), (54, 'thoracic')):
    q = Q[(abs(Q[:, 2]-z) < 1.1) & (arm < .35)]; q = q[abs(q[:, 0]) < 7]; w = np.percentile(abs(q[:, 0]), 96); y0, y1 = np.percentile(q[:, 1], 3), np.percentile(q[:, 1], 97); rr = min((y1-y0)/2, w); caps.append((bi(bn), (-(w-rr), (y0+y1)/2, z), ((w-rr), (y0+y1)/2, z), rr))
q = Q[Q[:, 2] > 60]; q = q[abs(q[:, 0]) < 3.6]; hc = [(0, float(np.percentile(q[:, 1], 50))+.2, 63.2)]; caps.append((bi('cranium'), (0, .6, 63.0), (0, -.6, 63.0), 2.95)); caps.append((bi('cervical'), (0, 1.3, 55.5), (0, .6, 60.0), 1.75))
for s, n in ((1, 'l'), (-1, 'r')): caps.append((bi('thoracic'), (s*1.5, 1.3, 55.0), (s*5.6, 1.2, 54.6), 1.9)); caps.append((bi(n+'humerus'), tuple(bp(n+'humerus')), tuple(bp(n+'humerusX')), 2.9 if s > 0 else 1.9)); caps.append((bi(n+'humerusX'), tuple(bp(n+'humerusX')), tuple(bp(n+'radius')), 1.6))
fv = lambda v: '{ %s }' % ', '.join('%.4ff' % x for x in v); out = ['// written by tools/nara/make_braids.py', '#define BR_NODES %d' % N, '#define BR_SEG %.4ff' % SEG, 'static const char *const brBoneName[] = { %s };' % ', '.join('"%s"' % b for b in BN), '// place and directions of these bones in the pose in which she was built']
R_ = lambda b: BP[BO[b]][:, :3]/np.linalg.norm(BP[BO[b]][:, :3], axis=0); out.append('static const float brBase[][3][4] = {\n%s\n};' % ',\n'.join('\t{ %s }' % ', '.join(fv([*R_(b)[i], bp(b)[i]]) for i in range(3)) for b in BN)); out.append('// the braids at rest, left and right, and the bone that carries each joint'); out.append('static const vec3_t brRest[2][BR_NODES] = {\n%s\n};' % ',\n'.join('\t{ %s }' % ', '.join(fv(v) for v in P[s]) for s in sides)); out.append('static const float brRadius[BR_NODES] = %s;' % fv([S*(.285+(.15-.285)*i/(N-1))*.95 for i in range(N)]))
out.append('// her body: bone, ends of a rounded bar, radius'); out.append('static const struct { int bone; vec3_t a, b; float r; } brBody[] = {\n%s\n};' % ',\n'.join('\t{ %d, %s, %s, %.3ff }' % (b, fv(x), fv(y), r_) for b, x, y, r_ in caps)); open(HERE+'/../../code/OpenJK/code/game/dv_braids_data.h', 'w').write('\n'.join(out)+'\n'); print('\n'.join('%s %s %s %.2f' % (BN[b], np.round(x, 1), np.round(y, 1), r_) for b, x, y, r_ in caps))
