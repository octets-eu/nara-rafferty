"""Pictures and models of the island: painted ground, details, stone, sea, sky, stone houses. Usage: venv/bin/python island/make_island_art.py [land|tex|sky|houses|grass|rocks]"""
import os, sys, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']
from land import *; from PIL import Image; from scipy import ndimage as nd; import gtlib
BASE = HERE+'/../../game/base'; TX = BASE+'/textures/is'; os.makedirs(TX+'/env', exist_ok=True); MD = BASE+'/models/map_objects/is'; os.makedirs(MD, exist_ok=True); SRC = HERE+'/sources/'; what = sys.argv[1:] or ['land', 'tex', 'sky', 'houses', 'grass', 'rocks', 'book']
src = lambda n, s=1024: np.asarray(Image.open(SRC+n+'.jpg').convert('RGB').resize((s, s), Image.LANCZOS), float)/255
def save(a, n, q=92): Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(TX+'/'+n, quality=q)
mix = lambda a, b, t: a*(1-t[..., None])+np.asarray(b)*t[..., None]
if 'land' in what:
    N = 4096; xs = (np.arange(N)+.5)/N*W-HX; ys = (np.arange(N)+.5)/N*H-HY; Z = np.zeros((N, N), 'f4')
    for k in range(0, N, 256): Z[k:k+256] = height(*np.meshgrid(xs, ys[k:k+256]))
    X, Y = np.meshgrid(xs, ys); gy, gx = np.gradient(Z, H/N, W/N); slope = np.hypot(gx, gy); n1 = fbm(X/900, Y/900, 5, 1); n2 = fbm(X/260, Y/260, 4, 3); n3 = fbm(X/70, Y/70, 3, 5); wet = nd.gaussian_filter(Z, 30)-Z
    green, lush, brown, heather, bracken = map(np.array, ((.300, .330, .160), (.240, .320, .135), (.360, .310, .190), (.310, .240, .235), (.355, .275, .160))); rock, sand, damp, earth, straw, peat = map(np.array, ((.375, .370, .350), (.700, .625, .475), (.430, .375, .280), (.345, .285, .200), (.455, .415, .225), (.160, .125, .095)))
    n4 = fbm(X/2100+3, Y/2100, 4, 0); n5 = fbm(X/420+7, Y/420+2, 4, 2); L = lambda *a: np.clip(np.prod(a, 0), 0, 1); road_, _ = road(X, Y); p = np.minimum(way(X, Y, GLEN), np.minimum(way(X, Y, GLEN2), way(X, Y, GLEN3))); q = np.hypot(X-QUARRY[0], Y-QUARRY[1])+240*(n1-.5); dh = np.min([np.hypot(X-a, Y-b) for a, b, *_ in HOUSES], 0)
    up = sm(150, 950, Z+900*(n1-.5))*.9; w_lush = sm(3, 34, wet+30*(n2-.5))*(1-up)*.9; w_heath = sm(.53, .61, n1+.20*(n2-.5))*sm(160, 560, Z)*.85; w_brack = sm(.56, .64, fbm(X/520+9, Y/520, 4, 6)+.12*(n5-.5))*sm(90, 300, Z)*.85; w_rock = np.maximum(sm(.62, .95, slope+.5*(n2-.5))*.95, sm(1500, 2300, Z+900*(n2-.5))*.6); w_quarry = (1-sm(QUARRY[2]-60, QUARRY[2]+120, q))*.9
    c = np.broadcast_to(green, (N, N, 3)).copy(); c = mix(c, straw, sm(.44, .58, n4+.30*(n5-.5))*.85); c = mix(c, lush*.85, sm(.56, .68, n5+.25*(n1-.5))*.55); c = mix(c, brown, up); c = mix(c, straw*.9, up*sm(.52, .62, n5)*.5); c = mix(c, lush, w_lush); c = mix(c, heather, w_heath); c = mix(c, bracken, w_brack)
    hag = sm(.645, .72, fbm(X/330+20, Y/330, 4, 3)+.10*(n3-.5))*sm(0, 14, wet+10)*(1-sm(.22, .40, slope))*sm(110, 240, Z); c = mix(c, peat*1.25, hag*.62)                                     # dark peat in the hollows
    t = (Z+90*(n5-.5)+46*(n2-.5))/44 % 1; c = c*(1-(np.exp(-((t-.5)/.13)**2)*sm(.24, .42, slope)*(1-sm(.60, .80, slope))*sm(.50, .62, fbm(X/240+5, Y/240+8, 3, 6))*.20)[..., None])         # tracks of sheep along the slopes
    hill = (1-sm(.80, 1.0, np.hypot((X+536)/1750, (Y-CLIFF)/1500)))*(1-(1-sm(420, 640, np.abs(Y-EXIT[1])+.3*np.maximum(0, X-EXIT[0])))*(X < EXIT[0]+230)); w_rock = w_rock*(1-.75*hill)          # the hill over the hangar is green like the others
    c = mix(c, rock, w_rock); c = mix(c, earth*1.12, (1-sm(26, 58, p+46*(n2-.5)))*.8*(Z > 20)); c = mix(c, earth*1.05, (1-sm(130, 330, dh+190*(n2-.5)))*.55)
    e = road_+34*(n2-.5); chips = np.array([.50, .485, .45]); c = mix(c, rock*1.05, w_quarry); c = mix(c, chips, (1-sm(QUARRY[2]-260, QUARRY[2]-20, q))*sm(.42, .60, n2)*.7)
    c = mix(c, np.array([.455, .385, .280]), (1-sm(RHALF-14, RHALF+16, e))*.92); c = mix(c, np.array([.50, .44, .335]), (1-sm(8, 46, e))*.6); c = mix(c, earth*.8, np.exp(-((e-RHALF-6)/13)**2)*.45)
    yard = np.hypot((X+1760)*.8, Y-EXIT[1])*1.6+150*(n2-.5)+90*(n1-.5); c = mix(c, earth*.95, (1-sm(300, 560, yard))*.75)          # trodden ground in front of the small way into the hill
    beach = 1-sm(26, 66, Z+34*(n2-.5)); c = mix(c, sand, beach); c = mix(c, damp, (1-sm(3, 15, Z+7*(n2-.5)))*.85); c = mix(c, np.array([.20, .25, .20]), (1-sm(-70, -12, Z))*.85); c *= (.76+.48*n3)[..., None]*(.86+.28*n2)[..., None]*1.50
    c *= (1-.30*sm(.52, .62, fbm(X/3600+11, Y/3000+5, 4, 1))*sm(0, 40, Z))[..., None]                                                                                         # shadows of the clouds
    K = np.full((N, N), 1, 'uint8'); K[w_lush > .45] = 2; K[up > .50] = 3; K[w_heath > .42] = 4; K[w_brack > .42] = 5; K[(Z < 105+50*(n5-.5))] = 6; K[w_rock > .5] = 7; K[(Z < 46) | (road_ < 125) | (p < 60) | (q < QUARRY[2]+60) | (dh < 215) | (hag > .6) | (yard < 520)] = 0
    np.save(HERE+'/kinds.npy', K[4::8, 4::8]); print('kinds', dict(zip(KINDS, (np.bincount(K[Z > 0], minlength=8)/(Z > 0).sum()).round(2))))
    c = np.roll(c, (N//2, N//2), (0, 1)); save(c, 'land.jpg', 90); Image.fromarray((np.clip(np.roll(c, (N//2, N//2), (0, 1))[::-1], 0, 1)*255).astype('uint8')).resize((1600, 1200), Image.LANCZOS).save(sys.argv[2], 'PNG') if len(sys.argv) > 2 and sys.argv[2].endswith('png') else None
if 'grass' in what:
    from PIL import ImageDraw
    def tuft(name, seed, draw, S=256, k=4):
        r = np.random.default_rng(seed); im = Image.new('RGBA', (S*k, S*k), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), r, S*k); a = np.asarray(im.resize((S, S), Image.LANCZOS), float)/255; al = np.clip(a[..., 3]*1.35, 0, 1); rgb = a[..., :3]; s = al > .3
        i = nd.distance_transform_edt(~s, return_distances=False, return_indices=True); rgb = rgb[tuple(i)]; Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al])*255).astype('uint8'), 'RGBA').save(TX+'/'+name+'.png')      # colour goes on under the transparent parts: no dark rims
    def blade(d, r, S, x, h, lean, w, col, foot=1.0):
        P = [(x+lean*t**1.9*S, S*foot-h*S*(t-.18*abs(lean)*t**3)) for t in np.linspace(0, 1, 12)]; col = np.array(col)*r.uniform(.78, 1.2)
        for i in range(11): t = i/11; c = np.clip(col*(.55+.62*t), 0, 1); d.line([P[i], P[i+1]], fill=tuple(int(v*255) for v in c)+(255,), width=max(2, int(w*S*(1-t*.82))))
        return P[-1]
    def grass(n, h, cols, w=.016, spread=.40, lean=.22, heads=None):
        def f(d, r, S):
            for i in range(n):
                u = r.normal(0, .5); u = float(np.clip(u, -1, 1)); x = S*(.5+u*spread*.62); H_ = r.uniform(*h)*(1-.25*abs(u)); e = blade(d, r, S, x, H_, u*lean+r.normal(0, .06), w*r.uniform(.7, 1.3), cols[r.integers(len(cols))])
                if heads and r.random() < heads[0]: s = heads[2]*S; c = tuple(int(v*255) for v in heads[1])+(255,); d.ellipse([e[0]-s*.45, e[1]-s, e[0]+s*.45, e[1]+s], fill=c)
        return f
    def fern(d, r, S):
        for k_ in range(13):
            u = r.uniform(-1, 1); x = S*(.5+u*.12); H_ = r.uniform(.45, .92); lean = u*.55; col = np.array(((.40, .26, .12), (.46, .32, .15), (.32, .31, .13), (.29, .34, .13))[r.integers(4)])*r.uniform(.8, 1.2); P = [(x+lean*t**1.6*S, S-H_*S*(t-.22*t**3)) for t in np.linspace(0, 1, 26)]; cc = lambda m: tuple(int(v) for v in np.clip(col*m, 0, 1)*255)+(255,)
            d.line(P, fill=cc(.6), width=int(.010*S))
            for i in range(5, 26):
                l = .085*S*((26-i)/21)**.75; ax, ay = P[i][0]-P[i-1][0], P[i][1]-P[i-1][1]; L_ = math.hypot(ax, ay); ax, ay = ax/L_, ay/L_
                for s in (-1, 1): d.line([P[i], (P[i][0]+(ax*.45-s*ay)*l, P[i][1]+(ay*.45+s*ax)*l+.03*S)], fill=cc(r.uniform(.7, 1.15)), width=int(.0085*S))
    def heath(d, r, S):
        for k_ in range(150):
            u = r.normal(0, .42); x = S*(.5+np.clip(u, -1, 1)*.40); H_ = r.uniform(.25, .78)*(1-.35*u*u); e = blade(d, r, S, x, max(H_, .1), u*.12+r.normal(0, .05), .009, ((.20, .17, .10), (.25, .22, .12), (.17, .19, .09))[r.integers(3)])
            for j in range(r.integers(2, 7)): s = r.uniform(.006, .013)*S; y = e[1]+j*.026*S; a = e[0]+r.normal(0, .010)*S; c = np.array(((.50, .27, .42), (.42, .22, .33), (.58, .36, .48), (.36, .22, .20))[r.integers(4)])*r.uniform(.75, 1.1); d.ellipse([a-s, y-s, a+s, y+s], fill=tuple(int(v*255) for v in c)+(255,))
    G1, G2, G3 = (.36, .42, .17), (.44, .45, .21), (.52, .48, .26)
    tuft('g_short', 1, grass(80, (.30, .85), (G1, G1, G2), .014)); tuft('g_tall', 2, grass(42, (.45, .97), (G2, G3, (.60, .54, .32)), .010, .30, .26, (.5, (.50, .40, .24), .020))); tuft('g_rush', 3, grass(46, (.45, .97), ((.17, .27, .11), (.21, .32, .13), (.27, .33, .15)), .011, .24, .13, (.25, (.26, .17, .09), .016)))
    tuft('g_moor', 4, grass(85, (.35, .95), ((.50, .40, .19), (.56, .45, .23), (.42, .37, .18)), .011, .34, .30)); tuft('g_dune', 5, grass(50, (.45, .97), ((.52, .54, .33), (.62, .60, .40), (.44, .48, .27)), .012, .28, .36)); tuft('g_fern', 6, fern); tuft('g_heath', 7, heath)
