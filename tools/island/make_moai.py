"""The stone figures of the island: shape, painted stone, models in several poses, solid blocks. Usage: venv/bin/python island/make_moai.py [preview.png]
A figure is a surface around an upright axis: r(angle, height). The face looks along +x. 170 units high, a person has 64."""
import os, sys, math, json, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']
import gtlib; from PIL import Image; from scipy import ndimage as nd; from scipy.spatial import ConvexHull
BASE = HERE+'/../../game/base'; TX = BASE+'/textures/is'; MD = BASE+'/models/map_objects/is'; H = 170.
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); bump = lambda x, c, w: np.exp(-((x-c)/w)**2)
KEY = np.array([  # height, half width, front, back
    (0, 35, 23, 23), (.10, 37, 25, 23), (.24, 37, 24, 22), (.32, 35, 22, 21), (.375, 30, 18, 19), (.415, 22.5, 15.5, 17), (.445, 21.5, 15.5, 16.5), (.462, 23.5, 25, 16.5), (.50, 25, 27, 16.5), (.56, 25.5, 25.5, 17), (.64, 26, 23.5, 18), (.72, 26, 22, 18.5), (.80, 25.5, 21.5, 18.5), (.845, 26, 25, 18.5), (.875, 25.5, 24, 18), (.93, 23.5, 19.5, 17), (.97, 20.5, 15, 14.5), (.99, 16, 11, 11), (1.0, 10, 7, 7)])
def figure(kind, th, t, fine=True):
    """radius for the angle th (0 is the face) at the height t (0 to 1)"""
    P = dict(a=dict(nose=1., wide=1., brow=1., worn=.6, ear=1., long=0, soft=1.), b=dict(nose=1.15, wide=.88, brow=1.15, worn=.8, ear=1.15, long=.02, soft=1.), c=dict(nose=.85, wide=1.12, brow=.9, worn=1.5, ear=.85, long=-.015, soft=.75), raw=dict(nose=.6, wide=1.05, brow=.6, worn=1.2, ear=.4, long=0, soft=.45))[kind]
    w, f, b = (np.interp(t, KEY[:, 0], KEY[:, k]) for k in (1, 2, 3)); w = w*(1+(P['wide']-1)*sm(.42, .5, t)); c, s = np.cos(th), np.sin(th); d = f*sm(-.35, .35, c)+b*(1-sm(-.35, .35, c)); n = np.where(t > .44, 3.4, 2.7); r = ((np.abs(c)/d)**n+(np.abs(s)/w)**n)**(-1/n)
    y = r*s; ay = np.abs(y); front = sm(.15, .5, c); g = t-P['long']*0; z = np.zeros_like(r)
    # brow: a straight heavy ridge, below it deep sockets
    z += P['brow']*front*3.8*bump(g, .845, .026)*(1-sm(20, 25, ay)); z -= P['soft']*front*9.5*sm(.735, .772, g)*(1-sm(.806, .826, g))*sm(4.0, 7.5, ay)*(1-sm(17, 23, ay)); z -= P['soft']*front*2.2*sm(.66, .74, g)*(1-sm(.75, .80, g))*sm(5, 10, ay)*(1-sm(18, 24, ay))
    # nose: narrow under the brow, broad and far out at the nostrils, hollow line
    k = np.clip((.832-g)/(.832-.632), 0, 1); prof = (2.0+8.6*k**1.5)*P['nose']; wn = 3.4+5.6*k**1.6; z += front*prof*(1-sm(wn*.55, wn*1.25, ay))*sm(.610, .640, g)*(1-sm(.825, .845, g)); z += P['nose']*front*3.0*bump(g, .645, .015)*np.exp(-((ay-7.6)/2.6)**2); z -= P['soft']*front*2.6*bump(g, .620, .008)*(1-sm(8, 13, ay))
    # thin lips, pushed out a little, corners turned down
    m = g+.00006*ay**2; z += front*(1-sm(11, 16, ay))*(3.6*bump(m, .581, .0095)+3.2*bump(m, .553, .010)-P['soft']*3.4*bump(m, .567, .0045)); z += front*2.0*bump(g, .487, .020)*(1-sm(10, 20, ay)); z -= front*1.8*bump(g, .527, .012)*(1-sm(6, 14, ay))
    z -= P['soft']*1.6*np.exp(-((ay-15.5)/3.2)**2)*front*sm(.52, .60, g)*(1-sm(.66, .74, g))          # hollow cheeks
    # long flat ears far back at the sides
    side = np.abs(np.abs(s)); x = r*c; e = np.exp(-(np.abs(x+3.5)/5.2)**4)*sm(.60, .9, side); lo = .555-P['long']; ear = sm(lo, lo+.012, g)*(1-sm(.842, .856, g)); z += P['ear']*e*ear*(4.6+1.6*bump(g, lo+.035, .03)); z -= P['ear']*np.exp(-((x+3.0)/1.7)**2)*sm(.6, .9, side)*sm(lo+.05, lo+.07, g)*(1-sm(.80, .83, g))*2.8
    # arms and hands in low relief
    arm = sm(.62, .85, side)*sm(.05, .08, g)*(1-sm(.33, .36, g)); z += arm*2.4; z -= 1.5*np.exp(-((x-11)/1.5)**2)*sm(.5, .7, side)*sm(.05, .09, g)*(1-sm(.30, .34, g)); hand = front*sm(.055, .068, g)*(1-sm(.105, .118, g))*(1-sm(26, 32, ay))*sm(3, 5, ay); z += hand*(1.8-.9*np.maximum(0, np.sin((g*H)*1.7)))
    z -= 1.6*bump(g, .447, .006)*(1-front*.3)
    if fine:
        # weather: broad dents, pits, chips; the surface closes around the axis
        u = th/(2*math.pi)+.5; big = noise(u, g, 5, 7, 11)-.5; mid = noise(u, g, 14, 20, 12)-.5; pit = noise(u, g, 60, 84, 13); z += P['worn']*(3.0*big+1.7*mid); z -= P['worn']*1.5*sm(.62, .80, pit)
    return np.maximum(r+z*sm(0, .02, 1.004-t), 1.0)
