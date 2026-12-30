"""Pictures and shaders of the parade street: houses, banners, crowd, wet street, storm sky. Usage: venv/bin/python empire/make_city.py <game/base>"""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']
from gtlib import *; from PIL import ImageFilter
OUT = sys.argv[1]; TX = OUT+'/textures/em/'; os.makedirs(TX+'env', exist_ok=True); R = np.random.default_rng(11)
def grime(a, k=1.0, seed=1): h, w = a.shape[:2]; st = fbm(h, w, 40, 2, 5, .55, seed); g = fbm(h, w, 4, 4, 5, .55, seed+1); return a*(1-.45*k*sm(.48, .72, st))[..., None]*(.70+.55*g)[..., None]
def facade(name, cols, floors, ribs, base, lit, amber, seed):
    """1024 pixels are 512 units: every floor about 100 units"""
    r = np.random.default_rng(seed); S = 1024; im = Image.new('RGB', (S, S), base); d = ImageDraw.Draw(im); gl = Image.new('RGB', (S, S)); e = ImageDraw.Draw(gl); fw, fh = S/cols, S/floors; shade = lambda k: tuple(int(min(255, c*k)) for c in base)
    for j in range(floors):
        y = j*fh; d.rectangle((0, y, S, y+fh*.16), fill=shade(1.35)); d.line((0, y+fh*.16, S, y+fh*.16), fill=shade(.35), width=4); run = 0
        for i in range(cols):
            x = i*fw; box = (x+fw*.17, y+fh*.30, x+fw*.83, y+fh*.88); d.rectangle((box[0]-4, box[1]-4, box[2]+4, box[3]+4), fill=shade(.45)); d.rectangle(box, fill=(17, 20, 26)); d.line((box[0], (box[1]+box[3])/2, box[2], (box[1]+box[3])/2), fill=shade(.5), width=3)
            for k in range(3): xx = r.uniform(box[0], box[2]); d.line((xx, box[1], xx-10, box[3]), fill=(27, 32, 40), width=int(r.integers(2, 9)))
            if r.random() < lit:
                c = np.array((255, 190, 110) if r.random() < amber else (190, 214, 236))*r.uniform(.35, .95); half = r.random() < .4; b2 = (box[0], box[1], box[2], (box[1]+box[3])/2) if half else box; c = tuple(int(v) for v in c); e.rectangle(b2, fill=c); d.rectangle(b2, fill=c)
                if r.random() < .5: bx = r.uniform(box[0], box[2]-14); [q.rectangle((bx, box[1], bx+r.uniform(8, 26), b2[3]), fill=(24, 22, 24)) for q in (d, e)]
        if ribs:
            for i in range(0, cols+1, ribs): x = i*fw; d.rectangle((x-13, y, x+13, y+fh), fill=shade(1.18)); d.line((x+13, y, x+13, y+fh), fill=shade(.3), width=4); e.rectangle((x-13, y, x+13, y+fh), fill=(0, 0, 0))
    save_img(grime(np.asarray(im, float)/255, 1, seed), TX+name); save_img(np.asarray(gl.filter(ImageFilter.GaussianBlur(1.2)), float)/255, TX+name+'_glow')
facade('house_a', 8, 5, 2, (74, 78, 86), .13, .25, 1); facade('house_b', 12, 6, 0, (58, 62, 70), .16, .15, 2); facade('house_c', 6, 4, 1, (88, 90, 94), .09, .4, 3)
a = np.zeros((512, 512, 3))+np.array((70, 73, 80))/255; im = Image.fromarray((a*255).astype('uint8')); d = ImageDraw.Draw(im)
for i in range(4): d.line((0, i*128, 512, i*128), fill=(40, 42, 47), width=4); d.line((0, i*128+4, 512, i*128+4), fill=(98, 102, 110), width=2)
for j in range(4):
    for i in range(3): x = (i*171+j*85) % 512; d.line((x, j*128, x, j*128+128), fill=(42, 44, 50), width=3)
