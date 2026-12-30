import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from scene import *
s = reset(); S = build(); s.cycles.samples = 12; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'
out = sys.argv[1]; w = sys.argv[2].split('+')
camera(*[((.2,-1.75,.55),(0,.3,.25),26,(560,350)), ((5.2,-1.2,.9),(-.8,0,.2),26,(560,350))][int(sys.argv[3])]); lights(S, w); s.view_settings.exposure = float(sys.argv[4])
s.render.filepath = f'{out}_{sys.argv[2]}_{sys.argv[3]}.png'; bpy.ops.render.render(write_still=True)
