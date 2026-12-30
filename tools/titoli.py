"""titoli di testa in 3D: python titoli.py font.ttf OUT.glb  (una mesh per parola, altezza maiuscole = 1)"""
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True); f = bpy.data.fonts.load(sys.argv[1]); m = bpy.data.materials.new('t')
for w in ('LUCA','RUBONI','IL TUO','SITO','YOUR','SITE'):
    c = bpy.data.curves.new(w, 'FONT'); c.body = w; c.font = f; c.size = 1; c.extrude = .10; c.bevel_depth = .008; c.bevel_resolution = 2; c.resolution_u = 6; c.align_x = 'CENTER'; c.space_character = .95
    o = bpy.data.objects.new(w, c); bpy.context.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.convert(target='MESH')
for o in list(bpy.data.objects):
    ys = [v.co.y for v in o.data.vertices]; k = 1/(max(ys)-min(ys)); xs = [v.co.x for v in o.data.vertices]; cx = (max(xs)+min(xs))/2; y0 = min(ys)
    for v in o.data.vertices: v.co = ((v.co.x-cx)*k, (v.co.y-y0)*k, v.co.z*k)
    o.name = 't_'+o.name.replace(' ', ''); o.data.materials.append(m); print(o.name, o.dimensions, len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=sys.argv[2], use_selection=True, export_yup=False)