if 'rocks' in what:
    n = 1024; a = np.asarray(Image.open(SRC+'rock_face_03.jpg').convert('RGB').resize((n, n), Image.LANCZOS), float)/255; l = a.mean(2); l /= l.mean(); XX, YY = np.meshgrid(np.arange(n)/n, np.arange(n)/n); import gtlib as gl; m1, m2 = gl.fbm(n, n, 5, 5, 6, .55, 5), gl.fbm(n, n, 22, 22, 4, .6, 8)
    c = l[..., None]**.85*np.array([.50, .495, .475]); c = mix(c, np.array([.68, .69, .62])*(.5+.5*l[..., None]), sm(.58, .66, m2)*.55); c = mix(c, np.array([.36, .40, .20])*(.55+.45*l[..., None]), sm(.54, .64, m1+.3*(m2-.5))*.75); save(c, 'boulder.jpg')
    def ico(s):
        t = (1+5**.5)/2; V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]; V = [np.array(v)/np.linalg.norm(v) for v in V]; F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        for _ in range(s):
            E, O = {}, []
            def m(a, b):
                k = (min(a, b), max(a, b))
                if k not in E: v = V[a]+V[b]; V.append(v/np.linalg.norm(v)); E[k] = len(V)-1
                return E[k]
            for a, b, c_ in F: x, y, z = m(a, b), m(b, c_), m(c_, a); O += [(a, x, z), (b, y, x), (c_, z, y), (x, y, z)]
            F = O
        return np.array(V), np.array(F)
    HULLS = []
    for k in range(6):
        r = np.random.default_rng(60+k); nn = r.normal(size=(15, 3)); nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn = np.vstack([nn, [(0, 0, 1)]]); hh = r.uniform(.62, 1.0, 16); hh[-1] = r.uniform(.5, .8); sc = np.array([r.uniform(.9, 1.25), r.uniform(.7, 1.0), r.uniform(.62, .95)])
        rad = lambda D: (np.maximum(D@nn.T/hh, 1e-3)**14).sum(1)**(-1/14)
        for lod, s in (('', 3), ('_m', 2), ('_s', 1)):
            D, F = ico(s); V = D*rad(D)[:, None]; w = .045*(fbm(D[:, 0]*3+9, D[:, 1]*3+D[:, 2]*2.3+9, 3, k)-.5)*2 if s > 1 else 0; V = V*(1+np.reshape(w, (-1, 1)) if s > 1 else 1)*sc*32; M = gtlib.Mesh(); F = np.where((np.einsum('ij,ij->i', np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), V[F].sum(1)) > 0)[:, None], F, F[:, ::-1]); ax = np.abs(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])).argmax(1); M.add('boulder', V[F].reshape(-1, 3), np.concatenate([V[f][:, [i for i in range(3) if i != a_]]/80 for f, a_ in zip(F, ax)]), np.arange(3*len(F)).reshape(-1, 3)); fn = MD+'/rock%d%s.md3' % (k, lod); M.md3(fn); b = open(fn, 'rb').read().replace(b'map_objects/gt/', b'map_objects/is/'); open(fn, 'wb').write(b)
        D, _ = ico(0); HULLS.append((D*rad(D)[:, None]*sc*32*.97).round(2).tolist())
    import json; json.dump(HULLS, open(HERE+'/rocks.json', 'w')); print('6 rocks')
