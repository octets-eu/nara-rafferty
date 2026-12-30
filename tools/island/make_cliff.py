"""The picture of the cliff: the rock of the island, lighter, with bands of layers, moss on the ledges and a few dark streaks of water. Usage: venv/bin/python island/make_cliff.py"""
import os, sys, numpy as np; from PIL import Image; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/..']; from scipy import ndimage as nd
TX = HERE+'/../../game/base/textures/is/'; a = np.asarray(Image.open(TX+'rock.jpg').convert('RGB').resize((2048, 2048), Image.LANCZOS), float)/255; n = 2048; r = np.random.default_rng(3)
def noise(sx, sy): f = nd.gaussian_filter(r.normal(size=(n, n)), (sy, sx), mode='wrap'); return (f-f.min())/(f.max()-f.min())
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
l = a.mean(2); l = l/nd.gaussian_filter(l, 160, mode='wrap'); band = noise(420, 16); fine = noise(240, 4); base = np.array([.80, .775, .72])*(.62+.52*band+.34*(fine-.5))[..., None]; c = base*(l**1.7)[..., None]
moss = sm(.52, .66, noise(60, 30))*sm(.9, 1.1, l+.5*(band-.5)); c = c*(1-moss[..., None]*.6)+np.array([.33, .37, .19])*l[..., None]*moss[..., None]*.6; lich = sm(.62, .72, noise(22, 22)); c = c*(1-lich[..., None]*.35)+np.array([.70, .69, .60])*lich[..., None]*.35
wet = sm(.70, .86, noise(26, 230))*sm(.45, .6, noise(200, 200)); c *= (1-.28*wet)[..., None]; crack = np.abs(noise(70, 34)-.5); c *= (1-.45*np.exp(-(crack/.006)**2))[..., None]; Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8')).save(TX+'cliff.jpg', quality=91)
