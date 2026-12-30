"""The little old men who walk the stone figures: bent, in grey-white hoods, dark faces with pale eyes, white beards. All of it our own. Usage: venv/bin/python island/make_elder.py [preview.png]
elder.md3 and elder_staff.md3, frames: 0-15 pulling a rope, 16-31 calling with the staff, 32-39 crouching in fear, 40-47 bowing. They look along +x and are 44 units high, a person has 64."""
import os, sys, math, struct, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../giants']; import gtlib; from PIL import Image, ImageDraw; from scipy import ndimage as nd
BASE = HERE+'/../../game/base'; TX = BASE+'/textures/is'; MD = BASE+'/models/map_objects/is'; sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); mix = lambda a, b, t: a+(b-a)*t
fold = lambda th: np.sin(7*th+1.9*np.sin(2*th+.6))*.6+np.sin(12*th+1.1+1.3*np.sin(3*th))*.4
def grid(P, U, V, tex):
    h, w = P.shape[:2]; I = np.arange(h*w).reshape(h, w); a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel(); return tex, P.reshape(-1, 3), np.stack([np.broadcast_to(U, (h, w)).ravel(), np.broadcast_to(V, (h, w)).ravel()], 1), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
def tube(pts, rad, n, tex, u0, u1, v0, v1):
    q = gtlib.spline(np.c_[np.array(pts, float), np.array(rad, float)], 7); c, r = q[:, :3], q[:, 3]; d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); th = np.linspace(0, 2*math.pi, n+1); P = []; u = np.cross(d[0], (0, 1, .01)); u /= np.linalg.norm(u)
    for i in range(len(c)): u = u-d[i]*(u@d[i]); u /= np.linalg.norm(u); v = np.cross(d[i], u); P.append(c[i]+r[i]*(np.cos(th)[:, None]*u+np.sin(th)[:, None]*v))
    return grid(np.array(P), np.linspace(u0, u1, n+1)[None], np.linspace(v0, v1, len(c))[:, None], tex)