if 'book' in what:
    import gtlib as gl; n = 256; yy, xx = np.mgrid[0:n, 0:n]/n; f = gl.fbm(n, n, 8, 8, 5, .55, 41); lea = np.array([.40, .17, .10])*(.65+.7*f)[..., None]; edge = np.minimum(np.minimum(xx, 1-xx), np.minimum(yy, 1-yy)); gold = np.array([.80, .62, .28]); g = np.exp(-((edge-.075)/.008)**2)+np.exp(-((edge-.10)/.004)**2); rr = np.hypot(xx-.5, yy-.45); g = g+np.exp(-((rr-.17)/.010)**2)+(rr < .15)*(np.cos(np.arctan2(yy-.45, xx-.5)*5+rr*40) > .55)*.8+((edge < .17) & (abs(np.abs(xx-.5)-np.abs(yy-.5)) < .035))*.8; lea = mix(lea, gold*(.7+.5*f)[..., None], np.clip(g, 0, 1)*.85); save(lea, 'book.jpg')
    pg = np.array([.86, .80, .64])*(.72+.28*np.sin(yy*n*1.9)*.5+.25*f)[..., None]; save(pg, 'book_pages.jpg'); save(np.array([.86, .82, .70])*(.85+.25*f)[..., None], 'candle.jpg'); fl = np.clip(1.25-np.hypot((xx-.5)*3.6/(.35+yy*.9), (yy-.62)*2.3), 0, 1)**1.3; save(fl[..., None]*np.array([1., .72, .30])+np.clip(fl-.6, 0, 1)[..., None]*np.array([.4, .6, .8]), 'flame.jpg')
    def boxm(M, tex, lo, hi, faces='xyzXYZ', turn=0):
        c, s = math.cos(turn), math.sin(turn)
        for fc in faces:
            k = 'xyz'.index(fc.lower()); i, j = [q for q in range(3) if q != k]; P = np.zeros((4, 3)); P[:, k] = hi[k] if fc.isupper() else lo[k]; P[:, i] = [lo[i], hi[i], hi[i], lo[i]]; P[:, j] = [lo[j], lo[j], hi[j], hi[j]]; T = np.array([(0, 1, 2), (0, 2, 3)]); nn = np.cross(P[1]-P[0], P[2]-P[0]); T = T if nn[k]*(1 if fc.isupper() else -1) > 0 else T[:, ::-1]; Q = P.copy(); Q[:, 0], Q[:, 1] = P[:, 0]*c-P[:, 1]*s, P[:, 0]*s+P[:, 1]*c; M.add(tex, Q, [(0, 0), (1, 0), (1, 1), (0, 1)], T, weld=False)
    def out(M, name): M.md3(MD+'/'+name+'.md3'); d = open(MD+'/'+name+'.md3', 'rb').read().replace(b'map_objects/gt/', b'map_objects/is/'); open(MD+'/'+name+'.md3', 'wb').write(d)
    M = gtlib.Mesh(); boxm(M, 'book', (-9, -6.5, 0), (9, 6.5, .9)); boxm(M, 'book', (-9, -6.5, 4.3), (9, 6.5, 5.2)); boxm(M, 'book', (-9, -6.7, .2), (9, -5.9, 5.0), 'yxXY'); boxm(M, 'book_pages', (-8.3, -6, .9), (8.3, 5.9, 4.3), 'xXY'); out(M, 'book')
    M = gtlib.Mesh(); M.tube('candle', [(0, 0, 0), (0, 0, 7)], [1.7, 1.5], n=10); M.tube('candle', [(4, 2, 0), (4, 2, 4)], [1.5, 1.4], n=10); out(M, 'candles'); M = gtlib.Mesh()
    for x, y, z in ((0, 0, 9.6), (4, 2, 6.6)): M.add('flame', [(x, y-2.6, z-3.2), (x, y+2.6, z-3.2), (x, y+2.6, z+3.2), (x, y-2.6, z+3.2)], [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], weld=False)
    out(M, 'flames'); print('book')
