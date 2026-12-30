# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""Grade the CC0 Poly Haven sources to one desert palette, make cloth, decals and the twin-sun skybox.
Usage: uv run make_textures.py <source dir> <game/base dir>"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
src, base = sys.argv[1:3]
out = os.path.join(base, 'textures/dv'); os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(7)
def load(n, k, s=1024, mode='RGB'):
    return np.asarray(Image.open(f'{src}/src_{n}_{k}.jpg').convert(mode).resize((s, s), Image.LANCZOS), float) / 255
def save(a, name, q=93):
    a = (np.clip(a, 0, 1) * 255 + .5).astype('uint8')
    if a.shape[2] == 4: Image.fromarray(a, 'RGBA').save(f'{out}/{name}.png')
    else: Image.fromarray(a, 'RGB').save(f'{out}/{name}.jpg', quality=q)
def grade(n, target, contrast=1.0, sat=.6, relief=.45, s=1024):
    d, ao, nr = load(n, 'd', s), load(n, 'a', s, 'L')[..., None], load(n, 'n', s)
    d = d * (.35 + .65 * ao) * (1 + relief * ((nr[..., :1] - .5) + (nr[..., 1:2] - .5)))
    lum = d.mean(2, keepdims=True); t = np.array(target) / 255
    d = lum + (d - lum) * sat
    d = d / d.mean((0, 1)) ; d = 1 + (d - 1) * contrast
    return np.clip(d, .15, 1.6) * t
G = dict(sand=((214,182,138),1.0), ground=((198,166,126),.9), ripple=((214,180,134),1.05), plaster=((220,203,172),1.25), plaster2=((208,182,144),1.1),
         plasterold=((204,180,144),.8), adobe=((206,172,132),1.0), stone=((172,146,112),.85), cobble=((172,148,116),.8), wood=((112,78,50),.9),
         planks=((130,106,82),.9), rust=((120,82,56),.8), metal=((118,112,102),.9), hessian=((168,142,104),.9))
for n, (t, c) in G.items(): save(grade(n, t, c), n)
def fbm(h, w, octs=6, bx=4, by=4, p=.5, seed=0):
    r = np.random.default_rng(seed); a = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octs):
        gx, gy = bx * 2**o, by * 2**o; g = r.random((gy, gx))
        x = np.arange(w) * gx / w; y = np.arange(h) * gy / h; x0 = x.astype(int); y0 = y.astype(int)
        fx = x - x0; fy = (y - y0)[:, None]; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
        x1 = (x0+1) % gx; y1 = (y0+1) % gy; x0 %= gx; y0 %= gy
        a += amp * ((g[y0][:, x0]*(1-fx) + g[y0][:, x1]*fx)*(1-fy) + (g[y1][:, x0]*(1-fx) + g[y1][:, x1]*fx)*fy); tot += amp; amp *= p
    return a / tot
# striped cloth
lin = load('linen', 'd', 512).mean(2, keepdims=True) * load('linen', 'a', 512, 'L')[..., None]; lin = lin / lin.mean()
fade = .82 + .36 * fbm(512, 512, 5, 3, 3, seed=3)[..., None]
u = (np.arange(512) / 512)[None, :, None]
for name, a, b, nst in [('cloth_red',(158,52,38),(224,204,170),4), ('cloth_blue',(52,84,112),(222,206,176),4), ('cloth_ochre',(196,130,48),(108,62,38),3), ('cloth_green',(84,104,70),(220,200,160),5), ('cloth_plain',(206,184,146),(196,172,134),1)]:
    s = ((u * nst) % 1 < .5).astype(float); save((s*np.array(a) + (1-s)*np.array(b)) / 255 * lin * fade, name)
