"""Nara's powers: the icons (gfx/dv/power_*.png), the shield (models/dv/shield.md3, shield_hit.md3 with pictures) and its sounds (sound/dv/shield_*.wav). Everything drawn and computed here.
Usage: tools/venv/bin/python tools/ui/make_power.py"""
import numpy as np, os, struct, sys, wave
from PIL import Image, ImageFilter
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/../../game/base/'; sys.path[:0] = [HERE, HERE+'/../giants']
import scribbles; from scribbles import FIG, L, F, S, circ, scribble; from gtlib import Mesh
for d in ('gfx/dv', 'models/dv', 'sound/dv'): os.makedirs(B+d, exist_ok=True)
# --- icons: chalk on dark leather -----------------------------------------------------------------------
FIG['heal'] = [(L, 7, [(50, 90), (24, 66), (10, 44), (14, 22), (30, 14), (44, 20), (50, 34)]), (L, 7, [(50, 90), (76, 66), (90, 44), (86, 22), (70, 14), (56, 20), (50, 34)]), (S, 6, [(22, 50), (38, 50), (45, 38), (54, 62), (61, 50), (78, 50)])]
FIG['shield'] = [(L, 7, [(8, 84), (8, 56), (22, 28), (50, 16), (78, 28), (92, 56), (92, 84)]), (S, 5, [(2, 86), (98, 86)]), (F, 1, circ(48, 50, 9)), (F, 1, [(34, 84), (34, 68), (44, 60), (58, 62), (68, 74), (68, 84)]), (S, 5, [(98, 2), (82, 22), (100, 30)]), (S, 5, [(91, 23), (100, 30), (91, 36)])]
def icon(name):
    a = np.asarray(scribble(name, 256), float)[..., 3]/255; c = np.zeros((256, 256, 4)); c[..., :3] = (250, 238, 208); c[..., 3] = np.clip(a*1.15, 0, 1)*255; Image.fromarray(c.astype('uint8')).resize((128, 128), Image.LANCZOS).save(B+'gfx/dv/power_%s.png' % name)
for k in ('heal', 'shield'): icon(k)
n = 256; y, x = np.mgrid[0:n, 0:n]/(n-1)*2-1; r = np.hypot(x, y); g = np.random.default_rng(3); q = nd.gaussian_filter(g.normal(size=(n, n)), 2.2); q /= q.std(); q2 = nd.gaussian_filter(g.normal(size=(n, n)), 14); q2 /= q2.std()
l = np.clip(1-.35*r+.10*q+.10*q2-.25*y, .3, 1.6)[..., None]; c = np.array([62, 42, 30])*l; rim = np.exp(-((r-.90)/.035)**2)[..., None]; c = c*(1-rim)+np.array([176, 136, 84])*(.75+.12*q[..., None])*rim; a = np.clip((.96-r)*60, 0, 1)*.82
Image.fromarray(np.dstack([np.clip(c, 0, 255), a*255]).astype('uint8')).resize((128, 128), Image.LANCZOS).save(B+'gfx/dv/power_disc.png')
glow = np.exp(-((r-.90)/.07)**2); Image.fromarray(np.dstack([np.full((n, n), 170), np.full((n, n), 214), np.full((n, n), 255), glow*255]).astype('uint8')).resize((128, 128), Image.LANCZOS).save(B+'gfx/dv/power_glow.png')
# --- the shield -----------------------------------------------------------------------------------------------
def tile(n, s, seed): f = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), s, mode='wrap'); return f/f.std()
n = 256; v = np.exp(-(tile(n, 11, 1)/.10)**2)*.8+np.exp(-(tile(n, 6, 2)/.09)**2)*.45; v = nd.gaussian_filter(v, .8, mode='wrap')          # thin veins, like light in shallow water
Image.fromarray(np.clip(np.dstack([v*110, v*165, v*215]), 0, 255).astype('uint8')).save(B+'models/dv/shield_veins.png')
w = .80+.10*tile(n, 20, 4)+.05*tile(n, 5, 5); Image.fromarray(np.clip(np.dstack([w*120, w*180, w*250]), 0, 255).astype('uint8')).save(B+'models/dv/shield_rim.png')
y, x = np.mgrid[0:n, 0:n]/(n-1)*2-1; r = np.hypot(x, y); h = np.exp(-(r/.16)**2)*1.2+np.exp(-((r-.42)/.05)**2)*.7+np.exp(-((r-.68)/.06)**2)*.35; h *= np.clip((1-r)*4, 0, 1)*(1+.12*tile(n, 5, 7)); Image.fromarray(np.clip(np.dstack([h*190, h*225, h*255]), 0, 255).astype('uint8')).save(B+'models/dv/shield_hit.png')
def out(m, name):
    p = B+'models/dv/%s.md3' % name; print(name, m.md3(p)); d = open(p, 'rb').read(); a = ('models/map_objects/gt/'+name).encode().ljust(64, b'\0'); assert a in d; d = bytearray(d.replace(a, ('models/dv/'+name).encode().ljust(64, b'\0')))
    s0 = d.index(b'IDP3', 4); nv, = struct.unpack_from('<i', d, s0+80); ox, = struct.unpack_from('<i', d, s0+100)          # gtlib writes the two angles of the normals the wrong way round; here they are simply the way outwards
    assert struct.unpack_from('<i', d, s0+76)[0] == 1, 'one shader'
    for i in range(nv):
        o = s0+ox+8*i; v = np.array(struct.unpack_from('<3h', d, o), float); v /= np.linalg.norm(v); struct.pack_into('<2B', d, o+6, int(round(np.arccos(np.clip(v[2], -1, 1))*256/(2*np.pi))) & 255, int(round(np.arctan2(v[1], v[0])*256/(2*np.pi))) & 255)
    open(p, 'wb').write(d)
