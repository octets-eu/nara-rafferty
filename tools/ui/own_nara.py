"""Nara for the journal, large and in her outfit, from our own model only, before a light wash of colour. Usage: tools/venv/bin/python tools/ui/own_nara.py   -> tools/ui/sources/own_nara.png (portrait) and own_nara_stage.png (whole figure), then make_book.py demo"""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); OUT_ = HERE+'/sources/'; sys.argv[1:] = [OUT_+'tmp_nara']; sys.path[:0] = [HERE+'/../nara']
from figure import *
from scipy import ndimage as nd
for name, yaw, res, up, dist, lens in (('own_nara', .42, (1780, 920), -.62, 30, 152), ('own_nara_stage', .30, (1200, 1200), None, 62, 112)):
    bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build(FACES['nara'], suit=False); dress(H); sc = bpy.context.scene; sc.render.film_transparent = True; p = OUT_+name+'.png'
    plane = bpy.ops.mesh.primitive_plane_add; stage.__globals__['mat'] = mat
    def hide(*a): 
        for o in bpy.context.scene.objects:
            if o.name.startswith('Plane'): o.hide_render = True
    bpy.app.handlers.render_pre[:] = [hide]
    k = {} if up is None else dict(at=ey[1]+up); stage(H, p, yaw, res=res, dist=dist, lens=lens, **k)
    a = np.asarray(Image.open(p).convert('RGBA'), float); h, w = a.shape[:2]; q = np.random.default_rng(7); n = lambda s: (lambda f: (f-f.mean())/f.std())(nd.gaussian_filter(q.normal(size=(h, w)), s)); y = np.linspace(0, 1, h)[:, None]
    t = np.clip(y*1.15+.09*n(90)+.03*n(18), 0, 1)[..., None]; bg = np.array([176, 192, 190])*(1-t)+np.array([222, 198, 150])*t; bg = bg*(1+.045*n(60)[..., None]+.010*n(9)[..., None])
    if up is None: d = np.exp(-(((np.arange(w)[None]-w*.53)/(w*.17))**2+((np.arange(h)[:, None]-h*.915)/(h*.022))**2)); bg = bg*(1-.42*d[..., None])
    m = a[..., 3:]/255; Image.fromarray(np.clip(a[..., :3]*m+bg*(1-m), 0, 255).astype('uint8')).save(p); print('ok', name)
