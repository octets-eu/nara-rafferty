"""Loose pebbles on the ground around trees and fountains, the same stones as at the border of the giants level (wish of the user, 2026-12-30).
Usage: tools/venv/bin/python tools/payday/make_stones.py"""
import os, sys, struct, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../giants']; from gtlib import Mesh, sm
MD = HERE+'/../../game/base/models/pd'
def noise(n, power, seed):
    k = np.fft.fftfreq(n)*n; K = np.hypot(*np.meshgrid(k, k)); f = np.where(K > 0, 1/np.maximum(K, 1)**power, 0); w = np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n)))*f)); return (w-w.mean())/w.std()
src = np.asarray(Image.open(HERE+'/../giants/sources/textures/'+[f for f in sorted(os.listdir(HERE+'/../giants/sources/textures')) if f.startswith('pebble_ground_01') and ('diff' in f or 'col' in f.lower() or '_d' in f)][0]).convert('RGB').resize((1024, 1024), Image.LANCZOS), float)/255          # Poly Haven, CC0
for name, n, seed, size in (('stones1', 1024, 3, 205), ('stones2', 512, 8, 112)):          # fountain, tree: half the width
    p = np.roll(src, (seed*97, seed*41), (0, 1))[:n, :n]; y, x = np.mgrid[0:n, 0:n]/n*2-1; r = np.hypot(x, y); l = nd.gaussian_filter(p.mean(2), 1.2); st = sm(.95, 1.25, l/nd.gaussian_filter(l, 40))
    p = np.clip((p/p.mean())**1.25*np.array([.60, .575, .53]), 0, 1); a = (1-sm(.60, .97, r+.10*noise(n, 1.5, seed)+.05*noise(n, .8, seed+1)))*(.10+.90*np.maximum(st, .92*(1-sm(.48, .78, r+.12*noise(n, 1.2, seed+2)))))*(1-sm(.93, .99, r))
    Image.fromarray((np.clip(np.dstack([p, a]), 0, 1)*255).astype('uint8'), 'RGBA').save(MD+'/%s.png' % name)
    m = Mesh(); q = np.linspace(-size, size, 15); X, Y = np.meshgrid(q, q); m.grid(name, np.dstack([X, Y, X*0]), (X/size+1)/2, (1-Y/size)/2); f = MD+'/%s.md3' % name; print(name, m.md3(f)); d = bytearray(open(f, 'rb').read()); o = struct.unpack_from('<i', d, 100)[0]
    for _ in range(struct.unpack_from('<i', d, 84)[0]): osh, ox, oe, nv = (struct.unpack_from('<i', d, o+k)[0] for k in (92, 100, 104, 80)); d[o+osh:o+osh+64] = ('models/pd/'+name).encode().ljust(64, b'\0'); [struct.pack_into('<H', d, o+ox+8*i+6, 0) for i in range(nv)]; o += oe          # normals straight up
    open(f, 'wb').write(d)