if 'tex' in what:
    g = src('leafy_grass'); l = g.mean(2); l = l-nd.gaussian_filter(l, 60, mode='wrap'); r_ = src('rocky_terrain_02').mean(2); r_ = r_-nd.gaussian_filter(r_, 60, mode='wrap'); d = .80+np.clip(l/l.std()*.085+r_/r_.std()*.045, -.40, .20); Image.fromarray((np.dstack([np.full(d.shape+(3,), .02), 1-np.clip(d, 0, 1)])*255).astype('uint8'), 'RGBA').save(TX+'/detail.png')   # dark and transparent: the renderer fogs that rightly, multiplied layers turn black far away
    def grey(n, col, sat=.22, gain=1.0): a = src(n, 2048); l = a.mean(2, keepdims=True); l = l/l.mean(); return np.clip((a/a.mean((0, 1))*sat+l*(1-sat))*np.array(col)*gain, 0, 1)
    s = grey('stacked_stone_wall', (.55, .545, .52), .25); f = fbm(*np.meshgrid(np.arange(2048)/128, np.arange(2048)/128), 5, 2); f2 = fbm(*np.meshgrid(np.arange(2048)/40, np.arange(2048)/40), 3, 4); s = mix(s, s*np.array([1.05, 1.12, .78]), sm(.52, .66, f)*.7); s = mix(s, np.array([.66, .66, .60])*(.6+s.mean(2, keepdims=True)), sm(.66, .74, f2)*.45); save(s, 'stone.jpg'); save(s*.62, 'stone_in.jpg')
    save(grey('rock_face_03', (.50, .495, .475), .2), 'rock.jpg'); save(src('coast_sand_01')*np.array([1.05, 1.02, .95]), 'sand.jpg')
    n = 512; k = np.fft.fftfreq(n)*n; KX, KY = np.meshgrid(k, k); K = np.hypot(KX, KY); rr = np.random.default_rng(3); F = np.fft.fft2(rr.normal(size=(n, n)))*np.where(K > 0, 1/np.maximum(K, 1)**1.25, 0)*np.exp(-(K/70)**2)*(.35+np.abs(KX*.8+KY*.6)/np.maximum(K, 1)); w = np.real(np.fft.ifft2(F)); w = (w-w.mean())/w.std(); crest = np.clip(1-np.abs(w)*1.1, 0, 1)**2.2; save(np.array([.055, .115, .125])+(.5+.16*w)[..., None]*np.array([.075, .125, .130])+crest[..., None]*np.array([.022, .030, .030]), 'sea.jpg'); save(np.repeat((nd.gaussian_filter(np.clip(crest-.35, 0, 1), .8, mode='wrap')*1.1)[..., None], 3, 2)*np.array([.75, .9, 1]), 'glint.jpg')