_N = {}
def noise(u, v, a, b, seed):
    if (a, b, seed) not in _N: _N[a, b, seed] = gtlib.fbm(1024, 1024, a, b, 4, .5, seed)
    g = _N[a, b, seed]; return nd.map_coordinates(g, [np.clip(v, 0, .999)*1023, (u % 1)*1024], order=1, mode='grid-wrap')
def cols(n):
    """more corners at the face than at the back"""
    q = np.linspace(-1, 1, n+1); return math.pi*(q*.46+.54*np.sign(q)*np.abs(q)**2.3)
def rows(n):
    q = np.linspace(0, 1, n*6); dens = .55+1.5*sm(.43, .47, q)*(1-sm(.87, .93, q))+1.2*sm(.96, .985, q); c = np.r_[0, np.cumsum(dens)[:-1]]; return np.interp(np.linspace(0, c[-1], n), c, q)
def points(kind, th, t, fine=True): r = figure(kind, th, t, fine); return np.stack([r*np.cos(th), r*np.sin(th), t*H], -1)
POSE = dict(up=(0, 0), lean=(13, 5), back=(-24, -7), face=(87, 12), lying=(-91, 8))
def pose(V, p, F=np.eye(3)):
    """turned around the foot and laid down: pitch forward, roll"""
    a, b = np.radians(POSE[p]); Ry = np.array([(math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))]); Rx = np.array([(1, 0, 0), (0, math.cos(b), -math.sin(b)), (0, math.sin(b), math.cos(b))]); q = V@(Ry@Rx).T
    return q
def picture(kind, S=1024):
    th, t = np.meshgrid(np.interp(np.arange(S)/(S-1), np.linspace(0, 1, 97), cols(96)), np.linspace(1, 0, S)); r = figure(kind, th, t); lap = lambda q: r-nd.gaussian_filter(r, q, mode=('nearest', 'wrap')); hollow = np.clip(-lap(26)*.16-lap(9)*.24, 0, 1); edge = np.clip(lap(7)*.35, 0, 1); u = th/(2*math.pi)+.5
    src = np.asarray(Image.open(HERE+'/sources/rock_face_03.jpg').convert('L').resize((1024, 1024), Image.LANCZOS), float)/255; src = src/src.mean(); uu, vv = (u*2.6*1024) % 1024, (t*2.1*1024) % 1024; det = nd.map_coordinates(src, [vv, uu], order=1, mode='grid-wrap'); grain = noise(u, t, 200, 240, 5)-.5; pit = noise(u, t, 60, 84, 13)
    c = np.array([.600, .585, .550])*(det**.9*(1+.55*grain)*(.80+.5*noise(u, t, 6, 5, 21)))[..., None]; streak = sm(.50, .70, noise(u, t*.10, 46, 5, 22)); c *= (1-.26*streak*(1-.3*t))[..., None]; c *= (1-.62*hollow)[..., None]*(1+.30*edge)[..., None]*(1-.35*sm(.6, .8, pit))[..., None]
    u = u+dict(a=0, b=.31, c=.57, raw=.8)[kind]; li = sm(.63, .72, noise(u, t, 34, 40, 23)+.16*(t-.6)+.12*(noise(u, t, 7, 7, 26)-.5))*.55; c = c*(1-li[..., None])+np.array([.66, .665, .60])*(.6+.4*det)[..., None]*li[..., None]; oc = sm(.68, .76, noise(u+.3, t, 30, 34, 24))*.32; c = c*(1-oc[..., None])+np.array([.52, .43, .20])*det[..., None]*oc[..., None]
    mo = sm(.50, .68, noise(u, t, 9, 10, 25)+.35*(1-sm(0, .20, t))-.15)*.65; c = c*(1-mo[..., None])+np.array([.26, .30, .14])*det[..., None]*mo[..., None]; Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8')).save(TX+'/moai_%s.jpg' % kind, quality=92)
