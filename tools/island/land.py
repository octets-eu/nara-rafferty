"""The lie of the land of the island: height, places of the houses, walls and paths. Shared by the map and the pictures. Units: 36 to a metre, sea level is 0.
800 by 600 metres: two ridges, a glen between them, bays with shallow water to wade in."""
import numpy as np, math
W, H = 28800, 21600; HX, HY = W/2, H/2; STEP = 192
_r = np.random.default_rng(77); _L = _r.random((8, 256, 256))
def noise(x, y, k=0):
    x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u = u*u*u*(u*(u*6-15)+10); v = v*v*v*(v*(v*6-15)+10); g = lambda a, b: _L[k, (i+a) & 255, (j+b) & 255]
    return (g(0, 0)*(1-u)+g(1, 0)*u)*(1-v)+(g(0, 1)*(1-u)+g(1, 1)*u)*v
def fbm(x, y, octs=4, k=0, p=.5):
    out, w, tot = 0, 1., 0
    for o in range(octs): out = out+w*noise(np.asarray(x)*2**o+o*17.3, np.asarray(y)*2**o+o*9.1, (k+o) % 8); tot += w; w *= p
    return out/tot
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
GLEN = [(1500, -9300), (900, -6200), (-900, -3200), (-1300, 0), (300, 3000), (2600, 5600), (3600, 8600)]        # its floor, from the south bay to the north bay
def _curve(P, n=7):
    q = np.array([P[0], *P, P[-1]], float); o = []
    for i in range(len(P)-1):
        a, b, c, d = q[i:i+4]
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(map(float, P[-1]))]
GLEN2 = [(-1300, 0), (-5200, 1400), (-9000, 300), (-12400, -400)]; GLEN3 = [(300, 3000), (4800, 1500), (7600, 350), (9000, 250), (10200, -500), (10450, -1450)]; GLEN, GLEN2, GLEN3 = map(_curve, (GLEN, GLEN2, GLEN3))
def way(x, y, P):
    """distance to a polyline"""
    d = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(P, P[1:]): dx, dy = bx-ax, by-ay; t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy), 0, 1); d = np.minimum(d, np.hypot(x-ax-t*dx, y-ay-t*dy))
    return d
# houses: x, y, kind (b beehive, o oratory), turn of the door. Hamlets and lonely ones
HOUSES = [(1500, -7050, 'b', 250), (650, -6500, 'b', 300), (1900, -6600, 'o', 230), (500, -7100, 'b', 20), (-1750, -900, 'o', 330), (-2150, -350, 'b', 300), (-1650, 350, 'b', 260), (-900, -1300, 'b', 120), (2400, 6250, 'b', 200), (3300, 6750, 'o', 220), (2250, 6900, 'b', 280), (3900, 6200, 'b', 160),
          (-8600, 1500, 'o', 280), (-9100, 1000, 'b', 340), (-8050, 800, 'b', 120), (8700, -300, 'b', 210), (9300, -900, 'o', 160), (8400, -1250, 'b', 60), (-5600, 5200, 'b', 270), (5700, -5600, 'b', 100), (-6400, -4600, 'o', 40), (6900, 4400, 'b', 230), (-3300, 6900, 'b', 250), (10700, 2500, 'b', 180), (-11000, -2100, 'b', 20)]
