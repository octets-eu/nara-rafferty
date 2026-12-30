"""Reads the skinned figures of the game (glm) and their animations (gla): posed corners for any frame."""
import zipfile, struct, io, re, os, numpy as np
from PIL import Image
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/base')
PAKS = [zipfile.ZipFile(BASE+'/assets%d.pk3' % i) for i in (3, 2, 1, 0)]
def rd(n):
    for z in PAKS:
        try: return z.read(n)
        except KeyError: pass
    raise KeyError(n)
class Skeleton:
    def __init__(s, path='models/players/_humanoid/_humanoid.gla'):
        s.d = d = rd(path); s.scale, s.nf, s.of, s.nb, s.pool, s.osk = struct.unpack('<f5i', d[72:96]); H = 100; s.parent, s.name = [], []
        for i in range(s.nb): o = H+struct.unpack('<i', d[H+4*i:H+4*i+4])[0]; s.name.append(d[o:o+64].split(b'\0')[0].decode()); s.parent.append(struct.unpack('<i', d[o+68:o+72])[0])
        s.seq = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r'^(BOTH_\w+)\s+(\d+)\s+(\d+)', rd('models/players/_humanoid/animation.cfg').decode('latin1'), re.M)}
    def bones(s, frame):
        M = []; o = s.of+frame*s.nb*3
        for b in range(s.nb):
            i = s.d[o+3*b] | s.d[o+3*b+1] << 8 | s.d[o+3*b+2] << 16; p = struct.unpack('<7H', s.d[s.pool+14*i:s.pool+14*i+14]); w, x, y, z = (np.array(p[:4])/16383.0)-2.0; t = np.array(p[4:])/64.0-512
            L = np.eye(4); L[:3, :3] = [[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]]; L[:3, 3] = t
            M.append(L)
        done = [None]*s.nb
        def world(b):
            if done[b] is None: done[b] = world(s.parent[b])@M[b] if s.parent[b] >= 0 else M[b]
            return done[b]
        return np.array([world(b) for b in range(s.nb)])
class Figure:
    """one detail level as one mesh: V, N, UV, T, texture per triangle, up to four bones per corner"""
    def __init__(s, name, skin='default', lod=3):
        d = rd('models/players/%s/model.glm' % name); lods, ol, ns, oh = struct.unpack('<4i', d[144:160]); sk = dict(l.strip().lower().split(',')[:2] for l in rd('models/players/%s/model_%s.skin' % (name, skin)).decode().splitlines() if ',' in l); nm = []
        for i in range(ns): o = 164+struct.unpack('<i', d[164+4*i:168+4*i])[0]; nm.append(d[o:o+64].split(b'\0')[0].decode().lower())
        o = ol
        for _ in range(min(lod, lods-1)): o += struct.unpack('<i', d[o:o+4])[0]
        V, N, UV, T, tx, B, W = [], [], [], [], [], [], []; n0 = 0; s.hand = {}
        for i in range(ns):
            a = o+4+struct.unpack('<i', d[o+4+4*i:o+8+4*i])[0]; _, si, _, nv, ov, nt, ot, nr, orf, _ = struct.unpack('<10i', d[a:a+40]); n = nm[si]
            if n.startswith('*') or '_cap_' in n or sk.get(n, '*off') == '*off' or 'augment' in n: continue
            ref = struct.unpack('<%di' % nr, d[a+orf:a+orf+4*nr])
            for k in range(nv):
                q = a+ov+32*k; f = struct.unpack('<6f', d[q:q+24]); u, = struct.unpack('<I', d[q+24:q+28]); c = (u >> 30)+1; bw = d[q+28:q+32]; b, w = [0]*4, [0]*4; tot = 0
                for j in range(c):
                    b[j] = ref[(u >> 5*j) & 31]; w[j] = 1-tot if j == c-1 else (bw[j] | ((u >> (12+2*j)) & 0x300))/1023; tot += w[j]
                N.append(f[:3]); V.append(f[3:]); B.append(b); W.append(w)
            q = a+ov+32*nv; UV += [struct.unpack('<2f', d[q+8*k:q+8*k+8]) for k in range(nv)]
            for k in range(nt): T.append([n0+v for v in struct.unpack('<3i', d[a+ot+12*k:a+ot+12*k+12])]); tx.append(re.sub(r'\.\w+$', '', sk[n]))
            if n in ('l_hand', 'r_hand'): s.hand[n] = (n0, n0+nv)
            n0 += nv
        s.V, s.N, s.UV, s.T, s.tx, s.B, s.W = map(np.array, (V, N, UV, T, tx, B, W))
    def pose(s, M, V=None, N=None, B=None, W=None):
        V, N, B, W = (s.V if V is None else V), (s.N if N is None else N), (s.B if B is None else B), (s.W if W is None else W); A = np.einsum('ij,ijkl->ikl', W, M[B]); P = np.einsum('ikl,il->ik', A[:, :3, :3], V)+A[:, :3, 3]; Q = np.einsum('ikl,il->ik', A[:, :3, :3], N); return P, Q/np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9)
def texture(n):
    for e in ('.jpg', '.png', '.tga'):
        try: return Image.open(io.BytesIO(rd(n+e))).convert('RGB')
        except KeyError: pass
    raise KeyError(n)
