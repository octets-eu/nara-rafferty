"""Builds the figures: two giants, a great head, leaf spirits, a carved post and a slit drum.
Usage: venv/bin/python giants/make_figures.py <game/base> <texture sources> [preview dir]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gtlib import *
BASE, SRC = sys.argv[1:3]; PREV = sys.argv[3] if len(sys.argv) > 3 else None
MD = BASE+'/models/map_objects/gt/'; PI = math.pi; MODELS = {}
def around(rows, n, *a): q = fbm(rows, n, *a); return np.hstack([q, q[:, :1]])        # noise that closes around the body
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
# --- a head ---------------------------------------------------------------------------------------------
# drawing units: the photo's pixels; z = 0 is the neck joint, the chin is at 55, the eyes near 135, the top at 218
def head_mesh(tex, top=218, cap=1.0, wide=1.0, eyes='tube', hooks=True, ears=128, n=44, rows=66, paint=None, base=(156, 124, 88), seed=1, dark=.5):
    m = Mesh(); H = top
    prof = [(11.5, -6), (12, 4), (14, 14), (21, 24), (28, 31), (31, 36), (27, 39.5), (21, 40.5), (22, 43), (30, 45.5), (31, 49), (27, 55), (25, 61), (28, 74), (34.5, 92), (41, 112), (45, 132), (46.5, 152), (45.5*cap, 170), (40*cap, 188*H/218), (30*cap, 203*H/218), (16*cap, 213*H/218), (5, 217.4*H/218), (.05, 218*H/218)]
    C = spline(prof, rows); r, z = C[:, 0], C[:, 1]; L = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]; v = 1-L/L[-1]; a = np.linspace(-PI, PI, n+1); A, Z = np.meshgrid(a, z); Rr = np.repeat(r[:, None], n+1, 1); plain = np.interp(z, [-6, 4, 14, 30, 45, 55, 61], [11.5, 12, 13.5, 19, 24, 25, 25])[:, None]
    front = np.exp(-(A/.95)**4); lip = (Z < 58) & (Z > 26); Rr = np.where(lip, plain*(1-front)+Rr*front, Rr)
    fl = np.exp(-((Z-41-6*np.abs(np.sin(A)))/8.5)**2)*np.abs(np.sin(A))**12; Rr = Rr+fl*32                    # side wings
    face = np.exp(-(A/.72)**4)*sm(60, 80, Z)*(1-sm(150, 172, Z))
    ex = np.degrees(A)*.785; eye = np.exp(-(((np.abs(ex)-22)/11)**2+((Z-137)/14)**2)); brow = np.exp(-((Z-158-5*np.cos((np.abs(ex)-22)/15))/5)**2)*np.exp(-(A/.8)**6); nose = np.exp(-(ex/(4+(150-Z)*.05).clip(3, 9))**2)*sm(62, 74, Z)*(1-sm(134, 152, Z))
    Rr = Rr-face*3.5-eye*6.5+brow*4.2+nose*7.5+(around(rows, n, 6, 6, 3, .5, seed+40)-.5)*2.2*sm(60, 90, Z); Rr[-1] = .05
    X, Y = np.cos(A)*Rr*.93, np.sin(A)*Rr*wide; X = X+np.where(lip, front*np.exp(-((Z-46)/9)**2)*13, 0); Zd = Z+np.where(lip, -np.abs(np.sin(A))**2*2-front*np.exp(-((Z-38)/6)**2)*3, 0)
    P = np.stack([X, Y, Zd], -1); U, V = np.meshgrid(np.linspace(0, 1, n+1), v); m.grid(tex, P, U, V)
    for s in (-1, 1):
        e = np.array([36, s*20.5*wide, 137.])
        if eyes == 'tube': m.tube('gt_skin', [e-(6, 0, 0), e+(5, s*2, -1), e+(12, s*4, -3)], [8, 7, 6.4], 12, 2, .03); m.ball('gt_eye', e+(11.5, s*4, -3), (3, 5.6, 5.6), 12, 6, dirx=(1, s*.3, -.2), uvf=1)
        else: m.ball('gt_eye', e+(-1, 0, 0), (7, 8.2, 8.2), 16, 8, dirx=(1, s*.35, 0), uvf=1)
        m.tube('gt_skin', [(4, s*40*wide, ears), (4, s*53*wide, ears+1), (6, s*61*wide, ears-3)], [5.5, 4.6, 1.8], 9, 2, .03)
        if hooks: t = np.linspace(0, 1.7*PI, 7); m.tube('gt_rope', [(0, s*(57+5*math.sin(k)*1.0), 44-8+8*math.cos(k)) for k in t], .9, 5, 1, .05)
    if paint: paint_head(m, tex, P, z, v, paint, base, seed, dark)
    return m
def paint_head(m, tex, P, z, v, paint, base, seed, dark, S=2048):
    img = barkcloth(S, S, base, seed, dark, 7); mono = np.maximum.accumulate(z+np.arange(len(z))*1e-4); ymap = lambda q: float(np.interp(q, mono, 1-v[::1]))*S; y2 = lambda q: S-ymap(q)
    c = Canvas(img, -141.3, 141.3, y2); paint(c)
    k = m.parts[0]; N = k[2].reshape(P.shape); ao = ao_grid(P[::2, ::2], N[::2, ::2], m.parts, 40); ao = nd.zoom(ao, (S/ao.shape[0], S/ao.shape[1]), order=1); rowv = np.interp(np.linspace(0, 1, S), v[::-1], np.linspace(1, 0, len(v)))
    ao = nd.map_coordinates(ao, np.meshgrid(rowv*(S-1), np.arange(S), indexing='ij'), order=1, mode='nearest'); img *= (.22+.78*ao**1.25)[..., None]
    zz = np.interp(np.linspace(1, 0, S), 1-v, z)[:, None]; aa = np.linspace(-PI, PI, S)[None]; mouth = np.exp(-((zz-41)/1.5)**2)*(1-sm(.62, .8, np.abs(aa)))*sm(20, 30, zz); img *= (1-.93*mouth)[..., None]
    save_img(img, MD+tex)
def bl(c, p, B, **k): c.bands(c.mask(p), B, **k)
INF = 99
def paint_one(c):
    """black heart-shaped mask, pale nose, falling stripes"""
    bl(c, [(0, 146), (8, 156), (24, 164), (37, 156), (42, 136), (37, 113), (28, 92), (17, 71), (7, 61), (0, 59)], [(-5, -3.6, BLACK), (-3.6, -1.4, PALE), (-1.4, 0, RED), (0, INF, BLACK), (2.0, 3.0, PALE)])
    c.bands(c.disc(23, 137, 13), [(0, 1.4, PALE), (3.6, 4.8, RED), (6.5, 7.6, PALE)])
    bl(c, [(0, 142), (3.5, 132), (5, 112), (8, 90), (10, 75), (5, 65), (0, 63)], [(0, INF, PALE), (1.6, 2.6, BLACK)])
    for i in range(4): z = 120-i*13; w = 31-i*5; bl(c, [(8+i*.5, z), (w*.62, z-9), (w, z-21), (w-1, z-25), (w*.55, z-15), (8+i*.5, z-6)], [(0, INF, PALE if i % 2 == 0 else RED), (1.3, 2.1, BLACK)])
    for z, w in ((176, 1.2), (180, 2.4), (185, 1.0)): stripe(c, z, w, BLACK if w < 2 else RED)
    dots(c, 190, 26, 1.4, PALE)
def stripe(c, z, w, col): c.bands(c.mask([(-140, z), (140, z), (140, z+w), (-140, z+w)], False, False), [(0, INF, col)])
def dots(c, z, n, r, col):
    im = np.zeros((c.h, c.w), bool)
    for i in range(n): im |= c.disc(-141+282*(i+.5)/n, z, r, False)
    c.bands(im, [(0, INF, col)])
def paint_two(c):
    """tall dark cap, brow band, rainbow arcs over the eyes, slanting blades"""
    cap = c.mask([(-141, 163), (141, 163), (141, 219), (-141, 219)], False, False); c.img[:] = np.where(cap[..., None], c.img*np.array([.40, .36, .35]), c.img*.92); stripe(c, 160, 3, PALE); stripe(c, 164.5, 1.2, RED)
    bl(c, [(3, 134), (6, 148), (18, 156), (32, 153), (40, 138), (38, 112), (31, 88), (20, 68), (5, 60), (3, 80)], [(0, INF, BLACK)])
    bl(c, [(10, 137), (13, 146), (22, 149), (32, 145), (35, 133), (28, 124), (17, 124)], [(-8.8, -7.4, PALE), (-5.8, -4.4, RED), (-2.8, -1.4, PALE), (0, INF, BLACK)])
    bl(c, [(0, 158), (3.4, 146), (3.4, 110), (5, 82), (4, 66), (0, 60)], [(0, INF, PALE), (1.0, 1.8, RED)])
    for i in range(4): z = 121-i*14; bl(c, [(7, z-12), (12, z-11), (33-i*4, z+4), (35-i*4, z-2), (20-i*2, z-14), (8, z-18)], [(0, INF, PALE), (1.4, 2.3, BLACK)])
    for k in range(-4, 5): x = k*32; c.bands(c.mask([(x-9, 168), (x, 200), (x+9, 168), (x, 176)], False, False), [(0, INF, PALE*.8), (1.2, 2.1, BLACK)])
def paint_great(c):
    """pale face, many lines around the eyes, flames that lock into each other"""
    stripe(c, 170, 1.0, BLACK); stripe(c, 167.5, 1.0, RED)
    y = np.array([c.ymap(z) for z in (118, 150)]); up = sm(y[0], y[1], np.arange(c.h)[:, None])*np.ones((1, c.w))
    bl(c, [(4, 128), (6, 146), (18, 155), (32, 152), (40, 136), (38, 112), (30, 86), (18, 66), (5, 60), (4, 90)], [(0, INF, BLACK), (-2.4, -1.4, BLACK)]); bl(c, [(4, 128), (6, 146), (18, 155), (32, 152), (40, 136), (38, 112), (30, 86), (18, 66), (5, 60), (4, 90)], [(-5.0, -3.9, BLACK), (-7.8, -6.7, RED), (-10.6, -9.5, BLACK)], only=up)
    c.bands(c.disc(22, 137, 12), [(0, 1.4, PALE), (4, 5, PALE)])
    F = [(PALE, (0, INF)), (BLACK, (1.3, 2.2)), (PALE, (2.2, INF))]; f = [(a, b, col) for col, (a, b) in F]
    for q in ([(6, 122), (10, 116), (13, 98), (9, 92), (6, 100)], [(36, 128), (37, 108), (29, 90), (20, 92), (27, 104)], [(17, 120), (22, 112), (19, 98), (16, 106)], [(5, 88), (12, 86), (18, 72), (9, 64), (5, 68)], [(27, 86), (24, 74), (18, 78), (15, 90), (21, 88)]): bl(c, q, f)
    bl(c, [(0, 150), (2.4, 130), (2.8, 90), (2.4, 66), (0, 62)], [(0, INF, PALE), (1.0, 1.7, RED)])
    for k in range(-3, 4): c.bands(c.disc(k*38, 192, 6.5, False), [(0, 1.2, BLACK), (2.6, 3.6, RED), (4.6, INF, BLACK)])
# --- shared skins -----------------------------------------------------------------------------------------
save_img(barkcloth(512, 512, (138, 108, 76), 71, .45), MD+'gt_skin'); save_img(barkcloth(256, 256, (92, 72, 50), 72, .3), MD+'gt_rope')
def eye_tex():
    y, x = np.mgrid[0:256, 0:256]; r = np.hypot(x-127.5, y-127.5)/127.5*2; n = fbm(256, 256, 12, 12, 4, .6, 7)[..., None]; r = r+(n[..., 0]-.5)*.05; col = np.zeros((256, 256, 3))+PALE
    for a, b, k in ((0, .22, BLACK), (.22, .34, WHITE), (.34, .46, BLACK), (.46, .60, RED), (.60, .68, BLACK), (.68, .84, WHITE), (.84, .93, BLACK)): col = np.where(((r >= a) & (r < b))[..., None], k, col)
    save_img(col*(.75+.5*n), MD+'gt_eye')
eye_tex()
# --- the giants: body and head are two models, so that the head can turn --------------------------------------
def giant(name, k, armsup, headargs, base, seed, dark):
    b = Mesh(); prof = [(.1, 48), (19, 49), (27, 57), (29.5, 70), (26, 92), (21.5, 130), (19, 190), (17.5, 260), (18, 330), (20.5, 388), (26, 418), (28.5, 436), (26.5, 450), (18, 465), (13.5, 478), (12, 490), (11.6, 502), (.1, 503)]
    n, rows = 24, 40; C = spline(prof, rows); C[:, 0] = np.maximum(C[:, 0], .1); a = np.linspace(-PI, PI, n+1); A, Z = np.meshgrid(a, C[:, 1]); wob = around(rows, n, 4, 10, 4, .5, seed+9)-.5; Rr = C[:, 0][:, None]*(1+wob*.16); bend = 7*np.sin((Z-50)/450*PI)*(1 if seed % 2 else -1)
    X, Y = np.cos(A)*Rr, np.sin(A)*Rr*1.08+bend; P = np.stack([X, Y, Z], -1); v = 1-(C[:, 1]-48)/455; U, V = np.meshgrid(np.linspace(0, 1, n+1), v); b.grid(name+'_body', P, U, V)
    for s in (-1, 1):
        up = 1 if armsup else -1; pts = [(4, s*18, 432), (4, s*42, 436), (6, s*67, 433+6*(up > 0)), (12, s*(74 if up < 0 else 84), 421 if up < 0 else 452), (17, s*(80 if up < 0 else 92), 396 if up < 0 else 480)]; b.tube('gt_skin', pts, [9, 6.5, 5.5, 5, 4], 11, 2, .025, 24)
        e = np.array(pts[-1], float)
        for f in (-1, 0, 1): b.tube('gt_skin', [e, e+(4+f*2, s*f*3.5, up*8), e+(5+f*4, s*f*6, up*15)], [2.2, 1.7, .8], 6, 1, .05, 7)
    b.tube('gt_skin', [(0, -66, 56), (0, -52, 52), (0, -28, 48), (0, 0, 49), (0, 28, 47), (0, 50, 53), (3, 66, 62), (6, 80, 60), (8, 90, 57)], [2, 6, 13, 16, 14, 9, 9.5, 7, 3.5], 14, 2, .02, 40)      # the animal that carries it
    for s in (-1, 1): b.ball('gt_eye', (8+s*6, 68, 69), (3.4, 3.4, 3.4), 8, 5, dirx=(s, .4, .6), uvf=1); b.tube('gt_skin', [(4+s*5, 62, 67), (3+s*9, 58, 78)], [2.6, .6], 6, 1, .05, 6)
    for y in (-26, 24):
        for s in (-1, 1): b.tube('gt_skin', [(s*8, y, 46), (s*17, y*1.16, 34), (s*15, y*1.2, 14), (s*17, y*1.2, 2), (s*17+7, y*1.2, .5)], [8, 6.5, 4.6, 4.2, 2.6], 10, 2, .025, 18)
    img = barkcloth(1024, 2048, base, seed, dark, 13); c = Canvas(img, -62, 62, lambda z: 2048*(1-(z-48)/455)); c.k = 1024/124
    for z, w, col in ((468, 2, BLACK), (473, 3, RED), (479, 2, BLACK), (404, 1.4, BLACK), (399, 2.6, RED), (395, 1.2, BLACK), (118, 1.4, BLACK), (112, 3, RED)): c.bands(c.mask([(-62, z), (62, z), (62, z+w), (-62, z+w)], False, False), [(0, INF, col)], wear=.6)
    for i in range(5):
        z = 372-i*52; bl(c, [(0, z), (7, z-9), (15, z-3), (15, z-10), (7, z-19), (0, z-11)], [(0, INF, BLACK), (1.4, 2.4, PALE)], wear=.55); c.bands(c.disc(0, z-28, 4.6, False), [(0, 1.2, BLACK), (2.4, INF, RED)], wear=.5)
    g = np.linspace(503, 48, 2048)[:, None]; img *= (1-.45*(1-sm(48, 80, g))-.35*sm(462, 500, g))[..., None]; img *= (1-.12*np.cos(np.linspace(-PI, PI, 1024))**2)[None, :, None]; save_img(img, MD+name+'_body')
    b.scaled(k); h = head_mesh(name+'_head', **headargs); h.scaled(k); MODELS[name+'_body'] = Mesh().merge(b, (0, 0, -120)); MODELS[name+'_head'] = h; MODELS['~'+name] = Mesh().merge(b).merge(h, (0, 0, 496*k))
giant('giant1', .60, False, dict(paint=paint_one, seed=11, base=(150, 118, 82)), (158, 126, 88), 21, .5)
giant('giant2', .60, True, dict(paint=paint_two, seed=12, cap=.93, wide=.92, top=226, eyes='ball', base=(140, 108, 76)), (138, 108, 76), 24, .6)
# --- the great head on its stake -------------------------------------------------------------------------------
g = head_mesh('great_head', paint=paint_great, seed=13, base=(178, 148, 108), dark=.35, top=236).scaled(.95); q = Mesh().merge(g, (0, 0, 66)); q.tube('gt_skin', [(0, 0, -20), (1, 0, 30), (0, 1, 72)], [6, 5, 4.4], 10, 2, .02, 8); q.tube('gt_skin', [(0, 0, 286), (0, 2, 300), (2, 1, 312)], [2.4, 1.8, 2.6], 7, 1, .04, 7); MODELS['great'] = q
# --- leaf spirit: round staring eyes, a beak, a coat of leaves -----------------------------------------------------
def leaf_strip():
    W, H = 1024, 512; a = np.zeros((H, W, 4)); y = np.arange(H)[:, None]/H; x = np.arange(W)[None]
    for i in range(130):
        cx = rng.uniform(0, W); w = rng.uniform(9, 20); L = rng.uniform(.72, 1); sw = rng.uniform(-26, 26); shade = rng.uniform(.45, 1.1); hue = rng.random(); d = np.abs((x-(cx+sw*y**2)+W/2) % W-W/2); half = w*np.clip((L-y)/L*3, 0, 1)**.6*(.55+.45*np.minimum(y*5, 1)); m = d < half
        col = (np.array([92, 96, 40])*(1-hue)+np.array([128, 98, 52])*hue)/255*shade; rib = 1+.35*np.exp(-(d/1.6)**2)-.3*(d/np.maximum(half, 1))**2; a[..., :3] = np.where(m[..., None], col*rib[..., None]*(1-.45*(1-y))[..., None], a[..., :3]); a[..., 3] = np.where(m, 1, a[..., 3])
    bg = a[..., 3:] == 0; a[..., :3] = np.where(bg, np.array([80, 76, 36])/255*.7, a[..., :3]); save_img(a, MD+'gt_leaves')
leaf_strip()
def spirit(name, seed, ears, tall=1.0):
    m = Mesh(); n = 34; prof = [(.1, 86), (18, 87), (24, 95), (27, 108), (27, 122), (24, 135), (17, 146), (8, 152), (.1, 153.5)]; C = spline(prof, 22); C[:, 0] = np.maximum(C[:, 0], .1); a = np.linspace(-PI, PI, n+1); A, Z = np.meshgrid(a, C[:, 1]); Rr = np.repeat(C[:, 0][:, None], n+1, 1); P = np.stack([np.cos(A)*Rr*.8, np.sin(A)*Rr*1.12, Z], -1); U, V = np.meshgrid(np.linspace(0, 1, n+1), 1-(C[:, 1]-86)/67.5); m.grid(name, P, U, V)
    img = barkcloth(1024, 512, (198, 176, 138), seed, .25); c = Canvas(img, -85, 85, lambda z: 512*(1-(z-86)/67.5))
    for i in range(7): z = 150-i*4.6; c.bands(c.mask([(-85, z), (85, z), (85, z+1.3), (-85, z+1.3)], False, False), [(0, INF, RED if i % 2 else BLACK)])
    for k in range(10): x = -76.5+k*17; c.bands(c.mask([(x-6, 90), (x, 112), (x+6, 90)], False, False), [(0, INF, BLACK), (1.5, 2.4, WHITE)])
    save_img(img, MD+name)
    for s in (-1, 1):
        d = np.array([1, s*.42, .1]); m.ball('gt_eye', (15, s*15.5, 122), (6.5, 14.5, 14.5), 26, 11, dirx=d, uvf=1)
        if ears == 'wing': m.tube('gt_skin', [(-2, s*22, 134), (-4, s*38, 150), (-5, s*47, 172), (-2, s*42, 188)], [7, 6, 4, .8], 10, 2, .03, 18); m.ball('gt_eye', (0, s*38, 150), (6.6, 6, 6), 12, 6, dirx=(1, s*.1, 0), uvf=1)
        else: m.tube('gt_skin', [(0, s*9, 148), (-3, s*13, 172), (-10, s*10, 196), (-22, s*3, 206)], [6, 4.5, 3, .6], 9, 2, .03, 18)
    m.ball('gt_skin', (26, 0, 103), (17, 15, 4.6), 20, 9, 2, 1); m.ball('gt_skin', (24, 0, 95), (15, 13, 3.8), 20, 9, 2, 1)       # beak
    w = np.linspace(-1, 1, 5); T = np.array([[(24+math.sin(t*1.6)*17-3*t, y*(6.2-2.6*t), 99-t*44+math.sin(t*2)*3) for y in w] for t in np.linspace(0, 1, 9)]); U, V = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 9)); m.grid('gt_tongue', T, U, V, weld=False); m.grid('gt_tongue', T-(1.2, 0, 0), U, V, True, weld=False)
    for z0, z1, r0, r1, o in ((94, 46, 17, 33, 0), (72, 20, 22, 40, .3), (50, 0, 25, 43, .6), (100, 74, 15, 30, .8)):
        a = np.linspace(-PI, PI, 25); t = np.linspace(0, 1, 5); A, Tt = np.meshgrid(a, t); r = r0+(r1-r0)*np.sin(Tt*PI/2)*(1+.07*np.sin(A*5+o*9)); P = np.stack([np.cos(A)*r*.9, np.sin(A)*r, z0+(z1-z0)*Tt**1.25], -1); U, V = np.meshgrid(np.linspace(o, o+1, 25), t); m.grid('gt_leaves', P, U, V)
    return Mesh().merge(m.scaled(tall), (0, 0, -50))        # lit at chest height, dv_giants.cpp lifts it again
save_img((.7+.6*fbm(64, 64, 6, 6, 3, .6, 3))[..., None]*np.array([168, 34, 24])/255, MD+'gt_tongue')
MODELS['spirit1'] = spirit('spirit1', 31, 'wing', .82); MODELS['spirit2'] = spirit('spirit2', 32, 'horn', .74)
# --- carved post: three faces above each other with pierced wings --------------------------------------------------
def flat_face(c, x, y, s, style, pal=(BLACK, RED, WHITE, YEL)):
    K, Rd, Wh, Y = pal; q = lambda p: [(x+a*s, y+b*s) for a, b in p]; mk = lambda p: c.mask(q(p), False)|c.mask(q([(-a, b) for a, b in p]), False); o = lambda B: [(a*s, b*s, col) for a, b, col in B]
    c.bands(mk([(0, 1.25), (.55, 1.1), (.9, .55), (.85, -.1), (.5, -.85), (0, -1.15)]), o([(-.09, 0, K), (0, 9, Rd if style % 2 else Wh), (.05, .11, Y if style % 2 else K)]))
    c.bands(mk([(.08, .5), (.4, .72), (.74, .5), (.72, .1), (.4, -.02), (.12, .15)]), o([(0, 9, K), (.06, .11, Wh)])); c.bands(c.disc(x+.41*s, y+.34*s, .2*s, False)|c.disc(x-.41*s, y+.34*s, .2*s, False), o([(0, 9, Wh), (.06, 9, Rd), (.12, 9, K)]))
    c.bands(mk([(0, .5), (.08, .2), (.2, -.2), (.1, -.32), (0, -.3)]), o([(0, 9, Y), (.03, .06, K)])); c.bands(mk([(0, -.48), (.36, -.4), (.46, -.6), (.3, -.8), (0, -.84)]), o([(0, 9, K)]))
    for i in range(-3, 4): c.bands(c.mask(q([(i*.11-.04, -.5), (i*.11+.04, -.5), (i*.11, -.63)]), False, False), o([(0, 9, Wh)]))
    c.bands(mk([(.52, -.02), (.8, -.1), (.62, -.5), (.5, -.35)]), o([(0, 9, K), (.05, .1, Wh)]))
def post():
    m = Mesh(); Hh = 236; n = 26; rows = 62; z = np.linspace(-12, Hh, rows); r = 12.5+1.8*np.cos((z-30)/68*2*PI); r[-3:] = [9, 5, .1]; a = np.linspace(-PI, PI, n+1); A, Z = np.meshgrid(a, z); Rr = np.repeat(r[:, None], n+1, 1)
    for cz in (52, 120, 188): f = np.exp(-(A/.55)**4); Rr = Rr+f*(3.5*np.exp(-((Z-cz-14)/4)**2)+4.5*np.exp(-((Z-cz-2)/8)**2)*np.exp(-(A/.2)**2)+3*np.exp(-((Z-cz+15)/6)**2))-2.5*np.exp(-((Z-cz-34)/3)**2)
    P = np.stack([np.cos(A)*Rr, np.sin(A)*Rr, Z], -1); U, V = np.meshgrid(np.linspace(0, 1, n+1), 1-(z+12)/(Hh+12)); m.grid('post', P, U, V); img = barkcloth(512, 2048, (150, 52, 32), 41, .55); c = Canvas(img, -40, 40, lambda q: 2048*(1-(q+12)/(Hh+12)))
    for i, cz in enumerate((52, 120, 188)): flat_face(c, 0, cz, 19, i)
    for cz in (18, 86, 154, 222):
        for d, col in ((0, BLACK), (3, WHITE), (6, BLACK)): c.bands(c.mask([(-40, cz+d-4), (40, cz+d-4), (40, cz+d-2), (-40, cz+d-2)], False, False), [(0, INF, col)])
        for k in range(8): c.bands(c.mask([(-40+k*10, cz+4), (-35+k*10, cz+11), (-30+k*10, cz+4)], False, False), [(0, INF, YEL if k % 2 else WHITE)])
    save_img(img, MD+'post')
    W, H = 512, 1024; img = barkcloth(W, H, (196, 178, 146), 42, .3); al = np.zeros((H, W), bool); c = Canvas(img, 0, 50, lambda q: H*(1-q/100)); D = lambda p, B: c.bands(c.mask(p, False), B)
    out = [(0, 4), (16, 6), (34, 16), (44, 32), (34, 40), (46, 52), (47, 72), (34, 86), (18, 97), (4, 99), (0, 96)]; M = c.mask(out, False); al |= M; c.bands(M, [(0, 1.8, BLACK), (1.8, 3.6, RED)])
    holes = [[(8, 14), (24, 18), (30, 27), (16, 25)], [(8, 32), (22, 33), (28, 42), (14, 46)], [(36, 54), (40, 68), (32, 78), (30, 64)], [(8, 54), (20, 52), (24, 66), (12, 72)], [(8, 80), (22, 76), (24, 84), (10, 91)]]
    for h in holes: q = c.mask(h, False); c.bands(q, [(-3.2, -2.2, RED), (-1.4, 0, BLACK)]); al &= ~q
    c.bands(c.disc(37, 28, 3.6, False), [(0, 1, BLACK), (1, 2.2, WHITE), (2.2, INF, RED)]); c.bands(c.disc(28, 50, 4, False), [(0, 1, BLACK), (1, 2.4, YEL), (2.4, INF, BLACK)]); save_img(np.dstack([img, al.astype(float)]), MD+'post_wing')
    for s in (-1, 1):
        for z0, w, h in ((24, 40, 88), (120, 34, 92)):
            G = np.array([[(-2-3*t, s*(10+w*t), z0+h*u) for t in np.linspace(0, 1, 4)] for u in np.linspace(1, 0, 5)]); U, V = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 5)); m.grid('post_wing', G, U, V, weld=False); m.grid('post_wing', G-(2.2, 0, 0), U, V, True, weld=False)
    return m
MODELS['post'] = post()
def drum():
    m = Mesh(); Hh = 196; n = 30; rows = 46; C = spline([(17, -14), (18, 10), (19.5, 60), (18.5, 108), (15, 119), (20, 128), (23, 150), (21, 172), (13, 190), (.1, 196)], rows); C[:, 0] = np.maximum(C[:, 0], .1); a = np.linspace(-PI, PI, n+1); A, Z = np.meshgrid(a, C[:, 1]); Rr = np.repeat(C[:, 0][:, None], n+1, 1); slit = np.exp(-(A/.17)**6)*sm(12, 18, Z)*(1-sm(98, 104, Z)); Rr = Rr*(1-.62*slit)+3.5*np.exp(-((np.abs(A)-.32)/.1)**2)*sm(8, 16, Z)*(1-sm(100, 108, Z))
    Rr = Rr+np.exp(-(A/.2)**2)*np.exp(-((Z-147)/12)**2)*7+np.exp(-(A/.7)**4)*(4*np.exp(-((Z-168)/4)**2)+3*np.exp(-((Z-129)/4)**2)); P = np.stack([np.cos(A)*Rr, np.sin(A)*Rr, Z], -1); v = 1-(C[:, 1]+14)/210; U, V = np.meshgrid(np.linspace(0, 1, n+1), v); m.grid('drum', P, U, V)
    img = barkcloth(1024, 1024, (104, 92, 74), 51, .5); moss = sm(.5, .66, fbm(1024, 1024, 6, 6, 5, .55, 53))[..., None]*.6; img = img*(1-moss)+np.array([66, 82, 36])/255*(.6+.8*fbm(1024, 1024, 40, 40, 3, .6, 54))[..., None]*moss; c = Canvas(img, -62, 62, lambda q: 1024*(1-(q+14)/210)); bl(c, [(0, 14), (3, 20), (3, 98), (0, 103)], [(0, INF, BLACK*.4)])
    for i in range(3): bl(c, [(26, 24+i*28), (40, 32+i*28), (52, 24+i*28), (40, 42+i*28)], [(0, 1.4, BLACK), (3, 4, PALE*.8)])
    bl(c, [(2, 131), (12, 134), (15, 130), (8, 126)], [(0, INF, BLACK)]); save_img(img, MD+'drum')
    for s in (-1, 1): m.ball('gt_eye', (20.5, s*10.5, 154), (3.6, 9.2, 9.2), 22, 9, dirx=(1, s*.45, 0), uvf=1)
    return m
MODELS['drum'] = drum()
# --- seated elder in the manner of the Sepik river: a long mask with spirals, tube eyes and a wide mouth ------------------
def sitter():
    m = Mesh(); n, h = 31, 54; u = np.linspace(-1, 1, n); v = np.linspace(0, 1, h); Uu, Vv = np.meshgrid(u, v); w = 19*np.clip(1-np.abs(2*Vv-1)**3.4, 0, 1)**.5*(.86+.16*Vv); Y = Uu*w; Zz = Vv*80; q = lambda y, z, sy, sz: np.exp(-((np.abs(Y)-y)/sy)**2-((Zz-z)/sz)**2)
    X = 9*np.sqrt(np.clip(1-Uu**2*.96, 0, 1))*np.clip(np.sin(PI*np.clip(Vv, .01, .99)), 0, 1)**.35+2.2*np.exp(-(Y/1.6)**2)*sm(18, 26, Zz)+5.5*np.exp(-(Y/(1.2+np.clip(30-Zz, 0, 12)*.33))**2)*np.exp(-((Zz-19)/5.5)**2)-2.6*q(8.5, 46, 4, 8)-1.8*q(8, 62, 4.5, 7)+1.8*np.exp(-((np.abs(Uu)-.95)/.07)**2)+1.6*np.exp(-(Y/12)**4)*np.exp(-((Zz-10.5-(np.abs(Y)/11)**2*3)/3.4)**2)
    P = np.stack([X, Y, Zz], -1); mk = Mesh(); mk.grid('sitter_mask', P, .5+Y/40, 1-Zz/80); mk.grid('gt_skin', np.stack([np.minimum(X-2.2, 1.0), Y, Zz], -1), Uu, Vv*3, True)
    for s in (-1, 1):
        mk.tube('gt_skin', [(4, s*9, 45), (10, s*9.4, 44.5), (13.5, s*9.6, 44)], [3.2, 2.9, 2.7], 12, 1, .05, 7); mk.ball('gt_eye', (13.4, s*9.6, 44), (1, 2.5, 2.5), 12, 6, dirx=(1, 0, 0), uvf=1); mk.tube('gt_rope', [(13, s*3.2, 20), (15.5, s*6.5, 20.5), (14.5, s*8.6, 25), (13, s*8, 28)], [.9, .8, .3], 7, 1, .05, 9)
        for i in range(16): t = i/15; a = s*(.12+t*1.5); mk.tube('gt_rope', [(1, 14*math.sin(a), 64+15*math.cos(a)), (-2, 21*math.sin(a), 68+19*math.cos(a)), (-7, 26*math.sin(a)+rng.normal(0, 1.5), 60+20*math.cos(a)-8*t)], [.9, .7, .2], 4, 1, .05, 5)
    img = barkcloth(1024, 2048, (206, 182, 146), 65, .25); c = Canvas(img, -20, 20, lambda z: 2048*(1-z/80), .5); OC = np.array([.62, .36, .22]); DK = BLACK*1.5
    out = [(0, 1.5), (9, 3.5), (15, 11), (17.6, 28), (18.2, 50), (16.5, 68), (10, 78), (0, 74)]; c.bands(c.mask(out), [(0, .35, DK), (1.6, 1.95, OC), (2.3, 2.6, OC), (3.0, 3.25, DK)])
    comma = [(5.0, 66), (7.4, 67.6), (9.0, 65.6), (8.0, 63.6), (7.2, 64), (11, 61.5), (13.3, 54), (13.2, 47), (11.6, 48), (11.8, 54), (9.4, 60.5), (6.2, 63)]; ln = [(-9.6+i*.9, -9.6+i*.9+.36, OC if i % 3 else DK) for i in range(10)]
    y = np.array([c.ymap(z) for z in (30, 36)]); up = sm(y[0], y[1], np.arange(c.h)[:, None])*sm(1.0, 1.8, np.abs(np.linspace(-20, 20, c.w)))[None]*(1-sm(15.0, 15.6, np.abs(np.linspace(-20, 20, c.w))))[None]; c.bands(c.mask(comma), ln+[(0, INF, DK)], only=up)
    c.bands(c.disc(9.4, 45.4, 4.2, sy=.95), [(-1.5, -1.1, DK), (0, INF, DK)]); bl(c, [(4, 33), (8, 29.5), (13.5, 32), (15.3, 39), (14.4, 38.6), (12.6, 34), (8, 31.6), (5, 34)], [(0, INF, DK), (-1.2, -.9, OC)])
    bl(c, [(1.0, 23), (4.5, 24), (6.6, 21), (4.5, 17), (1.2, 16.5)], [(0, INF, DK*1.6), (-1.0, -.7, OC)]); bl(c, [(0, 7.2), (6, 8.4), (10.8, 12), (11.4, 14.6), (9, 14.4), (5, 12.4), (0, 11.8)], [(-1.6, -1.2, OC), (-.6, 0, DK), (0, INF, OC*1.05)])
    for i in range(-9, 10): z = 9.6+(abs(i)/9)**2*3.4; c.bands(c.mask([(i*1.1-.42, z-1.9), (i*1.1+.42, z-1.9), (i*1.1+.42, z+1.9), (i*1.1-.42, z+1.9)], False, False), [(0, INF, PALE), (.0, .16, DK)])
    c.bands(c.mask([(-10, z) for z in (9.8, 10.2)]+[(10, 10.2), (10, 9.8)], False, False), [(0, INF, DK)]); c.bands(c.disc(14.6, 26, 1.3), [(0, .35, DK), (.8, INF, WHITE)]); c.bands(c.mask([(0, 28), (.35, 40), (.3, 60), (0, 73)]), [(0, INF, DK)]); save_img(img, MD+'sitter_mask')
    T = lambda p, r, k=14: m.tube('elder', p, r, 12, 2, .02, k)
    T([(0, 0, 40), (0, 0, 52), (0, 0, 66), (0, 0, 82), (0, 0, 88)], [9, 7.6, 8.4, 11, 4], 20)
    for s in (-1, 1):
        T([(0, s*7, 82), (0, s*14, 79), (1, s*17.5, 70), (3, s*17, 52), (13, s*13.5, 41), (18, s*11.5, 38)], [6, 6.4, 5, 3.9, 3.1, 2.6], 24); T([(0, s*6, 42), (10, s*8, 42), (19, s*9, 38), (18, s*8.6, 20), (16, s*8.6, 3)], [6.5, 6, 5, 3.6, 3.2], 24); T([(13, s*8.6, 2), (20, s*9, 2), (25, s*9.6, 1.4)], [3, 2.8, 1.6], 8); m.tube('gt_rope', [(4.6*math.cos(a)+.6, s*17.4+4.6*math.sin(a), 66) for a in np.linspace(0, 2*PI, 9)], .8, 5, 3, .1)
        for f in range(4): T([(17, s*(9+f*1.8), 38.5), (21.5, s*(8.6+f*1.9), 37.5), (23.5, s*(8.6+f*2), 34)], [1.0, .9, .6], 6)
    m.ball('elder', (0, 0, 34), (17, 21, 4.6), 24, 9, 4, 2); m.ball('elder', (6, 0, -1), (28, 26, 4), 26, 8, 5, 2)
    for sx in (-1, 1):
        for s in (-1, 1): T([(sx*9, s*14, 33), (sx*13, s*19, 22), (sx*8, s*15, 13), (sx*11, s*17, 0)], [4, 3.4, 3.2, 3.6], 14)
    save_img(barkcloth(512, 512, (112, 104, 88), 66, .5), MD+'elder')
    MODELS['mask'] = mk
    for t, V, N, UV, F in mk.parts: a = -.10; Rm = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); m.parts.append([t, V@Rm.T+np.array([7, 0, 78]), N@Rm.T, UV, F])
    return m
MODELS['sitter'] = sitter()
# --- painted front of the spirit house, and shields ------------------------------------------------------------------
def facade():
    W = 2048; img = barkcloth(W, W, (150, 92, 58), 61, .4); c = Canvas(img, -100, 100, lambda q: W*(1-q/200)); z = 4
    for row, (h, n) in enumerate(((44, 7), (40, 6), (36, 5), (30, 3), (24, 2), (18, 1))):
        half = 96*(1-(z+h*.55)/200)
        for i in range(n): x = 0 if n == 1 else -half+h*.32+(2*half-h*.64)*i/(n-1); flat_face(c, x, z+h*.5, h*.335, row+i)
        c.bands(c.mask([(-100, z-1.6), (100, z-1.6), (100, z+.6), (-100, z+.6)], False, False), [(0, .5, BLACK), (.5, INF, WHITE)]); z += h+1.5
    save_img(img, BASE+'/textures/gt/facade')
facade()
def finish():
    for k, m in MODELS.items():
        if k[0] != '~': print(k, m.md3(MD+k+'.md3'))
finish()
if PREV:
    from preview import shot
    os.makedirs(PREV, exist_ok=True)
    for k in ('~giant1', '~giant2', 'great', 'spirit1', 'spirit2', 'post', 'drum', 'sitter'): shot(MODELS[k], MD, PREV+'/'+k.strip('~')+'.png')
    for k in ('giant1_head', 'giant2_head'): shot(MODELS[k], MD, PREV+'/'+k+'.png')