def _raw(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.arctan2(y/9300, x/12900); r = np.hypot(x/12600, y/9200)+.62*(fbm(np.cos(a)*2.1+5, np.sin(a)*2.1+5, 3, 1)-.46)+.22*(fbm(x/2900, y/2900, 3, 2)-.5); s = 1-r
    shore = np.where(s > 0, 34*sm(0, .030, s)+120*sm(.02, .16, s), -44*sm(0, .055, -s)-280*sm(.055, .12, -s)); inland = sm(.05, .42, s)
    q = (x*.80-y*.60)/5200; t = (x*.60+y*.80)/11500; ridge = 1-np.abs(2*fbm(q+3.1, t+1.7, 3, 3, .42)-1); hill = 2300*ridge**2.1+520*fbm(x/2300, y/2300, 4, 4, .45)-150
    g = np.minimum(way(x, y, GLEN), np.minimum(way(x, y, GLEN2)*1.12, way(x, y, GLEN3)*1.12)); u = .07+.93*sm(300, 4300, g+1500*(fbm(x/2300, y/2300, 3, 5)-.5))**.85; z = shore+inland*u*hill
    k = 1-np.abs(2*fbm(x/1150+4, y/1150, 2, 7)-1); return z+sm(.02, .10, s)*(58*(fbm(x/480, y/480, 3, 6)-.5)+95*(k**2-.55)*(.35+.65*sm(.08, .3, s))+8*(noise(x/130, y/130, 7)-.5))      # humps and hollows
# the roads on which the stone figures walk: from the quarry in the middle to a platform on the west and one on the east coast; 4.5 m wide, a shallow bowl
QUARRY = (700, 1600, 520); ROAD_W = _curve([(700, 1600), (-200, 1150), (-1500, 950), (-3200, 1000), (-5200, 1350), (-9000, 300), (-12100, -330)]); ROAD_E = _curve([(700, 1600), (900, 2350), (2300, 2450), (4800, 1500), (7600, 350), (9000, 250), (10200, -500), (10420, -1250)]); ROADS = [ROAD_W, ROAD_E]; RHALF = 81
def _dense(P, step=60.):
    P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
from scipy.ndimage import gaussian_filter1d as _g1; from scipy.spatial import cKDTree as _KD
QZ = float(_raw(QUARRY[0]-250, QUARRY[1])); ROADP = [_dense(p) for p in ROADS]; ROADZ = []
for p in ROADP: z = _g1(_raw(p[:, 0], p[:, 1]), 9, mode='nearest'); k = sm(400, 1500, np.arange(len(z))*60.); ROADZ.append(QZ*(1-k)+z*k)
_T = _KD(np.vstack(ROADP)); _TZ = np.concatenate(ROADZ)
def road(x, y):
    """distance to the nearest road and its height there"""
    s = np.shape(x); d, i = _T.query(np.c_[np.ravel(x), np.ravel(y)], k=3); w = 1/(d+8.)**2; return d[:, 0].reshape(s), ((_TZ[i]*w).sum(1)/w.sum(1)).reshape(s)
_hill = _raw
def _raw(x, y):
    """hills with the quarry and the roads cut into them"""
    x, y = np.asarray(x, float), np.asarray(y, float); z = _hill(x, y); w = 1-sm(QUARRY[2], QUARRY[2]+260, np.hypot(x-QUARRY[0], y-QUARRY[1])+130*(fbm(x/300, y/300, 3, 2)-.5)); z = z*(1-w)+QZ*w
    d, rz = road(x, y); w = 1-sm(210, 640, d); return z*(1-w)+(rz-10*(1-sm(20, 200, d)))*w
HANGAR = (-576, 8738, 58, 90)          # x, y, floor, where the gate looks. In the hill of the northern headland, which ends in a cliff at CLIFF; the small way in at EXIT, on the west side
CLIFF, EXIT = 9168, (-1536, 8592)          # both on lines of the grid
_cut = _raw
def _raw(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = _cut(x, y); X = np.abs(x+536)
    r2 = (X/1750)**2+((CLIFF-np.minimum(y, CLIFF))/1500)**2; h = 830*np.maximum(0, 1-r2)**1.5; h = h*(1+.16*(fbm(x/600+7, y/600, 3, 5)-.5)*2)+46*(fbm(x/260, y/260, 2, 6)-.5)*sm(0, 200, h)          # half a round hill, its middle lies on the coast
    d = np.abs(z-h); t = sm(0, 60, h); z = z*(1-t)+(np.maximum(z, h)+np.maximum(0, 150-d)**2/600*sm(0, 120, h))*t          # it grows softly out of the land
    w = (1-sm(1700, 2300, X))*sm(CLIFF+12, CLIFF+170, y); z = z*(1-w)+np.minimum(z, -150)*w          # the half in the sea is cut off, deep water
    out = np.maximum(0, EXIT[0]-x); c = 57+.95*np.maximum(0, np.abs(y-EXIT[1])-190-.30*out); return np.where(x <= EXIT[0]+1, np.minimum(z, c), z)          # the notch in front of the small way in
HZ = [float(_raw(a, b)) for a, b, *_ in HOUSES]
def height(x, y):
    """with level ground under the houses"""
    z = _raw(x, y)
    for (a, b, k, _), h in zip(HOUSES, HZ): d = np.hypot(np.asarray(x, float)-a, np.asarray(y, float)-b); R0 = 250 if k == 'o' else 210; w = 1-sm(R0, R0+330, d); z = z*(1-w)+h*w
    return z
GX = np.arange(-HX-768, HX+769, STEP); GY = np.arange(-HY-768, HY+769, STEP); GZ = height(*np.meshgrid(GX, GY, indexing='ij'))
def floor_z(x, y):
    """the ground as the engine has it: flat triangles between the grid points"""
    i = int((x-GX[0])//STEP); j = int((y-GY[0])//STEP); u, v = (x-GX[i])/STEP, (y-GY[j])/STEP; a, b, c, d = GZ[i, j], GZ[i+1, j], GZ[i+1, j+1], GZ[i, j+1]
    if (i+j) % 2: return float(a+(b-a)*u+(c-b)*v if u >= v else a+(c-d)*u+(d-a)*v)
    return float(a+(b-a)*u+(d-a)*v if u+v <= 1 else c+(d-c)*(1-u)+(b-c)*(1-v))
KINDS = ['bare', 'meadow', 'wet', 'moor', 'heather', 'bracken', 'dune', 'scree']          # what grows where: kinds.npy, written by make_island_art.py land
PATHS = [GLEN, GLEN2, GLEN3]
def dykes():
    """dry stone walls: lines of points around the hamlets and across the glen"""
    o = []; r = np.random.default_rng(4)
    for (cx, cy, R) in ((1200, -6850, 900), (-1700, -400, 950), (2950, 6550, 900), (-8600, 1100, 900), (8800, -800, 950)):
        a0 = r.uniform(0, 6.28); n = 34; pts = [(cx+R*(1+.18*math.sin(3*a+a0))*math.cos(a), cy+R*(1+.18*math.cos(2*a+a0))*math.sin(a)*.85) for a in np.linspace(a0, a0+5.3, n)]; o += [pts[:13], pts[15:]]
    for x0, y0, a, n in ((-300, -4600, 2.6, 16), (1400, -4300, .3, 18), (-2600, 1500, 2.0, 16), (900, 1700, .1, 18), (-6000, 2300, 1.4, 14), (5600, 2300, 1.8, 14), (3700, -7000, .8, 12), (-3300, -1700, 3.4, 14)):
        p = [(x0, y0)]
        for i in range(n): a += r.normal(0, .10); p.append((p[-1][0]+95*math.cos(a), p[-1][1]+95*math.sin(a)))
        o.append(p)
    return o