def ball(c, r, tex, n=7, m=5): ph, th = np.meshgrid(np.linspace(0, math.pi, m), np.linspace(0, 2*math.pi, n+1), indexing='ij'); return grid(np.array(c)+np.stack([np.cos(ph)*r[0], np.sin(ph)*np.cos(th)*r[1], np.sin(ph)*np.sin(th)*r[2]], -1), th/6.283, ph/math.pi, tex)
def body(lean=0., hump=.8, squash=1., handl=(16, 5, 25), handr=(16, -5, 25), nod=.0, turn=0., staff=None, sway=0.):
    L = 31*squash; s = np.linspace(0, 1, 40); ang = lean+hump*s**1.6; cx, cz = np.r_[0, np.cumsum(np.sin(ang))[:-1]]*L/39, np.r_[0, np.cumsum(np.cos(ang))[:-1]]*L/39; at = lambda q: np.array([np.interp(q, s, cx), sway*np.asarray(q)**2, np.interp(q, s, cz)]); O = []
    # robe
    h = np.linspace(0, 1, 13)**.9; th = np.linspace(-math.pi, math.pi, 25); H_, T_ = np.meshgrid(h, th, indexing='ij'); w = np.interp(H_, (0, .12, .45, .62, .8, .93, 1), (13.5, 12.6, 10, 9.6, 9.8, 7.6, 4.5))*(1+.35*(1-squash)); r = w*(1+.10*(1-H_)**.8*fold(T_)); c = at(H_); belly = 1+.12*np.exp(-((H_-.55)/.2)**2)*np.maximum(np.cos(T_), 0); a = np.interp(H_, s, ang)
    X, Y = r*np.cos(T_)*belly, r*np.sin(T_)*1.02; O.append(grid(np.stack([c[0]+X*np.cos(a), c[1]+Y, np.maximum(c[2]-X*np.sin(a)*np.minimum(H_*4, 1), 0)], -1), (T_/6.2832+.5)*.5, 1-H_, 'elder'))
    b = np.interp(.60, s, ang); cb = at(.60); t2 = np.linspace(0, 2*math.pi, 13); O.append(tube([cb+np.array([10.9*math.cos(t)*math.cos(b), 10.1*math.sin(t), -10.9*math.cos(t)*math.sin(b)]) for t in t2], [.75]*13, 5, 'elder', .52, .72, .93, .97)) if False else None
    # hood, its pole looks forward: the opening is dark
    hd = at(1.)+np.array([3.0, 0, 5.4]); ny, nz = turn, nod; F = np.array([math.cos(ny)*math.cos(nz), math.sin(ny)*math.cos(nz), -math.sin(nz)]); S = np.cross((0, 0, 1), F); S /= np.linalg.norm(S); Up = np.cross(F, S)
    ph, t = np.meshgrid(np.array([0, .30, .55, .72, .80, .90, 1.10, 1.4, 1.75, 2.1, 2.45, 2.8, math.pi]), np.linspace(0, 2*math.pi, 19), indexing='ij'); f, y, z = np.cos(ph), np.sin(ph)*np.cos(t), np.sin(ph)*np.sin(t); k = np.interp(ph, (0, .55, .72, .82, 1.0, 1.4, math.pi), (.42, .52, .80, 1.07, 1.05, 1, 1)); k = k+.42*np.exp(-((f+.62)**2+y**2+(z-.75)**2)/.16)-.10*np.exp(-((z+1)**2)/.2)*(ph > .8)
    O.append(grid(hd+(f*k*8.4)[..., None]*F+(y*k*7.3)[..., None]*S+(z*k*8.6-.8*np.maximum(0, -f))[..., None]*Up, .52+.48*t/6.2832, .02+.46*ph/math.pi, 'elder'))
    # neck of the hood over the shoulders
    q = np.linspace(0, 1, 5); th = np.linspace(-math.pi, math.pi, 17); Q, T_ = np.meshgrid(q, th, indexing='ij'); base = at(.80); top = hd+np.array([-1.5, 0, -3.5]); cc = base[None, None]*(1-Q[..., None])+top*Q[..., None]; rr = mix(11.0, 6.2, Q**.7)*(1+.05*(1-Q)*fold(T_)); O.append(grid(cc+np.stack([rr*np.cos(T_)*math.cos(ang[-1]*.7), rr*np.sin(T_), -rr*np.cos(T_)*math.sin(ang[-1]*.7)], -1), .52+.46*(T_/6.2832+.5), .72-.22*Q, 'elder'))
    # eyes and beard
    for g in (-1, 1): O.append(ball(hd+F*6.0+S*g*2.35+Up*.9, (1.0, 1.05, .8), 'elder_eye', 6, 4))
    v, u = np.meshgrid(np.linspace(0, 1, 8), np.linspace(-1, 1, 7), indexing='ij'); wd = np.interp(v, (0, .25, .6, 1), (3.6, 4.3, 3.1, .5)); st = hd+F*5.6-Up*2.2; dn = np.array([.16, 0, -1])*mix(1, .8, 1-squash); O.append(grid(st+(v*15*squash**.5)[..., None]*dn+(u*wd)[..., None]*S+((1-u*u)*2.3*(1-.4*v)+1.2*np.sin(v*5)*.4)[..., None]*F, (u+1)/2, v, 'elder_beard'))
    # arms with wide sleeves, dark hands
    for g, hnd in ((1, handl), (-1, handr)):
        sh = at(.86)+np.array([1, g*6.6, 0]); hnd = np.array(hnd, float); el = (sh+hnd)/2+np.array([-1.5, g*3.4, -4.6*min(1, 20/max(8, np.linalg.norm(hnd-sh)))]); dr = (hnd-el)/np.linalg.norm(hnd-el); O.append(tube([sh, el, hnd-dr*2.0], [3.6, 3.5, 4.3], 8, 'elder', .52, .98, .76, .98)); O.append(ball(hnd, (2.0, 1.7, 1.8), 'elder_dark', 6, 5))
    if staff is not None: p = np.array(staff, float); O.append(tube([p, p+(.3, .2, 18), p+(0, -.3, 38), p+(.2, 0, 52), p+(2.2, 0, 57), p+(5, 0, 56)], [.75, .8, .85, .95, 1.0, .6], 6, 'elder_wood', 0, 1, 0, 6))
    return O
