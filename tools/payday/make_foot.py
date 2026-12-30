"""What lies at the foot of the walls of payday2, so that no ruler line is left between building and ground (user, 2026-12-30): drifted sand, tufts of dry grass, loose chips. One model for every building, placed at 0 0 0 (scale 6).
Usage: tools/venv/bin/python tools/payday/make_foot.py"""
import os, sys, math, struct, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh, sm
B = HERE+'/../../game/base'; MD = B+'/models/pd'; Q = 6.0
def out(m, name):
    p = MD+'/%s.md3' % name; print(name, m.md3(p)); d = bytearray(open(p, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]):
        osh, ox, oe, nv = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104, 80)); s = bytes(d[o+osh:o+osh+64]).split(b'\0')[0].split(b'/')[-1]; d[o+osh:o+osh+64] = (b'models/pd/'+s).ljust(64, b'\0'); a = np.frombuffer(d, 'u1', nv*8, o+ox).reshape(nv, 8).copy(); a[:, [6, 7]] = a[:, [7, 6]]; d[o+ox:o+ox+nv*8] = a.tobytes(); o += oe
    open(p, 'wb').write(d)
# --- pictures: four kinds of tufts side by side; sand that fades out ------------------------------------------------------------------------
R = np.random.default_rng(5); n, k = 256, 4; im = Image.new('RGBA', (4*n*k, n*k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for t in range(4):
    for i in range((95, 70, 120, 46)[t]):
        x0 = (t+.5+R.normal()*.085)*n*k; h = R.uniform(.35, .96)*n*k*(1, .8, .62, 1)[t]; ln = R.normal()*.26*n*k*(1, 1.1, 1.25, .7)[t]; x1 = np.clip(x0+ln, (t+.02)*n*k, (t+.98)*n*k); w = R.uniform(2.2, 5.2)*k*.5; c = np.array([(176, 158, 98), (150, 142, 84), (120, 124, 70), (196, 178, 122)][R.integers(4)])*R.uniform(.72, 1.1); P = []
        for q in np.linspace(0, 1, 9): P.append((x0+(x1-x0)*q**1.9, n*k-h*(q-.10*q*q)))
        for a, b, q in zip(P, P[1:], np.linspace(1, .18, 8)): d.line([a, b], fill=tuple(int(min(255, v*(.62+.45*(1-q)))) for v in c)+(255,), width=max(1, int(w*q)))
im = im.resize((4*n, n), Image.LANCZOS); a = np.asarray(im, float); al = a[..., 3:]/255; a = np.dstack([a[..., :3]*al+np.array([150, 138, 86])*(1-al), np.clip(al*1.5, 0, 1)*255]); Image.fromarray(a.astype('uint8'), 'RGBA').save(MD+'/tuft.png')
S = np.asarray(Image.open(B+'/textures/dv/sand.jpg').convert('RGB').resize((1024, 1024)), float)/255; g = np.asarray(Image.open(B+'/textures/dv/grain.jpg').convert('L').resize((512, 512)), float)/255; S = np.clip(S*(2*np.tile(g, (2, 2)))[..., None], 0, 1)
def noise(w, h, p, seed): KX, KY = np.meshgrid(np.fft.fftfreq(w)*w, np.fft.fftfreq(h)*h*w/h); K = np.hypot(KX, KY); f = np.where(K > 0, 1/np.maximum(K, 1)**p, 0); q = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(h, w)))*f)); return (q-q.mean())/q.std()
v = np.linspace(0, 1, 256)[:, None]; al = 1-sm(.45, .97, v+.10*noise(1024, 256, 1.3, 3)*v+.05*noise(1024, 256, .6, 4)*v); Image.fromarray((np.clip(np.dstack([S[:256], al]), 0, 1)*255).astype('uint8'), 'RGBA').save(MD+'/drift.png')          # above: at the wall, below: runs out
# --- the walls of a building: lines of points, open ground to the left of the way they run ----------------------------------------------------
P = lambda r, a: np.array([r*math.cos(math.radians(a)), r*math.sin(math.radians(a))])
def arc(r, a0, a1, step=22): n_ = max(2, int(abs(math.radians(a1-a0))*r/step)); return [P(r, a0+(a1-a0)*i/n_) for i in range(n_+1)]
def line(p, q, step=22): n_ = max(2, int(np.linalg.norm(q-p)/step)); return [p+(q-p)*i/n_ for i in range(n_+1)]
def around(a0, a1, stairs, back):
    E0, BK, w = 1210, 1970, math.degrees(62/1210); runs = []; cur = a0
    for s in sorted(stairs): runs.append(arc(E0, cur, s-w)[::-1]); cur = s+w
    runs.append(arc(E0, cur, a1)[::-1]); cur = a0; wb = math.degrees(64/1970)
    for s in sorted(back): runs.append(arc(BK, cur, s-wb)); cur = s+wb
    runs += [arc(BK, cur, a1), line(P(BK, a1), P(E0, a1)), line(P(E0, a0), P(BK, a0))]
    return runs
