"""Olive groves around the town of payday2 (user, 2026-12-30: nobody builds temple and bank in the middle of a desert). Real trees where Nara can walk, further away crossed pictures of the same tree, many in one model; a patch of dry grass under every tree.
Writes the models and tools/payday/grove.json (places) for make_payday2.py. Usage: tools/venv/bin/python tools/payday/make_grove.py"""
import os, sys, math, json, struct, glob, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh, sm
B = HERE+'/../../game/base'; MD = B+'/models/pd'; PI = math.pi
def out(m, name):          # gtlib writes the two angles of the normals the wrong way round; pictures lie in models/pd
    p = MD+'/%s.md3' % name; info = m.md3(p); d = bytearray(open(p, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]):
        osh, ox, oe, nv = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104, 80)); s = bytes(d[o+osh:o+osh+64]).split(b'\0')[0].split(b'/')[-1]; d[o+osh:o+osh+64] = (b'models/pd/'+s).ljust(64, b'\0'); a = np.frombuffer(d, 'u1', nv*8, o+ox).reshape(nv, 8).copy(); a[:, [6, 7]] = a[:, [7, 6]]; d[o+ox:o+ox+nv*8] = a.tobytes(); o += oe
    open(p, 'wb').write(d); return info
# --- the real tree, light enough for some hundred of them -----------------------------------------------------------------------------
def tree(seed):
    r = np.random.default_rng(seed); m = Mesh(); H = r.uniform(78, 92); lean = r.uniform(-14, 14, 2); T, C = [], []
    T.append(([(0, 0, -6), (lean[0]*.6, lean[1]*.6, H*.5), (lean[0], lean[1], H)], [15, 10, 9]))
    for i in range(4): a = i*PI/2+r.uniform(-.4, .4); T.append(([(lean[0], lean[1], H-8), (lean[0]+38*math.cos(a), lean[1]+38*math.sin(a), H+34), (lean[0]+66*math.cos(a), lean[1]+66*math.sin(a), H+60)], [7, 5, 2]))
    for p, q in T: m.tube('bark', p, q, 7, 1, .03, 4)
    for i in range(62):
        z = 1-1.75*(i+.5)/62; a = i*2.39996; q = math.sqrt(1-z*z); N = np.array([q*math.cos(a), q*math.sin(a), z]); f = r.uniform(.62, 1.0); c = np.array([lean[0], lean[1], H+62])+N*np.array([96, 96, 58])*f*(1+.14*math.sin(3*a+seed)); t = np.cross(N, r.normal(size=3)); t /= np.linalg.norm(t); v = np.cross(N, t)+N*r.uniform(-.5, .5); s = r.uniform(38, 50); nn = N+np.array([0, 0, .35]); nn /= np.linalg.norm(nn); C.append((c, t*s, v*s, nn))
    for c, u, v, n in C: m.add('leaves_dry', [c-u-v, c+u-v, c+u+v, c-u+v], [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([n], 4, 0))
    return m, T, C
L = Image.open(MD+'/leaves_dry.png').convert('RGBA'); la = np.asarray(L, float); lc = la[la[..., 3] > 128][:, :3].mean(0); SUN = np.array([-.2, -.5, .84])
def photo(T, C, S=512, W=290, top=False):          # looks at the tree from the side or from above; W units are the whole picture
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); k = S/W; ax = (0, 1) if top else (0, 2); P = lambda p: (S/2+p[0]*k, (S/2-p[1]*k) if top else (S-4-p[2]*k)); d = ImageDraw.Draw(im)
    if not top:
        for p, q in T:
            for (a, b, ra, rb) in zip(p, p[1:], q, q[1:]):
                a, b = P(a), P(b); n = np.array([-(b[1]-a[1]), b[0]-a[0]]); n = n/max(np.linalg.norm(n), 1e-6)
                for j in range(5): f0, f1 = -1+j*.4, -.6+j*.4; g = .55+.5*j/4; d.polygon([tuple(np.array(a)+n*ra*k*f0), tuple(np.array(a)+n*ra*k*f1), tuple(np.array(b)+n*rb*k*f1), tuple(np.array(b)+n*rb*k*f0)], fill=(int(92*g), int(76*g), int(58*g), 255))
    for c, u, v, n in sorted(C, key=lambda q: q[0][2] if top else -q[0][1]):
        c, u, v = np.array(P(c)), np.array([u[0], -u[1] if top else -u[2]])*k, np.array([v[0], -v[1] if top else -v[2]])*k; M = np.array([[2*u[0], -2*v[0]], [2*u[1], -2*v[1]]])/256
        if abs(np.linalg.det(M)) < .02: continue
        I = np.linalg.inv(M); o = c-u+v; q = -I@o; w = L.transform((S, S), Image.AFFINE, (I[0, 0], I[0, 1], q[0], I[1, 0], I[1, 1], q[1]), Image.BILINEAR); g = .62+.5*max(0, float(n@SUN)); w = Image.merge('RGBA', [b.point(lambda x: min(255, int(x*g))) for b in w.split()[:3]]+[w.split()[3]]); im.alpha_composite(w)
    a = np.asarray(im, float); al = a[..., 3:]/255; a = np.dstack([a[..., :3]*al+lc*(1-al), np.clip(al*1.7, 0, 1)*255]); return a.astype('uint8')