if 'sky' in what:
    q_ = 512; yy, xx = np.mgrid[0:q_, 0:q_]/q_*2-1; f_ = gtlib.fbm(q_, q_, 3, 3, 6, .55, 31); al = np.clip((1-sm(.15, .98, np.hypot(xx, yy*1.25)+.75*(f_-.5)))*.62, 0, 1)*(1-sm(.86, .99, np.maximum(abs(xx), abs(yy)))); Image.fromarray((np.dstack([np.repeat((.92+.16*(f_-.5))[..., None], 3, 2), al])*255).clip(0, 255).astype('uint8'), 'RGBA').save(TX+'/mist.png')
    r_ = np.random.default_rng(8); M = gtlib.Mesh()
    for k in range(14): t_ = k*2.4+r_.uniform(-.2, .2); q_ = (115, 205)[k % 2]*r_.uniform(.85, 1.15); c_ = np.array([q_*math.cos(t_), q_*math.sin(t_), r_.uniform(-25, 20)-(k % 2)*48]); w_ = r_.uniform(105, 165); M.add('mist', c_+np.array([(0, -w_, -w_*.6), (0, w_, -w_*.6), (0, w_, w_*.6), (0, -w_, w_*.6)]), [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], weld=False)
    M.md3(MD+'/mist.md3'); b_ = open(MD+'/mist.md3', 'rb').read().replace(b'map_objects/gt/', b'map_objects/is/'); open(MD+'/mist.md3', 'wb').write(b_)
    HAZE = (.70, .73, .755); m = 1024; g_ = gtlib.fbm(m, m, 3, 3, 7, .55, 12); g2 = gtlib.fbm(m, m, 7, 7, 5, .5, 13); al = sm(.42, .72, g_)*.55; Image.fromarray((np.dstack([np.repeat((.60+.34*(g2-.35))[..., None], 3, 2)*np.array([.97, 1, 1.04]), al])*255).clip(0, 255).astype('uint8'), 'RGBA').save(TX+'/cloud.png')          # torn low clouds that drift below the grey ceiling
    n = 1024; t = (np.arange(n)+.5)/n*2-1; A, B = np.meshgrid(t, t); o = np.ones_like(A); faces = dict(rt=(o, -A, -B), lf=(-o, A, -B), bk=(A, o, -B), ft=(-A, -o, -B), up=(B, -A, o), dn=(-B, -A, -o)); sun = np.array([math.cos(math.radians(215))*math.cos(math.radians(34)), math.sin(math.radians(215))*math.cos(math.radians(34)), math.sin(math.radians(34))])
    for f, D in faces.items():
        D = np.dstack(D); D /= np.linalg.norm(D, axis=2, keepdims=True); z = np.maximum(D[..., 2], 0); c = mix(np.broadcast_to(np.array(HAZE), D.shape), np.array([.545, .575, .610]), sm(.02, .55, z)); q = 1/(z+.20); u, v = D[..., 0]*q*1.1+7, D[..., 1]*q*1.1+7; a = fbm(u, v, 6, 1, .52); b = fbm(u*2.1+3, v*2.1+5, 5, 4, .5); k = sm(.03, .22, z); c = c*(1+k*(1.05*(a-.5)+.38*(b-.5)))[..., None]; s = np.clip(D@sun, 0, 1); c = c+((s**3*.10+s**14*.10)*(.6+.8*a))[..., None]*np.array([1, .97, .90]); save(c, 'env/isle_%s.jpg' % f, 94)
