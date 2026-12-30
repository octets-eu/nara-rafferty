# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""Fine sand grain for the ground close up. Usage: uv run make_ground_detail.py <game/base dir>"""
import sys, os, numpy as np
from PIL import Image
out = os.path.join(sys.argv[1], 'textures/dv'); r = np.random.default_rng(5)
# grain: neutral grey, brighter and darker grains of several sizes, seamless
S = 512; a = np.zeros((S, S))
def blur(x, s):
    f = np.fft.fft2(x); k = np.fft.fftfreq(S); g = np.exp(-2*(np.pi*s)**2*(k[:, None]**2 + k[None, :]**2)); y = np.real(np.fft.ifft2(f*g)); return y/y.std()
for s, w in ((.7, .34), (1.6, .34), (4, .22), (14, .16)): a += w*blur(r.standard_normal((S, S)), s)
p = np.zeros((S, S)); n = 260
for x, y, q in zip(r.integers(0, S, n), r.integers(0, S, n), r.uniform(1.2, 4.2, n)):   # small stones with a lit and a dark side
    yy, xx = np.mgrid[-8:9, -8:9]; d = np.hypot(xx, yy*r.uniform(1, 1.6)); m = np.clip(q-d, 0, 1)
    p[np.ix_((y+yy[:, 0]) % S, (x+xx[0]) % S)] += m*(-(xx+yy)/q)*.9 - np.clip(q+1.4-np.hypot(xx-1.2, yy-1.2), 0, 1)*(1-m)*.8
g = np.clip(.5 + .085*a + .13*p, .12, .92); g += .5-g.mean()
Image.fromarray((np.clip(g, 0, 1)[..., None]*np.array([1.02, 1.0, .97])*255).clip(0, 255).astype('uint8')).save(out+'/grain.jpg', quality=95)
print('ok')
