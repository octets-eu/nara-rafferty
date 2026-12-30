"""Picture of the app icon: Nara close from the front (chosen by the user on 2026-12-30), from our own figure only. Usage: tools/venv/bin/python tools/installer/draw_icon.py   -> tools/installer/icon.png, 1024 x 1024; make_icon.py turns it into the icon"""
import sys, os, tempfile; HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); sys.argv[1:] = [T]; sys.path[:0] = [HERE+'/../nara']
OUT_ = HERE+'/icon.png'          # figure.py has a HERE of its own
from figure import *
from PIL import ImageDraw
bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build(FACES['nara'], suit=False); dress(H); bpy.context.scene.render.film_transparent = True; stage.__globals__['mat'] = mat
def hide(*a):
    for o in bpy.context.scene.objects:
        if o.name.startswith('Plane'): o.hide_render = True
bpy.app.handlers.render_pre[:] = [hide]; stage(H, T+'/n.png', .14, res=(1500, 1500), dist=30, lens=190, at=ey[1]-.75)
N = 1648; a = np.asarray(Image.open(T+'/n.png').convert('RGBA'), float)/255; a[..., :3] = np.clip(a[..., :3]**.80*1.04, 0, 1); f = Image.fromarray((a*255).astype('uint8')).crop((405, 235, 1125, 955)).resize((N, N), Image.LANCZOS)
# olive green, lighter behind the head, a soft shadow around her
y, x = np.mgrid[0:N, 0:N]/N; d = np.exp(-(((x-.5)/.36)**2+((y-.42)/.36)**2))[..., None]; t = y[..., None]; c = np.array([60, 78, 44])*(1-t)+np.array([20, 30, 18])*t; m = Image.fromarray(np.clip(c*(1-d)+np.array([168, 176, 112])*d, 0, 255).astype('uint8')).convert('RGBA')
s = Image.new('RGBA', (N, N), (0, 0, 0, 0)); s.putalpha(f.getchannel('A').filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v*.55))); m.alpha_composite(s); m.alpha_composite(f)
k = Image.new('L', (3296, 3296), 0); ImageDraw.Draw(k).rounded_rectangle((0, 0, 3295, 3295), 740, fill=255); o = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); o.paste(m.convert('RGB').resize((824, 824), Image.LANCZOS), (100, 100), k.resize((824, 824), Image.LANCZOS)); o.save(OUT_)
