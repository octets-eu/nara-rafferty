"""Pictures and sounds of the marble town (work name payday): marble, dark grey paving, cloth, leaves, water, sky, coins and their clinking. All computed here, paving, wood and cloth from the CC0 sources in tools/texture-sources.
Usage: tools/venv/bin/python tools/payday/make_art.py"""
import os, sys, math, wave, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/../../game/base'; TX = B+'/textures/pd'; SRC = HERE+'/../texture-sources/src_%s_%s.jpg'
for d in (TX+'/env', B+'/gfx/pd', B+'/sound/pd'): os.makedirs(d, exist_ok=True)
def save(a, n, q=93): Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(TX+'/'+n, quality=q)
def load(n, k, s=1024, m='RGB'): return np.asarray(Image.open(SRC % (n, k)).convert(m).resize((s, s), Image.LANCZOS), float)/255
def noise(n, power, seed, sx=1, sy=1):          # seamless clouds
    k = np.fft.fftfreq(n)*n; KX, KY = np.meshgrid(k*sx, k*sy); K = np.hypot(KX, KY); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); w = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (w-w.mean())/w.std()
# --- marble ---------------------------------------------------------------------------------------------
def marble(n, base, vein, seed, amount=.55):
    a, b, c = noise(n, 1.7, seed), noise(n, 1.5, seed+1, 1, 1.6), noise(n, .9, seed+2); y, x = np.mgrid[0:n, 0:n]/n
    v = np.exp(-(np.abs(a+.35*b)/.10)**1.1)*np.clip(.55+.5*b, 0, 1)+.45*np.exp(-(np.abs(b-.5*a+.4)/.05)**1.1); v = np.clip(v*amount+.05*np.clip(a, -1, 2), 0, 1)[..., None]
    return (np.array(base)*(1-v)+np.array(vein)*v)*(1+.035*a+.018*c)[..., None]
def joints(p, rows, cols, depth, w=2.2, seed=1):          # blocks with thin joints, every block a little different
    n = len(p); r = np.random.default_rng(seed); o = p.copy(); y, x = np.mgrid[0:n, 0:n]; h = n/rows
    for i in range(rows):
        off = (i % 2)*n/cols/2; col = ((x-off) % n)//(n/cols); m = (y//h).astype(int) == i; tone = r.uniform(.90, 1.04, cols); sh = r.integers(0, n, (cols, 2))
        for c in range(cols): q = m & (col == c); o[q] = np.roll(p, sh[c], (0, 1))[q]*tone[c]
        dx = (x-off) % (n/cols); dx = np.minimum(dx, n/cols-dx); dy = y % h; dy = np.minimum(dy, h-dy); d = np.minimum(dx, dy); e = (np.exp(-(d/w)**2)*depth)[..., None]; o = np.where(m[..., None], o*(1-e), o)
    return o
white = marble(1024, (.86, .85, .82), (.50, .51, .53), 5); save(white, 'marble.jpg'); save(joints(white, 4, 2, .5), 'marble_wall.jpg'); save(marble(512, (.56, .565, .575), (.34, .35, .37), 9), 'marble_grey.jpg')
# --- paving, dark grey --------------------------------------------------------------------------------------
d, ao, nr = load('cobble', 'd'), load('cobble', 'a', m='L')[..., None], load('cobble', 'n'); l = (d.mean(2, keepdims=True)*(.25+.75*ao))*(1+.55*((nr[..., :1]-.5)+(nr[..., 1:2]-.5))); l = l/l.mean(); save(np.clip(1+(l-1)*1.05, .12, 1.9)*np.array([.262, .270, .285])*(1+.05*noise(1024, 1.6, 3))[..., None], 'paving.jpg')
# --- wood, cloth, leaves --------------------------------------------------------------------------------------
d, ao = load('wood', 'd') if os.path.exists(SRC % ('wood', 'd')) else load('planks', 'd'), 1; l = d.mean(2, keepdims=True); l = l/l.mean(); save(np.clip(1+(l-1)*.9, .2, 1.8)*np.array([.40, .255, .15]), 'wood.jpg')
lin = load('linen', 'd', 512).mean(2, keepdims=True)*load('linen', 'a', 512, 'L')[..., None]; lin = lin/lin.mean(); f = (1+.07*noise(512, 1.6, 4))[..., None]
for n, c, e in (('cloth_red', (.62, .10, .075), (.80, .62, .28)), ('cloth_green', (.10, .36, .20), (.84, .80, .66))):
    a = np.broadcast_to(np.array(c), (512, 512, 3)).copy(); u = np.arange(512)/512; a[:, (u > .045) & (u < .075) | (u > .925) & (u < .955)] = e; save(a*lin*f, n+'.jpg')          # a plain cloth with a thin border