# woven rug
y, x = np.mgrid[0:512, 0:256]; ux, uy = np.abs(x-127.5)/127.5, np.abs(y-255.5)/255.5
rug = np.zeros((512,256,3)) + np.array([128,38,30])
def put(m, c): rug[m] = c
put((ux>.86)|(uy>.93), (58,34,28)); put(((ux>.74)&(ux<=.86))|((uy>.87)&(uy<=.93)), (196,150,84)); put((((x//8+y//8)%2)==0)&(((ux>.77)&(ux<.83))|((uy>.885)&(uy<.915))), (44,66,86))
dm = np.abs(((y % 128) - 64)/64) + ux*1.25; put((dm<.85)&(uy<.85)&(ux<.72), (204,170,110)); put((dm<.66)&(uy<.85), (44,66,86)); put((dm<.42)&(uy<.85), (176,60,40)); put((dm<.2)&(uy<.85), (222,196,140))
save(rug/255 * lin[:, :256] * fade[:, :256], 'rug')
# multiply decals: dust at the wall foot, rain streaks under the roof edge
n = fbm(256, 512, 6, 8, 4, seed=11); v = np.linspace(0, 1, 256)[:, None]
m = np.clip((v - .25 - .55*(n-.5)*1.6)/.75, 0, 1)**1.3 * .62; save(1 - m[..., None] * (1 - np.array([.74,.56,.36])), 'grime_low')
st = fbm(256, 512, 4, 64, 2, seed=12); m = np.clip((1-v)*1.15 - .15, 0, 1)**1.6 * np.clip((st-.40)*3.2, 0, 1) * .55; save(1 - m[..., None] * (1 - np.array([.52,.42,.32])), 'grime_top')
save(np.zeros((32,32,3)) + np.array([46,38,32])/255, 'cable')
f = fbm(128, 128, 5, 4, 4, seed=5)[..., None]; save((.7+.6*f) * np.array([176,98,62])/255, 'clay')
save((.7+.6*f) * np.array([40,30,24])/255, 'dark')
# skybox
SUNS = [(200, 27, 1.9, (1.0,.95,.82)), (210, 31, 1.3, (1.0,.74,.48))]
D = lambda yaw, el: np.array([np.cos(np.radians(yaw))*np.cos(np.radians(el)), np.sin(np.radians(yaw))*np.cos(np.radians(el)), np.sin(np.radians(el))])
S = 1024; c = (np.arange(S)+.5)/S*2-1; s, t = np.meshgrid(c, -c); o = np.ones_like(s)
F = dict(rt=(o,-s,t), lf=(-o,s,t), bk=(s,o,t), ft=(-s,-o,t), up=(-t,-s,o), dn=(t,-s,-o))
cl = fbm(2048, 2048, 8, 5, 14, .55, seed=21); cl2 = fbm(2048, 2048, 7, 3, 4, .5, seed=22)
az_n = fbm(4, 4096, 9, 12, 1, .52, seed=31)[1]; az_m = fbm(4, 4096, 7, 7, 1, .45, seed=32)[1]
hz = np.array([232,204,164])/255; mid = np.array([150,176,190])/255; zen = np.array([70,112,158])/255
os.makedirs(os.path.join(base, 'textures/dv/env'), exist_ok=True)
for k, v3 in F.items():
    d = np.stack(v3, -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); el = np.degrees(np.arcsin(d[..., 2])); az = np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360
    e = np.clip(el, 0, 90)[..., None]; a = np.exp(-e/9); b = np.exp(-(e/34)**1.3)
    img = zen*(1-b) + mid*b; img = img*(1-a) + hz*a
    ds = np.maximum((d @ D(203, 28)), 0)[..., None]; img += np.array([.34,.20,.07])*ds**7*.42 + np.array([.3,.2,.1])*ds**40*.3
    z = np.maximum(d[..., 2], .03); X, Y = d[..., 0]/z, d[..., 1]/z; r = np.radians(25); Xr, Yr = X*np.cos(r)+Y*np.sin(r), -X*np.sin(r)+Y*np.cos(r)
    ix, iy = (Xr*150 % 2048).astype(int), (Yr*150 % 2048).astype(int); q = cl[iy, ix]*.62 + cl2[iy, ix]*.38
    m = (np.clip((q-.50)*4.2, 0, 1)**1.4 * np.clip((el-5)/14, 0, 1))[..., None]*.75
    img = img*(1-m) + (np.array([1.0,.95,.87])*(.90+.16*ds**3))*m
    for lay, (amp, off, nz, mixv) in enumerate([(3.4, .4, az_m, .80), (2.6, -.1, az_n, .62)]):
        p = nz[(az/360*4096).astype(int) % 4096]; h = off + amp*np.clip((p-.47)*5, 0, 1)**.35 * (p > .47)
        k2 = np.clip((h-el)*8, 0, 1)[..., None]*(el > -8)[..., None]; img = img*(1-k2) + (hz*mixv + np.array([150,104,72])/255*(1-mixv))*k2
    g = np.clip(-el/1.2, 0, 1)[..., None]; img = img*(1-g) + hz*.93*g
    for yaw, sel, rad, col in SUNS:
        an = np.degrees(np.arccos(np.clip(d @ D(yaw, sel), -1, 1)))[..., None]
        img += np.array(col)*(.26*np.exp(-an/1.7) + .13*np.exp(-an/8)); disc = np.clip((rad-an)*6, 0, 1); img = img*(1-disc) + np.minimum(np.array(col)*1.12, 1)*disc
    a8 = (np.clip(img + (rng.random(img.shape)-.5)/255, 0, 1)*255+.5).astype('uint8'); Image.fromarray(a8, 'RGB').save(f'{out}/env/dune_{k}.jpg', quality=95)
print('ok', len(os.listdir(out)))