m = Mesh(); m.ball('shield', (0, 0, 0), 54, 48, 30, us=6, vs=3, dirx=(0, 0, 1)); out(m, 'shield')
ph, th = np.meshgrid(np.linspace(0, np.radians(52), 9), np.linspace(0, 2*np.pi, 25), indexing='ij'); P = 54.6*np.stack([np.cos(ph), np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th)], -1); k = ph/ph.max()*.5; m = Mesh(); m.grid('shield_hit', P, .5+k*np.cos(th), .5+k*np.sin(th)); out(m, 'shield_hit')
# --- sounds ----------------------------------------------------------------------------------------------------
SR = 22050; T = lambda s: np.arange(int(s*SR))/SR; R = np.random.default_rng(9)
def save(x, name, peak): x = x/abs(x).max()*peak; f = wave.open(B+'sound/dv/'+name+'.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype('<i2').tobytes()); f.close()
ph = lambda f: 2*np.pi*np.cumsum(f)/SR
def hiss(t, lo, hi): z = R.normal(size=len(t)); return nd.gaussian_filter(z, SR/hi/6)-nd.gaussian_filter(z, SR/lo/6)
t = T(.75); f = 90+260*np.exp(-t*6); save((np.sin(ph(f))+.5*np.sin(ph(f*1.503))+.35*np.sin(ph(f*2.51)))*np.minimum(t/.02, 1)*np.exp(-t*4)+1.6*hiss(t, 400, 3500)*np.exp(-((t-.09)/.09)**2), 'shield_open', .8)
t = T(.6); f = 80+240*(1-np.exp(-t*5)); save((np.sin(ph(f))+.4*np.sin(ph(f*1.503)))*np.minimum(t/.02, 1)*np.exp(-t*6)+1.2*hiss(t, 300, 2500)*np.exp(-t*9), 'shield_close', .6)
t = T(.9); save(1.3*np.sin(ph(48+90*np.exp(-t*14)))*np.exp(-t*5)+2.2*hiss(t, 120, 1800)*np.minimum(t/.01, 1)*np.exp(-t*7), 'shield_push', .9)
for i, f0 in enumerate((620, 740, 540)): t = T(.45); save(sum(a*np.sin(2*np.pi*f0*m_*t*(1-.03*t))*np.exp(-t*(9+5*j)) for j, (m_, a) in enumerate(((1, 1), (1.51, .7), (2.32, .5), (3.7, .3))))+1.4*hiss(t, 900, 6000)*np.exp(-t*45), 'shield_hit%d' % (i+1), .7)
n = SR*2; t = np.arange(n)/SR; save(sum(a*np.sin(2*np.pi*f*t)*(1+.25*np.sin(2*np.pi*k*t)) for f, a, k in ((86, 1, 1.5), (129, .6, 2), (172.5, .35, 3), (258, .2, 2.5))), 'shield_loop', .30)          # whole waves in two seconds: no click
