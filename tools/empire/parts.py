"""Shared by make_parade.py and make_car.py: posed figures, blocks, md3 files with animation, simple shapes."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']
from ghoul import *; from gtlib import Mesh, save_img, fbm, sm
import bpy; from mathutils.kdtree import KDTree
from PIL import ImageDraw
OUT = sys.argv[1]; PREV = sys.argv[2] if len(sys.argv) > 2 else None; MD = OUT+'/models/map_objects/em/'; os.makedirs(MD, exist_ok=True)
def md3_anim(path, parts):
    """parts: shader, V[frames, corners, 3], N, UV, T"""
    nf = parts[0][1].shape[0]; S = []
    for t, V, N, UV, T in parts:
        cur, m = [], {}
        def flush():
            if cur: ids = np.array(list(m)); S.append((t, V[:, ids], N[:, ids], UV[ids], np.array(cur)))
        for a in T:
            if len(m)+sum(int(v) not in m for v in a) > 950 or len(cur) >= 1900: flush(); cur, m = [], {}
            cur.append([m.setdefault(int(v), len(m)) for v in a])
        flush()
    assert len(S) <= 32, (path, len(S)); allV = np.concatenate([s[1].reshape(-1, 3) for s in S]); assert abs(allV).max() < 511, (path, abs(allV).max()); body = b''
    for i, (t, V, N, UV, T) in enumerate(S):
        nv = V.shape[1]; la = np.arccos(np.clip(N[..., 2], -1, 1)); lo = np.arctan2(N[..., 1], N[..., 0]); n8 = ((np.round(lo*255/(2*np.pi)).astype(int) & 255) | ((np.round(la*255/(2*np.pi)).astype(int) & 255) << 8)); x = np.zeros((nf, nv, 4), '<i2'); x[..., :3] = np.round(V*64); x[..., 3] = n8.astype('<u2').view('<i2')
        a = 108; b = a+68; c = b+12*len(T); e = c+8*nv; f = e+8*nv*nf; body += b'IDP3'+('s%d' % i).encode().ljust(64, b'\0')+struct.pack('<10i', 0, nf, 1, nv, len(T), b, a, c, e, f)+('models/map_objects/em/'+t).encode().ljust(64, b'\0')+struct.pack('<i', 0)+T.astype('<i4').tobytes()+UV.astype('<f4').tobytes()+x.tobytes()
    fr = b''
    for k in range(nf): q = np.concatenate([s[1][k] for s in S]); fr += struct.pack('<10f', *q.min(0), *q.max(0), 0, 0, 0, float(np.linalg.norm(q, axis=1).max()))+b'f'.ljust(16, b'\0')
    of = 108; os_ = of+56*nf; h = b'IDP3'+struct.pack('<i', 15)+os.path.basename(path).encode().ljust(64, b'\0')+struct.pack('<9i', 0, nf, 0, len(S), 0, of, os_, os_, os_+len(body)); open(path, 'wb').write(h+fr+body); return dict(surfaces=len(S), corners=sum(s[1].shape[1] for s in S), triangles=sum(len(s[4]) for s in S), frames=nf)
SK = Skeleton(); ROT = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])       # the figures look along -y, models along +x
def lighter(F, want):
    """fewer triangles; the new corners take the bones of the nearest old corner"""
    me = bpy.data.meshes.new('m'); me.from_pydata(F.V.tolist(), [], F.T.tolist()); uv = me.uv_layers.new(); uv.data.foreach_set('uv', F.UV[F.T.ravel()].ravel()); tx = sorted(set(F.tx)); me.polygons.foreach_set('material_index', [tx.index(t) for t in F.tx])
    for t in tx: me.materials.append(bpy.data.materials.new(t))
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .02
    if want < len(F.T): d = o.modifiers.new('d', 'DECIMATE'); d.ratio = want/len(F.T)
    q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q.calc_loop_triangles(); kd = KDTree(len(F.V)); [kd.insert(v, i) for i, v in enumerate(F.V)]; kd.balance(); V, N, UV, T, tt, near, key = [], [], [], [], [], [], {}
    for t in q.loop_triangles:
        r = []
        for li in t.loops:
            vi = q.loops[li].vertex_index; u = tuple(round(c, 3) for c in q.uv_layers.active.data[li].uv); k = (vi, u, t.material_index)
            if k not in key: key[k] = len(V); V.append(tuple(q.vertices[vi].co)); UV.append(u); near.append(kd.find(V[-1])[1]); N.append(F.N[near[-1]])
            r.append(key[k])
        T.append(r); tt.append(tx[t.material_index])
    return np.array(V), np.array(N), np.array(UV), np.array(T), np.array(tt), F.B[near], F.W[near]
def blocky(F, tx_all, small):
    """a figure made of boxes for the distance: every box follows the bones of the part it stands for; colours come from a palette"""
    P = lambda s: s; V, N, UV, T, B, W = [], [], [], [], [], []; kd = KDTree(len(F.V)); [kd.insert(v, i) for i, v in enumerate(F.V)]; kd.balance()
    z, x = F.V[:, 2], F.V[:, 0]; hz = z.max(); boxes = []       # base pose: upright, arms to the sides, looks along -y
    def part(sel, col, shrink=(1, 1, 1), front=None): p = F.V[sel]; lo, hi = np.percentile(p, 4, 0), np.percentile(p, 96, 0); c, h = (lo+hi)/2, (hi-lo)/2*np.array(shrink); boxes.append((c, h, col, front))
    ax = abs(x); leg = z < hz*.50
    part(z > hz*.865, 0, (.84, .84, .9), front=3); part((z > hz*.60) & (z < hz*.86) & (ax < hz*.115), 1); part((z > hz*.47) & (z < hz*.60) & (ax < hz*.12), 2)
    for s in (-1, 1): part(leg & (z < hz*.27) & (x*s > 0), 1); part(leg & (z > hz*.24) & (x*s > .5), 1)
    if not small:
        for s in (-1, 1): part((x*s > hz*.13) & (x*s < hz*.24) & (z > hz*.6), 1); part((x*s >= hz*.22) & (z > hz*.6), 1)
    for c, h, col, front in boxes:
        q = [c+h*np.array(k) for k in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for k, (f, n) in enumerate((((0, 1, 5, 4), (0, -1, 0)), ((1, 2, 6, 5), (1, 0, 0)), ((2, 3, 7, 6), (0, 1, 0)), ((3, 0, 4, 7), (-1, 0, 0)), ((4, 5, 6, 7), (0, 0, 1)))):
            o = len(V); i0 = kd.find(tuple(c))[1]
            for i in f: V.append(q[i]); N.append(n); UV.append(((front if k == 0 and front is not None else col)*.25+.125, .5)); B.append(F.B[i0]); W.append(F.W[i0])
            T += [(o, o+2, o+1), (o, o+3, o+2)]
    return np.array(V), np.array(N, float), np.array(UV), np.array(T), np.array(['pal']*len(T)), np.array(B), np.array(W)
def block(name, fig, skin, anim, nf, want, rows=5, cols=8, rifle=True, short=None):
    F = Figure(fig, skin); s0, sn = SK.seq[anim]; frames = [SK.bones(s0+int(round(i*sn/nf)) % sn) for i in range(nf)]; V, N, UV, T, tt, B, W = lighter(F, want) if want > 100 else blocky(F, None, want < 60); PV, PN = [], []; hands = []
    for M in frames: p, n = F.pose(M, V, N, B, W); q, _ = F.pose(M); hands.append(((q[slice(*F.hand['l_hand'])].mean(0)+q[slice(*F.hand['r_hand'])].mean(0))/2)@ROT.T); PV.append(p@ROT.T); PN.append(n@ROT.T)
    PV, PN = np.array(PV), np.array(PN); low = PV[..., 2].min(); PV[..., 2] -= low
    # how fast the ground must pass so that the feet do not slide
    if want > 100:
        foot = PV[:, PV[0, :, 2] < 1e9]; sp = []
        for i in range(nf): j = (i+1) % nf; dn = (PV[i, :, 2] < 1.6) & (PV[j, :, 2] < 1.6); sp += (PV[i, dn, 0]-PV[j, dn, 0]).tolist()
        print(name, 'walks %.1f units per cycle' % (np.median([s for s in sp if s > .2] or [0])*nf))
    short = dict(short, pal=name[:-1]+'_pal'); parts = {}
    def put(t, V, N, UV, T): parts.setdefault(t, []).append((V, N, UV, T))
    r = np.random.default_rng(3); gun = []
    if rifle:       # a simple rifle across the chest
        a = np.array([.10, .62, .78]); a /= np.linalg.norm(a); b = np.cross(a, (1, 0, 0)); b /= np.linalg.norm(b); c = np.cross(a, b)
        for l0, l1, w, h in ((-9, 11, .9, 1.7), (11, 19, .45, .45)): P = np.array([a*l+b*w*u+c*h*v for l in (l0, l1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); gun.append((P, [[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [4, 5, 6], [4, 6, 7]]))
        if want < 100: gun = gun[:1]
    for i in range(rows):
        for j in range(cols):
            off = np.array([(rows-1)/2*46-i*46+r.normal(0, .8), (j-(cols-1)/2)*40+r.normal(0, .8), 0]); y = math.radians(r.normal(0, 1.6)); R = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])*r.uniform(.985, 1.015)
            for t in sorted(set(tt)): u = T[tt == t]; ids, inv = np.unique(u, return_inverse=True); put(short[t], PV[:, ids]@R.T+off, PN[:, ids]@R.T, UV[ids], inv.reshape(-1, 3))
            for P, tr in gun: h = np.array([hh-np.array([0, 0, low]) for hh in hands]); vv = np.array([(P+q+np.array([3.2, 0, 1]))@R.T+off for q in h]); nn = np.repeat((P-P.mean(0))[None], nf, 0); put('gun', vv, nn/np.linalg.norm(nn, axis=2, keepdims=True), np.full((8, 2), .5), np.array(tr))
    out = []
    for t, L in parts.items(): o = np.cumsum([0]+[l[0].shape[1] for l in L[:-1]]); out.append((t, np.concatenate([l[0] for l in L], 1), np.concatenate([l[1] for l in L], 1), np.vstack([l[2] for l in L]), np.vstack([l[3]+k for l, k in zip(L, o)])))
    print(name, md3_anim(MD+name+'.md3', out)); return out
class Bag:
    def __init__(s): s.V, s.N, s.U, s.T = [], [], [], []
    def poly(s, P, uv=1/300):
        P = np.array(P, float); n = np.cross(P[1]-P[0], P[2]-P[0]); n /= max(np.linalg.norm(n), 1e-9); ax = int(np.argmax(abs(n))); i, j = [(1, 2), (0, 2), (0, 1)][ax]; b = len(s.V)
        for p in P: s.V.append(p); s.N.append(n); s.U.append((p[i]*uv+.13*ax, -p[j]*uv))
        for k in range(1, len(P)-1): s.T.append((b, b+k, b+k+1))
    def loft(s, A, B, cap=(1, 1)):
        n = len(A); c = (np.mean(A, 0)+np.mean(B, 0))/2
        def out(P): P = np.array(P); return P if np.dot(np.cross(P[1]-P[0], P[2]-P[0]), P.mean(0)-c) > 0 else P[::-1]
        for i in range(n): j = (i+1) % n; s.poly(out([A[i], A[j], B[j], B[i]]))
        if cap[0]: s.poly(out(A))
        if cap[1]: s.poly(out(B))
def ring(c, r, ax, n=12): t = np.linspace(0, 2*math.pi, n, endpoint=False); e = {'y': lambda a, b: (a, 0, b), 'x': lambda a, b: (0, a, b), 'z': lambda a, b: (a, b, 0)}[ax]; return [np.array(c)+np.array(e(r*math.cos(q), r*math.sin(q))) for q in t]
def rect(x, y0, y1, z0, z1, ch=0): return [np.array((x, *p)) for p in ((y0+ch, z0), (y1-ch, z0), (y1, z0+ch), (y1, z1-ch), (y1-ch, z1), (y0+ch, z1), (y0, z1-ch), (y0, z0+ch))]
