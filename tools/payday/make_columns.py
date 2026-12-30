"""Greek (Doric) columns: twenty flutes with sharp edges, no foot, a round cushion and a square plate on top, white marble only (wish of the user with a photo, 2026-12-30).
Usage: tools/venv/bin/python tools/payday/make_columns.py"""
import os, sys, math, struct, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh
B = HERE+'/../../game/base'; MD = B+'/models/pd'; PI = math.pi
m_ = np.asarray(Image.open(B+'/textures/pd/marble.jpg').convert('RGB').resize((512, 512), Image.LANCZOS), float)/255; g = m_.mean(2, keepdims=True); Image.fromarray((np.clip(np.array([.955, .945, .92])*(1+(g/g.mean()-1)*.45), 0, 1)*255).astype('uint8')).save(MD+'/column.jpg', quality=94)
OLD = [None]          # height of a worn column: its picture runs once around and once up
def put(m, P):          # smooth inside one piece, sharp between pieces, faces look outwards
    P = np.asarray(P, float); n = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]); c = P[:2, :2].mean((0, 1)); axis = np.array([0, 0, c[2]]); a = np.arctan2(P[..., 1], P[..., 0]); a = np.where(a-a[0, 0] > PI, a-2*PI, np.where(a-a[0, 0] < -PI, a+2*PI, a)); d = c-axis
    if abs(n[2]) > .95*np.linalg.norm(n): d = np.array([0, 0, -1.0])          # lower side of the plate
    m.grid('column' if not OLD[0] else 'column_old', P, a*30/128 if not OLD[0] else a/(2*PI), P[..., 2]/128 if not OLD[0] else 1-P[..., 2]/OLD[0], flip=bool(n@d < 0), weld=False)
def column(name, h, rb, rt, rings, nf=20, old=False):
    OLD[0] = h if old else None; W = np.random.default_rng(int(h)+rings); wear = np.ones((nf, rings+1))
    if old:          # edges knocked off here and there
        for _ in range(9): k, j = W.integers(nf), W.integers(1, rings); wear[k, j] = W.uniform(.90, .95); wear[k, max(1, j-1)] = min(wear[k, max(1, j-1)], .975)
    m = Mesh(); neck = h-rt*1.02; Z = np.concatenate([[.4], np.linspace(0, neck, rings+1)[1:]]); T = np.array([0, .16, .5, .84, 1])
    rad = lambda z: rb+(rt-rb)*(z/neck)**1.25          # a little belly
    f = lambda k, j, t: min(1-.085*math.sin(PI*t)**.8, 1 if 0 < t < 1 else wear[(k+int(t)) % nf, j])
    for k in range(nf): put(m, [[(rad(z)*f(k, j, t)*math.cos(2*PI*(k+t)/nf), rad(z)*f(k, j, t)*math.sin(2*PI*(k+t)/nf), z) for t in T] for j, z in enumerate(Z)])
    s = rt/22; A = np.linspace(0, 2*PI, 41); turn = lambda pr: put(m, [[(r*math.cos(a), r*math.sin(a), z) for a in A] for r, z in pr])
    turn([(rt*.90, neck), (rt*1.03, neck)]); turn([(rt*1.03, neck), (rt*1.03, neck+2.2*s)]); turn([(rt*.98, neck+2.2*s), (rt*1.06, neck+3.4*s), (rt*1.24, neck+7.5*s), (rt*1.40, neck+11.5*s), (rt*1.46, neck+13.6*s), (rt*1.44, neck+14.6*s)])
    q, z0 = rt*1.5, neck+14.6*s; L = np.linspace(-q, q, 5)
    for i in range(4):
        c, n_ = math.cos(i*PI/2), math.sin(i*PI/2); put(m, [[(q*c-y*n_, q*n_+y*c, z) for y in L] for z in (z0, h-.3)])
    put(m, [[(x, y, z0) for x in L] for y in L])
    p = MD+'/%s.md3' % name; print(name, m.md3(p)); d = bytearray(open(p, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]):          # gtlib writes the two angles of the normals the wrong way round
        osh, ox, oe, nv = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104, 80)); d[o+osh:o+osh+64] = (b'models/pd/column_old' if old else b'models/pd/column').ljust(64, b'\0'); a = np.frombuffer(d, 'u1', nv*8, o+ox).reshape(nv, 8).copy(); a[:, [6, 7]] = a[:, [7, 6]]; d[o+ox:o+ox+nv*8] = a.tobytes(); o += oe
    open(p, 'wb').write(d)
column('column1', 230, 29, 23, 8); column('column2', 434, 38, 30, 12)          # temple and palaces, bank
# worn picture: dust at the foot, darker flutes, a few stains running down
from scipy import ndimage as nd
def noise(n, p, seed, sx=1, sy=1): KX, KY = np.meshgrid(np.fft.fftfreq(n)*n*sx, np.fft.fftfreq(n)*n*sy); K = np.hypot(KX, KY); f = np.where(K > 0, 1/np.maximum(K, 1)**p, 0); q = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (q-q.mean())/q.std()
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); n = 1024; c = np.asarray(Image.open(MD+'/column.jpg').resize((n, n), Image.LANCZOS), float)/255; y, x = np.mgrid[0:n, 0:n]/n; up = 1-y; n1, n2, n3 = noise(n, 1.6, 1), noise(n, 1.0, 2), noise(n, .4, 3); s = noise(n, 1.1, 4, .12, 3)
fl = np.sin(math.pi*((x*20) % 1))**1.5; c = c*(1-.10*np.clip(.5+.5*n1, 0, 1.4)[..., None]*np.array([.6, .9, 1.4])); c *= (1-fl*(.07+.20*np.exp(-up/.20))*(1+.4*n2))[..., None]; foot = np.clip((1-sm(0, .16, up+.03*n1+.012*n2))*.6, 0, 1)[..., None]; c = c*(1-foot)+np.array([.66, .56, .42])*foot; st = nd.gaussian_filter(np.clip(sm(.2, 2, s)*sm(.45, .95, up), 0, 1), (5, 2))[..., None]; c = c*(1-.22*st)*(1+.022*n3+.02*n2)[..., None]
Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8')).save(MD+'/column_old.jpg', quality=93); column('column1o', 230, 29, 23, 11, old=True); column('column2o', 434, 38, 30, 15, old=True)
