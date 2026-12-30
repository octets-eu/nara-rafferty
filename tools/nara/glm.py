"""Writes figures for the game (glm) and skeletons (gla). Nothing in them comes from files of the game, only the names it asks for."""
import sys, os, struct, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../empire'); from ghoul import rd, Skeleton, Figure
def pack(V, N, UV, T, B, W):
    """one surface: corners with up to four bones"""
    pad = int(np.ceil(len(T)/1.75))-len(V)          # the renderer joins surfaces until 1000 corners are full and forgets to count the triangles (at most 2000): never more than two triangles for a corner
    if pad > 0: V, N, UV, B, W = [np.concatenate([np.asarray(a), np.repeat(np.asarray(a)[:1], pad, 0)]) for a in (V, N, UV, B, W)]
    ref = sorted({int(b) for bb, ww in zip(B, W) for b, w in zip(bb, ww) if w > 0}); assert len(ref) <= 31, len(ref); ix = {b: i for i, b in enumerate(ref)}; out = b''
    for v, n, bb, ww in zip(V, N, B, W):
        p = sorted([(w, int(b)) for b, w in zip(bb, ww) if w > .004], reverse=True)[:4]; s = sum(w for w, _ in p); q = [min(1023, max(0, int(round(w/s*1023)))) for w, _ in p]; u = (len(p)-1) << 30
        for j, (w, b) in enumerate(p): u |= ix[b] << (5*j); u |= (q[j] & 0x300) << (12+2*j)
        out += struct.pack('<6fI4B', *n, *v, u, *[(q[j] & 255) if j < len(q) else 0 for j in range(4)])
    return dict(tri=np.asarray(T, '<i4').tobytes(), nt=len(T), verts=out, nv=len(V), uv=np.asarray(UV, '<f4').tobytes(), ref=tuple(ref))
def tag(p, a, b, bones):
    """a mark for the game: an invisible triangle at the point p, one short side along a, one longer side along b"""
    u = lambda v: np.asarray(v, float)/np.linalg.norm(v); a, b = u(a), u(b); a = u(a-b*(a@b)); p = np.asarray(p, float); n = u(np.cross(a, b)); w = 1/len(bones); q = list(bones)+[bones[0]]*(4-len(bones)); return pack([p+.6*a, p+1.3*b, p], [n]*3, np.zeros((3, 2)), [[0, 1, 2]], [q]*3, [[w]*len(bones)+[0]*(4-len(bones))]*3)
def write_glm(path, anim, nb, body, marks, new):
    """the figure of the player, all of it our own work. body: name -> (parent, simple shape for hits) in the names the game knows for parts of the body, marks: name -> (parent, tag),
    new: list of (name, dict from pack) with everything that is seen. First detail level: what is seen. Second one: only for hits, the memory of the engine for them is small (dv_demo.cpp)"""
    names = list(body)+list(marks)+[n for n, _ in new]; ix = {n: i for i, n in enumerate(names)}; full = list(body.values()); g = full[0][1]; dot = dict(tri=np.zeros(3, '<i4').tobytes(), nt=1, nv=1, verts=g['verts'][:32], uv=g['uv'][:8], ref=g['ref'])
    par = [ix.get(p, -1) for p, _ in full]+[ix[p] for p, _ in marks.values()]+[ix['torso']]*len(new); fl = [0]*len(body)+[1]*len(marks)+[0]*len(new); ns = len(names); M = [t for _, t in marks.values()]; S = [dot]*len(body)+M+[x for _, x in new]; S1 = [x for _, x in full]+M+[dot]*len(new); hier, of = b'', []
    for i, n in enumerate(names): kids = [j for j in range(ns) if par[j] == i]; of.append(4*ns+len(hier)); hier += n.encode().ljust(64, b'\0')+struct.pack('<I', fl[i])+b'\0'*64+struct.pack('<3i', 0, par[i], len(kids))+struct.pack('<%di' % len(kids), *kids)
    H = struct.pack('<%di' % ns, *of)+hier; ol = 164+len(H)
    def level(at, T):
        """one detail level that starts at the place at of the file"""
        body, so = b'', []
        for i, s in enumerate(T):
            so.append(4*ns+len(body)); a = 40; r = a+12*s['nt']; v = r+4*len(s['ref']); e = v+40*s['nv']; body += struct.pack('<10i', 0, i, -(at+4+4*ns+len(body)), s['nv'], v, s['nt'], a, len(s['ref']), r, e)+s['tri']+struct.pack('<%di' % len(s['ref']), *s['ref'])+s['verts']+s['uv']
        return struct.pack('<i', 4+4*ns+len(body))+struct.pack('<%di' % ns, *so)+body
    lod = level(ol, S); lod += level(ol+len(lod), S1); open(path, 'wb').write(b'2LGM'+struct.pack('<i', 6)+b'nara'.ljust(64, b'\0')+anim.encode().ljust(64, b'\0')+struct.pack('<7i', 0, nb, 2, ol, ns, 164+4*ns, ol+len(lod))+H+lod); return ns, sum(s['nv'] for s in S), sum(s['nt'] for s in S), sum(s['nt'] for s in S1)
