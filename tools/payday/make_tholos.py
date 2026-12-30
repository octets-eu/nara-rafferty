"""The small round temple in the middle of the park (user, 2026-12-30, idea after a photo of a round temple with twelve columns and a flat dome). Everything drawn and shaped here.
Models: column3 (slim, fluted, leaves at the top), drum1-3 and capital (pieces of the two columns the ship knocked over). Pictures: frieze, cornice, dome, coffer.
Usage: tools/venv/bin/python tools/payday/make_tholos.py (after make_columns.py)"""
import os, sys, math, struct, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh
B = HERE+'/../../game/base'; MD, TX = B+'/models/pd', B+'/textures/pd'; PI = math.pi; H = 230; RB, RT = 17, 14.4
def put(m, P, out=None):          # faces look away from the axis (or along out); the picture column_old runs once around and once up
    P = np.asarray(P, float); n = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]); i = 0
    while np.linalg.norm(n) < 1e-6 and i < P.shape[0]-2: i += 1; n = np.cross(P[i, 1]-P[i, 0], P[i+1, 0]-P[i, 0])
    c = P[i:i+2, :2].mean((0, 1)); d = np.array([c[0], c[1], 0]) if out is None else np.asarray(out, float); a = np.arctan2(P[..., 1], P[..., 0]); a = np.where(a-a[0, 0] > PI, a-2*PI, np.where(a-a[0, 0] < -PI, a+2*PI, a))
    m.grid('column_old', P, a*30/128, 1-np.clip(P[..., 2]/H, 0, 1), flip=bool(n@d < 0), weld=False)
A = np.linspace(0, 2*PI, 25); T = np.array([0, .18, .5, .82, 1]); NF = 18
def lathe(m, pr, out=None): put(m, [[(r*math.cos(a), r*math.sin(a), z) for a in A] for r, z in pr], out)
Z0, Z1 = 13, H-34          # shaft
rad = lambda z: RB+(RT-RB)*((z-Z0)/(Z1-Z0))**1.3
def shaft(m, z0, z1, k, jag=None):
    J = np.random.default_rng(jag or 0); up, lo = J.uniform(-5, 5, NF), J.uniform(-4, 4, NF)
    for q in range(NF): put(m, [[(rad(z)*(1-.10*math.sin(PI*t)**.8)*math.cos(2*PI*(q+t)/NF), rad(z)*(1-.10*math.sin(PI*t)**.8)*math.sin(2*PI*(q+t)/NF), z+(0 if jag is None else (up[(q+round(t)) % NF] if j == k else lo[(q+round(t)) % NF] if j == 0 else 0))) for t in T] for j, z in enumerate(np.linspace(z0, z1, k+1))])
def foot(m):
    q = RB*1.42; L = np.linspace(-q, q, 3)
    for i in range(4): c, s = math.cos(i*PI/2), math.sin(i*PI/2); put(m, [[(q*c-y*s, q*s+y*c, z) for y in L] for z in (0, 4)])
    put(m, [[(x, y, 4) for x in L] for y in L], (0, 0, 1)); lathe(m, [(RB*1.30, 4), (RB*1.40, 6), (RB*1.30, 8.2)]); lathe(m, [(RB*1.14, 8.2), (RB*1.12, 9.6)]); lathe(m, [(RB*1.18, 9.6), (RB*1.24, 11.2), (RB*1.04, Z0)])
def leaf(m, a, z, h, w, r0, lean, curl):          # bent outwards, the tip hangs over
    G = []
    for s in np.linspace(0, 1, 6):
        g = s*s; rr = r0+lean*g+curl*max(0, s-.62)*1.9; zz = z+h*(s if s < .8 else .8+(s-.8)*.1-(s-.8)**2*2.2); ww = w*(.62+.55*math.sin(PI*min(1, s*1.05))**.7)*(1 if s < .95 else .45)
        G.append([((rr-abs(t)*1.4*(1-s*.4))*math.cos(a)-t*ww*math.sin(a), (rr-abs(t)*1.4*(1-s*.4))*math.sin(a)+t*ww*math.cos(a), zz) for t in (-1, -.45, 0, .45, 1)])
    put(m, G)
