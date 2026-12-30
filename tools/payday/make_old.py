"""Weathered marble for payday2, a few centuries old (user, 2026-12-30): blocks of different length with worn corners, joints open or filled, chips, dirt from the ground, streaks below the roof. The engine has no bump maps, so the relief is painted in as light and shadow.
Pictures of walls: 4096 x 2048 at .3 units a pixel, lower edge = ground. old_<height>: outside of a building with this roof; old_plain: inside. Layout of the blocks goes to old.json for make_payday2.py.
Usage: tools/venv/bin/python tools/payday/make_old.py (after make_art.py)"""
import os, sys, math, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); TX = HERE+'/../../game/base/textures/pd'; W, H, U = 4096, 2048, .3
def noise(w, h, power, seed, sx=1, sy=1):          # seamless, features of the same size in both directions
    KX, KY = np.meshgrid(np.fft.fftfreq(w)*w*sx, np.fft.fftfreq(h)*h*w/h*sy); K = np.hypot(KX, KY); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); q = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(h, w)))*f)); return ((q-q.mean())/q.std()).astype('f4')
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def save(a, n): Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(TX+'/'+n+'.jpg', quality=93)
marble = np.asarray(Image.open(TX+'/marble.jpg').convert('RGB'), 'f4')/255; mg = marble.mean(2); vein = mg/nd.gaussian_filter(mg, 60, mode='wrap')
R = np.random.default_rng(44); nn = noise(W, H, 1.35, 7); n1, n2, n3, n4 = noise(W, H, 1.7, 1), noise(W, H, 1.05, 2), noise(W, H, .45, 3), noise(W, H, 1.4, 4)
height, col, mask = np.zeros((H, W), 'f4'), np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'); blocks = []
TONES = np.array([(.87, .85, .81), (.845, .83, .79), (.885, .87, .84), (.84, .81, .755), (.825, .815, .79), (.865, .835, .775)]); z = 0.
while z < H*U:
    ch = R.uniform(40, 58); y1 = H-z/U; y0 = y1-ch/U; x = R.uniform(0, 200); end = x+W
    while x < end-1:
        w = R.uniform(74, 176)/U
        if end-(x+w) < 210: w = end-x
        X = np.arange(int(x)-4, int(x+w)+5); Y = np.arange(max(0, int(y0)-4), min(H, int(y1)+5))
        if len(Y):
            ix = np.ix_(Y, X % W); XX, YY = np.meshgrid(X-x, Y-y0); hh = y1-y0; wob = 1.0*nn[ix]+.22*n3[ix]; dx, dy = np.minimum(XX, w-XX)+wob, np.minimum(YY, hh-YY)+wob; r = R.uniform(4, 12); d = np.where((dx < r) & (dy < r), r-np.hypot(r-dx, r-dy), np.minimum(dx, dy))-R.uniform(.9, 2.3)
            for cx, cy in ((0, 0), (w, 0), (0, hh), (w, hh)):          # broken corners
                if R.random() < .075: q = R.uniform(14, 44); d = np.minimum(d, np.hypot(XX-cx, (YY-cy)*R.uniform(.8, 1.5))-q+6*nn[ix]+1.2*n3[ix])
            for _ in range(int(R.random() < .45)+int(R.random() < .15)):          # chips along an edge
                q, cx, cy = R.uniform(5, 13), R.uniform(0, w), R.choice((0, hh)); d = np.minimum(d, np.hypot(XX-cx, YY-cy)-q+3*nn[ix]+n3[ix])
            m = sm(0, 3, d); e = sm(0, 17, d); a, b, f = R.integers(0, 1024, 2).tolist()+[R.choice((-1, 1))]; v = vein[(Y[:, None]+a) % 1024, (f*X[None, :]+b) % 1024]; t = TONES[R.integers(len(TONES))]*R.uniform(.93, 1.05)
            c = t*np.clip(1+(v-1)*R.uniform(.5, 1.0), .6, 1.12)[..., None]; height[ix] = np.maximum(height[ix], m*(.55+.45*e)*R.uniform(.86, 1.0)); col[ix] = col[ix]*(1-m[..., None])+c*m[..., None]; mask[ix] = np.maximum(mask[ix], m); blocks.append((round(x % W), round(w), round(z, 1), round(ch, 1)))
        x += w
    z += ch