r = np.random.default_rng(6); n = 256; a = np.zeros((n, n, 3))+(.08, .14, .055)
for i in range(5200):
    x, y, t, L = r.integers(0, n), r.integers(0, n), r.uniform(-.5, .5), r.integers(5, 11); c = np.array([.25, .40, .14])*r.uniform(.45, 1.35)*(.5+.5*i/5200)
    for k in range(L): a[int(y-k*math.cos(t)) % n, int(x+k*math.sin(t)) % n] = c
save(a, 'leaf.jpg')
save((np.array([.23, .235, .25])*(1+.22*noise(512, 1.3, 31)+.05*noise(512, .5, 32))[..., None]), 'iron.jpg')
h_ = noise(512, 1.5, 41); h2 = noise(512, .7, 42); t_ = np.clip(.5+.45*h_+.25*h2, 0, 1)[..., None]; save((np.array([.50, .44, .30])*(1-t_)+np.array([.26, .33, .17])*t_)*(1+.10*h2)[..., None], 'hill.jpg')
# --- dry grass, sand shows through (hot climate, wish of the user, 2026-12-30) ----------------------------------------------------
g1, g2, g3 = noise(1024, 1.35, 51), noise(1024, .55, 52), noise(1024, .15, 53); k_ = np.clip(.5+.75*g1+.30*g2, 0, 1)[..., None]; b_ = np.clip(.5+.6*noise(1024, 1.5, 54)+.2*g2, 0, 1)[..., None]; gr = np.array([.52, .53, .31])*(1-b_)+np.array([.62, .55, .34])*b_
save((np.array([.80, .70, .52])*(1-k_)+gr*k_)*(1+.05*g3+.05*g2)[..., None], 'lawn_dry.jpg')
fl_ = marble(1024, (.80, .775, .72), (.62, .60, .56), 15, .35); save(joints(fl_, 4, 4, .28, 1.8, 3), 'marble_floor.jpg')          # calm slabs for floors
lv = Image.open(B+'/models/pd/leaves.png').convert('RGBA'); a_ = np.asarray(lv, float)/255; l_ = a_[..., :3].mean(2, keepdims=True); l_ = l_/max(l_[a_[..., 3] > .5].mean(), .01); Image.fromarray((np.clip(np.dstack([l_*np.array([.47, .485, .37]), a_[..., 3]]), 0, 1)*255).astype('uint8'), 'RGBA').save(B+'/models/pd/leaves_dry.png')          # olive grey
# --- water ------------------------------------------------------------------------------------------------------
w = noise(256, 1.4, 12); s = np.clip(1-np.abs(w)*1.6, 0, 1)**3; Image.fromarray((np.clip(np.dstack([.30+.5*s, .52+.42*s, .56+.42*s, .50+.35*s]), 0, 1)*255).astype('uint8'), 'RGBA').save(TX+'/water.png')
w = noise(256, 1.2, 14, 5, .6); x = np.linspace(-1, 1, 256); Image.fromarray((np.clip(np.dstack([.80+.12*w, .90+.08*w, .94+.06*w, (.38+.30*w)*np.clip(1.5-1.5*np.abs(x)[None, :], 0, 1)]), 0, 1)*255).astype('uint8'), 'RGBA').save(TX+'/stream.png')
# --- sky: deep blue, a few small clouds ------------------------------------------------------------------------------
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); N0 = noise(1024, 1.75, 21); N1 = noise(1024, 1.2, 22)
def smp(P, u, v): return nd.map_coordinates(P, [(v*1024) % 1024, (u*1024) % 1024], order=1, mode='grid-wrap')
n = 1024; t = (np.arange(n)+.5)/n*2-1; A, C = np.meshgrid(t, t); o = np.ones_like(A); SUN = np.array([math.cos(math.radians(222))*math.cos(math.radians(58)), math.sin(math.radians(222))*math.cos(math.radians(58)), math.sin(math.radians(58))])
for f, D in dict(rt=(o, -A, -C), lf=(-o, A, -C), bk=(A, o, -C), ft=(-A, -o, -C), up=(C, -A, o), dn=(-C, -A, -o)).items():
    D = np.dstack(D); D /= np.linalg.norm(D, axis=2, keepdims=True); z = np.maximum(D[..., 2], 0); k = sm(0, .75, z)[..., None]**.7; c = np.array([.74, .83, .90])*(1-k)+np.array([.16, .37, .70])*k
    q = 1/(z+.16); u, v = D[..., 0]*q*.10+.3, D[..., 1]*q*.10+.6; a = smp(N0, u, v)+.35*smp(N1, u*2.3, v*2.3); m = (sm(1.05, 2.1, a)*sm(.03, .20, z)*.85)[..., None]; c = c*(1-m)+np.array([.97, .97, .96])*m
    s = np.clip(D@SUN, 0, 1); c = c+(s**12*.16+s**90*.35+np.clip((s-.99955)*9000, 0, 1))[..., None]*np.array([1, .96, .86]); save(c, 'env/day_%s.jpg' % f, 94)
