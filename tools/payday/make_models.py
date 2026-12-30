"""Models and pictures for the rich place of payday: broken ship, debris, trees, flowers, lawn, tiles, skid marks. Everything drawn and computed here.
Usage: tools/venv/bin/python tools/payday/make_models.py (after make_art.py)"""
import os, sys, math, struct, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']; from gtlib import Mesh, sm
B = HERE+'/../../game/base'; MD = B+'/models/pd'; TX = B+'/textures/pd'; os.makedirs(MD, exist_ok=True); PI = math.pi
def noise(n, power, seed, sx=1, sy=1):
    k = np.fft.fftfreq(n)*n; KX, KY = np.meshgrid(k*sx, k*sy); K = np.hypot(KX, KY); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); w = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (w-w.mean())/w.std()
def img(a, p): a = (np.clip(a, 0, 1)*255).astype('uint8'); Image.fromarray(a, 'RGBA' if a.shape[2] == 4 else 'RGB').save(p, **({} if p.endswith('png') else dict(quality=93)))
def out(m, name):          # gtlib writes the two angles of the normals the wrong way round: turned here, and the pictures lie in models/pd
    p = MD+'/%s.md3' % name; print(name, m.md3(p)); d = bytearray(open(p, 'rb').read().replace(b'models/map_objects/gt/', b'models/pd/'+b'\0'*0+b''.ljust(0)) if False else open(p, 'rb').read()); ns = struct.unpack_from('<i', d, 84)[0]; o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(ns):
        nv = struct.unpack_from('<i', d, o+80)[0]; osh, ox, oe = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104)); s = bytes(d[o+osh:o+osh+64]).split(b'\0')[0].replace(b'models/map_objects/gt/', b'models/pd/'); d[o+osh:o+osh+64] = s.ljust(64, b'\0')
        a = np.frombuffer(d, 'u1', nv*8, o+ox).reshape(nv, 8).copy(); a[:, [6, 7]] = a[:, [7, 6]]; d[o+ox:o+ox+nv*8] = a.tobytes(); o += oe
    open(p, 'wb').write(d)
