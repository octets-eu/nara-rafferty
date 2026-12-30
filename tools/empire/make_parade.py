"""Everything that marches: blocks of 40 troopers and officers with their walk recorded in, and the AT-AT.
Usage: venv/bin/python empire/make_parade.py <game/base> [preview dir]
Since 2026-12-30 the figures of the game are made by tools/installer/parade.swift, in the app and in setup.sh, without Python and Blender. This script stays for the walkers and their picture (atat, plates), which are our own."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
TR = {'models/players/stormtrooper/torso_legs': 'tr_body', 'models/players/stormtrooper/helmet': 'tr_head', 'models/players/stormtrooper/armor': 'tr_arm'}
A = [block('troop%d' % i, 'stormtrooper', 'default', 'BOTH_WALK2', nf, want, short=TR) for i, (nf, want) in enumerate(((12, 369), (12, 95), (12, 50)))]
OF = Figure('imperial', 'default'); OFT = {t: 'of_'+t.split('/')[-1] for t in sorted(set(OF.tx))}; print(OFT)
Bk = [block('officer%d' % i, 'imperial', 'default', 'BOTH_WALK1', nf, want, rifle=False, short=OFT) for i, (nf, want) in enumerate(((13, 330), (13, 95), (13, 50)))]
def pal(n, cols): save_img(np.repeat(np.repeat(np.array(cols, float)[None]/255, 16, 1), 16, 0), MD+n)
pal('troop_pal', ((214, 218, 222), (196, 200, 205), (92, 95, 100), (38, 40, 44))); pal('officer_pal', ((58, 58, 60), (40, 41, 43), (30, 30, 32), (150, 118, 98)))
# --- AT-AT ---------------------------------------------------------------------------------------------------------
def plates():
    im = Image.new('L', (1024, 1024), 128); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
    def cut(x0, y0, x1, y1, k):
        if k == 0 or min(x1-x0, y1-y0) < 70: d.rectangle((x0, y0, x1, y1), fill=int(128+r.normal(0, 9)), outline=78); d.line((x0+2, y1-2, x0+2, y0+2, x1-2, y0+2), fill=160); return
        if (x1-x0) > (y1-y0)*r.uniform(.7, 1.4): m = int(x0+(x1-x0)*r.uniform(.3, .7)); cut(x0, y0, m, y1, k-1); cut(m, y0, x1, y1, k-1)
        else: m = int(y0+(y1-y0)*r.uniform(.3, .7)); cut(x0, y0, x1, m, k-1); cut(x0, m, x1, y1, k-1)
    cut(0, 0, 1023, 1023, 6)
    for _ in range(90): x, y = r.integers(20, 990, 2); d.rectangle((x, y, x+r.integers(6, 34), y+r.integers(4, 14)), fill=int(r.integers(70, 150)))
    a = np.asarray(im, float)/255; g = fbm(1024, 1024, 5, 5, 6, .55, 11); st = fbm(1024, 1024, 60, 3, 4, .55, 12); save_img((a*(.72+.5*g)*(1-.35*sm(.52, .72, st)))[..., None]*np.array([.60, .63, .67]), MD+'plates')
plates(); K = .6
def atat(ph):
    """one moment of the walk; ph from 0 to 1"""
    b = Bag(); st = 190; H = 455+4*math.sin(4*math.pi*ph); roll = 2.4*math.sin(2*math.pi*ph); feet = []
    for lx, ly, o in ((150, 78, 0), (150, -78, .5), (-150, 78, .75), (-150, -78, .25)):
        q = (ph+o) % 1
        if q < .72: fx, fz = st/2-st*q/.72, 0
        else: t = (q-.72)/.28; e = t*t*(3-2*t); fx, fz = -st/2+st*e, 62*math.sin(math.pi*t)
        feet.append((lx, ly, lx+fx, fz))
    body = lambda x, w, z0, z1, ch: [p+np.array((0, roll*.4, H-455)) for p in rect(x, -w, w, z0, z1, ch)]
    b.loft(body(-225, 70, 520, 660, 18), body(-190, 98, 455, 705, 30)); b.loft(body(-190, 98, 455, 705, 30), body(170, 98, 455, 705, 30), (0, 0)); b.loft(body(170, 98, 455, 705, 30), body(222, 74, 500, 670, 20))
    b.loft(body(-150, 104, 560, 640, 4), body(120, 104, 560, 640, 4)); b.loft(body(-120, 60, 430, 470, 6), body(120, 60, 430, 470, 6))
    hx = 6*math.sin(2*math.pi*ph+1); nz = H-455; b.loft([p+(0, hx*.3, nz) for p in ring((215, 0, 575), 38, 'x', 10)], [p+(0, hx, nz) for p in ring((292, 0, 565), 34, 'x', 10)], (0, 0)); hd = lambda x, w, z0, z1, ch: [p+np.array((0, hx, nz-2)) for p in rect(x, -w, w, z0, z1, ch)]
    b.loft(hd(285, 58, 515, 628, 16), hd(400, 54, 508, 618, 14)); b.loft(hd(400, 54, 508, 618, 14), hd(446, 34, 520, 582, 8), (0, 1)); b.loft(hd(402, 57, 578, 596, 2), hd(438, 44, 572, 586, 2)); b.loft(hd(300, 30, 486, 515, 4), hd(395, 26, 490, 512, 4))
    for s in (-1, 1): b.loft([p+(0, hx, nz) for p in ring((380, s*16, 494), 6, 'x', 6)], [p+(0, hx, nz) for p in ring((478, s*16, 492), 4, 'x', 6)]); b.loft([p+(0, hx, nz) for p in ring((330, s*62, 560), 13, 'y', 8)], [p+(0, hx, nz) for p in ring((330, s*76, 560), 11, 'y', 8)]); b.loft([p+(0, hx, nz) for p in ring((330, s*70, 560), 5, 'x', 6)], [p+(0, hx, nz) for p in ring((418, s*70, 556), 3, 'x', 6)])
    for lx, ly, fx, fz in feet:
        s = 1 if ly > 0 else -1; hip = np.array((lx, ly+s*24, H+15.)); an = np.array((fx, ly+s*24, 46+fz)); d = an-hip; D = math.hypot(d[0], d[2]); a = 212.; D = min(D, 2*a-1); m = (hip+an)/2; h = math.sqrt(max(a*a-D*D/4, 0)); nrm = np.array((-d[2], 0, d[0]))/max(math.hypot(d[0], d[2]), 1e-6); kn = m+nrm*h*(-1 if nrm[0] < 0 else 1)*(.92 if lx > 0 else -.92)
        def limb(p, q, w0, w1, y0, y1):
            u = (q-p)/np.linalg.norm(q-p); v = np.array((-u[2], 0, u[0])); f = lambda c, w: [c+v*w*i+np.array((0, j, 0)) for i, j in ((-1, y0), (1, y0), (1, y1), (-1, y1))]; b.loft(f(p, w0), f(q, w1))
        limb(hip, kn, 27, 21, -17, 17); limb(kn, an, 19, 24, -14, 14); limb(hip+(0, 0, -30), kn+(0, 0, 40), 12, 10, s*17, s*24)
        for c, r, w in ((hip, 44, 25), (kn, 31, 22), (an+(0, 0, 6), 26, 20)): b.loft(ring(c+(0, -w, 0), r, 'y', 12), ring(c+(0, w, 0), r, 'y', 12))
        f0 = np.array((fx, ly+s*24, fz)); b.loft(ring(f0+(0, 0, 0), 62, 'z', 12), ring(f0+(0, 0, 16), 60, 'z', 12)); b.loft(ring(f0+(0, 0, 16), 54, 'z', 12), ring(f0+(0, 0, 42), 27, 'z', 12), (0, 1))
    return b
W_ = [atat(i/24) for i in range(24)]; V = np.array([w.V for w in W_])*K; N = np.array([w.N for w in W_]); U = np.array(W_[0].U); T = np.array(W_[0].T); print('atat', md3_anim(MD+'atat.md3', [('plates', V, N, U, T)]))
if PREV:
    from preview import shot
    for n in ('torso_legs', 'helmet', 'armor'): save_img(np.asarray(texture('models/players/stormtrooper/'+n), float)/255, PREV+'/'+TRN[n] if False else PREV+'/'+TR['models/players/stormtrooper/'+n])
    for t, k in OFT.items(): save_img(np.asarray(texture(t), float)/255, PREV+'/'+k)
    [Image.open(MD+q+'_pal.jpg').save(PREV+'/'+q+'_pal.jpg', quality=95) for q in ('troop', 'officer')]; save_img(np.full((8, 8, 3), .06), PREV+'/gun'); Image.open(MD+'plates.jpg').save(PREV+'/plates.jpg', quality=92)
    for n, L in (('troop0', A[0]), ('troop1', A[1]), ('troop2', A[2]), ('officer0', Bk[0]), ('officer1', Bk[1])):
        m = Mesh(); [m.add(t, V_[3], UV, T_[:, ::-1] if t != 'gun' else T_, N=N_[3]) for t, V_, N_, UV, T_ in L]; shot(m, PREV+'/', PREV+'/p_'+n+'.png', (900, 560), (1, -.55, .42))
    for f in (0, 9): m = Mesh(); m.add('plates', V[f], U, T, N=N[f]); shot(m, PREV+'/', PREV+'/p_atat%d.png' % f, (900, 760), (1, -.8, .15))