def write_own(path, anim, root, parts):
    """a figure of our own without anything from the game. parts: (name, shader, dict from pack)"""
    dot = dict(parts[0][2], tri=np.zeros(3, '<i4').tobytes(), nt=1, nv=1, verts=parts[0][2]['verts'][:32], uv=parts[0][2]['uv'][:8]); S = [dict(dot, name=root, shader='', parent=-1)]+[dict(g, name=n, shader=s, parent=0) for n, s, g in parts]; ns = len(S); hier, of = b'', []
    for i, s in enumerate(S): kids = list(range(1, ns)) if i == 0 else []; of.append(4*ns+len(hier)); hier += s['name'].encode().ljust(64, b'\0')+struct.pack('<I', 0)+s['shader'].encode().ljust(64, b'\0')+struct.pack('<3i', 0, s['parent'], len(kids))+struct.pack('<%di' % len(kids), *kids)
    H = struct.pack('<%di' % ns, *of)+hier; ol = 164+len(H); body, so = b'', []
    for i, s in enumerate(S):
        so.append(4*ns+len(body)); a = 40; r = a+12*s['nt']; v = r+4*len(s['ref']); e = v+40*s['nv']; body += struct.pack('<10i', 0, i, -(ol+4+4*ns+len(body)), s['nv'], v, s['nt'], a, len(s['ref']), r, e)+s['tri']+struct.pack('<%di' % len(s['ref']), *s['ref'])+s['verts']+s['uv']
    lod = struct.pack('<i', 4+4*ns+len(body))+struct.pack('<%di' % ns, *so)+body; nb = max(max(s['ref']) for s in S)+1; open(path, 'wb').write(b'2LGM'+struct.pack('<i', 6)+os.path.basename(path).encode().ljust(64, b'\0')+anim.encode().ljust(64, b'\0')+struct.pack('<7i', 0, nb, 1, ol, ns, 164+4*ns, ol+len(lod))+H+lod)
def write_gla(path, name, bones):
    """a skeleton without movements: all bones hang on the first one and rest at zero, the game code moves them"""
    I = struct.pack('<12f', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0); nb = len(bones); sk, of = b'', []
    for i, n in enumerate(bones): kids = list(range(1, nb)) if i == 0 else []; of.append(4*nb+len(sk)); sk += n.encode().ljust(64, b'\0')+struct.pack('<Ii', 0, -1 if i == 0 else 0)+I+I+struct.pack('<i', len(kids))+struct.pack('<%di' % len(kids), *kids)
    S = struct.pack('<%di' % nb, *of)+sk; fr = b'\0'*((3*nb+3)//4*4); pool = struct.pack('<7H', 49149, 32766, 32766, 32766, 32768, 32768, 32768)+b'\0\0'; a = 100+len(S); b = a+len(fr); open(path, 'wb').write(b'2LGA'+struct.pack('<i', 6)+name.encode().ljust(64, b'\0')+struct.pack('<f6i', 1, 1, a, nb, b, 100, b+len(pool))+S+fr+pool)
