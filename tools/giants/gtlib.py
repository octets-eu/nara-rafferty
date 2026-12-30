"""Shapes, painting and MD3 export for the giants map. Units: a person is 64 high, models look along +x."""
import numpy as np, struct, os, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
rng = np.random.default_rng(5)
def fbm(h, w, bx=4, by=4, octs=6, p=.5, seed=0):
    r = np.random.default_rng(seed); a = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octs):
        gx, gy = bx*2**o, by*2**o
        if gx > w or gy > h: break
        g = r.random((gy, gx)); x = np.arange(w)*gx/w; y = np.arange(h)*gy/h; x0 = x.astype(int); y0 = y.astype(int); fx = x-x0; fy = (y-y0)[:, None]; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy); x1 = (x0+1) % gx; y1 = (y0+1) % gy
        a += amp*((g[y0][:, x0]*(1-fx)+g[y0][:, x1]*fx)*(1-fy)+(g[y1][:, x0]*(1-fx)+g[y1][:, x1]*fx)*fy); tot += amp; amp *= p
    return a/tot
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def barkcloth(w, h, base=(156, 124, 88), seed=1, dark=.5, wraps=0):
    """beaten bark: fibres, stains and overlapping strips"""
    f = fbm(h, w, 48, 6, 5, .6, seed); g = fbm(h, w, 10, 60, 4, .55, seed+1); s = fbm(h, w, 5, 6, 5, .55, seed+2); m = fbm(h, w, 24, 24, 4, .6, seed+3)
    hgt = f*.6+g*.4+m*.35
    if wraps:
        yy = np.arange(h)[:, None]/h*wraps+fbm(h, w, 3, 3, 3, .5, seed+4)*1.3; e = yy % 1; hgt = hgt+.5*np.exp(-((e-.04)/.03)**2)-.55*np.exp(-((e-.0)/.012)**2)
    gy, gx = np.gradient(nd.gaussian_filter(hgt, 1.0, mode='wrap')); rel = np.clip(1+(gy*1.0+gx*.7)*9, .55, 1.5)
    tone = (1-dark*sm(.48, .68, s))*(.78+.44*f); col = np.array(base)/255*tone[..., None]*rel[..., None]
    return col*(1-.10*sm(.5, .7, g)[..., None]*np.array([.2, .6, 1.0]))
BLACK, PALE, RED, YEL, WHITE = [np.array(c)/255 for c in ((25, 19, 17), (214, 190, 150), (150, 46, 28), (196, 134, 48), (226, 214, 190))]
class Canvas:
    """x and y are drawing units with y up; img is float rgb"""
    def __init__(s, img, x0, x1, ymap, wob=2.2): s.img = img; s.h, s.w = img.shape[:2]; s.x0, s.x1, s.ymap = x0, x1, ymap; s.k = s.w/(x1-x0); s.wx = (fbm(s.h, s.w, 14, 14, 3, .5, 91)-.5)*s.k*wob; s.wy = (fbm(s.h, s.w, 14, 14, 3, .5, 92)-.5)*s.k*wob; s.wear = fbm(s.h, s.w, 60, 40, 4, .6, 93)
    def px(s, p): return ((p[0]-s.x0)*s.k, s.ymap(p[1]))
    def mask(s, pts, mirror=True, curve=True):
        im = Image.new('L', (s.w, s.h)); d = ImageDraw.Draw(im); q = smooth(pts) if curve else pts
        d.polygon([s.px(p) for p in q], fill=255)
        if mirror: d.polygon([s.px((-p[0], p[1])) for p in q], fill=255)
        return np.asarray(im) > 127
    def disc(s, x, y, r, mirror=True, sy=1): return s.mask([(x+r*math.cos(t), y+r*sy*math.sin(t)) for t in np.linspace(0, 2*math.pi, 40)[:-1]], mirror, False)
    def bands(s, m, B, only=None, wear=.35):
        """B: [(from, to, colour)] by signed distance to the edge, inside is positive"""
        ys, xs = np.where(m)
        if not len(ys): return
        P = int(s.k*18); y0, y1, x0, x1 = max(0, ys.min()-P), min(s.h, ys.max()+P), max(0, xs.min()-P), min(s.w, xs.max()+P); c = m[y0:y1, x0:x1]
        d = np.where(c, nd.distance_transform_edt(c), -nd.distance_transform_edt(~c)); Y, X = np.mgrid[0:c.shape[0], 0:c.shape[1]]
        d = nd.map_coordinates(d.astype(np.float32), [Y+s.wy[y0:y1, x0:x1], X+s.wx[y0:y1, x0:x1]], order=1, mode='nearest')/s.k
        I = s.img[y0:y1, x0:x1]; e = 1.0/s.k; tex = I/np.maximum(nd.uniform_filter(I, (41, 41, 1)), .02)
        for a, b, col in B:
            t = sm(a-e, a+e, d)*(1-sm(b-e, b+e, d)); t = t*(1-wear*sm(.52, .7, s.wear[y0:y1, x0:x1]))
            if only is not None: t = t*only[y0:y1, x0:x1]
            I[:] = I*(1-t[..., None])+np.array(col)*(.45+.55*tex)*t[..., None]
