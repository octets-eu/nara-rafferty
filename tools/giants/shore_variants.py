"""Ground of the border strip in quieter versions. Usage: venv/bin/python giants/shore_variants.py <texture sources> <out dir>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gtlib import *
SRC, OUT = sys.argv[1:3]
def src(n, k='d', mode='RGB'): return np.asarray(Image.open('%s/%s_%s.jpg' % (SRC, n, k)).convert(mode).resize((1024, 1024), Image.LANCZOS), float)/255
def tex(n): nr = src(n, 'n'); return np.clip(src(n)*(.4+.6*src(n, 'a', 'L')[..., None])*(1+.6*((nr[..., :1]-.5)+(nr[..., 1:2]-.5))), 0, 1)[:512]
n1 = fbm(512, 1024, 8, 3, 5, .6, 61); n2 = fbm(512, 1024, 40, 20, 3, .6, 62); n3 = fbm(512, 1024, 14, 7, 4, .6, 63); v = np.abs(np.linspace(-1, 1, 512))[:, None]; edge = 1-sm(.80, 1, v)
band = np.clip(1-sm(.30, 1.0, v+(n1-.5)*.9+(n2-.5)*.45), 0, 1)*edge
pb = tex('pebble_ground_01')*.6+tex('rocks_ground_02')*.4; g = pb.mean(2, keepdims=True); pb = np.clip((pb/pb.mean())**1.35*.50, 0, 1)
stones = sm(.46, .60, nd.gaussian_filter(g[..., 0]/g.mean()*.5, 1.2)); patch = sm(.44, .60, n3)
save_img(np.dstack([pb*np.array([.92, .96, .90]), band*.62]), OUT+'/shore_a')                          # the same, quieter
save_img(np.dstack([pb*np.array([.95, .97, .92]), band*(.12+.88*patch)*(.25+.75*stones)*.8]), OUT+'/shore_b')          # single stones among the leaves
mo = tex('mossy_rock'); mo = mo/mo.mean()*.34*np.array([.80, 1.12, .66]); save_img(np.dstack([np.clip(mo, 0, 1), band*(.45+.55*patch)*.85]), OUT+'/shore_c')      # moss
