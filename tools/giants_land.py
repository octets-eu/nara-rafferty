"""The lie of the land of the giants map, shared by the map and by the ground model."""
from kit import vn, smooth, sin
import math
# the three places of the Empire: x, y, radius of the level ground, height
SITES = [(-1850, 260, 330, 14), (1680, -560, 360, 185), (380, 1960, 430, 34)]
PATHS = [[(50, -2080), (-70, -1560), (50, -1050), (0, -640), (-50, -330), (0, -90)],
         [(-1850, 260), (-1500, 230), (-1180, 60), (-800, -60), (-380, 40), (-90, 0)],
         [(1680, -560), (1220, -420), (800, -330), (380, -130), (90, 0)],
         [(380, 1960), (470, 1420), (590, 900), (430, 430), (60, 70)]]
HILLS = [(-1190, 760, 175, 200), (1060, -1230, 150, 210), (1130, 1330, 190, 230), (-700, -1500, 120, 260)]        # good places for a rifle
WATER = -34
def stream(y): return -1290+170*sin(y/520)+60*sin(y/210+1)
def seg(x, y, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; t = max(0, min(1, ((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))); return math.hypot(x-a[0]-t*dx, y-a[1]-t*dy)
def path_dist(x, y): return min(seg(x, y, a, b) for p in PATHS for a, b in zip(p, p[1:]))
HOUSE = (60, 800)                          # the door looks south, the room reaches 455 further north
def height(x, y):
    """the land, level under the spirit house"""
    d = math.hypot(max(0, abs(x-HOUSE[0])-215), max(0, abs(y-1030)-245)); z = raw_height(x, y)
    return z if d >= 150 else HOUSE_Z+(z-HOUSE_Z)*smooth(0, 150, d)
def raw_height(x, y):
    r = math.hypot(x, y); pd = path_dist(x, y); out = smooth(560, 1250, r); z = (vn(x/170, y/170, 1)-.5)*12*smooth(120, 420, r)
    z += out*((vn(x/520, y/520, 2)-.38)*230+(vn(x/190, y/190, 3)-.5)*44)*(.30+.70*smooth(70, 330, pd))+out*14
    for hx, hy, h, w in HILLS: z += h*math.exp(-((x-hx)**2+(y-hy)**2)/(w*w))
    sd = abs(x-stream(y)); z *= 1-.8*(1-smooth(110, 420, sd))
    for sx, sy, sr, sz in SITES: w = 1-smooth(sr, sr*1.75+abs(sz), math.hypot(x-sx, y-sy)); z = z*(1-w)+sz*w
    z += smooth(2320, 3350, r)*560; z = max(z, -22)
    return min(z, -66+(sd/92)**2*62+smooth(2600, 3300, r)*300) if sd < 240 else z
HOUSE_Z = raw_height(*HOUSE)
EDGE = 2320                                # the invisible wall
E = 3500; G = [-E, -3230, -2990, -2780, -2600, -2450]+list(range(-2340, 2341, 90))+[2450, 2600, 2780, 2990, 3230, E]; Z = {(i, j): height(x, y) for i, x in enumerate(G) for j, y in enumerate(G)}
def floor_z(x, y):
    """the terrain as the engine has it: flat triangles between the grid points"""
    i = max(k for k in range(len(G)-1) if G[k] <= x); j = max(k for k in range(len(G)-1) if G[k] <= y); u, v = (x-G[i])/(G[i+1]-G[i]), (y-G[j])/(G[j+1]-G[j]); a, b, c, d = Z[i, j], Z[i+1, j], Z[i+1, j+1], Z[i, j+1]
    if (i+j) % 2: return a+(b-a)*u+(c-b)*v if u >= v else a+(c-d)*u+(d-a)*v
    return a+(b-a)*u+(d-a)*v if u+v <= 1 else c+(d-c)*(1-u)+(b-c)*(1-v)
def shore(a):
    """middle of the pebble strip that shows the border, for an angle in radians"""
    return EDGE-72+16*sin(a*7+1)+9*sin(a*17)