# --- ground ------------------------------------------------------------------------------------------------
n = 1024; g = noise(n, .9, 3); g2 = noise(n, 1.7, 4); b = noise(n, .35, 5); img((np.array([.150, .270, .085])*(1+.13*g+.10*g2+.20*b)[..., None]+np.clip(b-1.2, 0, 2)[..., None]*np.array([.05, .07, .02])), TX+'/lawn.jpg')
y, x = np.mgrid[0:n, 0:n]/n*8; c = ((x.astype(int)+y.astype(int)) % 2); e = np.minimum(np.minimum(x % 1, 1-x % 1), np.minimum(y % 1, 1-y % 1)); w = np.asarray(Image.open(TX+'/marble.jpg'), float)/255; k = np.asarray(Image.open(TX+'/marble_grey.jpg').resize((n, n)), float)/255; t = np.where(c[..., None] == 1, w*.92, k*1.12); t *= (1-.45*np.exp(-(e/.018)**2))[..., None]*(1+.05*np.random.default_rng(2).normal(size=(8, 8))[(y.astype(int)), (x.astype(int))])[..., None]; img(t, TX+'/tiles.jpg')
w = noise(512, 1.3, 8); w2 = noise(512, .7, 9); img(np.array([.27, .185, .115])*(1+.22*w+.14*w2)[..., None], TX+'/earth.jpg')
img(np.array([.33, .56, .47])*(1+.12*noise(512, 1.4, 17, 1, .25)+.06*noise(512, .8, 18))[..., None], TX+'/copper.jpg'); img(np.array([.50, .52, .54])*(1+.05*noise(512, .8, 19, .1, 3))[..., None], TX+'/steel.jpg')
# marks of the slide: multiplied, white is nothing. Three broad tracks with scratches along them
n = 512; X = np.linspace(-1, 1, n)[None, :]; L = noise(n, 1.0, 30, .05, 1).T if False else nd.zoom(np.random.default_rng(30).normal(size=(4, n)), (n/4, 1), order=1); s = sum(a*np.exp(-np.abs((X-c)/w)**3) for c, w, a in ((-.62, .13, .75), (.62, .13, .75), (.04, .26, .55))); s = s*(.72+.22*np.clip(L, -1.5, 1.5))+.5*np.clip(L-1.6, 0, 1)*(np.abs(X) < .8); s = np.clip(s*(1+.25*noise(n, 1.5, 31)), 0, .88); img(1-s[..., None]*np.array([.92, .95, 1]), TX+'/skid.jpg')
y, x = np.mgrid[0:n, 0:n]/n*2-1; r = np.hypot(x, y)+.16*noise(n, 1.6, 32)+.05*noise(n, .9, 33); a = (1-sm(.25, .92, r))*.93; img(1-a[..., None]*np.array([.95, .97, 1]), TX+'/scorch.jpg')
f = noise(n, 1.3, 34); a = (1-sm(.55, .93, np.abs(x)+.11*f)); d = np.array([.21, .145, .09])*(1+.35*noise(n, 1.0, 35)+.35*np.cos(x*5))[..., None]; img(np.dstack([d, a]), TX+'/furrow.png')
# a big gold coin for the bank
n = 512; y, x = np.mgrid[0:n, 0:n]/n*2-1; r = np.hypot(x, y); h = .5*np.exp(-((r-.90)/.045)**2)+.35*(np.abs(r-.74) < .015)+.6*((np.abs(x) < .09) & (r < .54))+.6*((np.abs(np.abs(x)-.30) < .06) & (np.abs(y) < .34)); h = nd.gaussian_filter(h, 4); gy, gx = np.gradient(h); l = 1+12*(-gx-gy)+.03*noise(n, 1.2, 40); img(np.dstack([np.array([.93, .68, .20])*l[..., None], (r < .975).astype(float)]), TX+'/coin.png')
# --- plants ------------------------------------------------------------------------------------------------
def leaves(path, seed, n=256, k=4, N=430, col=((38, 66, 22), (92, 128, 48))):
    r = np.random.default_rng(seed); im = Image.new('RGBA', (n*k, n*k), (50, 78, 30, 0)); d = ImageDraw.Draw(im)
    for i in range(N):
        a, q = r.uniform(0, 2*PI), n*k*.46*math.sqrt(r.uniform(0, 1))*r.uniform(.75, 1); cx, cy, t, l = n*k/2+q*math.cos(a), n*k/2+q*math.sin(a), r.uniform(0, 2*PI), r.uniform(9, 15)*k; u = r.uniform(0, 1)*(.35+.65*i/N); c = tuple(int(p+(q_-p)*u) for p, q_ in zip(*col))
        d.polygon([(cx+l*math.cos(t), cy+l*math.sin(t)), (cx+l*.36*math.cos(t+1.3), cy+l*.36*math.sin(t+1.3)), (cx-l*math.cos(t), cy-l*math.sin(t)), (cx+l*.36*math.cos(t-1.3), cy+l*.36*math.sin(t-1.3))], fill=c+(255,))
    im.resize((n, n), Image.LANCZOS).save(path)