def building(name, a0, a1, stairs, seed, back=(), runs=None):
    r = np.random.default_rng(seed); m = Mesh(); runs = runs or around(a0, a1, stairs, back)
    f1, f2, f3 = (np.random.default_rng(seed+j).normal(size=400) for j in (1, 2, 3)); wave = lambda f, s, l: np.interp(s/l % 399, np.arange(400), f)
    for run in runs:
        L = np.array(run); d_ = np.gradient(L, axis=0); d_ /= np.linalg.norm(d_, axis=1)[:, None]; N = np.stack([d_[:, 1], -d_[:, 0]], 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); off = r.uniform(0, 9000)
        big = np.clip(.45+.55*wave(f1, s+off, 170)+.25*wave(f2, s+off, 60), .06, 1.9); end = np.clip(np.minimum(s, s[-1]-s)/40, .25, 1); H, W = 8.5*big*end, (17+25*big)*(.6+.4*end); V, UU, VV = [], [], []          # height at the wall, how far it reaches
        for q, h in ((-.05, 1.0), (.22, .72), (.5, .32), (.78, .07), (1.0, -.01)): V.append(np.column_stack([L+N*(W*q-1)[:, None], np.maximum(H*h, .25)])); UU.append((s+off)/300); VV.append(np.full(len(s), .02+.96*max(q, 0)))
        V = np.array(V); up = np.cross(V[0, 1]-V[0, 0], V[1, 0]-V[0, 0])[2]; m.grid('drift', V/Q, np.array(UU), np.array(VV), flip=up < 0, weld=False)
        n_ = int(s[-1]/4.6)
        for _ in range(n_):          # tufts in loose groups, more of them in corners
            t = r.uniform(0, s[-1]); dens = sm(.05, 1.25, wave(f3, np.array([t+off]), 130)[0]+.9*math.exp(-min(t, s[-1]-t)/45)); 
            if r.random() > dens: continue
            p, nn = np.array([np.interp(t, s, L[:, i]) for i in (0, 1)]), np.array([np.interp(t, s, N[:, i]) for i in (0, 1)]); q = abs(r.normal())*15+3; p = p+nn*q; z = max(0, np.interp(t, s, H)*(1-q/np.interp(t, s, W)))-1.2; h = r.uniform(14, 36)*(1-.3*(q > 24)); k_ = r.integers(4); a = r.uniform(0, math.pi)
            for e in (0, 1): c = np.array([math.cos(a+e*1.5), math.sin(a+e*1.5), 0])*h*.62; b = np.array([p[0], p[1], z]); u = k_/4+.004; m.add('tuft', np.array([b-c, b+c, b+c+(0, 0, h), b-c+(0, 0, h)])/Q, [(u, .995), (u+.242, .995), (u+.242, .01), (u, .01)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([(nn[0]*.35, nn[1]*.35, .87)], 4, 0))
    out(m, name)
building('foot_left', 185.8, 233.2, (209,), 11)
building('foot_right', 306.8, 354.2, (331,), 12); building('foot_temple', 5.8, 174.2, (34.3, 95.06, 145.7), 13, (34.3, 95.06, 145.7))
A, E_ = 244.8, 295.2; top = 258+31*math.degrees(21/2020)+4          # the bank: low step in front, stairs outside at the back
building('foot_bank', A, E_, (), 14, runs=[arc(1230, A, E_)[::-1], arc(1970, A, 257.8), arc(2080, 258, top), line(P(2080, top), P(1970, top)), arc(1970, top, E_), line(P(1970, E_), P(1230, E_)), line(P(1230, A), P(1970, A))])
