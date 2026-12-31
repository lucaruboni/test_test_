"""scatta.py SCENA CARTELLA [i,j,..] [lato] [campioni]: fotogrammi EXR (colore + profondita') + camere.json"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mondo import *
SC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def camere(sc):
    """(occhio, sguardo, focale) per ogni fotogramma"""
    if sc == 'cancello':
        n = 13; return [((.05*math.sin(i*.6), -9.6+9.9*(i/(n-1)), 1.50), (0+.15*(i/(n-1)), -9.6+9.9*(i/(n-1))+6, 1.62-.10*i/(n-1)), 27) for i in range(n)]
    if sc == 'viale':
        K = [((0, .9, 1.5), (.35, 5, 1.2), 27)]
        for k, s, y, n, q in EROI:
            h = alt_eroe(k)+(.27 if k not in ('adl', 'torre') else .20 if k == 'adl' else .36); c = (s*XE, y, h)
            def lato_(e, f, k=.27):
                dx, dy = c[0]-e[0], c[1]-e[1]; a = math.atan2(dx, dy)-math.atan(k*18/f); r = math.hypot(dx, dy); return (e[0]+r*math.sin(a), e[1]+r*math.cos(a), c[2]-.02)
            for e, f in (((-s*.08, y-1.50, 1.36), 33), ((-s*.24, y-1.12, 1.30), 36), ((-s*.48, y-.74, 1.32), 34)): K.append((e, lato_(e, f), f))
            K += [((-s*.60, y+.05, 1.45), (s*.25, y+2.2, 1.12), 28)]
        K += [((-.2, 26.9, 1.5), (.3, 33, .8), 27)]
        # tempo: soste larghe sugli eroi
        E_ = np.array([k[0] for k in K]); S_ = np.array([k[1] for k in K]); F_ = np.array([[k[2]] for k in K]); m = []; 
        for a in range(len(K)-1):
            gap = 2 if a % 4 in (1, 2) else 2 ; m += [a+j/gap for j in range(gap)]
        m.append(len(K)-1); 
        def I(M, t):
            i = min(len(M)-2, int(t)); u = t-i; p0 = M[max(0, i-1)]; p1, p2 = M[i], M[i+1]; p3 = M[min(len(M)-1, i+2)]; return .5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3)
        return [(tuple(I(E_, t)), tuple(I(S_, t)), float(I(F_, t)[0])) for t in m]
    if sc == 'laghetto':
        n = 12; E_ = catmull([(-.25, 27.9, 1.5), (-.22, 29.2, 1.45), (.0, 30.6, 1.38), (.08, 31.8, 1.38), (.15, 32.9, 1.42)], n); S_ = catmull([(.5, 33.5, .55), (.75, 33.6, .5), (.65, 35, .55), (.35, 37, .85), (.1, 38.5, 1.05)], n); return [(tuple(a), tuple(b), 26) for a, b in zip(E_, S_)]
    if sc == 'bottega':
        n = 10; E_ = catmull([(.12, 33.2, 1.45), (.1, 34.5, 1.42), (.08, 35.6, 1.42), (.06, 36.35, 1.36), (.05, 36.72, 1.26)], n); S_ = catmull([(0, 38.5, 1.25), (0, 38.5, 1.2), (0, 38.2, 1.08), (-.02, 38.0, .98), (-.03, 37.95, .93)], n); return [(tuple(a), tuple(b), 27+4*i/(n-1)) for i, (a, b) in enumerate(zip(E_, S_))]
C = camere(SC); s = reset(); t = time.time(); costruisci(SC == 'bottega'); print('mondo', round(time.time()-t, 1), flush=True)
LU = dict(cancello=('kloofendal_misty_morning_puresky', 1.0, (1, 1, 1), 7.5, (1, .74, .48), (-.36, 1, .34)), viale=('qwantani_mid_morning_puresky', .85, (1, 1, 1), 5.6, (1, .87, .70), (-.62, -.42, .80)), laghetto=('qwantani_mid_morning_puresky', 1.25, (1, .92, .82), 6.5, (1, .70, .42), (-.75, -.62, .62)), bottega=('qwantani_dusk_2_puresky', .55, (.55, .72, 1.2), 0, (1, 1, 1), (0, 1, 1)))[SC]
n = s.world.node_tree; e = n.nodes.new('ShaderNodeTexEnvironment'); e.image = img(f'{A}/hdr/{LU[0]}.hdr'); mu = n.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = LU[2]; n.links.new(e.outputs[0], mu.inputs[0]); n.links.new(mu.outputs[0], n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value = LU[1]
if LU[3]: l = D.lights.new('sole', 'SUN'); l.energy = LU[3]; l.color = LU[4]; l.angle = .012; o = D.objects.new('sole', l); o.rotation_euler = V(LU[5]).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
c = D.cameras.new('c'); c.sensor_width = 36; c.clip_start = .03; co = D.objects.new('c', c); s.collection.objects.link(co); s.camera = co
lato = int(sys.argv[4]) if len(sys.argv) > 4 else 1120; s.render.resolution_x = s.render.resolution_y = lato; s.cycles.samples = int(sys.argv[5]) if len(sys.argv) > 5 else 40; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
s.cycles.use_denoising = True; s.cycles.denoising_prefilter = 'FAST'; s.view_layers[0].use_pass_z = True; s.render.use_persistent_data = True
s.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth = '16'
if os.environ.get('FILI'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['FILI'])
J = []; q = [int(i) for i in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[3] != '-' else range(len(C))
for i, (a, b, f) in enumerate(C):
    co.location = a; co.rotation_euler = (V(b)-V(a)).to_track_quat('-Z', 'Y').to_euler(); c.lens = f; bpy.context.view_layer.update(); J.append([round(x, 5) for r in list(co.matrix_world)[:3] for x in r]+[round(f, 3)])
json.dump(J, open(f'{OUT}/{SC}.json', 'w'))
if SC == 'viale': json.dump([round(.27*max(0, 1-abs(((i/2-1) % 4)-1)/1.6), 3) if 1 < i/2 < len(EROI)*4+.5 else 0 for i in range(len(C))], open(f'{OUT}/lato.json', 'w'))
if os.environ.get('SOLO_CAMERE'): sys.exit(); print(len(C), 'inquadrature', flush=True)
for i in q:
    p = f'{OUT}/{SC}{i:02d}.exr'
    if os.path.exists(p): continue
    t = time.time(); a, b, f = C[i]; co.location = a; co.rotation_euler = (V(b)-V(a)).to_track_quat('-Z', 'Y').to_euler(); c.lens = f; s.render.filepath = p[:-4]+'_tmp.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+'_tmp.exr', p); print(SC, i, round(time.time()-t, 1), flush=True)