leaves(MD+'/leaves.png', 1); w = noise(256, 1.2, 50, 4, .5); img(np.array([.34, .28, .21])*(1+.25*w)[..., None], MD+'/bark.jpg')
def bloom(path, cols, seed, n=256, k=4):
    r = np.random.default_rng(seed); im = Image.new('RGBA', (n*k, n*k), (52, 84, 34, 0)); d = ImageDraw.Draw(im); S = n*k
    for i in range(70): x0 = r.uniform(.05, .95)*S; x1 = x0+r.uniform(-.09, .09)*S; h = r.uniform(.25, .72)*S; g = r.uniform(.6, 1.2); d.line([(x0, S), ((x0+x1)/2, S-h*.6), (x1, S-h)], fill=(int(46*g), int(82*g), int(28*g), 255), width=int(2.6*k))
    for i in range(34):
        cx, cy, q = r.uniform(.07, .93)*S, S-r.uniform(.34, .90)*S, r.uniform(8, 13)*k; c = cols[r.integers(len(cols))]; g = r.uniform(.75, 1.1)
        for j in range(6): t = j*PI/3+r.uniform(0, .4); d.ellipse([cx+q*.62*math.cos(t)-q*.52, cy+q*.5*math.sin(t)-q*.46, cx+q*.62*math.cos(t)+q*.52, cy+q*.5*math.sin(t)+q*.46], fill=tuple(int(min(255, v*g*(.88+.05*j))) for v in c)+(255,))
        d.ellipse([cx-q*.3, cy-q*.28, cx+q*.3, cy+q*.28], fill=(214, 168, 58, 255))
    im.resize((n, n), Image.LANCZOS).save(path)
