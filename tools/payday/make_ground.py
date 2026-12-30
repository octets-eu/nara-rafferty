"""Ground of payday2 in one picture: dry grass that thins out into sand, streets shown only by the density of pebbles (user, 2026-12-30), and the same pebbles as a strip for the streets out into the desert.
Usage: tools/venv/bin/python tools/payday/make_ground.py (after make_art.py)"""
import os, sys, math, struct, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh, sm
B = HERE+'/../../game/base'; TX = B+'/textures/pd'; MD = B+'/models/pd'
def noise(n, power, seed):          # seamless
    k = np.fft.fftfreq(n)*n; K = np.hypot(*np.meshgrid(k, k)); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); w = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (w-w.mean())/w.std()
load = lambda p, s: np.asarray(Image.open(p).convert('RGB').resize((s, s), Image.LANCZOS), float)/255
P = load(HERE+'/../giants/sources/textures/pebble_ground_01_d.jpg', 512); P = np.clip((P/P.mean())**1.25*np.array([.62, .59, .53]), 0, 1)          # Poly Haven, CC0; 512 pixels are 375 units
l = nd.gaussian_filter(P.mean(2), .7, mode='wrap'); l = l/nd.gaussian_filter(l, 14, mode='wrap'); rank = np.empty(l.size); rank[np.argsort(l.ravel())] = np.linspace(0, 1, l.size); rank = rank.reshape(l.shape)          # how much a point is stone: with little density only the brightest stones stay
def stones(D, reps): q = np.tile(rank, (reps, reps)); return sm(-.10, .10, q-(1-D))*sm(0, .06, D)          # alpha for a density 0..1
STREETS = (0, 180, 239, 301); CORE, SOFT = 60, 235          # as in make_payday2.py; half the width with full density, where it ends
def profile(off, wob): return .93*(1-sm(CORE, SOFT, np.abs(off)+wob))
# --- the place: 3072 x 3072 units on 4096 pixels, the middle of the world in the corner of the picture ----------------------------------
N, U = 4096, .75; big = lambda s, w, seed: np.tile(noise(s, w, seed), (N//s, N//s)); i = np.arange(N); X = ((i+N//2) % N-N//2+.5)*U; X, Y = np.meshgrid(X, -X); r = np.hypot(X, Y)
n1, n2, n3 = noise(N, 1.6, 71), noise(N, 1.0, 72), noise(N, .5, 73)
S = load(B+'/textures/dv/sand.jpg', 1024); s_ = 1.1; col = np.dstack([nd.map_coordinates(S[..., c], [(-Y/s_) % 1024, (X/s_) % 1024], order=1, mode='grid-wrap') for c in range(3)])          # lies exactly on the sand around it
G = np.tile(load(TX+'/lawn_dry.jpg', 1024), (4, 4, 1)); off = np.full((N, N), 1e9)
for a in STREETS: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); along = X*c+Y*s; off = np.where(along > 0, np.minimum(off, np.abs(-X*s+Y*c)), off)
mouth = (1-sm(70, 330, off+40*n1))*sm(560, 1000, r+60*n1)          # the grass gives way where a street comes in
g = 1-sm(-.55, .75, (r-985)/105+.75*n1+.35*n2+.12*n3+2.0*mouth); g = g*(1-.25*sm(.6, 1.6, n2)); col = col*(1-g[..., None])+G*g[..., None]
D = profile(off, 34*n1+16*n2)*sm(720, 1180, r+70*n1); D = np.maximum(D, (.30+.12*n2)*sm(930, 1060, r+60*n1)); D = np.clip(np.maximum(D, .035+.03*n1), 0, .95); a = stones(D, 8)[..., None]*.94; col = col*(1-a)+np.tile(P, (8, 8, 1))*a
Image.fromarray((np.clip(col, 0, 1)*255).astype('uint8')).save(TX+'/ground2.jpg', quality=93)
# --- a piece of street: 750 x 750 units on 1024 pixels, can be repeated along its length ---------------------------------------------------
n = 1024; y = ((np.arange(n)+.5)/n-.5)*750; Yo = np.repeat(y[:, None], n, 1); a = stones(np.clip(profile(Yo, 34*noise(n, 1.4, 81)+16*noise(n, .9, 82)), 0, .95), 2)*.94*(1-sm(330, 368, np.abs(Yo)))
ramp = sm(.02, .42, np.linspace(0, 1, n)[None, :]+.05*noise(n, 1.3, 83))          # the first piece fades in over the painted ground
for name, al, length in (('street', a, 1500), ('street0', a*ramp, 750)):
    Image.fromarray((np.clip(np.dstack([np.tile(P, (2, 2, 1)), al]), 0, 1)*255).astype('uint8'), 'RGBA').save(MD+'/%s.png' % name)
    q, m = .3, Mesh(); x, w = np.linspace(0, length, length//50+1), np.linspace(-375, 375, 15); XX, YY = np.meshgrid(x, w); m.grid(name, np.dstack([XX*q, YY*q, XX*0]), np.clip(XX/750, .002, .998) if length == 750 else XX/750, .5-YY/750); f = MD+'/%s.md3' % name; print(m.md3(f)); d = bytearray(open(f, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]): osh, ox, oe, nv = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104, 80)); d[o+osh:o+osh+64] = ('models/pd/'+name).encode().ljust(64, b'\0'); [struct.pack_into('<H', d, o+ox+8*j+6, 0) for j in range(nv)]; o += oe
    open(f, 'wb').write(d)