# joints: filled with sandy mortar or open and dark
fill = sm(-1.1, .3, n4)[..., None]; J = np.array([.66, .60, .50])*fill+np.array([.36, .325, .28])*(1-fill); col = col+J*(1-mask[..., None])*(1+.10*n3)[..., None]; height = np.maximum(height, (.30*fill[..., 0]+.02*n3)*(1-mask))
crack = np.abs(noise(W, H, 1.5, 9)+.10*n2); cr = (1-sm(.004, .022, crack))*sm(1.05, 1.6, noise(W, H, 1.6, 10)); height -= .35*cr*mask; pits = sm(1.9, 2.8, n3+.5*n2)*mask; height -= .16*pits          # a few cracks, small holes
h = nd.gaussian_filter(height+.009*n3+.022*n2*mask, 1.1); gy, gx = np.gradient(h); shade = np.clip(1+1.7*(gy*1.0+gx*.45), .62, 1.2); ao = 1-.42*np.clip(nd.gaussian_filter(height, 11)-height, 0, 1); col *= (shade*ao*(1+.035*n1+.030*n2+.022*n3))[..., None]; col = col*(1-.45*cr[..., None])
col = col*(1-.10*sm(.3, 1.8, n1+.5*n4)[..., None]*np.array([.6, .85, 1.25]))          # warm old patches
zz = (H-np.arange(H)[:, None])*U*np.ones((1, W))
def weather(roof):
    c = col.copy(); foot = 1-sm(0, 1, (zz-5-9*n4-5*n2)/(46+26*n1.clip(-1.4, 1.8))); c = c*(1-.62*foot[..., None])+np.array([.64, .53, .38])*(1+.05*n3)[..., None]*shade[..., None]*.62*foot[..., None]; dark = np.exp(-((zz-4)/7)**2)*(.7+.3*n2); c *= (1-.30*np.clip(dark, 0, 1))[..., None]          # dust and splashed earth
    if roof:
        s = noise(W, H, 1.1, 21, .10, 3.0); s2 = noise(W, H, .8, 22, .05, 2.2); L = 34+78*np.clip(noise(W, H, 1.2, 23, .3, 40)+.5, 0, 2.2); down = (roof-26-zz); st = nd.gaussian_filter(np.clip(sm(-.1, 2.0, s+.35*s2)*(1-sm(0, 1, down/L)), 0, 1), (6, 2.2))*(down > -3); c = c*(1-st[..., None]*np.array([.30, .32, .35]))
        lic = sm(1.5, 2.3, n2+.6*n3+.4*n1)*sm(.35, 1, zz/roof); c = c*(1-.35*lic[..., None])+np.array([.60, .52, .30])*.35*lic[..., None]          # a little lichen
    return c
[save(weather(h_), 'old_%d' % h_) for h_ in (380, 440, 500)]; save(col, 'old_plain'); json.dump(blocks, open(HERE+'/old.json', 'w'))
# --- floor, steps and edges: 1024 x 1024 --------------------------------------------------------------------------------------------------------
n = 1024; a, b, c3, d4 = noise(n, n, 1.6, 31), noise(n, n, 1.0, 32), noise(n, n, .4, 33), noise(n, n, 1.5, 34); ck = (1-sm(.004, .03, np.abs(d4+.1*b)))*sm(.7, 1.4, a)
for src, out, dirt in (('marble_floor', 'old_floor', .42), ('marble', 'old_marble', .22)):
    m = np.asarray(Image.open(TX+'/%s.jpg' % src).convert('RGB').resize((n, n), Image.LANCZOS), 'f4')/255; g = m.mean(2); jt = np.clip(1-g/nd.gaussian_filter(g, 25, mode='wrap'), 0, 1); q = np.clip(sm(-.2, 1.9, a+.5*b)*dirt+sm(.05, .2, nd.gaussian_filter(jt, 3, mode='wrap'))*dirt*.8, 0, .8)[..., None]
    p = nd.gaussian_filter(.05*c3+.09*b-.5*ck, 1, mode='wrap'); gy, gx = np.gradient(p); m = m*np.array([.97, .945, .90])*(1-q)+np.array([.63, .53, .39])*q; save(m*(np.clip(1+1.6*(gy+.4*gx), .7, 1.2)*(1-.4*ck)*(1+.02*c3))[..., None], out)
print(len(blocks), 'blocks')