bloom(MD+'/fl_red.png', ((188, 26, 30), (206, 52, 40), (160, 18, 34)), 2); bloom(MD+'/fl_white.png', ((236, 232, 220), (222, 214, 196), (240, 226, 190)), 3); bloom(MD+'/fl_violet.png', ((116, 72, 160), (142, 96, 186), (92, 60, 140)), 4)
def card(m, t, c, u, v, N): c, u, v = map(np.array, (c, u, v)); m.add(t, [c-u-v, c+u-v, c+u+v, c-u+v], [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([N], 4, 0))
for name in ('red', 'white', 'violet'):
    r = np.random.default_rng(len(name)); m = Mesh()
    for i in range(16): a = r.uniform(0, PI); s = r.uniform(15, 19); h = r.uniform(12, 16); card(m, 'fl_'+name, (r.uniform(-22, 22), r.uniform(-22, 22), h-1), (s*math.cos(a), s*math.sin(a), 0), (r.uniform(-2, 2), r.uniform(-2, 2), h), (0, 0, 1))
    out(m, 'fl_'+name)
for k in range(2):
    r = np.random.default_rng(20+k); m = Mesh(); H = 150+20*k; m.tube('bark', [(0, 0, -6), (3, 2, H*.4), (-3, 4, H*.8), (2, 0, H+40)], [13, 9, 7.5, 3], 12, 2, .02)
    for i in range(6): a = i*PI/3+r.uniform(-.3, .3); m.tube('bark', [(0, 0, H*.72+i*4), (28*math.cos(a), 28*math.sin(a), H+14), (62*math.cos(a), 62*math.sin(a), H+44+r.uniform(-12, 22))], [5, 3.6, 1.6], 8, 1, .02, 8)
    for i in range(150):
        z = 1-2*(i+.5)/150; a = i*2.39996; q = math.sqrt(1-z*z); N = np.array([q*math.cos(a), q*math.sin(a), z]); f = r.uniform(.72, 1.02); c = np.array([0, 0, H+58])+N*np.array([98, 98, 74])*f*(1+.10*math.sin(3*a+k)); t = np.cross(N, r.normal(size=3)); t /= np.linalg.norm(t); v = np.cross(N, t)+N*r.uniform(-.5, .5); s = r.uniform(27, 38); nn = N*np.array([1, 1, 1.2])+np.array([0, 0, .25]); card(m, 'leaves', c, t*s, v*s, nn/np.linalg.norm(nn))
    out(m, 'tree%d' % (k+1))
# --- the ship: the front half of a small transport, torn open behind ----------------------------------------------
n = 1024; rr = np.random.default_rng(7); a = np.zeros((n, n))+.52; ln = np.zeros((n, n))          # u along the ship (0 torn end, 1 nose), v around it
def panels(x0, y0, x1, y1, d):
    if d == 0 or rr.random() < .12 and d < 4: q = rr.uniform(-.045, .045); a[y0:y1, x0:x1] += q; ln[y0:y0+2, x0:x1] = 1; ln[y0:y1, x0:x0+2] = 1; return
    if (x1-x0) > (y1-y0)*rr.uniform(.7, 1.6): m = int(x0+(x1-x0)*rr.uniform(.35, .65)); panels(x0, y0, m, y1, d-1); panels(m, y0, x1, y1, d-1)
    else: m = int(y0+(y1-y0)*rr.uniform(.35, .65)); panels(x0, y0, x1, m, d-1); panels(x0, m, x1, y1, d-1)
for i in range(8): panels(0, i*128, n, (i+1)*128, 5)
a = a*(1-.55*nd.gaussian_filter(ln, .6)); col = np.dstack([a, a*1.01, a*1.04]); ey, ex = np.mgrid[0:n, 0:n]/n
col *= (1+.05*noise(n, 1.5, 60)+.07*nd.zoom(np.random.default_rng(61).normal(size=(n//2, 6)), (2, n/6), order=1))[..., None]
burn = np.clip((1-sm(.02, .46, ex+.09*noise(n, 1.6, 62)+.03*noise(n, .9, 63)))*1.0, 0, 1)[..., None]; hull = col*(1-burn*.93)+np.array([.10, .055, .03])*burn*.25
for i in range(90):          # soot and holes blown forward
    cx, cy, q = rr.beta(1, 2.6)*n, rr.uniform(0, n), rr.uniform(4, 22); m = np.exp(-(((ex*n-cx)/(q*2.8))**2+((ey*n-cy)/q)**2)); hull *= (1-.7*m)[..., None]
SEC = [(1, .34), (1, .64), (.70, 1), (-.70, 1), (-1, .64), (-1, .34), (-.62, 0), (.62, 0)]; XS = [(-150, 118, 8, 152), (20, 118, 8, 152), (110, 104, 13, 140), (175, 76, 23, 110), (216, 42, 34, 80), (232, 24, 43, 66)]
def prof(x): q = np.array(XS, float); return [np.interp(x, q[:, 0], q[:, k]) for k in (1, 2, 3)]
def point(x, j, t, k=1.0):          # facet j, 0..1 along it
    w, z0, z1 = prof(x); (y0, h0), (y1, h1) = SEC[j], SEC[(j+1) % 8]; zc = (z0+z1)/2; y, h = y0+(y1-y0)*t, h0+(h1-h0)*t; return np.array([x, y*w*k, zc+(z0+(z1-z0)*h-zc)*k])
def tag(j, x0, x1, v0, v1, c):          # paint on facet j between x0 and x1
    u0, u1 = int((x0+150)/382*n), int((x1+150)/382*n); hull[int((j+v0)*128):int((j+v1)*128), u0:u1] = np.array(c)*(.8+.2*rr.random())
for v0 in (.10, .40, .70): tag(2, 116, 168, v0, v0+.22, (.03, .045, .06)); tag(2, 118, 122, v0+.02, v0+.20, (.35, .42, .48))
for j in (1, 3): tag(j, 118, 164, .25, .85, (.03, .045, .06))
for j in (0, 4): tag(j, -40, 180, .40, .56, (.36, .10, .07))
img(hull, MD+'/hull.jpg'); q = 1+.25*noise(512, 1.2, 70); y, x = np.mgrid[0:512, 0:512]; img(np.array([.125, .118, .112])*(q*(1-.5*((x % 64 < 3) | (y % 64 < 3))))[..., None]+np.clip(noise(512, 1.4, 71)-2.1, 0, 1)[..., None]*np.array([.75, .22, .04]), MD+'/inner.jpg')
J = np.random.default_rng(12); K = 5; edge = {}
for j in range(8):
    for k in range(K): edge[j*K+k] = max(0, 34+30*math.sin(j*1.7)+J.uniform(-34, 52))
def loft(m, tex, k, flip):
    for j in range(8):
        P, U, V = [], [], []
        for i in range(K+1):
            e = -150+edge[(j*K+i) % (8*K)]; xs = np.concatenate([np.linspace(e, 110, 7), [142, 175, 196, 216, 232]]); P.append([point(x, j, i/K, k) for x in xs]); U.append((xs+150)/382 if tex == 'hull' else xs/90); V.append(np.full(len(xs), (j+.01+.98*i/K)/8 if tex == 'hull' else i*.35))
        m.grid(tex, np.array(P), np.array(U), np.array(V), flip=flip, weld=True)
def bar(m, a, b, r, tex='inner'): m.tube(tex, [a, (np.array(a)+np.array(b))/2, b], r, 7, 1, .02, 5)
def bent(m, tex, c, u, v, n_, bend, seed, nu=7, nv=6, ucut=.3, uv=(0, 1, 0, 1)):          # torn, bent sheet, both sides
    r = np.random.default_rng(seed); c, u, v, n_ = (np.array(q, float) for q in (c, u, v, n_)); ja, jb = r.uniform(0, ucut, nv), r.uniform(0, ucut, nv); P = np.zeros((nv, nu, 3)); U = np.zeros((nv, nu)); V = np.zeros((nv, nu))
    for i in range(nv):
        for j in range(nu): s = -1+ja[i]+(2-ja[i]-jb[i])*j/(nu-1); t = -1+2*i/(nv-1); P[i, j] = c+u*s+v*t+n_*(bend*(s*s*.8+.35*t*s)+r.normal()*bend*.07); U[i, j] = uv[0]+(uv[1]-uv[0])*(s+1)/2; V[i, j] = uv[2]+(uv[3]-uv[2])*(t+1)/2
    m.grid(tex, P, U, V, weld=True); m.grid('inner', P-n_/np.linalg.norm(n_)*1.6, U, V, flip=True, weld=True)
m = Mesh(); loft(m, 'hull', 1, False); loft(m, 'inner', .945, True)
for j in range(8):          # the torn edge between both skins
    P = np.array([[point(-150+edge[(j*K+i) % (8*K)], j, i/K, k) for i in range(K+1)] for k in (1, .945)]); m.grid('inner', P, np.tile(np.arange(K+1)*.3, (2, 1)), np.array([[0]*(K+1), [.1]*(K+1)]), weld=False)
tip = np.array([point(232, j, 0) for j in range(8)]); m.add('hull', np.vstack([tip, tip.mean(0)[None]+(3, 0, 0)]), np.tile([(.96, .5)], (9, 1)), [(j, (j+1) % 8, 8) for j in range(8)], weld=False)
for x in (-96, -48, 2):          # ribs
    for j in range(8): bar(m, point(x, j, 0, .90), point(x, j, 1, .90), 4.2)
for j, l, dz in ((1, 72, 14), (2, 95, -22), (3, 60, 26), (4, 88, -6), (5, 50, -14), (0, 64, 8)): p = point(-90, j, .3, .92); bar(m, p, p+np.array([-l, J.uniform(-16, 16), dz]), 3.2)
m.add('inner', [(-120, -96, 40), (60, -96, 40), (60, 96, 40), (-120, 96, 40)], [(0, 0), (3, 0), (3, 3), (0, 3)], [(0, 1, 2), (0, 2, 3)], weld=False); m.add('inner', [(60, -100, 12), (60, 100, 12), (60, 100, 146), (60, -100, 146)], [(0, 0), (3, 0), (3, 2), (0, 2)], [(0, 1, 2), (0, 2, 3)], weld=False)
def wing(m, side_, rise, length, seed):          # a thick plate that ends torn
    r = np.random.default_rng(seed); cs, sn = math.cos(rise), math.sin(rise); N = 7; P = []
    for i in range(N+1):
        t = i/N; y = 104+length*t*cs; z = 66+length*t*sn; x0, x1 = -20+60*t, 130-22*t
        if i == N: y += 0
        P.append([(x0, side_*y, z), (x0+12, side_*(y-5*sn), z+5*cs), (x1-26, side_*(y-5*sn), z+5*cs), (x1, side_*y, z), (x1-26, side_*(y+5*sn), z-5*cs), (x0+12, side_*(y+5*sn), z-5*cs), (x0, side_*y, z)])
    P = np.array(P, float); P[-1] += r.uniform(-26, 26, P[-1].shape)*np.array([.3, 1, .4]); U = np.tile(np.array([.30, .34, .66, .70, .66, .34, .30]), (N+1, 1)); V = np.repeat(np.linspace(.02, .23, N+1)[:, None], 7, 1); m.grid('hull', P, U, V, flip=side_ > 0, weld=False); c = P[-1].mean(0); m.add('inner', np.vstack([P[-1], c[None]]), np.random.default_rng(1).uniform(0, 1, (8, 2)), [(i, i+1, 7) for i in range(6)], weld=False)
wing(m, 1, .10, 150, 3); wing(m, -1, .95, 120, 4)
bar(m, (90, 40, 130), (62, 46, 196), 1.6); bar(m, (92, 30, 130), (78, 34, 176), 1.2); out(m, 'ship')
# --- pieces -------------------------------------------------------------------------------------------------------------
for i, (a, b, c_, uv) in enumerate(((62, 44, 16, (0, .4, .02, .12)), (38, 52, 22, (.1, .4, .15, .24)), (84, 34, 30, (.05, .5, .52, .62)), (24, 20, 7, (.05, .2, .4, .5)))): m = Mesh(); bent(m, 'hull', (0, 0, 0), (a, 0, 0), (0, b, 0), (0, 0, 1), c_, 40+i, uv=uv); [bar(m, (-a*.7, b*q, c_*.3), (a*.8, b*q*.8, c_*.45), 2.2) for q in (-.5, .5)] if i < 3 else 0; out(m, 'plate%d' % (i+1))
m = Mesh(); th = np.linspace(0, 2*PI, 21)          # an engine, lying on its side
def turn(tex, prof_, flip=False, vs=1): P = np.array([[(x, r_*math.cos(t), r_*math.sin(t)) for t in th] for x, r_ in prof_]); m.grid(tex, P, *np.meshgrid(np.linspace(0, 1, 21), np.linspace(.05, .5, len(prof_))), flip=flip)
turn('hull', [(-78, 47), (-74, 52), (-30, 50), (-28, 42), (20, 42), (22, 47), (58, 45), (62, 38)]); turn('inner', [(-78, 47), (-40, 30), (-38, 0.5)], True); turn('inner', [(62, 38), (50, 20), (66, 1)])
for i in range(8): t = i*PI/4; bar(m, (-26, 45*math.cos(t), 45*math.sin(t)), (20, 45*math.cos(t+.25), 45*math.sin(t+.25)), 3)
for i in range(5): t = i*1.3; bar(m, (58, 26*math.cos(t), 26*math.sin(t)), (92+J.uniform(-8, 26), 38*math.cos(t+.5), 38*math.sin(t+.5)), 2.4)
out(m, 'engine')
m = Mesh(); bent(m, 'hull', (0, 0, 78), (52, 0, 14), (-26, 0, 92), (0, 1, 0), 12, 77, 7, 8, .25, uv=(.45, .85, .77, .98)); [bar(m, (-40+q*26, 2, 8), (-62+q*26, 4, 150), 2.4) for q in range(4)]; out(m, 'fin')
m = Mesh()
for i in range(7): t = -.9+i*.36; bar(m, (0, 92*math.sin(t), 92-92*math.cos(t)*.0+(-92*math.cos(t))+92), (0, 92*math.sin(t+.36), 92-92*math.cos(t+.36)+0), 4.5) if i < 6 else 0
out(m, 'rib')