pics = []
for i in (1, 2): m, T, C = tree(i+4); print('olive%d' % i, out(m, 'olive%d' % i)); pics += [photo(T, C)]
top = photo(T, C, top=True); Image.fromarray(np.vstack([np.hstack(pics), np.hstack([top, np.rot90(top)])]), 'RGBA').save(MD+'/grove.png')          # two trees above, seen from the top below
# --- a patch of dry grass -----------------------------------------------------------------------------------------------------------------
def noise(n, power, seed):
    k = np.fft.fftfreq(n)*n; K = np.hypot(*np.meshgrid(k, k)); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); w = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (w-w.mean())/w.std()
n = 512; g = np.asarray(Image.open(B+'/textures/pd/lawn_dry.jpg').convert('RGB'), float)[:n, :n]/255; y, x = np.mgrid[0:n, 0:n]/n*2-1; r = np.hypot(x, y); a = (1-sm(.35, .92, r+.16*noise(n, 1.5, 5)+.07*noise(n, .8, 6)))*.88*(1-sm(.92, .99, r)); Image.fromarray((np.clip(np.dstack([g*np.array([.92, .98, .86]), a]), 0, 1)*255).astype('uint8'), 'RGBA').save(MD+'/patch.png')
m = Mesh(); q = np.linspace(-190, 190, 5); X, Y = np.meshgrid(q, q); m.grid('patch', np.dstack([X, Y, X*0]), (X/190+1)/2, (1-Y/190)/2); out(m, 'patch')
# --- places: rows 270 apart, not on streets, channels and the way behind the buildings ------------------------------------------------------------
STREETS, CANALS, NEAR, FAR = (0, 180, 239, 301), (42, 90, 138, 209.5, 270, 330.5), 3500, 8400; R = np.random.default_rng(12); Q = noise(256, 1.6, 9); real, far = [], []
def off(x, y, A): return min((abs(-x*math.sin(math.radians(a))+y*math.cos(math.radians(a))) for a in A if x*math.cos(math.radians(a))+y*math.sin(math.radians(a)) > 0), default=1e9)
for i in range(-32, 33):
    for j in range(-32, 33):
        x, y = i*270+R.uniform(-55, 55), j*270+R.uniform(-55, 55); r = math.hypot(x, y); w = Q[int(y/70) % 256, int(x/70) % 256]; u = R.random()
        if r < 2560 or r > FAR or off(x, y, STREETS) < 330 or off(x, y, CANALS) < 95 or u < .10+.9*float(sm(5400, 8600, r+w*900)): continue
        (real if r < NEAR else far).append((round(x), round(y), int(R.integers(2)), round(float(R.uniform(.88, 1.2)), 2), int(R.integers(360))))
[os.remove(f) for f in []]; cells = []; K = 12
for ring, (r0, r1) in enumerate(((NEAR, 4900), (4900, 6500), (6500, 9000))):
    for s in range(K):
        L_ = [t for t in far if r0 <= math.hypot(*t[:2]) < r1 and int((math.degrees(math.atan2(t[1], t[0])) % 360)/(360/K)) == s]
        if not L_: continue
        c = np.round(np.mean([t[:2] for t in L_], 0)); m, name = Mesh(), 'grove_%d_%d' % (ring, s)
        for x, y, k, z, a in L_:
            o = np.array([x-c[0], y-c[1], 0]); h = 145*z
            for e in range(2): t = math.radians(a+90*e); d = np.array([math.cos(t), math.sin(t), 0])*h; up = np.array([0, 0, 2*h]); nn = np.array([0, 0, 1.0]); u0 = .5*((k+e) % 2)+.004; m.add('grove', (np.array([o-d, o+d, o+d+up, o-d+up])-np.array([0, 0, 4]))/10, [(u0, .497), (u0+.492, .497), (u0+.492, .004), (u0, .004)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([nn], 4, 0))
            q = np.array([[-h, -h, 158*z], [h, -h, 158*z], [h, h, 158*z], [-h, h, 158*z]]); m.add('grove', (o+q)/10, [(.004, .996), (.496, .996), (.496, .504), (.004, .504)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([[0, 0, 1.0]], 4, 0))
            q = np.array([[-190, -190, 0], [190, -190, 0], [190, 190, 0], [-190, 190, 0]])*1.15; m.add('patch', (o+q)/10, [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([[0, 0, 1.0]], 4, 0))
        out(m, name); cells.append((name, int(c[0]), int(c[1])))
json.dump(dict(real=real, cells=cells), open(HERE+'/grove.json', 'w')); print(len(real), 'real trees,', len(far), 'pictures in', len(cells), 'models')
