"""python bake.py export|lamp|mon|dawn OUTDIR — GLB + lightmap + ambiente 360° per ciascun set di luci."""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
from scene import *
import numpy as np
stage, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
s = reset(); S = build()
props = join(S['props'], 'props');

for o in (S['desk'], S['wall'], props, S['monitor']):
    o.data.uv_layers.new(name='LM'); o.data.uv_layers.active = o.data.uv_layers['LM']
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=.0)
    bpy.ops.object.mode_set(mode='OBJECT')
BK = dict(desk=(S['desk'],1024,1024), wall=(S['wall'],1024,1024), props=(props,1024,1024), monitor=(S['monitor'],512,512))

if stage == 'export':
    for w, o in S['caps'].items(): o.location = (0,0,0); o.hide_render = False
    ex = [b[0] for b in BK.values()] + list(S['caps'].values())
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in ex: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT+'/set.glb', use_selection=True, export_image_format='WEBP', export_image_quality=82, export_yup=True, export_apply=True)
    K = kb_matrix()
    json.dump(dict(keys=[{k: (round(v,5) if isinstance(v,float) else v) for k,v in q.items()} for q in keys()], kb=KB, screen=SCR, lamp=[round(c,4) for c in LAMP]), open(OUT+'/set.json','w'), ensure_ascii=False)
    print({o.name: len(o.data.polygons) for o in ex}); sys.exit()

lights(S, [stage])
def save(img, name): 
    a = np.empty(len(img.pixels), dtype=np.float32); img.pixels.foreach_get(a); np.save(f'{OUT}/{name}.npy', a.reshape(img.size[1], img.size[0], 4)[..., :3])
# ambiente 360° dal punto in cui galleggiano gli oggetti
s.cycles.use_denoising = True; s.cycles.samples = 96
c = D.cameras.new('p'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; co = D.objects.new('p', c); bpy.context.collection.objects.link(co)
co.location = (0,-.30,.24); co.rotation_euler = (math.pi/2,0,0); s.camera = co
s.render.resolution_x, s.render.resolution_y = 1024, 512
s.render.image_settings.file_format = 'OPEN_EXR'; s.render.filepath = f'{OUT}/env_{stage}.exr'; t = time.time()
bpy.ops.render.render(write_still=True); im = D.images.load(f'{OUT}/env_{stage}.exr'); im.colorspace_settings.name = 'Non-Color'; save(im, f'env_{stage}'); print('env', time.time()-t, flush=True)
# lightmap
s.cycles.use_denoising = False
bk = s.render.bake; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6
only = os.environ.get('ONLY', 'desk,wall,monitor,props').split(',')
spp = int(os.environ.get('SPP', 160))
for n in only:
    o, w, h = BK[n]; img = D.images.new('lm_'+n, w, h, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'
    for sl in o.material_slots:
        m = sl.material; m.use_nodes = True; nd = m.node_tree.nodes; t = nd.new('ShaderNodeTexImage'); t.image = img; nd.active = t
    me = o.data; me.uv_layers.active = me.uv_layers['LM']
    for u in me.uv_layers: u.active_render = (u.name == 'UVMap')
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    s.cycles.samples = spp if n != 'props' else spp//2; t = time.time()
    # i metalli non hanno diffuse: per l'irradianza vanno resi dielettrici durante il baking
    met = []
    for sl in o.material_slots:
        for q in sl.material.node_tree.nodes:
            if q.type == 'BSDF_PRINCIPLED':
                ip = q.inputs['Metallic']; ls = list(ip.links)
                for l in ls: sl.material.node_tree.links.remove(l)
                ip.default_value = 0
    bpy.ops.object.bake(type='DIFFUSE', uv_layer='LM'); save(img, f'{n}_{stage}'); print(n, time.time()-t, flush=True)
