"""Flowers of payday2 (user, 2026-12-30). Outside, wild between the olive trees: lavender, small daisies, yellow everlastings (field_*.md3). In the park, "a park people maintain": beds in rows around the fountains (bed.md3). Muted colours, no dark green. All drawn here.
Usage: tools/venv/bin/python tools/payday/make_flowers.py"""
import os, sys, math, struct, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh
MD = HERE+'/../../game/base/models/pd'; n, k = 512, 3; S = n*k; PI = math.pi
def out(m, name):          # normals and names as in make_foot.py
    p = MD+'/%s.md3' % name; print(name, m.md3(p)); d = bytearray(open(p, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]):
        osh, ox, oe, nv = (struct.unpack_from('<i', d, o+q)[0] for q in (92, 100, 104, 80)); s = bytes(d[o+osh:o+osh+64]).split(b'\0')[0].split(b'/')[-1]; d[o+osh:o+osh+64] = (b'models/pd/'+s).ljust(64, b'\0'); a = np.frombuffer(d, 'u1', nv*8, o+ox).reshape(nv, 8).copy(); a[:, [6, 7]] = a[:, [7, 6]]; d[o+ox:o+ox+nv*8] = a.tobytes(); o += oe
    open(p, 'wb').write(d)
R = np.random.default_rng(8); im = Image.new('RGBA', (4*S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = lambda c, g: tuple(int(min(255, max(0, v*g))) for v in c)+(255,)
def blade(x0, x1, h, w, c, bend=1.7):          # from the ground up, thinner towards the end; gives the end
    P = [(x0+(x1-x0)*q**bend, S-h*q) for q in np.linspace(0, 1, 9)]
    for a, b, q in zip(P, P[1:], np.linspace(1, .3, 8)): d.line([a, b], fill=col(c, .62+.42*(1-q)), width=max(2, int(w*q)))
    return P[-1], math.atan2(P[-1][1]-P[-3][1], P[-1][0]-P[-3][0])
def dot(x, y, rx, ry, c, g=1): d.ellipse([x-rx, y-ry, x+rx, y+ry], fill=col(c, g))
GREY, OLIVE = ((142, 148, 116), (124, 134, 100), (158, 160, 130)), ((160, 154, 104), (176, 164, 114), (144, 142, 92))
for t in (0, 1):          # lavender: a round bush, spikes above it
    c0 = (t+.5)*S
    for i in range(210): u = R.normal()*.42; blade(c0+u*.16*S, c0+np.clip(u, -1, 1)*.40*S, R.uniform(.22, .52)*S*(1-.28*u*u), 5*k, GREY[R.integers(3)])
    for i in range(62):
        u = np.clip(R.normal()*.5, -1.05, 1.05); (x, y), a = blade(c0+u*.12*S, c0+u*.43*S, R.uniform(.60, .95)*S*(1-.26*u*u), 2.6*k, GREY[R.integers(3)]); L = R.uniform(.09, .17)*S; c = ((134, 116, 166), (154, 138, 184), (118, 102, 148), (168, 154, 190))[R.integers(4)]
        for q in np.linspace(1, 0, 11): w = (5.4-2.6*q)*k*R.uniform(.8, 1.15); dot(x-math.cos(a)*L*(1-q)+R.normal()*1.6*k, y-math.sin(a)*L*(1-q)*1, w, w*.85, c, R.uniform(.78, 1.12))
def stems(t, count, lo, hi, spread):
    c0 = (t+.5)*S; ends = []
    for i in range(150): x = c0+R.uniform(-.43, .43)*S; blade(x, x+R.normal()*.06*S, R.uniform(.05, .30)*S*(1-((x-c0)/(.46*S))**2), 3.2*k, OLIVE[R.integers(3)])
    for i in range(count): x = c0+R.uniform(-spread, spread)*S; ends.append(blade(x, np.clip(x+R.normal()*.07*S, c0-.44*S, c0+.44*S), R.uniform(lo, hi)*S, 2.4*k, OLIVE[R.integers(3)])[0])
    return sorted(ends, key=lambda e: e[1])
for x, y in stems(2, 30, .34, .86, .40):          # daisies, seen from the side and from above
    r, f, g = R.uniform(15, 21)*k, R.uniform(.42, .95), R.uniform(.88, 1.03); o = R.uniform(0, 1)
    for j in range(13): a = 2*PI*(j+o)/13; ex, ey = x+r*.62*math.cos(a), y+r*.62*f*math.sin(a); w = r*.17; ax, ay = math.cos(a), f*math.sin(a); L = math.hypot(ax, ay)*r*.46; q = math.atan2(ay, ax); d.polygon([(ex+L*math.cos(q+b)*c_-0, ey+L*math.sin(q+b)*c_) for b, c_ in ((0, 1), (.42, .8), (2.7, .8), (PI, 1), (-2.7, .8), (-.42, .8))], fill=col((236, 231, 215), g*(.90+.10*math.sin(a+4))))
    dot(x, y-r*.05, r*.27, r*.25*max(f, .6), (206, 160, 62), g); dot(x-r*.06, y-r*.12, r*.13, r*.10, (226, 186, 92), g)
for x, y in stems(3, 26, .40, .90, .38):          # everlastings: a flat head of many small yellow buttons
    w = R.uniform(17, 27)*k
    for j in range(26): a, q = R.uniform(0, 2*PI), math.sqrt(R.uniform(0, 1)); dot(x+w*q*math.cos(a), y+w*.42*q*math.sin(a), 4.1*k*R.uniform(.8, 1.2), 3.7*k, ((212, 184, 96), (222, 200, 122), (190, 158, 76))[R.integers(3)], .84+.22*(1-(math.sin(a)*q+1)/2))
im = im.resize((4*n, n), Image.LANCZOS); a = np.asarray(im, float); al = a[..., 3:]/255; rgb = np.where(al > .02, a[..., :3], 0)
base = np.zeros((n, 4*n, 3))
for t, c in enumerate(((140, 138, 134), (140, 138, 134), (168, 164, 128), (164, 154, 98))): base[:, t*n:t*n+n] = c
a = np.dstack([rgb*al+base*(1-al), np.clip(al*1.6, 0, 1)*255]); Image.fromarray(a.astype('uint8'), 'RGBA').save(MD+'/flowers.png')
im.close()
# --- garden flowers: white, light blue, pale yellow, and a low clipped hedge -----------------------------------------------------------------------
im = Image.new('RGBA', (4*S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); LEAF = ((116, 128, 82), (132, 142, 92), (102, 114, 74))
for t, cs in enumerate((((236, 232, 220), (224, 219, 204), (242, 236, 216)), ((142, 172, 206), (164, 190, 216), (124, 154, 194)), ((226, 206, 136), (236, 220, 164), (214, 190, 116)))):
    c0 = (t+.5)*S
    for i in range(1100): x, y, q = c0+R.uniform(-.45, .45)*S, S-R.uniform(.0, .62)*S, R.uniform(26, 46)*k; a_ = R.uniform(-2.6, -.5); d.polygon([(x, y), (x+q*.5*math.cos(a_-.4), y+q*.5*math.sin(a_-.4)), (x+q*math.cos(a_), y+q*math.sin(a_)), (x+q*.5*math.cos(a_+.4), y+q*.5*math.sin(a_+.4))], fill=col(LEAF[R.integers(3)], .62+.5*(S-y)/S+R.uniform(-.06, .06)))
    for x, y in sorted([(c0+R.uniform(-.42, .42)*S, S-R.uniform(.46, .92)*S) for _ in range(84)], key=lambda e: e[1]):
        r, f, g, o, c = R.uniform(17, 23)*k, R.uniform(.62, .95), R.uniform(.86, 1.04), R.uniform(0, 6), cs[R.integers(3)]
        for j in range(5): b = o+j*2*PI/5; dot(x+r*.52*math.cos(b), y+r*.52*f*math.sin(b), r*.46, r*.44*f, c, g*(.90+.09*math.sin(b+4)))
        dot(x, y, r*.20, r*.18*f, (196, 150, 66), g)
c0 = 3.5*S
for i in range(2600): x, y = c0+R.uniform(-.485, .485)*S, S-R.uniform(0, .93)*S; q = R.uniform(7, 13)*k; b = R.uniform(0, PI); d.ellipse([x-q*abs(math.cos(b))-3*k, y-q*abs(math.sin(b))*.8-3*k, x+q*abs(math.cos(b))+3*k, y+q*abs(math.sin(b))*.8+3*k], fill=col(LEAF[R.integers(3)], .60+.55*(S-y)/S*R.uniform(.8, 1.15)))
im = im.resize((4*n, n), Image.LANCZOS); a = np.asarray(im, float); al = a[..., 3:]/255; a = np.dstack([a[..., :3]*al+np.array([134, 142, 104])*(1-al), np.clip(al*1.6, 0, 1)*255]); Image.fromarray(a.astype('uint8'), 'RGBA').save(MD+'/flowers_bed.png')
# --- models ---------------------------------------------------------------------------------------------------------------------------------------
def card(m, x, y, a, w, h, t, flip, tex='flowers'): c, s = math.cos(a)*w/2, math.sin(a)*w/2; u = (t/4+.004, t/4+.246)[::-1 if flip else 1]; m.add(tex, [(x-c, y-s, -1), (x+c, y+s, -1), (x+c, y+s, h), (x-c, y-s, h)], [(u[0], 1), (u[1], 1), (u[1], 0), (u[0], 0)], [(0, 1, 2), (0, 2, 3)], weld=False, N=np.repeat([(0, 0, 1)], 4, 0))
for v in range(3):          # a piece of wild ground, 420 x 260
    r = np.random.default_rng(v+3); m = Mesh()
    if v < 2:
        for row in range(4):
            for i in range(8):
                if r.random() < .22: continue
                x, y, a, z = -190+54*i+r.normal()*13, -105+70*row+r.normal()*13, r.uniform(0, PI), r.uniform(.75, 1.08)
                for j in range(3): card(m, x, y, a+j*PI/3, 50*z, 39*z, j % 2, r.integers(2))
        out(m, 'field_lavender%d' % (v+1))
    else:
        for i in range(34):
            x, y, t = r.normal()*95, r.normal()*60, 2+int(r.random() < .45)
            for j in range(2): card(m, x+r.normal()*7, y+r.normal()*7, r.uniform(0, PI), r.uniform(34, 46), r.uniform(18, 25), t, r.integers(2))
        out(m, 'field_mixed')
r = np.random.default_rng(2); m = Mesh()          # a quarter of the bed around a fountain, its middle in the fountain; rows from the water outwards
for rad_, t, w, h, step in ((140, 3, 17, 12, 13), (149, 2, 22, 15, 14), (159, 0, 23, 17, 14.5), (169, 1, 23, 15, 14)):
    N_ = round(math.radians(68)*rad_/step)
    for i in range(N_+1):
        a = math.radians(-34+68*i/N_); x, y = rad_*math.cos(a), rad_*math.sin(a)
        for j, b in enumerate((a+PI/2, a+PI/2+1.15) if t != 3 else (a+PI/2, a+.1)): card(m, x+r.normal()*.8, y+r.normal()*.8, b+r.normal()*.08, w*(1.12 if t == 3 and j == 0 else 1)*r.uniform(.94, 1.06), h*r.uniform(.92, 1.08), t, r.integers(2), 'flowers_bed')
out(m, 'bed')
