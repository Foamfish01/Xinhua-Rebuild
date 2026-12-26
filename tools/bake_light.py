"""Bake soft daylight from the public .blend, without saving changes to the source.
Run with Blender in background. Run pack_light.py next to encode the results.
"""
from pathlib import Path
import math, sys, time
import bpy as B
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
hd='--arc03' in sys.argv
out = root / 'build' / ('walk-hd' if hd else 'light')
out.mkdir(exist_ok=True, parents=True)
args = set(sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else set()
arc='--arc' in args or hd
args.discard('--arc03')
args.discard('--arc')
src=root / 'Blender' / ('Arc/XinhuaCampus-Arc.blend' if arc else 'XinhuaCampus.blend')
if hd: src=root/'Blender'/'Arc03'/'XinhuaCampus-Arc03.blend'
B.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s = B.context.scene
s.render.engine = 'CYCLES'
if arc:
    s.cycles.device='CPU'
    s.render.threads_mode='FIXED'
    s.render.threads=14 if hd else 10
s.cycles.max_bounces = 5 if hd else 4
s.cycles.diffuse_bounces = 3 if hd else 2
s.cycles.glossy_bounces = 2
s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = .041 if hd else .075
s.render.use_persistent_data = False
if not arc: s.view_settings.exposure = .36
sun = B.data.objects['September']
if hd:
    # Keep the calibrated sun and sky from the car-free scene. Save the
    # actual light direction for aligning the WebGL shadow camera.
    assert not any('行驶车辆' in o.name or '停放车辆' in o.name or '实验楼车位' in o.name for o in s.objects)
    v=sun.matrix_world.to_quaternion()@Vector((0,0,1))
    print('WEB SUN', (v.x,v.z,-v.y),sun.data.energy,list(sun.data.color),flush=True)
    s.cycles.sample_clamp_indirect=4.0
    s.cycles.use_light_tree=True
else:
    sun.data.energy = 4.38
    sun.data.angle = .091
    sun.data.color = (1, .91, .80)
    sun.rotation_euler = Vector((.36, .86, -.91)).to_track_quat('-Z', 'Y').to_euler()
B.ops.object.select_all(action='DESELECT')

def grade():
    # Sample this scene's own display transform on a log-spaced RGB cube.
    n = 48
    axis = (np.exp2(np.linspace(0., 10., n, dtype=np.float32)) - 1.) / 64.
    b, g, r = np.meshgrid(axis, axis, axis, indexing='ij')
    pixels = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    img = B.data.images.new('AgX look', width=n*n, height=n, float_buffer=True)
    img.pixels.foreach_set(pixels.ravel())
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '8'
    s.render.dither_intensity = 0.
    img.save_render(str(out / 'display.png'), scene=s)
    B.data.images.remove(img)

def bake(name, verts, faces, uv, size, samples):
    started = time.perf_counter()
    mesh = B.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    layer = mesh.uv_layers.new()
    coords = np.asarray(uv, dtype=np.float32).ravel()
    assert len(coords) == len(mesh.loops)*2
    layer.data.foreach_set('uv', coords)
    obj = B.data.objects.new(name, mesh)
    s.collection.objects.link(obj)
    # The original meshes cast shadows, the sampling proxy must never occlude them.
    for kind in ('shadow', 'diffuse', 'glossy', 'transmission', 'volume_scatter'):
        setattr(obj, 'visible_' + kind, False)
    mat = B.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    diffuse = tree.nodes.new('ShaderNodeBsdfDiffuse')
    diffuse.inputs[0].default_value = (1., 1., 1., 1.)
    tree.links.new(diffuse.outputs[0], tree.nodes.get('Material Output').inputs[0])
    img = B.data.images.new(name, width=size, height=size, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    target = tree.nodes.new('ShaderNodeTexImage')
    target.image = img
    tree.nodes.active = target
    mesh.materials.append(mat)
    B.context.view_layer.objects.active = obj
    obj.select_set(True)
    s.cycles.samples = samples
    print('START', name, size, samples, len(faces), flush=True)
    B.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT','INDIRECT'}, margin=2 if hd else 3,
                      margin_type='EXTEND', use_clear=True, use_selected_to_active=False)
    data = np.empty(size*size*4, np.float32)
    img.pixels.foreach_get(data)
    rgb = data.reshape(size, size, 4)[:, :, :3]
    print('DONE', name, time.perf_counter()-started, np.percentile(rgb[::10, ::10], [1,10,50,90,99]), flush=True)
    np.save(out / (name + '.npy'), rgb.astype(np.float16))
    B.data.objects.remove(obj, do_unlink=True)
    B.data.meshes.remove(mesh)
    B.data.images.remove(img)

if not args or 'floor' in args:
    grade()
    corners = [(-1,-1), (1,-1), (1,1), (-1,1)]
    bake('floor', [(x*128., y*128., .154) for x,y in corners], [(0,1,2,3)],
         [(0,0),(1,0),(1,1),(0,1)], 4096 if hd else 2560, 20 if hd else 10 if arc else 20)

if not args or 'walls' in args:
    sys.path.insert(0,str(root / 'tools'))
    import light_layout
    geom = light_layout.layout(s, out / 'mapping.npz')
    bake('walls', *geom, light_layout.SIZE, 18 if hd else 8 if arc else 14)
