"""Pictures for the halls of payday2: hammered bronze, its shine, the two suns on the wall of the temple. All made here.
Usage: tools/venv/bin/python tools/payday/make_halls.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
TX = os.path.dirname(os.path.abspath(__file__))+'/../../game/base/textures/pd'; pi = np.pi
def noise(n, power, seed): k = np.fft.fftfreq(n)*n; K = np.hypot(*np.meshgrid(k, k)); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); q = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (q-q.mean())/q.std()
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def save(a, n, **k): Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(TX+'/'+n, **k)
def dents(n, count, seed, r):          # marks of the hammer: every point belongs to the nearest one
    from scipy.spatial import cKDTree
    p = np.random.default_rng(seed).uniform(0, n, (count, 2)); q = np.concatenate([p+[i*n, j*n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); Y, X = np.mgrid[0:n, 0:n]; d, _ = cKDTree(q).query(np.stack([X, Y], -1).reshape(-1, 2), workers=-1); return np.minimum(d.reshape(n, n)/r, 1)**2
def metal(h, tone, seed, relief=1.):          # colour from the relief, dark and green where nobody rubs it
    n = len(h); gy, gx = np.gradient(nd.gaussian_filter(h, 1)); sh = np.clip(1+relief*(gy+.5*gx), .5, 1.45); a, b, c = noise(n, 1.6, seed), noise(n, 1.0, seed+1), noise(n, .4, seed+2); low = np.clip(nd.gaussian_filter(h, n/60)-h, 0, 1); q = np.array(tone)*(sh*(1+.05*a+.05*b+.03*c))[..., None]
    q *= (1-.75*np.clip(low*2.2, 0, .8))[..., None]; g = np.clip(sm(.5, 2.2, a+.6*b)*.45+low*.9, 0, .55)[..., None]; return q*(1-g)+np.array([.30, .40, .34])*(sh*(1+.06*c))[..., None]*g
save(metal(.5*dents(512, 420, 1, 20), (.50, .30, .13), 5, 5), 'bronze.jpg', quality=92)
n = 256; y = np.linspace(0, 1, n)[:, None]; s = np.exp(-((y-.42)/.10)**2)+.35*np.exp(-((y-.70)/.05)**2); s = s*(.75+.25*nd.gaussian_filter(np.random.default_rng(2).normal(size=(1, n)), (0, 5), mode='wrap')*4).clip(.3, 1.3); save(s[..., None]*np.array([1, .86, .62]), 'bronze_sheen.jpg', quality=92)
def sun(name, rays, tone, seed):          # disc with rings and a swirl, long and short rays, cut out
    n = 1024; Y, X = np.mgrid[0:n, 0:n]; x, y = (X-n/2+.5)/(n/2), (n/2-Y-.5)/(n/2); r, t = np.hypot(x, y), np.arctan2(y, x)+pi/2; w = (t/(2*pi)*rays) % 1; i = np.floor(t/(2*pi)*rays).astype(int) % 2; q = np.abs(w-.5)*2; D = .56; end = np.where(i == 0, .97, .82); ray = (end-r)/(end-D)-q          # > 0 inside a ray
    disc = D+.02-r; a = np.maximum(disc*8, np.where(r > D-.02, ray, -1)); alpha = sm(-.02, .03, a); h = np.where(r > D+.02, .55*np.clip(ray*2.2, 0, 1)*(1-.5*(q < .10)), 0)
    dome = np.sqrt(np.clip(1-(r/.30)**2, 0, 1)); rings = sum(np.exp(-((r-c)/.013)**2) for c in (.54, .47, .335)); beads = np.clip(1-np.hypot(((t/(2*pi)*36) % 1-.5)*2*pi*.405/36, r-.405)/.024, 0, 1)**.6; swirl = .5+.5*np.sin(8*t+14*np.log(np.maximum(r, .02))); inner = np.where(r < .30, .55*dome+.16*swirl*sm(.30, .24, r)*sm(.03, .08, r), 0)
    h = np.where(r <= D+.02, .5+.5*rings+.45*beads+inner, h)+.05*dents(n, 1500, seed, 22); c = metal(h, tone, seed+3, 6); im = np.dstack([c, alpha]); save(im, name+'.png')
sun('sun1', 24, (.86, .62, .25), 11); sun('sun2', 20, (.72, .38, .22), 31)
# --- furniture: light wood, striped cloth, painted jars, scrolls ----------------------------------------------------------------------------------
n = 512; Y, X = np.mgrid[0:n, 0:n]/n; a, b, c = noise(n, 1.6, 51), noise(n, 1.0, 52), noise(n, .3, 53)
k = np.fft.fftfreq(n)*n; KX, KY = np.meshgrid(k, k); f = 1/np.maximum(np.hypot(KX*14, KY), 1)**1.05; f[0, 0] = 0; g = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(54).normal(size=(n, n)))*f)); g /= g.std(); plank = np.abs(((Y*3) % 1)-.5) > .488
save((np.array([.66, .53, .37])*(1+.10*g+.05*a+.02*c)[..., None])*np.where(plank, .55, 1)[..., None], 'oak.jpg', quality=92)
weave = 1+.05*np.sin(2*pi*X*128)*np.sin(2*pi*Y*128)+.03*c+.04*a; s = (X*4) % 1; m = (sm(.0, .012, s)-sm(.46, .472, s))+(sm(.60, .612, s)-sm(.66, .672, s)); save((np.array([.87, .86, .81])*(1-m[..., None])+np.array([.48, .64, .76])*m[..., None])*weave[..., None], 'stripe.jpg', quality=92)
save(np.array([.80, .70, .50])*(1+.06*a+.04*b+.03*c)[..., None], 'parch.jpg', quality=92); save(np.array([.66, .38, .25])*(1+.06*a+.05*b+.04*c)[..., None], 'terra.jpg', quality=92)
save(np.array([.52, .22, .15])*(1+.05*a+.05*c)[..., None]+np.array([.07, .07, .0])*np.clip(a, 0, 1.5)[..., None], 'fruit.jpg', quality=90)
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n; T = 1-Y; A, B, C = noise(n, 1.6, 61), noise(n, 1.0, 62), noise(n, .4, 63)
KEY = np.array([[q == 'X' for q in r] for r in ('XXXXXX', 'X.....', 'X.XXX.', 'X.X.X.', 'X...X.', 'XXXXX.')])
def jar(name, ground, paint, second):          # one half around, T: 0 foot, 1 lip
    o = np.zeros((n, n), int); band = lambda t0, t1, v=1: np.where((T >= t0) & (T < t1), v, o)
    o = np.where((T < .20) & (np.abs((X*10) % 1-.5)*2 < 1-(T-.03)/.17), 1, o); o = band(0, .03); o = band(.225, .24); o = band(.25, .256, 2); o = band(.40, .412); o = band(.418, .424, 2)
    h = .085; t = (T-.435)/h; o = np.where((t >= 0) & (t < 1) & KEY[np.clip((t*6).astype(int), 0, 5), np.floor(X*9*6).astype(int) % 6], 1, o); o = band(.53, .542); o = band(.548, .553, 2)
    p = 1/7; x = ((X+p/2) % p-p/2)/p*2; y = (T-.62)/.052; r, w = np.hypot(x, y), np.arctan2(y, x); wave = np.where(r < 1, (r*1.5-w/(2*pi)-1) % 1 < .5, y < 0); o = np.where(np.abs(T-.62) < .06, wave*1, o); o = band(.56, .568); o = band(.69, .70); o = np.where((T > .72) & (T < .80) & (np.abs((X*16) % 1-.5)*2 < np.sqrt(np.clip(1-((T-.76)/.04)**2, 0, 1))*.8), 2, o); o = band(.82, .83); o = band(.90, 1)
    c = np.array([ground, paint, second])[o]*(1+.05*A+.05*B+.03*C)[..., None]; worn = sm(1.1, 2.0, B+.5*C)[..., None]*(o > 0)[..., None]*.7; c = c*(1-worn)+np.array(ground)*worn; d = sm(.2, 2.2, A)[..., None]*.3; save(c*(1-d)+np.array([.60, .52, .40])*d, name+'.jpg', quality=92)
jar('jar1', (.70, .43, .27), (.20, .16, .14), (.45, .24, .16)); jar('jar2', (.80, .75, .64), (.28, .40, .52), (.62, .42, .28))
# shelf full of scrolls: ends of rolls in a wooden frame, 150 x 130 units
w_, h_ = 1200, 1040; Y, X = np.mgrid[0:h_, 0:w_].astype(float); pic = np.ones((h_, w_, 3))*np.array([.24, .18, .125]); R = np.random.default_rng(7); cw, ch = w_/5, h_/4
for i in range(5):
    for j in range(4):
        x0, y1 = i*cw+16, (j+1)*ch-14; rows = R.integers(3, 6)
        for q in range(rows):
            for p in range(5-q % 2):
                if R.random() < (.05 if q < 2 else .30): continue
                r = R.uniform(18.5, 21); cx, cy = x0+20+(q % 2)*20.5+p*41.5+R.uniform(-1.5, 1.5), y1-20-q*36+R.uniform(-1, 1)
                if cx > x0+cw-40: continue
                ys, xs = slice(int(cy-23), int(cy+24)), slice(int(cx-23), int(cx+24)); dx, dy = X[ys, xs]-cx, Y[ys, xs]-cy; d = np.hypot(dx, dy); t = np.arctan2(dy, dx); spiral = .5+.5*np.cos(d*1.9-t); tone = np.array([.82, .72, .52])*R.uniform(.72, 1.05)*np.array([1, R.uniform(.95, 1.02), R.uniform(.85, 1.05)]); col = tone*(.62+.38*spiral)[..., None]*(1-.28*(dy/r))[..., None]; col = np.where((d < 3.2)[..., None], np.array([.30, .20, .12]), col); m = sm(r, r-1.6, d)[..., None]; pic[ys, xs] = pic[ys, xs]*(1-m)+col*m
shade = np.clip(((Y % ch)/ch)*1.3+.35, .4, 1); pic *= shade[..., None]; oak = np.asarray(Image.open(TX+'/oak.jpg').resize((w_, h_)), float)/255; fr = ((X % cw) < 12) | ((X % cw) > cw-12) | ((Y % ch) < 12) | ((Y % ch) > ch-12); pic = np.where(fr[..., None], oak*np.where((Y % ch) > ch-12, 1.05, .82)[..., None], pic); Image.fromarray((np.clip(pic, 0, 1)*255).astype('uint8')).resize((1024, 1024), Image.LANCZOS).save(TX+'/scrolls.jpg', quality=92)
# an open scroll: columns of signs nobody can read
w_, h_ = 1024, 512; q = np.asarray(Image.open(TX+'/parch.jpg').resize((w_, h_)), float)/255; ink = np.zeros((h_, w_))
for col_ in range(5):
    for row in range(17):
        x, y = 40+col_*196, 40+row*26; end = x+R.uniform(120, 164)
        while x < end:
            for _ in range(R.integers(1, 4)): x0, y0 = x+R.uniform(0, 7), y+R.uniform(0, 12); an = R.choice((0, pi/2, pi/4, -pi/4)); [ink.__setitem__((int(y0+u*np.sin(an)), int(min(w_-2, x0+u*np.cos(an)))), 1) for u in np.linspace(-6, 6, 26)]
            x += R.uniform(12, 17)
ink = np.clip(nd.gaussian_filter(ink, .8)*2, 0, .85)[..., None]; save(q*1.08*(1-ink)+np.array([.20, .14, .10])*ink, 'scroll_open.jpg', quality=92)
