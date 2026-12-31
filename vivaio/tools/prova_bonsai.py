import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bonsai import *
import time
q = sys.argv[1].split(','); out = sys.argv[2]; s = reset(); t = time.time(); T = ciuffi(); R = tutti(T); print('crescita', time.time()-t, flush=True)
n = s.world.node_tree.nodes; e = n.new('ShaderNodeTexEnvironment'); e.image = img(f'{A}/hdr/kloofendal_overcast_puresky.hdr'); s.world.node_tree.links.new(e.outputs[0], n['Background'].inputs[0])
l = D.lights.new('s', 'SUN'); l.energy = 4; l.angle = .03; l.color = (1, .9, .75); o = D.objects.new('s', l); o.rotation_euler = (.9, 0, .7); s.collection.objects.link(o)
obj('p', [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)], tinta('gr', (.30, .32, .31), .8)); obj('m', [(-4, 1.2, -1), (4, 1.2, -1), (4, 1.2, 4), (-4, 1.2, 4)], [(0, 1, 2, 3)], tinta('gr2', (.12, .14, .13), .9))
for i, k in enumerate(q): posa(R[k], (i*1.0-(len(q)-1)/2, 0, 0 if k != 'adl' else .0))
c = D.cameras.new('c'); c.lens = 60; o = D.objects.new('c', c); s.collection.objects.link(o); o.location = (0, -1.75*len(q), .45+.1*len(q)); o.rotation_euler = (math.radians(90-3.5), 0, 0); s.camera = o
s.render.resolution_x = 480*len(q); s.render.resolution_y = 480; s.cycles.samples = 20; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.render.filepath = out; s.render.threads_mode = 'FIXED'; s.render.threads = 2; bpy.ops.render.render(write_still=True); print('ok', time.time()-t)