def frames(st):
    A = []
    for i in range(16):          # a slow pull: lean back, hold, give way
        p = i/16; q = float(sm(0, .5, p)*(1-sm(.68, 1., p))); w = math.sin(2*math.pi*p); A.append(body(lean=mix(.05, -.27, q), hump=mix(.95, .80, q), handl=(mix(19.5, 13, q), 2.2, mix(23, 21.5, q)), handr=(mix(16, 9.5, q), -2.2, mix(22, 20.5, q)), nod=mix(.10, -.12, q), sway=.5*w, staff=(15, -8.5, 0) if st else None))
    for i in range(16):          # the caller: lifts the staff, sets it down, the other hand shows the way
        p = i/16; u = float(sm(.05, .38, p)*(1-sm(.44, .56, p))); g = float(sm(0, .35, p)*(1-sm(.62, 1, p))); sz = 6.0*u; A.append(body(lean=.02-.05*u, hump=mix(.95, .72, u), handr=(15, -8.5, 24+sz), handl=(mix(11, 14, g), mix(5, 11, g), mix(20, 33, g)), nod=mix(.16, -.16, u), turn=.10*math.sin(2*math.pi*p), staff=(15, -8.5, sz) if st else None))
    for i in range(8): q = float(sm(0, 1, i/7)); A.append(body(lean=mix(.05, .12, q), hump=mix(.95, 1.25, q), squash=mix(1, .60, q), handl=(mix(19, 13.5, q), mix(2.2, 5.5, q), mix(23, 25.5, q)), handr=(mix(16, 13.5, q) if not st else 15, mix(-2.2, -5.5, q) if not st else -8.5, mix(22, 25.5, q) if not st else mix(24, 15, q)), nod=mix(.1, .45, q), staff=(15, -8.5, 0) if st else None))
    for i in range(8): q = float(sm(0, 1, i/7)); A.append(body(lean=mix(.05, .10, q), hump=mix(.9, 1.55, q), handl=(mix(19, 15, q), mix(2.2, 1.4, q), mix(22, 17, q)), handr=(mix(16, 15, q) if not st else 15, mix(-2.2, -1.4, q) if not st else -8.5, mix(22, 17, q) if not st else mix(24, 20, q)), nod=mix(.1, .62, q), staff=(15, -8.5, 0) if st else None))
    return A
