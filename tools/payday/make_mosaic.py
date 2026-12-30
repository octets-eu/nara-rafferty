"""Mosaic floors for payday2 (user, 2026-12-30), all drawn here, nothing taken from the pictures in packs/ (stock photos, only ideas).
A pattern is a map of colours; stones follow the curve of the pattern and are cut along its lines. Light and shadow of every stone are painted in.
mos_<building>.jpg: 440 x 440 units, repeats along the building, lower edge = inner wall, border of 70 units on both sides. mos_<name>.jpg: round medallion, 340 units across. mos_pool.jpg: bottom of the fountains.
Usage: tools/venv/bin/python tools/payday/make_mosaic.py [name ...]"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); TX = HERE+'/../../game/base/textures/pd'; N, SS = 2048, 2; n = N*SS; pi = np.pi
def noise(power, seed, m=1024):          # seamless, enlarged to the full picture
    k = np.fft.fftfreq(m)*m; K = np.hypot(*np.meshgrid(k, k)); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); q = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(m, m)))*f)); q = (q-q.mean())/q.std(); return nd.zoom(q, n//m, order=1, mode='grid-wrap', grid_mode=True).astype('f4')
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
# colours: 0 cream, 1 dark, 2 middle, 3 accent, 4 light tone of the middle, 5 warm red
PAL = dict(temple=[(.79, .75, .66), (.27, .32, .37), (.50, .57, .60), (.72, .57, .35), (.66, .70, .69), (.60, .38, .28)],
           left=[(.80, .78, .71), (.22, .32, .44), (.40, .54, .66), (.70, .62, .47), (.62, .72, .77), (.33, .43, .54)],
           right=[(.80, .74, .62), (.36, .27, .24), (.68, .44, .31), (.75, .58, .34), (.80, .66, .48), (.57, .33, .25)],
           round=[(.81, .78, .68), (.27, .30, .27), (.47, .54, .40), (.72, .60, .38), (.63, .67, .53), (.40, .31, .33)])
KEY = np.array([[c == 'X' for c in r] for r in ('XXXXXX', 'X.....', 'X.XXX.', 'X.X.X.', 'X...X.', 'XXXXX.')])          # lowest row first
def key(x, y, h): u = h/6; return np.where(KEY[np.clip((y/u).astype(int), 0, 5), np.floor(x/u).astype(int) % 6], 1, 0)          # one key is h long
def waves(x, y, p, a=1, b=0):          # running waves, y from the middle; dark below, light above, every curl is a spiral
    X = (x+p/2) % p-p/2; rho, th = np.hypot(X, y), np.arctan2(y, X); s = (rho/(p/2)*1.5-th/(2*pi)-1.0) % 1; return np.where(np.where(rho < p/2, s < .5, y < 0), a, b)
def braid(x, y, p, h, c=(2, 3)):          # two strands over and under, one eye in every gap; h: height of the band, y from the middle
    k = pi/p; A, w = h*.27, h*.17; out = np.full(x.shape, 1); s = np.cos(k*x); q = 1/np.sqrt(1+(A*k*np.sin(k*x))**2); d1, d2 = np.abs(y-A*s)*q, np.abs(y+A*s)*q; up = np.sin(k*x) > 0
    def lay(o, d, col): o = np.where(d < w+1.2, 1, o); o = np.where(d < w-.6, col, o); return np.where(d < w*.36, 0, o)
    a, b = lay(lay(out, d2, c[1]), d1, c[0]), lay(lay(out, d1, c[0]), d2, c[1]); o = np.where(up, a, b); return np.where(np.hypot((x+p/2*0) % p-0, y) < 0, 0, o)
def lines(o, y, spec):          # straight bands: (from, to, colour)
    for a, b, c in spec: o = np.where((y >= a) & (y < b), c, o)
    return o
# --- the floor along the building: x 0..440 (repeats), y 0..440 from the inner wall -------------------------------------------------------
def border(o, x, y, kind):          # 70 units, the same on both sides, mirrored
    e = np.minimum(y, 440-y); o = lines(o, e, [(0, 8, 0), (8, 13, 1), (13, 17, 0), (57, 61, 0), (61, 66, 1), (66, 70, 0)]); m = (e >= 17) & (e < 57); t = e-17
    b = key(x, t, 40) if kind == 'temple' else braid(x, t-20, 27.5, 40) if kind == 'left' else np.where(np.abs(t-20) > 17, 5, waves(x, t-20, 440/13, 5, 0)); return np.where(m, b, o)
def floor(kind, x, y):
    o = np.zeros(x.shape, int); f = y-70; c = 440/6; g = (f-150)*c/75          # four rows fit between the borders
    if kind == 'temple':          # net of diamonds, a small star in each
        X, Y = (x % c)-c/2, ((g+c/2+c/2) % c)-c/2; d = np.abs(X)+np.abs(Y); o = np.where(np.abs(d-c/2) < 1.9, 2, o); r, t = np.hypot(X, Y), np.arctan2(Y, X); star = 6+5.5*np.abs(np.cos(2*t))**3; o = np.where(r < star, 1, o); o = np.where(r < 3.2, 3, o)
        X2, Y2 = ((x+c/2) % c)-c/2, ((g+c/2) % c)-c/2; o = np.where(np.abs(X2)+np.abs(Y2) < 7.5, 2, o); o = np.where(np.abs(X2)+np.abs(Y2) < 3.2, 0, o)
    elif kind == 'left':          # circles through each other: four leaves around a cream field
        R = c/np.sqrt(2)*.985; k = np.zeros(x.shape, int); X, Y = x % c, g % c
        for i in (0, 1):
            for j in (0, 1): k += np.hypot(X-i*c, Y-j*c) < R
        o = np.where(k >= 2, 2, 0); edge = np.zeros(x.shape, bool)
        for i in (0, 1):
            for j in (0, 1): edge |= np.abs(np.hypot(X-i*c, Y-j*c)-R) < 1.3
        o = np.where(edge & (k >= 1), 5, o); o = np.where(np.abs(X-c/2)+np.abs(Y-c/2) < 8, 3, o); o = np.where(np.abs(X-c/2)+np.abs(Y-c/2) < 3.5, 0, o)
    else:          # long bands that follow the wall, as in a labyrinth
        for i in range(6):
            a = i*50; o = lines(o, f, [(a+3, a+7, 2), (a+43, a+47, 2)]); t = f-a-25; m = np.abs(t) < 11
            b = braid(x, t, 440/20, 22, (2, 3)) if i % 2 == 0 else np.where(np.abs(((x+(i*17)) % 22)-11) > (t+11)/2, 3, 0); o = np.where(m, b, o)
    return border(o, x, y, kind)
# --- medallions: r, t around the middle, 170 = edge -------------------------------------------------------------------------------------------
def ringed(o, r, t, mode):          # frame of all medallions
    o = lines(o, r, [(164, 171, 1), (160, 164, 0), (134, 138, 0), (130, 134, 1)]); m = (r >= 138) & (r < 160); k = 40; x = t/(2*pi)*k*22; return np.where(m, braid(x, r-149, 22, 22, mode), o)
def swirl(r, t, cnt, tw1, tw2, cols):          # triangles that grow outwards
    b = np.log(np.maximum(r, 1)/30)*cnt/(2*pi); a = t*cnt/(2*pi); u, v = a+b*tw1, a*(tw2 == -1)+b*(1 if tw2 != -1 else -1); fu, fv = u % 1, v % 1; i = np.floor(u).astype(int); return np.where(fu > fv, np.array(cols)[i % len(cols)], 0)
def rose(o, r, t, R, k, c1, c2):          # flower
    p = np.abs(np.cos(k*t/2)); q = np.abs(np.sin(k*t/2)); o = np.where(r < R, 0, o); o = np.where(r < R*(.35+.62*q**.7), c2, o); o = np.where(r < R*(.30+.62*p**.7), c1, o); o = np.where(r < R*(.18+.50*p**1.6), 0, o); o = np.where(r < R*.2, 1, o); return np.where(r < R*.12, 3, o)
def medal(name, X, Y):
    r, t = np.hypot(X, Y), np.arctan2(Y, X) % (2*pi); o = np.zeros(r.shape, int)
    if name == 't1': o = np.where(r < 130, swirl(r, t, 32, 1, 1, [1, 2, 3, 4]), o); o = lines(o, r, [(0, 42, 0), (38, 42, 1), (42, 45, 0)]); o = rose(o, r, t, 36, 8, 2, 4); o = ringed(o, r, t, (2, 3))
    if name == 't2':          # two suns
        cnt = 28; b = np.log(np.maximum(r, 1)/30)*cnt/(2*pi); a = t*cnt/(2*pi); u, v = a+b, a-b; i, j = np.floor(u).astype(int), np.floor(v).astype(int); tri = (u % 1)+(1-(v % 1)) > 1; o = np.where(r < 130, np.where(tri, np.array([1, 3, 2, 3])[(i-j) % 4], 0), o); o = lines(o, r, [(0, 48, 0), (44, 48, 1), (48, 51, 0)])
        o = np.where(r < 44, 4, o)
        for cx, cy, R, c, K in ((-15, 11, 9.5, 3, 12), (20, -15, 5.5, 5, 10)):
            q, w = np.hypot(X-cx, Y-cy), np.arctan2(Y-cy, X-cx); ray = R+2+R*1.15*(1-np.abs(((w/(2*pi)*K) % 1)-.5)*2); o = np.where(q < ray, c, o); o = np.where(q < R+1.5, 0, o); o = np.where(q < R, c, o)
        o = ringed(o, r, t, (2, 3))
    if name == 't3': o = np.where(r < 130, swirl(r, t, 32, -1, 1, [2, 1, 4, 3]), o); o = lines(o, r, [(0, 42, 0), (38, 42, 1), (42, 45, 0)]); o = rose(o, r, t, 36, 12, 3, 5); o = ringed(o, r, t, (3, 2))
    if name == 'l1':          # waves around a flower
        o = np.where((r >= 88) & (r < 126), waves(t/(2*pi)*16*36, r-107, 36, 1, 4), o); o = lines(o, r, [(126, 130, 0), (84, 88, 0), (79, 84, 1), (75, 79, 0)]); m = (r >= 55) & (r < 75); o = np.where(m, np.where(np.abs((t/(2*pi)*32) % 1-.5)*2 > (r-55)/20, 2, 0), o); o = lines(o, r, [(50, 55, 1), (0, 50, 0)]); o = rose(o, r, t, 48, 8, 2, 4); o = ringed(o, r, t, (2, 4))
    if name == 'r1':          # labyrinth: rings with gates in four quarters
        o = np.where(r < 130, 0, o)
        for k in range(6):
            a = 46+k*14; seg = (t/(pi/2)+(k % 2)*.5) % 1; gate = np.abs(seg-.5)*pi/2*(a+3) < 9; o = np.where((r >= a) & (r < a+6) & ~gate, [5, 2, 3, 1, 2, 5][k], o)
            if k < 5: q = np.abs((seg-.5)*pi/2*r); o = np.where((r >= a) & (r < a+20) & (q > 9) & (q < 14) & (k % 2 == 0), [5, 2, 3, 1, 2, 5][k], o)
        o = lines(o, r, [(0, 42, 0), (38, 42, 1)]); w = np.abs(((t/(2*pi)*8) % 1)-.5)*2; o = np.where(r < 10+26*w**1.0, np.where((t/(2*pi)*16) % 2 < 1, 5, 3), o); o = np.where(r < 9, 1, o); o = np.where(r < 5.5, 3, o); o = ringed(o, r, t, (2, 3))
    if name == 'c1':          # round temple in the park: wreath of olive branches, key border; the middle is under the pedestal. No glint (user)
        o = lines(o, r, [(164, 172, 1), (160, 164, 0), (132, 136, 1), (76, 80, 1), (72, 76, 0), (40, 44, 1)]); m = (r >= 137.5) & (r < 159.5); o = np.where(m, np.where(key(t/(2*pi)*40*22, r-137.5, 22) == 1, 2, 0), o)
        o = np.where((r >= 44) & (r < 72), np.where(np.abs((t/(2*pi)*24) % 1-.5)*2 > (r-44)/28, 3, 0), o); mid = 106; o = np.where(np.abs(r-mid-2.5*np.sin(t*16)) < 1.6, 5, o); K = 32
        for side in (1, -1):          # leaves in pairs along the branch, olives between them
            for k0 in (-1, 0, 1):
                k = np.floor(t/(2*pi)*K)+k0; a = (k+.5+.18*side)*2*pi/K; u, v = r*np.sin(t-a), r*np.cos(t-a)-mid; ca, sa = np.cos(.62), np.sin(.62); p, q_ = u*sa+side*v*ca, u*ca-side*v*sa; w = 4.7*np.sqrt(np.clip(p/24, 0, 1))*np.sqrt(np.clip(1-p/24, 0, 1))*1.9; leaf = (p > 1) & (np.abs(q_) < w)
                o = np.where(leaf, np.where((k.astype(int)+(side > 0)) % 2 == 0, 2, 4), o); o = np.where(leaf & (np.abs(q_) < .7), 1, o)
                b = (k+.0)*2*pi/K; uu, vv = r*np.sin(t-b), r*np.cos(t-b)-mid; o = np.where((np.hypot(uu, vv-side*10) < 3.7) & (k.astype(int) % 2 == (side > 0)), 5, o)
    return o
# --- stones -----------------------------------------------------------------------------------------------------------------------------------
def cells(a, b, size, seed, cnt, wrap=None):          # rows b, stones along a; cnt: stones per turn in a row; gives number of the stone and distance to its edge
    R = np.random.default_rng(seed); row = np.floor(b/size).astype(int); fb = b/size-row; c = cnt(row); off = R.random(4096)[row % 4096]; u = a*c+off; col = np.floor(u).astype(int); fu = u-col; col = col % np.maximum(c, 1).astype(int); return row*4001+col, fu, fb, c
def make(name, pal, img, a, b, turn, size, U, seed, broken=1.):
    """img: colours; a: 0..1 along a row, b: units across rows, turn: length of a row in units (array or number), U: units per picture"""
    px = n/U; w1, w2 = noise(1.5, seed), noise(1.5, seed+1); fine = noise(.35, seed+2, 2048); big = noise(1.5, seed+3); mid = noise(1.0, seed+4)
    cnt = lambda row: np.maximum(np.round(turn(row)/size), 3); bb = b+w1*.35; ident, fu, fb, c = cells(a+w2*.35/np.maximum(turn(np.floor(bb/size)), 1), bb, size, seed, cnt); L = turn(np.floor(bb/size))/c
    d = np.minimum(np.minimum(fu, 1-fu)*L, np.minimum(fb, 1-fb)*size); e = np.zeros(img.shape, bool); e[:, 1:] |= img[:, 1:] != img[:, :-1]; e[1:] |= img[1:] != img[:-1]; de = nd.distance_transform_edt(~e)/px; d = np.minimum(d, de+.12); return finish(name, pal, img, ident*7+img, d, U, seed, size, fine, big, mid, broken)
def finish(name, pal, img, ident, d, U, seed, size, fine, big, mid, broken, grout=(.60, .55, .46)):
    R = np.random.default_rng(seed+9); T = R.random((65537, 5)).astype('f4'); h = ident*2654435761 % 65537; T1 = T[h]; P = np.array(pal, 'f4')[img]; tone = 1+(T1[..., 0]-.5)*.24; P = P*tone[..., None]*(1+(T1[..., 1:2]-.5)*np.array([.10, 0, -.12]))
    gone = (T1[..., 3] < .006*broken) | ((big > 1.75) & (T1[..., 3] < .8*broken) & (mid > .1)); d = d+.05*fine; m = sm(.20, .42, d)*(1-gone); dome = sm(.15, 1.3, d); px = n/U
    H = (m*(.6+.4*dome)*(.9+.2*T1[..., 4])).astype('f4'); gy, gx = np.gradient(nd.gaussian_filter(H, 1.2, mode='wrap')); sh = np.clip(1+(gy+.5*gx)*2.1*SS*(4.65/(px/SS))**-.3*.72, .78, 1.13); G = np.array(grout)*(1+.07*fine+.06*mid)[..., None]*np.where(gone, .97, .90)[..., None]
    c = G*(1-m[..., None])+P*(1+.02*fine)[..., None]*m[..., None]; c *= sh[..., None]; dirt = np.clip(sm(-.3, 2.2, big+.5*mid)*.34, 0, .5)[..., None]; c = c*(1-dirt)+np.array([.62, .54, .42])*sh[..., None]*dirt; c *= (1+.03*mid)[..., None]
    if name not in ('pool', 'c1'):          # tilt of every stone and its polish, for dvGlint in the renderer: half the size
        T2 = np.random.default_rng(seed+77).normal(size=(65537, 2)).astype('f4')[h]*.05; q = np.stack([.5+3*np.clip(T2[..., 0]-gx*.5, -.16, .16), .5+3*np.clip(T2[..., 1]-gy*.5, -.16, .16), np.full(H.shape, .5, 'f4'), np.clip(m*(1.05-2.2*dirt[..., 0])*(.55+.45*T1[..., 2]), 0, 1)], -1)
        q = q.reshape(N//2, SS*2, N//2, SS*2, 4).mean((1, 3)); Image.fromarray((np.clip(q, 0, 1)*255).round().astype('uint8')[::-1]).save(TX+'/mos_'+name+'_n.png')
    c = c.reshape(N, SS, N, SS, 3).mean((1, 3)); Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8')[::-1]).save(TX+'/mos_'+name+'.jpg', quality=92); print('mos_'+name, flush=True)
want = sys.argv[1:]; q = (np.arange(n)+.5)/n
XX, YY = np.meshgrid(q, q); XX, YY = XX.astype('f4'), YY.astype('f4')
for i, k in enumerate(('temple', 'left', 'right')):
    if not want or k in want: make(k, PAL[k], floor(k, XX*440, YY*440), XX, YY*440, lambda row: np.full(row.shape, 440.), 4.4, 440, 20+i*10, .12)          # repeats, so hardly any holes
for i, (k, p) in enumerate((('t1', 'temple'), ('t2', 'temple'), ('t3', 'temple'), ('l1', 'left'), ('r1', 'right'), ('c1', 'round'))):
    if not want or k in want: X, Y = (XX-.5)*342, (YY-.5)*342; r = np.hypot(X, Y); make(k, PAL[p], medal(k, X, Y), (np.arctan2(Y, X)/(2*pi)) % 1, r, lambda row: 2*pi*(np.maximum(row, 0)+.5)*3.8, 3.8, 342, 60+i*10, .6)
if not want or 'pool' in want:          # broken blue tiles
    U = 196; R = np.random.default_rng(3); g = 34; p = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2)+R.uniform(.12, .88, (g*g, 2)))/g*U; A = np.stack([XX*U, YY*U], -1).reshape(-1, 2); dd, ii = cKDTree(p).query(A, k=2, workers=-1); s = np.linalg.norm(p[ii[:, 0]]-p[ii[:, 1]], axis=1); d = ((dd[:, 1]**2-dd[:, 0]**2)/(2*s)).reshape(n, n); ident = ii[:, 0].reshape(n, n); rr = np.hypot(*(p-U/2).T); col = np.where(R.random(g*g) < .16, 0, R.integers(1, 5, g*g)); col = np.where((np.abs(rr-80) < 4.5) | (np.abs(rr-40) < 4), 5, col)
    finish('pool', [(.13, .30, .46), (.20, .43, .58), (.28, .55, .67), (.40, .66, .74), (.24, .49, .64), (.78, .78, .70)], col[ident], ident, d.astype('f4')*.8, U, 91, 5, noise(.35, 5, 2048), noise(1.5, 6), noise(1, 7), .3, (.74, .74, .69))
