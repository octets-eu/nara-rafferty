"""Quick look at a mesh with Cycles, before it goes into the game."""
import bpy, os, math, numpy as np
from mathutils import Vector
def shot(m, MD, out, size=(620, 900), view=(1, -.38, .12)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; allv = np.vstack([p[1] for p in m.parts])
    for i, (t, V, N, UV, T) in enumerate(m.parts):
        me = bpy.data.meshes.new('m%d' % i); me.from_pydata(V.tolist(), [], T.tolist()); uv = me.uv_layers.new(); c = UV[np.array([l.vertex_index for l in me.loops])].copy(); c[:, 1] = 1-c[:, 1]; uv.data.foreach_set('uv', c.ravel()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
        o = bpy.data.objects.new('o%d' % i, me); s.collection.objects.link(o); mt = bpy.data.materials.new(t); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; f = MD+t+'.jpg'; f = f if os.path.exists(f) else MD+t+'.png'; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f, check_existing=True); nt.links.new(im.outputs[0], b.inputs['Base Color'])
        if f.endswith('png'): nt.links.new(im.outputs[1], b.inputs['Alpha'])
        me.materials.append(mt)
    lo, hi = allv.min(0), allv.max(0); c = Vector((lo+hi)/2); d = Vector(view).normalized(); h = max((hi[2]-lo[2]), max(hi[1]-lo[1], hi[0]-lo[0])*size[1]/size[0])*1.08; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = h; cam.data.clip_end = 5000; cam.location = c+d*1500; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    for e, col, dr in ((3.4, (1, .82, .62), (1, .7, .5)), (1.0, (.5, .65, 1), (.2, -1, .4))): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = col; l.angle = .2; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.rotation_euler = Vector(dr).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.22, .26, .32, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    s.render.engine = 'CYCLES'; s.cycles.samples = 20; s.cycles.use_denoising = False; s.render.resolution_x, s.render.resolution_y = size; s.view_settings.view_transform = 'Standard'; s.render.filepath = out; bpy.ops.render.render(write_still=True)