# the sky of payday2 (user, 2026-12-30): two suns of different colours, very few clouds. Direction and height as in pd.shader (sky2)
def way(a, h): a, h = math.radians(a), math.radians(h); return np.array([math.cos(a)*math.cos(h), math.sin(a)*math.cos(h), math.sin(h)])
TWO = ((way(256, 34), 1.9, (1, .97, .88), .30), (way(76, 22), 1.25, (1, .62, .34), .34))          # direction, radius in degrees, colour, strength of the glow
for f, D in dict(rt=(o, -A, -C), lf=(-o, A, -C), bk=(A, o, -C), ft=(-A, -o, -C), up=(C, -A, o), dn=(-C, -A, -o)).items():
    D = np.dstack(D); D /= np.linalg.norm(D, axis=2, keepdims=True); z = np.maximum(D[..., 2], 0); k = sm(0, .75, z)[..., None]**.7; c = np.array([.80, .84, .86])*(1-k)+np.array([.24, .45, .72])*k
    q = 1/(z+.16); u, v = D[..., 0]*q*.10+.3, D[..., 1]*q*.10+.6; a = smp(N0, u, v)+.35*smp(N1, u*2.3, v*2.3); m = (sm(1.85, 2.8, a)*sm(.03, .20, z)*.7)[..., None]; c = c*(1-m)+np.array([.98, .97, .95])*m
    for S_, r_, col_, g_ in TWO:
        t_ = np.degrees(np.arccos(np.clip(D@S_, -1, 1))); c = c+((np.exp(-t_/16)*.45+np.exp(-t_/3.5))*g_)[..., None]*np.array(col_); d_ = np.clip((r_-t_)/.14+.5, 0, 1)[..., None]; c = c*(1-d_)+np.clip(np.array(col_)*1.08, 0, 1)*d_
    save(c, 'env/two_%s.jpg' % f, 94)
