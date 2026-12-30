"""Draws the pictures of the rifle scope: mask, reticle, zoom mark and tick. Own work. Usage: venv/bin/python make_scope.py"""
import os, math, numpy as np; from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/base/gfx/dv'); os.makedirs(OUT, exist_ok=True)
N = 2048; K = N/480; C = N/2; yy, xx = np.mgrid[0:N, 0:N]; R = np.hypot(xx+.5-C, yy+.5-C)/K; aa = lambda d: np.clip(d*K+.5, 0, 1)         # sizes in the 480 lines of the screen
def save(rgb, a, n): Image.fromarray(np.dstack([np.clip(rgb, 0, 1)*255, np.clip(a, 0, 1)*255]).astype('uint8'), 'RGBA').save(OUT+'/'+n)
# mask: black outside, a metal rim, glass that gets darker at the edge
ang = np.arctan2(yy-C, xx-C); rim = aa(R-219); out = aa(R-233); light = .10+.10*np.clip(np.cos(ang+2.2), 0, 1)**3+.05*np.clip(np.cos(ang-1.0), 0, 1)**6; prof = np.clip(1-abs(R-226)/7, 0, 1)**.6
g = light*prof*(1-out); rgb = np.dstack([g*.95, g, g*1.02]); glass = .78*np.clip((R-128)/91, 0, 1)**2.6; a = np.maximum(rim, glass); rgb = rgb*rim[..., None]; line = aa(.8-abs(R-219.5))*.55; rgb = rgb*(1-line[..., None])+np.array([.35, .85, .80])*line[..., None]; save(rgb, np.maximum(a, line), 'scope_mask.png')
# reticle: thin cross, open in the middle, marks for distance; three tracks at the edge: ammunition right, charge left, zoom below
S = 2; im = Image.new('L', (N*S, N*S)); d = ImageDraw.Draw(im); P = lambda x, y: (C*S+x*K*S, C*S+y*K*S)
def ln(x0, y0, x1, y1, w, v): d.line([P(x0, y0), P(x1, y1)], fill=v, width=max(1, int(round(w*K*S))))
for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    ln(sx*9, sy*9, sx*118, sy*118, .55, 215); ln(sx*118, sy*118, sx*176, sy*176, 2.0, 190)
    for i in range(1, 8): r = 9+i*14; q = 4.4 if i % 2 == 0 else 2.6; ln(sx*r-sy*q, sy*r-sx*q, sx*r+sy*q, sy*r+sx*q, .5, 200)
d.ellipse([P(-.85, -.85), P(.85, .85)], fill=255)
def arc(r, a0, a1, w, v): b = [P(-r, -r), P(r, r)]; d.arc([*b[0], *b[1]], a0, a1, fill=v, width=int(round(w*K*S)))
arc(52, 0, 360, .4, 90)
for a0, a1 in ((-80, -15), (195, 260)): arc(204, a0, a1, .6, 170); arc(178, a0, a1, .6, 170); [ln(178*math.cos(math.radians(q)), 178*math.sin(math.radians(q)), 204*math.cos(math.radians(q)), 204*math.sin(math.radians(q)), .6, 170) for q in (a0, a1)]
arc(200, 22, 158, .6, 150)
for i in range(18): q = math.radians(22+8*i); r = 194 if i % 4 else 190; ln(r*math.cos(q), r*math.sin(q), 200*math.cos(q), 200*math.sin(q), .6, 150)
m = np.asarray(im.resize((N, N), Image.LANCZOS), float)/255; dark = np.asarray(im.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4)), float)/255; col = np.array([.62, 1.0, .94])*m[..., None]/np.maximum(m+dark*.35, 1e-3)[..., None]; save(col, np.maximum(m, dark*.55), 'scope_ring.png')
# zoom mark: a small wedge that points to the middle; tick: a rounded bar
n = 128; im = Image.new('L', (n*4, n*4)); d = ImageDraw.Draw(im); d.polygon([(n*4*.18, n*4*.12), (n*4*.82, n*4*.12), (n*4*.5, n*4*.88)], fill=255); a = np.asarray(im.resize((n, n), Image.LANCZOS), float)/255; save(np.ones((n, n, 3))*np.array([.75, 1, .96]), a, 'scope_mark.png')
im = Image.new('L', (n*4, n*4)); d = ImageDraw.Draw(im); d.rounded_rectangle([n*4*.30, n*4*.10, n*4*.70, n*4*.90], radius=n*.35, fill=255); a = np.asarray(im.resize((n, n), Image.LANCZOS), float)/255; save(np.ones((n, n, 3)), a, 'scope_tick.png')
