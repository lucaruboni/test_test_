import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from scene import *
s = reset(); S = build(); _,_,h = lamp_head(S); print('HEAD', h, len(keys()))
s.cycles.samples = 24; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'
out = sys.argv[1]
camera((.05,-1.0,.62),(0,.05,.24),32,(800,500))
for w in (['lamp','mon'],['dawn']):
    lights(S, w, h); s.view_settings.exposure = 1.2 if w[0]=='lamp' else 0
    s.render.filepath = f'{out}_{w[0]}.png'; bpy.ops.render.render(write_still=True)
camera((-.12,-.42,.16),(.02,-.12,.02),45,(800,500)); lights(S, ['lamp','mon'], h); s.view_settings.exposure = 1.2
s.render.filepath = f'{out}_kb.png'; bpy.ops.render.render(write_still=True)