# --- coins: gold, silver, copper and a bar in one picture of 256 x 256, each in its own quarter; the lower right corner of every quarter is the colour of its edge --------------
def coin(rgb, seed, mark):
    n = 512; y, x = np.mgrid[0:n, 0:n]/n*2-1; r = np.hypot(x, y); h = .5*np.exp(-((r-.88)/.05)**2)+.35*(np.abs(r-.70) < .02)
    if mark == 0: h += .6*((np.abs(x) < .09) & (r < .5))+.6*((np.abs(np.abs(x)-.30) < .06) & (np.abs(y) < .32))          # own signs, not those of the films
    if mark == 1: h += .6*(np.abs(np.abs(x)+np.abs(y)-.42) < .07)+.6*(r < .10)
    if mark == 2: h += .6*sum(np.exp(-((x-.36*math.cos(k*2.094+.5))**2+(y-.36*math.sin(k*2.094+.5))**2)/.012) for k in range(3))
    h = nd.gaussian_filter(h, 4); gy, gx = np.gradient(h); l = 1+13*(-gx-gy)+.05*noise(n, 1, seed); return np.asarray(Image.fromarray((np.clip(np.array(rgb)*l[..., None], 0, 1)*255).astype('uint8')).resize((128, 128), Image.LANCZOS))
def bar(rgb): n = 512; y, x = np.mgrid[0:n, 0:n]/n*2-1; h = nd.gaussian_filter(((np.maximum(abs(x), abs(y)) < .86)*.6+(np.abs(np.maximum(abs(x), abs(y))-.55) < .05)*.4), 5); gy, gx = np.gradient(h); return np.asarray(Image.fromarray((np.clip(np.array(rgb)*(1+13*(-gx-gy))[..., None], 0, 1)*255).astype('uint8')).resize((128, 128), Image.LANCZOS))
Image.fromarray(np.vstack([np.hstack([coin((.94, .70, .22), 1, 0), coin((.78, .80, .82), 2, 1)]), np.hstack([coin((.86, .50, .28), 3, 2), bar((.96, .76, .30))])])).save(B+'/gfx/pd/coins.png')
n = 64; y, x = np.mgrid[0:n, 0:n]/(n-1)*2-1; g = np.exp(-(x**2+y**2)*9)+.55*np.exp(-np.abs(x)*26-y**2*5)+.55*np.exp(-np.abs(y)*26-x**2*5); g *= np.clip((1-np.hypot(x, y))*3, 0, 1); Image.fromarray((np.clip(g[..., None]*np.array([1, .93, .72]), 0, 1)*255).astype('uint8')).save(B+'/gfx/pd/glint.png')
# --- sounds ------------------------------------------------------------------------------------------------------------
SR = 22050; R = np.random.default_rng(4); T = lambda s: np.arange(int(s*SR))/SR
def put(x, name, peak): x = x/np.abs(x).max()*peak; f = wave.open(B+'/sound/pd/'+name+'.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype('<i2').tobytes()); f.close()
def clink(f0, L=.5):
    t = T(L); s = sum(a*np.sin(2*np.pi*f0*m*t+R.uniform(0, 6))*np.exp(-t*(7+4.5*j)) for j, (m, a) in enumerate(((1, 1), (1.47, .8), (2.09, .6), (2.56, .45), (3.1, .25)))); return s*np.minimum(t/.0008, 1)+.5*R.normal(size=len(t))*np.exp(-t*900)
def drop(f0):          # falls, jumps twice, comes to rest
    o = np.zeros(int(1.0*SR)); at, g = 0., 1.
    for k, gap in enumerate((.17, .10, .06, .035, .02, .01)): s = clink(f0*(1+.01*k), .45)*g; i = int(at*SR); o[i:i+len(s)] += s[:len(o)-i]; at += gap*R.uniform(.9, 1.1); g *= .58
    return o
FR = (2350, 2720, 3080, 3390, 2050, 2890)
for i, f in enumerate(FR): put(drop(f), 'coin%d' % (i+1), .55)
L = 8.0; o = np.zeros(int(L*SR)); K = [clink(f*R.uniform(.92, 1.1), .3) for f in FR*5]
for at in np.concatenate([L*R.beta(2.2, 3.0, 2300)]): i = int(at*SR); s = K[R.integers(len(K))]*R.uniform(.05, 1)**2; j = min(len(o), i+len(s)); o[i:j] += s[:j-i]
put(o, 'shower', .75)
t = T(.10); put(np.sin(2*np.pi*1650*t)*np.minimum(t/.004, 1)*np.exp(-t*25), 'beep', .5)
