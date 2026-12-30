"""First half of the figure for the game: builds Nara Rafferty with her outfit, reduces the faces, paints the outfit into one picture. Slow, needs to run only when the figure changes.
Usage: venv/bin/python nara/take.py <work dir> [mothma | dougal]"""
import sys, os, math, json, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import portrait; portrait.GAME = True
from figure import *
MOTHMA_ = 'mothma' in sys.argv[2:]
if MOTHMA_: from mothma import build_m, dress_m
if 'dougal' in sys.argv[2:]: from dougal import build_d as build_m, dress_d as dress_m; MOTHMA_ = True          # men and women share all steps
import mathutils
SIZE = 2048
RATIO = dict(body=.36, eyes=.3, lash=1, brow=1, cap=1, wisp=1, braid=1, wrap=.35, band=.6, Sphere=.10, vest=.40, seam=.35, hem=.4, trousers=.22, belt=.25, belt2=.25, shaft=.30, foot=.22, sole=.35, strap=.35, knee=.22, knee2=.22, bracer=.30, cuff=.18, glove=.28, bandage=.18, pad=.22, pad2=.22, armband=.18, hol=.18, rod=.5, cloak=.55, Cube=.6, dress=.6, sash=.3, upper=.35, mantle=.75, skirt=.75, panel=.8, sleeve=.8, chain=.7, medal=.6, mhair=1, beard=.14, hairs=.16, fcap=.35, scarf=.35)
kind = lambda n: n.split('.')[0]
bpy.ops.wm.read_factory_settings(use_empty=True); H, ey = build_m() if MOTHMA_ else build(FACES['nara'], suit=False); (dress_m if MOTHMA_ else dress)(H); sc = bpy.context.scene
H.skin_object.modifiers['s'].levels = 1
dg = bpy.context.evaluated_depsgraph_get(); new = []
for o in [o for o in sc.objects if kind(o.name) in ('braid', 'wrap')]: bpy.data.objects.remove(o)          # the braids swing, make_braids.py
for o in [o for o in sc.objects if o.type == 'MESH']:
    k = RATIO.get(kind(o.name), .4)
    for m in o.modifiers:
        if m.type == 'SUBSURF': m.levels = 0 if kind(o.name) == 'cloak' else min(m.levels, 1)
    if k < 1: t = o.modifiers.new('dec', 'DECIMATE'); t.ratio = k; t.use_collapse_triangulate = True
    new.append(o)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); done = []
for o in new:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); q = bpy.data.objects.new('g_'+o.name, me); done.append(q)
for o in new: bpy.data.objects.remove(o)
for o in done: sc.collection.objects.link(o)
def tree(objs):
    V, F, own = [], [], []
    for o in objs:
        n = len(V); V += [v.co[:] for v in o.data.vertices]; F += [[n+i for i in p.vertices] for p in o.data.polygons]
    return mathutils.bvhtree.BVHTree.FromPolygons(V, F)
name = lambda o: kind(o.name[2:]); SOFTHAIR = ('lash', 'brow', 'cap', 'wisp', 'braid', 'eyes', 'mhair', 'beard', 'hairs'); gear = [o for o in done if name(o) not in SOFTHAIR+('body',)]; body = [o for o in done if name(o) == 'body'][0]
cover = tree([o for o in gear if name(o) not in ('cloak', 'Cube', 'rod', 'Sphere', 'wrap', 'skirt', 'panel', 'sleeve', 'chain', 'medal')]); allv = tree([body]+[o for o in gear if name(o) not in ('cloak', 'Cube', 'rod', 'Sphere', 'wrap', 'skirt', 'panel', 'sleeve', 'chain', 'medal')])
def prune(o, T, reach):
    """removes faces that look at something close: the insides of the clothes and the skin below them"""
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); dead = []
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal
        if all(T.ray_cast(p+n*.004, n, reach)[0] is not None for p in [c]+[v.co.lerp(c, .12) for v in f.verts]): dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(o.data); bm.free(); return len(dead)
print('skin hidden', prune(body, cover, .40))
for o in gear:
    if name(o) not in ('cloak', 'Cube', 'rod', 'Sphere', 'skirt', 'panel', 'sleeve', 'chain', 'medal', 'band', 'mantle', 'sash'): prune(o, allv, .16)          # the band lost faces in front of the forehead and one could look through
