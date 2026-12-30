"""After q3map2: 1. bent ground is stored without a direction, then the renderer grows no plants on it: every surface *_terrain gets the direction up. 2. The light of the corners at the border of two kinds of plants is missing there (white tufts): taken from the neighbours. 3. Rocks: corners under the ground are black and darken the visible part: light of the nearest corner above ground.
Usage: venv/bin/python fix_ground.py map.bsp"""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/island'); import land; from scipy.spatial import cKDTree; from scipy.interpolate import RegularGridInterpolator
p = sys.argv[1]; d = bytearray(open(p, 'rb').read()); L = np.frombuffer(d, '<i4', 36, 8).reshape(18, 2)
names = [bytes(d[L[1, 0]+72*i:L[1, 0]+72*i+64]).split(b'\0')[0].decode() for i in range(L[1, 1]//72)]
S = np.frombuffer(d, np.dtype([('h', '<i4', 7), ('a', 'V64'), ('o', '<f4', 3), ('v', '<f4', (3, 3)), ('p', '<i4', 2)]), L[13, 1]//148, L[13, 0]); V = np.frombuffer(d, np.dtype([('x', '<f4', 3), ('st', '<f4', 2), ('lm', '<f4', 8), ('n', '<f4', 3), ('c', 'u1', (4, 4))]), L[10, 1]//80, L[10, 0]); assert V.dtype.itemsize == 80 and S.dtype.itemsize == 148
G = [i for i in range(len(S)) if names[S['h'][i, 0]].endswith('_terrain')]
for i in G:
    if S['h'][i, 2] == 1: S['v'][i, 2] = (0, 0, 1)
idx = np.concatenate([np.arange(S['h'][i, 3], S['h'][i, 3]+S['h'][i, 4]) for i in G]); X = V['x'][idx]; C = V['c'][idx, 0, :3].astype(float); key, inv = np.unique(np.round(X[:, :2]).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); lo = np.full((len(key), 3), 999.); np.minimum.at(lo, inv, C)
T = cKDTree(key); near = T.query(key, k=9)[1]; med = np.median(lo[near], 1); new = np.minimum(lo, med*1.25+6); print(len(G), 'pieces of ground,', int((C.max(1) > new[inv].max(1)+25).sum()), 'corners with wrong light'); V['c'][idx, 0, :3] = np.clip(new[inv], 0, 255)
fl = RegularGridInterpolator((land.GX, land.GY), land.GZ, bounds_error=False, fill_value=-300); k = 0
for i in range(len(S)):
    if not names[S['h'][i, 0]].endswith('/boulder') and '/moai_' not in names[S['h'][i, 0]]: continue
    a, n = S['h'][i, 3:5]; x = V['x'][a:a+n]; c = V['c'][a:a+n, 0, :3]; up = x[:, 2] > fl(x[:, :2])+1.5
    if up.any() and not up.all():
        amb = np.array([88, 94, 102])*(.75+.35*V['n'][a:a+n, 2:]); c = np.maximum(c, np.clip(amb, 0, 255)).astype('u1')
        q = x+V['n'][a:a+n]*40; j = np.where(up)[0]; m = cKDTree(q[j]).query(q[~up])[1]; c[~up] = (c[j][m]*.8).astype('u1'); V['c'][a:a+n, 0, :3] = c; k += 1
open(p, 'wb').write(d); print(k, 'rocks')