def write(path, A):
    """md3 with frames; the pieces of one texture together"""
    S = []
    for tex in ('elder', 'elder_dark', 'elder_beard', 'elder_eye', 'elder_wood'):
        ids = [k for k, o in enumerate(A[0]) if o[0] == tex]
        if not ids: continue
        o = np.cumsum([0]+[len(A[0][k][1]) for k in ids]); T = np.vstack([A[0][k][3]+q for k, q in zip(ids, o)]); UV = np.vstack([A[0][k][2] for k in ids]); V = np.stack([np.vstack([a[k][1] for k in ids]) for a in A]); N = []
        for v in V:
            fn = np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]]); key = np.unique(np.round(np.c_[v, np.repeat(np.arange(len(ids)), np.diff(o))], 2), axis=0, return_inverse=True)[1].ravel(); a = np.zeros((key.max()+1, 3))
            for k in range(3): np.add.at(a, key[T[:, k]], fn)
            n = a[key]; N.append(n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        N = np.stack(N)
        for q, k in zip(o, ids):          # normals outward, piece by piece
            e = q+len(A[0][k][1]); c = V[0, q:e].mean(0); f = np.einsum('ij,ij->', V[0, q:e]-c, N[0, q:e]); m = (T[:, 0] >= q) & (T[:, 0] < e)
            if tex == 'elder_beard': f = N[0, q:e, 0].sum()
            if f < 0: N[:, q:e] *= -1
            else: T[m] = T[m][:, ::-1]
        assert V.shape[1] < 1000, V.shape; S.append((tex, V, N, UV, T))
    nf = len(A); bd = b''
    for i, (t, V, N, UV, T) in enumerate(S):
        nv = V.shape[1]; la = np.arccos(np.clip(N[..., 2], -1, 1)); lo = np.arctan2(N[..., 1], N[..., 0]); n8 = ((np.round(lo*255/(2*np.pi)).astype(int) & 255) | ((np.round(la*255/(2*np.pi)).astype(int) & 255) << 8)); x = np.zeros((nf, nv, 4), '<i2'); x[..., :3] = np.round(V*64); x[..., 3] = n8.astype('<u2').view('<i2')
        a = 108; b = a+68; c = b+12*len(T); e = c+8*nv; f = e+8*nv*nf; bd += b'IDP3'+('s%d' % i).encode().ljust(64, b'\0')+struct.pack('<10i', 0, nf, 1, nv, len(T), b, a, c, e, f)+('models/map_objects/is/'+t).encode().ljust(64, b'\0')+struct.pack('<i', 0)+T.astype('<i4').tobytes()+UV.astype('<f4').tobytes()+x.tobytes()
    fr = b''
    for k in range(nf): q = np.concatenate([s[1][k] for s in S]); fr += struct.pack('<10f', *q.min(0), *q.max(0), 0, 0, 0, float(np.linalg.norm(q, axis=1).max()))+b'f'.ljust(16, b'\0')
    of = 108; os_ = of+56*nf; open(path, 'wb').write(b'IDP3'+struct.pack('<i', 15)+os.path.basename(path).encode().ljust(64, b'\0')+struct.pack('<9i', 0, nf, 0, len(S), 0, of, os_, os_, os_+len(bd))+fr+bd); print(os.path.basename(path), nf, 'frames', sum(len(s[4]) for s in S), 'triangles')
def pictures():
    n = 1024; r = np.random.default_rng(4); f = lambda a, b, s, o=5: gtlib.fbm(n, n, a, b, o, .55, s); yy, xx = np.mgrid[0:n, 0:n]/n; weave = .5+.25*np.sin(xx*n*math.pi/2.5)+.25*np.sin(yy*n*math.pi/2.5); c = np.array([.66, .65, .625])*(.80+.34*f(6, 6, 1)+.10*(weave-.5)+.16*(f(90, 90, 2, 3)-.5))[..., None]
    ln = lambda m, col, k: c*(1-(m*k)[..., None])+np.array(col)*(m*k)[..., None]
    robe = xx < .505; T_ = (xx/.5-.5)*6.2832; k = np.clip(-fold(T_), 0, 1)*sm(.05, .8, yy); c = np.where(robe[..., None], c*(1-.42*k)[..., None], c); hem = robe*sm(.80, 1.0, yy+.10*(f(14, 5, 5)-.5)); c = ln(hem, (.30, .27, .21), .7); belt = robe*np.exp(-((yy-.41)/.013)**4); c = ln(belt, (.33, .27, .19), .9); c = ln(robe*np.exp(-((yy-.425)/.006)**2), (.15, .13, .11), .5)
    patch = robe*(sm(.60, .62, f(9, 9, 9))*(yy > .5)); c = c*(1-.10*patch)[..., None]; hood = (~robe)*(yy < .49); d = hood*(1-sm(.118, .150, yy)); c = ln(d, (.045, .035, .035), 1.); c = ln(hood*np.exp(-((yy-.152)/.006)**2), (.40, .38, .34), .7); streak = f(3, 40, 6); c = c*(1-.20*(~robe)*(sm(.45, .7, streak)))[..., None]; c = ln((~robe)*(yy > .955), (.36, .33, .27), .6)
    save = lambda a, nm: Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).save(TX+'/'+nm, quality=92); save(c, 'elder.jpg'); m = 128; g = gtlib.fbm(m, m, 6, 6, 4, .5, 3); save(np.array([.20, .155, .13])*(.7+.6*g)[..., None], 'elder_dark.jpg'); save(np.array([.34, .26, .17])*(.6+.8*gtlib.fbm(m, m, 16, 2, 4, .5, 4))[..., None], 'elder_wood.jpg')
    Y, X = np.mgrid[0:64, 0:64]/63*2-1; save(np.array([.80, .93, 1.])*np.clip(1.15-.5*np.hypot(X, Y), 0, 1)[..., None], 'elder_eye.jpg')
    Y, X = np.mgrid[0:128, 0:128]/127*2-1; q = np.hypot(X, Y); save(np.repeat((np.clip(1-q, 0, 1)**2.2*.8+np.exp(-(q/.16)**2)*.6)[..., None], 3, 2), 'soul.jpg')
    im = Image.new('RGBA', (512, 1024), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i in range(1500):
        x0 = r.uniform(.03, .97); s0 = r.uniform(-.1, .35); l = r.uniform(.35, .75); g = int(np.clip(r.normal(200, 24), 120, 245)); pts = [((x0+(.5-x0)*(.75*t**1.5)+.018*math.sin(9*t+i))*512, (s0+l*t)*1024) for t in np.linspace(0, 1, 12)]; dr.line(pts, fill=(g, g, int(g*.96), 255), width=int(r.integers(3, 7)))
    im.resize((256, 512), Image.LANCZOS).save(TX+'/elder_beard.png')
if __name__ == '__main__':
    pictures(); A, B = frames(False), frames(True); write(MD+'/elder.md3', A); write(MD+'/elder_staff.md3', B)
    if len(sys.argv) > 1:
        import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mats = {}
        for t in ('elder', 'elder_dark', 'elder_beard', 'elder_eye', 'elder_wood'):
            m = bpy.data.materials.new(t); m.use_nodes = True; nt = m.node_tree; i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(TX+'/'+t+('.png' if 'beard' in t else '.jpg')); bs = nt.nodes['Principled BSDF']; nt.links.new(i.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .95; mats[t] = m
            if 'beard' in t: nt.links.new(i.outputs[1], bs.inputs['Alpha'])
            if 'eye' in t: nt.links.new(i.outputs[0], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 2
        for i, (fr, a) in enumerate(((A[0], -40), (A[8], 0), (A[8], -60), (B[21], -50), (B[24], -90), (A[39], -50), (A[47], -30), (A[2], 150))):
            a = math.radians(a); R = np.array([(math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)])
            for j, (t, V, UV, T) in enumerate(fr):
                me = bpy.data.meshes.new('m'); me.from_pydata((V@R.T+np.array([(i-3.5)*42, 0, 0])).tolist(), [], T.tolist()); uv = me.uv_layers.new(); idx = T.ravel(); uv.data.foreach_set('uv', np.c_[UV[idx, 0], 1-UV[idx, 1]].ravel()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(mats[t]); sc.collection.objects.link(bpy.data.objects.new('m', me))
        l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.5; l.angle = .5; o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(48), 0, math.radians(-35)); sc.collection.objects.link(o); wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.40, .45, .42, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .8
        cd = bpy.data.cameras.new('c'); cd.lens = 60; cm = bpy.data.objects.new('c', cd); cm.location = (0, -580, 45); cm.rotation_euler = (math.radians(88), 0, 0); sc.collection.objects.link(cm); cd.clip_end = 3000; sc.camera = cm; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1800, 420; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