for o in done: o.data.calc_loop_triangles()
print({n: sum(len(o.data.loop_triangles) for o in done if name(o) == n) for n in sorted({name(o) for o in done})}, 'all', sum(len(o.data.loop_triangles) for o in done), flush=True)
# one picture for the outfit
part = []
for i, o in enumerate(gear): a = o.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', [i]*len(o.data.polygons)); part.append(o.name[2:])
names = [name(o) for o in gear]; bpy.ops.object.select_all(action='DESELECT')
for o in gear:
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='uv'); o.select_set(True)
G = gear[0]; bpy.context.view_layer.objects.active = G; bpy.ops.object.join(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=.0015, area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT'); G.data.calc_loop_triangles()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.bake.margin = 6; sc.render.bake.use_selected_to_active = False
def bake(o, typ, size, samples=1, flt=False, **kw):
    im = bpy.data.images.new(typ, size, size, float_buffer=flt); im.colorspace_settings.name = 'Non-Color' if flt else 'sRGB'
    for m in {s.material for s in o.material_slots}:
        n = m.node_tree.nodes; t = n.get('bake') or n.new('ShaderNodeTexImage'); t.name = 'bake'; t.image = im; n.active = t
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = samples; bpy.ops.object.bake(type=typ, **kw); a = np.empty(size*size*4, 'f4'); im.pixels.foreach_get(a); return a.reshape(size, size, 4)[::-1, :, :3].astype(float)
mats = {s.material for s in G.material_slots}
for m in mats:          # leather gets a grain of small cells
    if m.name.split('.')[0] in ('lea', 'dark', 'leather'):
        n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; c = n.new('ShaderNodeTexCoord'); v = n.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 17; l.new(c.outputs['Object'], v.inputs['Vector']); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = .22; l.new(v.outputs['Distance'], mr.inputs['Value']); q = n.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .5; q.inputs['Distance'].default_value = .012; l.new(mr.outputs['Result'], q.inputs['Height'])
        for k in list(b.inputs['Normal'].links): l.new(k.from_socket, q.inputs['Normal'])
        l.new(q.outputs['Normal'], b.inputs['Normal'])
gl = dict(lea=.85, dark=.45, clo=.10, moss=.06, steel=1.0, wrap=.06, brass=1.0, leather=.75, robe=.05, mantle=.07, sash=.10)
for m in mats: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0
P_ = dict(pass_filter={'COLOR'}, use_clear=True); col = bake(G, 'DIFFUSE', SIZE, 4, **P_); w_ = bpy.data.worlds.new('w'); sc.world = w_; w_.light_settings.distance = 2.5
nb = bake(G, 'NORMAL', SIZE, 4, True, normal_space='OBJECT')*2-1; keep = []
for m in mats:
    b = m.node_tree.nodes['Principled BSDF']
    for l in list(b.inputs['Normal'].links): m.node_tree.links.remove(l)
    for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value = (*[gl.get(m.name.split('.')[0], .3)]*3, 1)
ng = bake(G, 'NORMAL', SIZE, 1, True, normal_space='OBJECT')*2-1; sh = bake(G, 'DIFFUSE', SIZE, 1, True, **P_); ao = bake(G, 'AO', SIZE, 48, True); aos = bake(body, 'AO', 1024, 48, True)
np.savez_compressed(OUT+'/bake.npz', col=col.astype('f4'), nb=nb.astype('f4'), ng=ng.astype('f4'), sh=sh.astype('f4')[..., :1], ao=ao.astype('f4')[..., :1], aos=aos.astype('f4')[..., :1])
def mesh(o):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); V = np.array([v.co[:] for v in me.vertices]); T = np.empty(n*3, int); L = np.empty(n*3, int); P = np.empty(n, int); me.loop_triangles.foreach_get('vertices', T); me.loop_triangles.foreach_get('loops', L); me.loop_triangles.foreach_get('polygon_index', P); uv = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', uv); return V, T.reshape(-1, 3), uv.reshape(-1, 2)[L].reshape(-1, 3, 2), P
out = []
for o in done if False else [body]+[o for o in sc.objects if o.type == 'MESH' and name(o) in SOFTHAIR]: V, T, U, _ = mesh(o); out.append((o.name[2:], V, T, U))
V, T, U, P = mesh(G); a = np.empty(len(G.data.polygons), 'i4'); G.data.attributes['part'].data.foreach_get('value', a); a = a[P]
for i, n in enumerate(part):
    t = T[a == i]; ids, inv = np.unique(t, return_inverse=True)
    if len(t): out.append((n, V[ids], inv.reshape(-1, 3), U[a == i]))
J = {g[6:]: B(joint(H, g[6:])[None])[0] for g in {g for g in H.G if g.startswith('joint')}}
bid = np.unique(np.concatenate([H.F[i] for i in H.body])); pickle.dump(dict(parts=out, joints=J, body=bid, V=B(H.V), eye=ey), open(OUT+'/parts.pkl', 'wb')); print('saved', len(out))