def smooth(p, n=10):
    p = np.array(p, float); o = []; N = len(p)
    for i in range(N):
        a, b, c, d = p[i-1], p[i], p[(i+1) % N], p[(i+2) % N]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return [tuple(q) for q in o]
def spline(p, n):
    """open curve through the points, n samples evenly by length"""
    p = np.array(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]
        for t in np.linspace(0, 1, 24, endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o = np.array(o+[p[-1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; s = np.linspace(0, L[-1], n); return np.stack([np.interp(s, L, o[:, k]) for k in range(o.shape[1])], 1)
class Mesh:
    def __init__(s): s.parts = []      # name, V, N, UV, T
    def grid(s, tex, P, U, V, flip=False, weld=True, caps=()):
        h, w = P.shape[:2]; I = np.arange(h*w).reshape(h, w); a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
        T = np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1).reshape(-1, 3);  T = T[:, ::-1] if flip else T
        s.add(tex, P.reshape(-1, 3), np.stack([U.ravel(), V.ravel()], 1), T, weld)
    def add(s, tex, V, UV, T, weld=True, N=None):
        V = np.asarray(V, float); T = np.asarray(T, int)
        if N is None:
            fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); key = np.unique(np.round(V, 2), axis=0, return_inverse=True)[1].ravel() if weld else np.arange(len(V)); A = np.zeros((key.max()+1, 3))
            for k in range(3): np.add.at(A, key[T[:, k]], fn)
            N = A[key]; N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        ok = np.linalg.norm(np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), axis=1) > 1e-6
        s.parts.append([tex, V, N, np.asarray(UV, float), T[ok]])
    def tube(s, tex, pts, rad, n=12, us=2, vs=.02, rows=None):
        """rad: radius or list along the points; closed ends"""
        rows = max(5, int((rows or max(6, len(pts)*4))*.55)); n = max(5, int(n*.75)); q = np.c_[np.array(pts, float), np.interp(np.arange(len(pts)), np.linspace(0, len(pts)-1, np.size(rad)), np.atleast_1d(rad))]; C = spline(q, rows); c, r = C[:, :3], np.maximum(C[:, 3], .05)
        c = np.vstack([c[:1], c, c[-1:]]); r = np.r_[.02, r, .02]; d = np.gradient(C[:, :3], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); d = np.vstack([d[:1], d, d[-1:]])
        u = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); P = []; th = np.linspace(0, 2*math.pi, n+1)
        for i in range(len(c)):
            u = u-d[i]*np.dot(u, d[i]); u /= np.linalg.norm(u); v = np.cross(d[i], u); P.append(c[i]+r[i]*(np.cos(th)[:, None]*u+np.sin(th)[:, None]*v))
        P = np.array(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; U, V = np.meshgrid(np.linspace(0, us, n+1), L*vs); s.grid(tex, P, U, V)
    def ball(s, tex, c, r, n=16, m=9, us=1, vs=1, dirx=(1, 0, 0), uvf=None):
        """ellipsoid; the pole looks along dirx, uv around the pole for painted discs if uvf"""
        n, m = max(8, int(n*.7)), max(5, int(m*.75)); d = np.array(dirx, float); d /= np.linalg.norm(d); y = np.cross((0, 0, 1), d) if abs(d[2]) < .9 else np.array((0, 1., 0)); y /= np.linalg.norm(y); z = np.cross(d, y); r = np.broadcast_to(r, 3)
        ph, th = np.meshgrid(np.linspace(0, math.pi, m), np.linspace(0, 2*math.pi, n+1), indexing='ij'); X, Y, Z = np.cos(ph), np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th)
        P = np.array(c)+X[..., None]*d*r[0]+Y[..., None]*y*r[1]+Z[..., None]*z*r[2]
        if uvf: U, V = .5+ph/math.pi*np.cos(th)*.98, .5-ph/math.pi*np.sin(th)*.98
        else: U, V = th/(2*math.pi)*us, ph/math.pi*vs
        s.grid(tex, P, U, V)
    def merge(s, o, off=(0, 0, 0)):
        for t, V, N, UV, T in o.parts: s.parts.append([t, V+np.array(off), N, UV, T])
        return s
    def scaled(s, k):
        for p in s.parts: p[1] = p[1]*k
        return s
    def md3(s, path):
        """surfaces of at most 950 corners, all with the same texture together"""
        S = []; by = {}
        for t, V, N, UV, T in s.parts: by.setdefault(t, []).append((V, N, UV, T))
        for t, L in by.items():
            o = 0; Vs, Ns, Us, Ts = [], [], [], []
            for V, N, UV, T in L: Vs.append(V); Ns.append(N); Us.append(UV); Ts.append(T+o); o += len(V)
            V, N, UV, T = map(np.vstack, (Vs, Ns, Us, Ts)); fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); bad = np.einsum('ij,ij->i', fn, N[T].sum(1)) > 0; T = T.copy(); T[bad] = T[bad][:, ::-1]
            cur, m = [], {}
            def flush():
                if cur: ids = np.array(list(m)); S.append((t, V[ids], N[ids], UV[ids], np.array(cur)))
            for a in T:
                if len(m)+sum(int(v) not in m for v in a) > 950 or len(cur) >= 1900: flush(); cur, m = [], {}
                cur.append([m.setdefault(int(v), len(m)) for v in a])
            flush()
        assert len(S) <= 32, (path, len(S)); allv = np.vstack([p[1] for p in s.parts]); lo, hi = allv.min(0), allv.max(0); assert abs(allv).max() < 511, (path, abs(allv).max())
        body = b''
        for i, (t, V, N, UV, T) in enumerate(S):
            sh = ('models/map_objects/gt/'+t).encode(); la = np.arccos(np.clip(N[:, 2], -1, 1)); lo2 = np.arctan2(N[:, 1], N[:, 0]); n8 = ((np.round(lo2*255/(2*np.pi)).astype(int) & 255) | ((np.round(la*255/(2*np.pi)).astype(int) & 255) << 8))
            a = 108; b = a+68; c = b+12*len(T); d = c+8*len(V); e = d+8*len(V)
            hd = b'IDP3'+('s%d' % i).encode().ljust(64, b'\0')+struct.pack('<10i', 0, 1, 1, len(V), len(T), b, a, c, d, e); xyz = np.zeros((len(V), 4), '<i2'); xyz[:, :3] = np.round(V*64); xyz[:, 3] = n8.astype('<u2').view('<i2')
            body += hd+sh.ljust(64, b'\0')+struct.pack('<i', 0)+T.astype('<i4').tobytes()+UV.astype('<f4').tobytes()+xyz.tobytes()
        fr = struct.pack('<10f', *lo, *hi, 0, 0, 0, float(np.linalg.norm(allv, axis=1).max()))+b'f'.ljust(16, b'\0'); h = b'IDP3'+struct.pack('<i', 15)+path.split('/')[-1].encode().ljust(64, b'\0')+struct.pack('<9i', 0, 1, 0, len(S), 0, 108, 108+56, 108+56, 108+56+len(body))
        os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(h+fr+body); return len(S), sum(len(x[1]) for x in S), sum(len(x[4]) for x in S)
def save_img(a, path, q=93):
    a = (np.clip(a, 0, 1)*255+.5).astype('uint8'); os.makedirs(os.path.dirname(path), exist_ok=True)
    if a.shape[2] == 4: Image.fromarray(a, 'RGBA').save(path+'.png')
    else: Image.fromarray(a, 'RGB').save(path+'.jpg', quality=q)
def ao_grid(P, N, others, rays=56, far=70, floor=None):
    """how open the sky is at every point of a grid, by rays against all parts"""
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V = np.vstack([p[1] for p in others]); o = 0; F = []
    for p in others: F += (p[4]+o).tolist(); o += len(p[1])
    B = BVHTree.FromPolygons(V.tolist(), F); r = np.random.default_rng(1); D = r.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); out = np.ones(P.shape[:2])
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            n = N[i, j]; p = P[i, j]+n*.6; hit = 0; tot = 0
            for d in D:
                k = d@n; e = d if k > 0 else -d; k = abs(k); h = B.ray_cast(Vector(p), Vector(e), far); tot += k; hit += k*(1-(h[3]/far)**.7 if h[0] is not None else 0)
            out[i, j] = 1-hit/tot
    return out