def model(kind, p, n=50, m=84):
    th, t = np.meshgrid(cols(n), rows(m)); V = pose(points(kind, th, t).reshape(-1, 3), p).reshape(m, n+1, 3); top = pose(np.array([(0, 0, H+.6)]), p)[0]; V = np.vstack([np.zeros((1, n+1, 3)), V[:1], V, np.broadcast_to(top, (1, n+1, 3))]); U = np.broadcast_to(np.linspace(0, 1, n+1), (m+3, n+1)); W = np.vstack([np.full((1, n+1), .86), np.ones((1, n+1)), 1-t, np.zeros((1, n+1))]); V[:, -1] = V[:, 0]
    M = gtlib.Mesh(); M.grid('moai_'+kind, V, U, W); f = MD+'/moai_%s_%s.md3' % (kind, p); M.md3(f); d = open(f, 'rb').read().replace(b'map_objects/gt/', b'map_objects/is/'); open(f, 'wb').write(d); return V, U, W
def solid(kind, p):
    """a few convex blocks: body, shoulders, neck, head in three parts, nose"""
    o = []
    for a, b in ((0, .33), (.33, .43), (.43, .60), (.60, .83), (.83, 1.0)): th = np.linspace(0, 2*math.pi, 11)[:-1]; o.append(np.vstack([points(kind, th, np.full(10, q), False)*np.array([.99, .99, 1]) for q in (a, b)]))
    nose = np.array([(x, y, z*H) for x, y, z in ((20, -3, .82), (20, 3, .82), (20, -9, .635), (20, 9, .635), (35, -5, .640), (35, 5, .640))]); return [pose(q, p).round(2).tolist() for q in o+[nose]]
LIST = [('a', 'up'), ('b', 'up'), ('c', 'up'), ('a', 'lean'), ('b', 'back'), ('c', 'lean'), ('a', 'face'), ('b', 'lying'), ('raw', 'up'), ('raw', 'lying')]
if __name__ == '__main__':
    G = {}; [picture(k) for k in ('a', 'b', 'c', 'raw')]; Image.fromarray((np.asarray(Image.open(TX+'/moai_b.jpg'), float)*.60).astype('uint8')).save(TX+'/moai_walk.jpg', quality=92)          # for the walked ones: figures get more light than stones of the map
    for k, p in LIST: G[k, p] = model(k, p)
    json.dump({'%s_%s' % (k, p): solid(k, p) for k, p in LIST}, open(HERE+'/moai.json', 'w')); print(len(LIST), 'models,', sum(v[0].shape[0]*v[0].shape[1] for v in G.values()), 'corners')
    if len(sys.argv) > 1:
        import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
        for i, (k, p) in enumerate((('a', 'up'), ('b', 'up'), ('c', 'up'), ('raw', 'up'), ('b', 'back'))):
            V, U, W = G[k, p]; h, w = V.shape[:2]; I = np.arange(h*w).reshape(h, w); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); a = math.radians((0, -90, -118, -150, -30)[i]); R = np.array([(math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)]); X = V.reshape(-1, 3)@R.T+np.array([(i-2)*105, 0, 0])
            me = bpy.data.meshes.new(k); me.from_pydata(X.tolist(), [], F.tolist()); uv = me.uv_layers.new(); idx = np.array([l.vertex_index for l in me.loops]); uv.data.foreach_set('uv', np.c_[U.ravel()[idx], 1-W.ravel()[idx]].ravel()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); ob = bpy.data.objects.new(k, me); sc.collection.objects.link(ob); mt = bpy.data.materials.new(k); mt.use_nodes = True; nt = mt.node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(TX+'/moai_%s.jpg' % k); nt.links.new(im.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; me.materials.append(mt)
        l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .3; o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(48), 0, math.radians(-42)); sc.collection.objects.link(o); wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.62, .68, .75, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .7
        cd = bpy.data.cameras.new('c'); cd.lens = 60; cd.clip_end = 5000; cm = bpy.data.objects.new('c', cd); cm.location = (0, -900, 70); cm.rotation_euler = (math.radians(91), 0, 0); sc.collection.objects.link(cm); sc.camera = cm; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1600, 620; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