if 'houses' in what:
    r = np.random.default_rng(21)
    def shell(M, tex, prof, n, courses, H_, door, flip, seed, rough):
        """rings of stones, each course a little further in. prof(z, angle) -> x, y of the wall"""
        q = np.random.default_rng(seed); th = np.linspace(0, 2*math.pi, n+1); rows, zs = [], []; zk = np.linspace(-14, H_, courses+1)
        for i in range(courses):
            j = q.normal(0, rough, n+1); j = np.repeat(j[::2], 2)[:n+1]; j[-1] = j[0]
            for zz in (zk[i], zk[i+1]-.4): P = np.array([prof(max(zk[i], 0), a) for a in th]); L = np.hypot(P[:, 0], P[:, 1]); P = P*((L+j)/np.maximum(L, 1))[:, None]; rows.append(np.c_[P, np.full(n+1, zz)]); zs.append(zz)
        rows.append(np.c_[np.zeros((n+1, 2)), np.full(n+1, H_+(2 if not flip else -2))]) if prof(H_, 0)[0] < 40 else None; P = np.array(rows); R0 = np.hypot(*np.array(prof(0, .7))); V = np.vstack([np.zeros(n+1), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1, keepdims=True)*np.ones(n+1), axis=0)])/150; V, U = V, np.broadcast_to(th*R0/150, P.shape[:2]); I = np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]); T = []
        for a in range(P.shape[0]-1):
            for b in range(n):
                m = P[a:a+2, b:b+2].reshape(-1, 3).mean(0)
                if m[0] > 0 and abs(m[1]) < door[0] and m[2] < door[1]: continue
                T += [(I[a, b], I[a, b+1], I[a+1, b+1]), (I[a, b], I[a+1, b+1], I[a+1, b])]
        T = np.array(T); T = T[:, ::-1] if flip else T; M.add(tex, P.reshape(-1, 3), np.stack([U.ravel(), 1-V.ravel()], 1), T, weld=False)
    def slab(M, tex, x0, x1, y0, y1, z0, z1):
        for ax, v in ((0, x0), (0, x1), (1, y0), (1, y1), (2, z0), (2, z1)):
            o = [(x0, x1), (y0, y1), (z0, z1)]; i, j = [k for k in range(3) if k != ax]; P = np.zeros((2, 2, 3)); P[..., ax] = v
            for a in (0, 1):
                for b in (0, 1): P[a, b, i] = o[i][a]; P[a, b, j] = o[j][b]
            c = P.reshape(-1, 3); T = np.array([(0, 1, 3), (0, 3, 2)]); nrm = np.cross(c[1]-c[0], c[3]-c[0]); out = 1 if v == o[ax][1] else -1; T = T if nrm[ax]*out > 0 else T[:, ::-1]; M.add(tex, c, c[:, [i, j]]/150, T, weld=False)
    def house(name, prof, prof_in, H_, H_in, xo, xi, courses, n, seed):
        M = gtlib.Mesh(); door = (23, 80); shell(M, 'stone', prof, n, courses, H_, door, False, seed, 1.7); shell(M, 'stone_in', prof_in, n, courses, H_in, door, True, seed+1, .9)
        for s in (-1, 1): y = sorted((s*20, s*31)); slab(M, 'stone', xi-3, xo+2, y[0], y[1], -14, 80)
        slab(M, 'stone', xi-4, xo+4, -34, 34, 78, 90); p = MD+'/'+name+'.md3'; M.md3(p); d = open(p, 'rb').read().replace(b'map_objects/gt/', b'map_objects/is/'); open(p, 'wb').write(d); print(name, sum(len(q[4]) for q in M.parts), 'faces')
    dome = lambda R, H_: (lambda z, a: ((lambda q: (q*math.cos(a), q*math.sin(a)))(R*max(.02, 1-(max(z, 0)/(H_*1.03))**2.1)**.62)))
    house('beehive', dome(112, 150), dome(86, 128), 150, 128, 104, 78, 21, 56, 5)
    def orat(a_, b_, H_):
        def f(z, a): t = max(z, 0)/H_; A_, B_ = a_*(1-.20*t**1.3), b_*max(.03, 1-t**1.75); c, s = math.cos(a), math.sin(a); k = (abs(c)**7+abs(s)**7)**(-1/7); return A_*c*k, B_*s*k
        return f
    house('oratory', orat(150, 112, 196), orat(120, 82, 168), 196, 168, 150, 120, 27, 72, 9)