def capital(m):
    lathe(m, [(RT, Z1), (RT*1.12, Z1+1.6), (RT, Z1+3.2)]); lathe(m, [(RT*.96, Z1+3), (RT*.98, Z1+16), (RT*1.18, H-6)])
    for i in range(8): leaf(m, 2*PI*i/8, Z1+3, 13.5, 5.3, RT*1.0, 2.6, 5.2); leaf(m, 2*PI*(i+.5)/8, Z1+4, 22, 5.0, RT*1.0, 3.8, 6)
    for i in range(4): leaf(m, PI/4+i*PI/2, Z1+13, 16.5, 3.6, RT*1.02, 7.4, 6.5)          # scrolls at the corners
    q = RT*1.42; n = 7
    for i in range(4):          # plate with hollow sides
        c, s = math.cos(i*PI/2), math.sin(i*PI/2); E = [(q-3.6*(1-(t/q)**2), t) for t in np.linspace(-q, q, n)]
        for z0, z1, k in ((H-6, H-3.4, .94), (H-3.4, H-.3, 1)): put(m, [[(k*(x*c-y*s), k*(x*s+y*c), z) for x, y in E] for z in (z0, z1)])
        put(m, [[(f*(x*c-y*s), f*(x*s+y*c), H-6) for x, y in E] for f in (.55, .94)], (0, 0, -1))
def save(m, name):
    p = MD+'/%s.md3' % name; print(name, m.md3(p)); d = bytearray(open(p, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]):          # gtlib writes the two angles of the normals the wrong way round
        osh, ox, oe, nv = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104, 80)); d[o+osh:o+osh+64] = b'models/pd/column_old'.ljust(64, b'\0'); a = np.frombuffer(d, 'u1', nv*8, o+ox).reshape(nv, 8).copy(); a[:, [6, 7]] = a[:, [7, 6]]; d[o+ox:o+ox+nv*8] = a.tobytes(); o += oe
    open(p, 'wb').write(d)
m = Mesh(); foot(m); shaft(m, Z0, Z1, 5); capital(m); save(m, 'column3')
def cap(m, z, up, J):          # broken face
    J = np.random.default_rng(J); put(m, [[(rad(z)*f*math.cos(a), rad(z)*f*math.sin(a), z+(J.uniform(-3, 3) if 0 < f < 1 else 0)*(1 if up else -1)) for a in A[::2]] for f in (1.0, .55, .02)], (0, 0, 1 if up else -1))