save_img(grime(np.asarray(im, float)/255, 1.1, 21), TX+'stone')
def crest(S, fg, bg=None):
    im = Image.new('RGBA', (S*4, S*4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S*2; r = S*1.9; f = lambda k, a: (c+r*k*math.cos(a), c+r*k*math.sin(a)); C = lambda k, col: d.ellipse((c-r*k, c-r*k, c+r*k, c+r*k), fill=col); E = (0, 0, 0, 0); C(1, fg); C(.905, E); C(.80, fg); C(.50, E)
    for i in range(6): a0 = math.pi/3*i+math.pi/6; d.polygon([f(.92, a0-.17), f(.92, a0+.17), f(.60, a0+.19), f(.60, a0-.19)], fill=E); a1 = a0+math.pi/6; d.polygon([f(.56, a1-.17), f(.56, a1+.17), f(.18, a1+.50), f(.18, a1-.50)], fill=fg)
    C(.30, fg); C(.13, E); return im.resize((S, S), Image.LANCZOS)
def banner():
    W, H = 256, 1024; a = np.zeros((H, W, 3))+np.array((150, 12, 16))/255; im = Image.fromarray((a*255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 15, H), fill=(26, 24, 26)); d.rectangle((W-16, 0, W, H), fill=(26, 24, 26)); k = crest(196, (226, 226, 224, 255)); im.alpha_composite(k, (30, 230)); a = np.asarray(im.convert('RGB'), float)/255; x = np.arange(W)/W; y = np.arange(H)[:, None]/H
    fold = .78+.26*np.sin(x[None]*2*math.pi*3.5+y*3+1.6*fbm(H, W, 3, 2, 3, .5, 31))*(.4+.6*y); a = a*fold[..., None]*(1-.35*y)[..., None]*(.8+.4*fbm(H, W, 30, 20, 3, .5, 32))[..., None]; save_img(a, TX+'banner')
banner()
def crowd(seed):
    """dark people in the rain, seen from the street side: hoods, coats, a few helmets and umbrellas"""
    r = np.random.default_rng(seed); W, H = 1024, 256; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for row in range(3):
        for i in range(34):
            x = (i+r.uniform(-.3, .3))*W/34+row*11; h = r.uniform(150, 182)-row*22; w = r.uniform(15, 20); y0 = H-h-(2-row)*24; k = (.55+.22*row)*r.uniform(.7, 1.2); c = np.array([(46, 48, 56), (56, 46, 44), (40, 46, 44), (62, 60, 60), (70, 34, 34)][r.integers(0, 5)])*k; col = tuple(int(v) for v in c)+(255,); dk = tuple(int(v*.6) for v in c)+(255,)
            for ox in (0, W, -W):
                X = x+ox; d.polygon([(X-w*.6, y0+24), (X+w*.6, y0+24), (X+w*1.15, y0+58), (X+w*1.1, H), (X-w*1.1, H), (X-w*1.15, y0+58)], fill=col); d.line((X, y0+34, X, H), fill=dk, width=2); d.ellipse((X-9.5, y0, X+9.5, y0+27), fill=col)
                if i % 3: s = tuple(int(v*k*.75) for v in (150, 118, 100))+(255,); d.ellipse((X-5.5, y0+7, X+5.5, y0+23), fill=s)
                if (i*7+row) % 11 == 0: d.pieslice((X-32, y0-26, X+32, y0+20), 180, 360, fill=(20, 20, 24, 255)); d.line((X, y0-24, X, y0+30), fill=(20, 20, 24, 255), width=2)
                if (i*5+row) % 13 == 0: d.line((X+12, y0+40, X+20, y0-34), fill=(30, 28, 28, 255), width=2); d.polygon([(X+20, y0-34), (X+52, y0-28), (X+50, y0-8), (X+18, y0-14)], fill=(int(130*k), 10, 14, 255))
    save_img(np.asarray(im, float)/255, TX+'crowd%d' % seed)
crowd(1); crowd(2)
S = 1024; im = Image.new('L', (S, S), 100); d = ImageDraw.Draw(im); r = np.random.default_rng(4)
for i in range(8):
    for j in range(8): d.rectangle((i*128, j*128, i*128+127, j*128+127), fill=int(98+r.normal(0, 6)), outline=58)
g = np.asarray(im, float)/255; pud = fbm(S, S, 3, 3, 6, .55, 41); wet = sm(.46, .60, pud); g = g*(.75+.45*fbm(S, S, 40, 40, 4, .55, 42)); col = g[..., None]*np.array([.62, .66, .74])*(1-.45*wet)[..., None]; save_img(np.dstack([col, .86-.40*wet]), TX+'street')
y, x = np.mgrid[0:256, 0:256]; save_img((np.clip(1-abs(y-127.5)/127.5, 0, 1)**2*(.4+.6*fbm(256, 256, 24, 2, 3, .6, 44)))[..., None]*np.array([.62, .72, .86]), TX+'sheen'); save_img(np.zeros((16, 16, 3))+.86, TX+'line'); save_img(np.zeros((16, 16, 3))+np.array([.5, .03, .04]), TX+'red')
# storm sky with a far city in it
o = np.ones((S, S)); c = (np.arange(S)+.5)/S*2-1; s, t = np.meshgrid(c, -c); F = dict(rt=(o, -s, t), lf=(-o, s, t), bk=(s, o, t), ft=(-s, -o, t), up=(-t, -s, o), dn=(t, -s, -o)); c1, c2 = fbm(2048, 2048, 7, 7, 8, .56, 51), fbm(2048, 2048, 3, 4, 7, .5, 52); tw = np.random.default_rng(7); N = 720; sky1 = np.zeros(N); sky2 = np.zeros(N)
for a, m, (h0, h1) in ((sky1, 95, (3, 15)), (sky2, 70, (6, 25))):
    for _ in range(m): i = tw.integers(0, N); w = tw.integers(2, 9); h = tw.uniform(h0, h1); [a.__setitem__((i+k) % N, max(a[(i+k) % N], h*(1-.28*abs(k-w/2)/(w/2+.1)))) for k in range(w)]
for k, v3 in F.items():
    d3 = np.stack(v3, -1); d3 /= np.linalg.norm(d3, axis=-1, keepdims=True); el = np.degrees(np.arcsin(d3[..., 2])); az = np.degrees(np.arctan2(d3[..., 1], d3[..., 0])) % 360; z = np.maximum(d3[..., 2], .09); X, Y = d3[..., 0]/z, d3[..., 1]/z; ix, iy = (X*120 % 2048).astype(int), (Y*120 % 2048).astype(int); q = c1[iy, ix]*.6+c2[iy, ix]*.4
    img = np.array([.215, .235, .27])*(.62+1.15*sm(.36, .66, q))[..., None]; hz = np.exp(-np.clip(el, 0, 90)/11)[..., None]; img = img*(1-hz*.8)+np.array([.30, .325, .36])*hz*.8
    for a, k2, cc in ((sky2, .5, 9), (sky1, .72, 5)):
        i = az/360*N; h = a[i.astype(int) % N]; m = np.clip((h-el)*9, 0, 1)[..., None]*(el > -9)[..., None]; img = img*(1-m)+np.array([.150, .168, .20])*(1.0 if cc == 5 else 1.32)*m; win = (np.modf(az*6.0)[0] < .4) & (np.modf(np.abs(el)*5)[0] < .35) & (fbm(S, S, 256, 256, 1, .5, 60+cc) > .72) & (el < h-.6) & (el > 1); img = img+win[..., None]*np.array([.42, .40, .34])*m*.55
    save_img(img, TX+'env/storm_'+k, 94)
# --- shaders ------------------------------------------------------------------------------------------------------------
o = []; A = o.append; MDL = 'models/map_objects/em/'
for n, p in (('tr_body', 'stormtrooper/torso_legs'), ('tr_head', 'stormtrooper/helmet'), ('tr_arm', 'stormtrooper/armor'), *(('of_'+q, 'imperial/'+q) for q in 'basic_hand boots_hips face head key mouth_eyes officer_legs officer_torso'.split()), ('troop_pal', None), ('officer_pal', None), ('plates', None), ('car_pal', None), *(('mo_'+q, None) for q in 'basic_hand key bl_boots_hips bl_face bl_head bl_mouth_eyes bl_officer_legs bl_officer_torso'.split())): A('%s%s\n{\n\tcull\ttwosided\n\t{\n\t\tmap %s\n\t\trgbGen lightingDiffuse\n\t}\n%s}\n' % (MDL, n, 'models/players/'+p if p else MDL+n, '\t{\n\t\tmap %s\n\t\tblendFunc GL_ONE GL_ONE\n\t\tdepthFunc equal\n\t\trgbGen lightingDiffuse\n\t}\n' % ('models/players/'+p if p else MDL+n) if n[:2] in ('tr', 'mo') or n in ('plates', 'car_pal') else ''))
A(MDL+'gun\n{\n\tcull\ttwosided\n\t{\n\t\tmap $whiteimage\n\t\trgbGen const ( 0.05 0.05 0.06 )\n\t}\n}\n')
for n in ('house_a', 'house_b', 'house_c'):
    A('textures/em/%s\n{\n\tqer_editorimage\ttextures/em/%s\n\tq3map_lightmapSampleSize\t32\n\t{\n\t\tmap $lightmap\n\t}\n\t{\n\t\tmap textures/em/%s\n\t\tblendFunc GL_DST_COLOR GL_ZERO\n\t}\n\t{\n\t\tmap textures/em/%s_glow\n\t\tblendFunc GL_ONE GL_ONE\n\t\trgbGen const ( 0.62 0.62 0.62 )\n\t}\n}\n' % (n, n, n, n))
    A('textures/em/%s_mir\n{\n\tqer_editorimage\ttextures/em/%s\n\tsurfaceparm\tnonsolid\n\tsurfaceparm\tnomarks\n\tq3map_nolightmap\n\tcull\ttwosided\n\t{\n\t\tmap textures/em/%s\n\t\trgbGen const ( 0.42 0.45 0.50 )\n\t}\n\t{\n\t\tmap textures/em/%s_glow\n\t\tblendFunc GL_ONE GL_ONE\n\t}\n}\n' % (n, n, n, n))
for n, c in (('banner', '0.80 0.80 0.84'), ('banner_mir', '0.75 0.75 0.80')): A('textures/em/%s\n{\n\tqer_editorimage\ttextures/em/banner\n\tsurfaceparm\tnonsolid\n\tsurfaceparm\tnomarks\n\tsurfaceparm\ttrans\n\tq3map_nolightmap\n\tcull\ttwosided\n\tdeformVertexes\twave 220 sin 0 7 0 0.16\n\t{\n\t\tmap textures/em/banner\n\t\trgbGen const ( %s )\n\t}\n}\n' % (n, c))
for n in ('crowd1', 'crowd2'): A('textures/em/%s\n{\n\tqer_editorimage\ttextures/em/%s\n\tsurfaceparm\tnonsolid\n\tsurfaceparm\tnomarks\n\tsurfaceparm\ttrans\n\tq3map_nolightmap\n\tcull\ttwosided\n\t{\n\t\tmap textures/em/%s\n\t\talphaFunc GE128\n\t\tdepthWrite\n\t\trgbGen const ( 0.80 0.84 0.92 )\n\t}\n}\n' % (n, n, n))
A('''textures/em/street
{
	qer_editorimage	textures/em/street
	surfaceparm	trans
	q3map_nolightmap
	{
		map textures/em/street
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.66 0.69 0.76 )
	}
	{
		map textures/em/sheen
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.13 0.14 0.16 )
		tcGen environment
	}
}
textures/em/outside
{
	surfaceparm	outside
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nodraw
	surfaceparm	nomarks
	q3map_nolightmap
}
textures/em/haze
{
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	fog
	surfaceparm	trans
	q3map_nolightmap
	fogparms	( 0.205 0.225 0.255 ) 6400.0
}
textures/em/sky
{
	qer_editorimage	textures/em/env/storm_ft
	surfaceparm	sky
	surfaceparm	noimpact
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_sunExt	0.80 0.88 1.0 90 250 58 6 4
	q3map_skyLight	330 3
	q3map_lightRGB	0.72 0.82 1.0
	notc
	skyParms	textures/em/env/storm 512 -
}
'''); open(OUT+'/shaders/em.shader', 'w').write('\n'.join(o)); sl = OUT+'/shaders/shaderlist.txt'; q = open(sl).read(); open(sl, 'w').write(q if 'em' in q.split() else q.rstrip()+'\nem\n'); print('city ok')
