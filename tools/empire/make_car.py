"""The open car of the Grand Moff: hovering car with driver and two red guards (car.md3), and he himself (moff.md3: 12 moments of standing, 20 of falling).
Usage: venv/bin/python empire/make_car.py <game/base> [preview dir]
Since 2026-12-30 the figures of the game are made by tools/installer/parade.swift, in the app and in setup.sh, without Python and Blender. This script stays for its preview."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
def join(P): o = np.cumsum([0]+[len(p[0]) for p in P[:-1]]); return [np.concatenate([p[i] for p in P]) for i in range(3)]+[np.concatenate([p[3]+k for p, k in zip(P, o)])]
def paint(b, c): return (np.array(b.V, float), np.array(b.N, float), np.full((len(b.V), 2), (c+.5)/8), np.array(b.T))        # one colour of the palette
COL = ((30, 31, 36), (74, 78, 88), (150, 155, 165), (128, 14, 16), (196, 24, 24), (14, 14, 16), (205, 200, 185), (90, 60, 40)); save_img(np.repeat(np.repeat(np.array(COL, float)[None]/255, 8, 1), 64, 0), MD+'car_pal')
S = lambda x, w, z0, z1, ch: rect(x, -w, w, z0, z1, ch); black, grey, chrome, red, bright, dark = Bag(), Bag(), Bag(), Bag(), Bag(), Bag()
secs = [S(-128, 34, 26, 44, 5), S(-110, 46, 15, 50, 8), S(-30, 48, 14, 48, 8), S(40, 47, 14, 46, 8), (S(100, 40, 16, 40, 8)), S(134, 24, 21, 32, 4)]
for i in range(5): black.loft(secs[i], secs[i+1], (i == 0, i == 4))
for s in (-1, 1):
    black.loft([p+(0, s*50, 0) for p in S(-120, 8, 12, 40, 4)], [p+(0, s*50, 0) for p in S(-40, 8, 10, 34, 4)]); black.loft([p+(0, s*47, 0) for p in S(52, 9, 10, 32, 4)], [p+(0, s*36, 0) for p in S(128, 6, 15, 25, 3)])
    chrome.loft([p+(0, s*48.5, 0) for p in S(-108, 1.4, 34, 37, .4)], [p+(0, s*48.5, 0) for p in S(60, 1.4, 32, 35, .4)])
    chrome.loft(ring((62, s*30, 40), 1.1, 'z', 6), ring((62, s*30, 82), .8, 'z', 6)); bright.loft([np.array(v, float) for v in ((60, s*30, 60), (60, s*30.8, 60), (60, s*30.8, 81), (60, s*30, 81))], [np.array(v, float) for v in ((26, s*32, 63), (26, s*32.8, 63), (26, s*32.8, 80), (26, s*32, 80))])      # pennants
    grey.loft(ring((-133, s*22, 32), 8, 'x', 10), ring((-118, s*22, 32), 9, 'x', 10))
dark.loft(S(-104, 40, 47, 51, 2), S(6, 40, 47, 51, 2)); dark.loft(S(14, 34, 45, 49, 2), S(54, 32, 44, 48, 2))       # floors of the open body
for x0, x1, w, z in ((-108, -104, 44, 70), (6, 10, 42, 62), (56, 60, 34, 60)): black.loft(S(x0, w, 44, z, 3), S(x1, w, 44, z, 3))
for s in (-1, 1): black.loft([p+(0, s*42, 0) for p in S(-106, 2.4, 44, 62, .5)], [p+(0, s*42, 0) for p in S(8, 2.4, 44, 60, .5)])
chrome.loft(ring((-22, -26, 84), 1.3, 'y', 6), ring((-22, 26, 84), 1.3, 'y', 6))
for y in (-26, 0, 26): chrome.loft(ring((-22, y, 50), 1.2, 'z', 6), ring((-22, y, 84), 1.2, 'z', 6))
for y in (-25, 25):         # two guards in red cloaks
    c = lambda z, r, dx=0: [p*(1, 1, 1) for p in ring((-86+dx, y, z), r, 'z', 12)]
    for (z0, r0), (z1, r1) in zip(((50, 14), (72, 10.5), (92, 11.5), (102, 10)), ((72, 10.5), (92, 11.5), (102, 10), (106, 5))): red.loft(c(z0, r0), c(z1, r1), (0, 0))
    for (z0, r0), (z1, r1) in zip(((103, 6.4), (112, 6.6), (117, 5.6), (120, 3)), ((112, 6.6), (117, 5.6), (120, 3), (121.5, .6))): bright.loft(c(z0, r0), c(z1, r1), (0, 0))
    dark.loft([np.array(v, float) for v in ((-79.2, y-3.6, 111), (-79.2, y+3.6, 111), (-79.2, y+3.6, 113.4), (-79.2, y-3.6, 113.4))], [np.array(v, float) for v in ((-81, y-4, 111), (-81, y+4, 111), (-81, y+4, 113.4), (-81, y-4, 113.4))]); chrome.loft(ring((-74, y+np.sign(y)*9, 50), .9, 'z', 6), ring((-74, y+np.sign(y)*9, 138), .7, 'z', 6))
OF = Figure('imperial', 'default'); short = {t: 'of_'+t.split('/')[-1] for t in sorted(set(OF.tx))}; low = None
def person(F, anim, fr, at, want=900):
    """posed figure -> per frame corners; feet of the first frame at 'at'"""
    s0, sn = SK.seq[anim]; V, N, UV, T, tt, B, W = lighter(F, want); PV, PN = [], []
    for f in fr: p, n = F.pose(SK.bones(s0+min(sn-1, int(f*sn))), V, N, B, W); PV.append(p@ROT.T); PN.append(n@ROT.T)
    PV, PN = np.array(PV), np.array(PN); PV[..., 2] -= PV[0, :, 2].min(); PV += np.array(at); return PV, PN, UV, T, tt
P = [('car_pal', V[None], N[None], U, T) for V, N, U, T in [join([paint(b, c) for b, c in ((black, 0), (grey, 1), (chrome, 2), (red, 3), (bright, 4), (dark, 5))])]]
V, N, UV, T, tt = person(OF, 'BOTH_STAND1', [0], (34, 0, 14))          # the driver, half hidden in the car
for t in sorted(set(tt)): u = T[tt == t]; ids, inv = np.unique(u, return_inverse=True); P.append((short[t], V[:, ids], N[:, ids], UV[ids], inv.reshape(-1, 3)))
print('car', md3_anim(MD+'car.md3', P))
MF = Figure('imperial', 'commander'); print(sorted(set(MF.tx)), [k for k in SK.seq if 'DEATH' in k][:12]); mshort = {t: 'mo_'+t.split('/')[-1] for t in set(MF.tx)}; print(mshort)
A = person(MF, 'BOTH_STAND1', [i/12 for i in range(12)], (-44, 0, 51)); D = person(MF, 'BOTH_DEATH1', [i/19 for i in range(20)], (-44, 0, 51)); M = []
for t in sorted(set(A[4])): u = A[3][A[4] == t]; ids, inv = np.unique(u, return_inverse=True); M.append((mshort[t], np.concatenate([A[0][:, ids], D[0][:, ids]]), np.concatenate([A[1][:, ids], D[1][:, ids]]), A[2][ids], inv.reshape(-1, 3)))
print('moff', md3_anim(MD+'moff.md3', M))
for t, k in mshort.items():          # white dress uniform: the only light figure in the column, so that one finds him
    a = np.asarray(texture(t).convert('RGB'), float)/255; l = a.mean(2, keepdims=True)
    if 'torso' in t or 'legs' in t or t.endswith('bl_head'): l = l/max(np.percentile(l, 90), .05); a = np.clip(.66+.34*np.clip(l, 0, 1), 0, 1)*np.array([.93, .94, .90])
    save_img(a, MD+k)
if PREV:
    from preview import shot
    for F, k in ((OF, short), (MF, mshort)):
        for t in set(F.tx): save_img(np.asarray(texture(t), float)/255, PREV+'/'+k[t]) if F is OF else Image.open(MD+k[t]+'.jpg').save(PREV+'/'+k[t]+'.jpg')
    Image.open(MD+'car_pal.jpg').save(PREV+'/car_pal.jpg')
    for name, f, view in (('car_a', 0, (1, -.9, .5)), ('car_b', 0, (-.7, -1, .8)), ('car_dead', 31, (.4, -1, .8))):
        m = Mesh(); [m.add(t, V[0], U, T, N=N[0]) for t, V, N, U, T in P]; [m.add(t, V[f], U, T, N=N[f]) for t, V, N, U, T in M]; shot(m, PREV+'/', PREV+'/p_'+name+'.png', (900, 620), view)
