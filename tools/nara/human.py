"""A person from the CC0 data of MakeHuman: base body, shape controls (targets) and things that fit to it (eyes, lashes, brows, teeth).
Units: decimetres, y up, looks along +z, like the source."""
import os, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE+'/sources/mh/makehuman/data'; A = HERE+'/sources/assets'
def obj(path):
    V, U, F, FT, G, g = [], [], [], [], [], ''
    for l in open(path, errors='replace'):
        s = l.split()
        if not s: continue
        if s[0] == 'v': V.append(list(map(float, s[1:4])))
        elif s[0] == 'vt': U.append(list(map(float, s[1:3])))
        elif s[0] == 'g': g = s[1] if len(s) > 1 else ''
        elif s[0] == 'f': q = [p.split('/') for p in s[1:]]; F.append([int(p[0])-1 for p in q]); FT.append([int(p[1])-1 if len(p) > 1 and p[1] else 0 for p in q]); G.append(g)
    return np.array(V), np.array(U) if U else np.zeros((1, 2)), F, FT, G
_cache = {}
def target(name):
    if name not in _cache:
        r = [l.split() for l in open(D+'/targets/'+name+'.target') if l.strip() and l[0] != '#']; _cache[name] = (np.array([int(x[0]) for x in r], int), np.array([list(map(float, x[1:4])) for x in r]).reshape(-1, 3))
    return _cache[name]
class Human:
    def __init__(s, shape):
        """shape: target name -> weight; 'eyes/*-eye-scale-incr' means left and right"""
        s.V, s.U, s.F, s.FT, s.G = obj(D+'/3dobjs/base.obj'); s.body = [i for i, g in enumerate(s.G) if g == 'body']
        for n, w in shape.items():
            for m in ([n.replace('*', 'l'), n.replace('*', 'r')] if '*' in n else [n]): i, d = target(m); s.V[i] += d*w
    def fit(s, path):
        """a thing that sits on the body: V, U, F, FT"""
        base = os.path.dirname(path); sc = np.ones(3); rows = []; on = False; o = None
        for l in open(path, errors='replace'):
            q = l.split()
            if not q or q[0][0] == '#': continue
            if q[0] in ('x_scale', 'y_scale', 'z_scale'): k = 'xyz'.index(q[0][0]); sc[k] = abs(s.V[int(q[1])][k]-s.V[int(q[2])][k])/float(q[3])
            elif q[0] == 'obj_file': o = base+'/'+q[1]
            elif q[0] == 'verts': on = True
            elif on and re.match(r'^-?[0-9]', q[0]): rows.append(list(map(float, q)))
            elif q[0] in ('weights', 'delete_verts'): on = False
        V, U, F, FT, _ = obj(o); P = []
        for r in rows[:len(V)]:
            if len(r) == 1: P.append(s.V[int(r[0])])
            else: P.append(sum(s.V[int(r[k])]*r[3+k] for k in range(3))+np.array(r[6:9])*sc)
        return np.array(P), U, F, FT
def normals(V, F):
    N = np.zeros_like(V)
    for f in F: n = np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]]); N[f] += n
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