for n, z0, z1, j in (('drum1', 60, 134, 1), ('drum2', 140, 192, 2), ('drum3', 24, 64, 3)): m = Mesh(); shaft(m, z0, z1, 3, j); cap(m, z0+2, False, j); cap(m, z1-2, True, j+5); save(m, n)
m = Mesh(); foot(m); shaft(m, Z0, 44, 2, 9); cap(m, 42, True, 9); save(m, 'stump'); m = Mesh(); capital(m); cap(m, Z1, False, 4); lathe(m, [(RT*1.3, H-.4), (RT*.6, H-.4), (.2, H-.4)], (0, 0, 1)); save(m, 'capital')
# --- pictures: relief from a height map on the old marble ------------------------------------------------------------------------------------------
stone = np.asarray(Image.open(TX+'/old_marble.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS), float)/255; stone = .5*stone+.5*stone.mean((0, 1))*1.03
def relief(h, name, power=1., depth=.34, size=None):
    hh, w = h.shape; g = nd.gaussian_filter(h, 1.1, mode='wrap'); gy, gx = np.gradient(g); low = np.clip(nd.gaussian_filter(h, 9, mode='wrap')-g, 0, 1); c = stone[:hh, :w] if hh <= 1024 and w <= 1024 else np.tile(stone, (1, 2, 1))[:hh, :w]; c = c*np.clip(1+(gy*1.0+gx*.45)*power*7, .52, 1.22)[..., None]*(1-depth*np.clip(low*3, 0, 1)[..., None]*np.array([.8, 1, 1.25])); im = Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8')); (im.resize(size, Image.LANCZOS) if size else im).save(TX+'/'+name+'.jpg', quality=92)
S = 2; W, Hh = 1024*S, 256*S; im = Image.new('L', (W, Hh)); d = ImageDraw.Draw(im); P = W/4          # frieze: tendrils that curl left and right in turn, a flower in every curl
def stroke(pts, w, v=235): d.line([tuple(p) for p in pts], fill=v, width=int(w*S), joint='curve'); [d.ellipse((x-w*S/2, y-w*S/2, x+w*S/2, y+w*S/2), fill=v) for x, y in (pts[0], pts[-1])]
def blade(x, y, a, l, w, v=215): u = np.linspace(0, 1, 9); L = [(x+l*S*t*math.cos(a)-w*S*math.sin(PI*t)**.8*s*math.sin(a), y+l*S*t*math.sin(a)+w*S*math.sin(PI*t)**.8*s*math.cos(a)) for s, T_ in ((1, u), (-1, u[::-1])) for t in T_]; d.polygon(L, fill=v)
for ox in (-W, 0, W):
    stroke([(ox+x, Hh/2+62*S*math.sin(2*PI*x/P)) for x in np.linspace(0, W, 400)], 9)
    for i in range(8):
        s = 1 if i % 2 else -1; cx, cy = ox+(i+.5)*P/2, Hh/2+s*16*S; sp = [(cx+(56-44*t)*S*math.cos(-s*(PI/2+t*3.6*PI)), cy+(56-44*t)*S*math.sin(-s*(PI/2+t*3.6*PI))) for t in np.linspace(0, .8, 60)]; stroke(sp, 7)
        for k in range(8): blade(cx, cy, k*PI/4, 19, 5, 250)
        d.ellipse((cx-5*S, cy-5*S, cx+5*S, cy+5*S), fill=255)
        for t, l in ((.0, 24), (.14, 21), (.28, 18)): x, y = sp[int(t*59/.8)]; a = math.atan2(y-cy, x-cx); blade(x, y, a+.7*s, l, 5.5); blade(x, y, a-.5*s, l*.8, 4.5)
        blade(ox+i*P/2, Hh/2, PI/2*s+.4, 34, 8); blade(ox+i*P/2, Hh/2, PI/2*s-.5, 28, 7)
h = np.asarray(im, float)/255; h = h*.8+.2*nd.gaussian_filter(h, 5, mode='wrap'); y = np.linspace(0, 1, Hh)[:, None]; h = np.maximum(h, (y < .035)*1.); h = np.maximum(h, (y > .965)*1.); relief(h, 'frieze', 1.3, .40, (1024, 256))
n, k = 1024, 256; Y, X = np.mgrid[0:k, 0:n]; y = 1-Y/k; x = (X/n*16) % 1; e = (X/n*16+.5) % 1          # cornice, from below: teeth, eggs, smooth edge
h = np.zeros((k, n)); h = np.where((y > .06) & (y < .34) & (np.abs(x-.5) < .31), .9, h); h = np.where((y >= .36) & (y < .41), .8, h); egg = 1-((x-.5)/.30)**2-((y-.56)/.13)**2; h = np.where((y >= .42) & (y < .70), np.maximum(np.sqrt(np.clip(egg, 0, 1)), .75*((np.abs(egg+.55) < .2) & (y < .69))), h); h = np.where((y >= .42) & (y < .68) & (np.abs(e-.5) < .035), .7, h); h = np.where(y >= .72, .8+.2*np.sin(np.clip((y-.72)/.28, 0, 1)*PI), h); relief(h, 'cornice', 1.2, .45)
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n; v = 1-Y; seam = np.abs(((X*2+.5) % 1)-.5); rib = np.exp(-(seam/.035)**2); h = .75*rib          # dome: two sheets with ribs, v from the edge to the top
for q in (.0, .26, .50, .72, .90): h = np.maximum(h, .55*np.exp(-((v-q)/.008)**2))
relief(h, 'dome', 1.0, .5); im = np.asarray(Image.open(TX+'/dome.jpg'), float)/255; N = lambda s, sx, sy: (lambda a: (a-a.mean())/a.std())(nd.gaussian_filter(np.random.default_rng(s).normal(size=(n, n)), (sy, sx), mode='wrap')); st = np.clip(N(3, 7, 90)*.5+.3*N(4, 40, 40), 0, 1.6)[..., None]; im = im*(1-.15*st*np.array([.8, .95, 1.2])); Image.fromarray((np.clip(im, 0, 1)*255).astype('uint8')).save(TX+'/dome.jpg', quality=92)
x, w_ = (X*2) % 1, (v*5) % 1; fx, fy = np.abs(x-.5)*2, np.abs(w_-.5)*2; f = np.maximum(fx, fy); h = np.where(f > .80, 1., np.where(f > .66, .62, .22)); r = np.hypot((x-.5), (w_-.5)); a = np.arctan2(w_-.5, x-.5); h = np.where(r < .07+.13*np.abs(np.cos(3*a)), .62, h); h = np.where(r < .05, .8, h); relief(h, 'coffer', 1.0, .55)          # ceiling: frames with a flower
print('pictures')
