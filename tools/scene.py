"""Costruisce la suite d'angolo al piano alto: vetrate, scrivania, monitor, tastiera (metri, Z in alto). Usato da bake.py e preview.py."""
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix
A = os.environ.get('ASSETS', 'assets')
D = bpy.data

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.world = D.worlds.new('w'); s.world.use_nodes = True
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 4
    s.cycles.sample_clamp_indirect = 4
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    return s

def mat(name, color=(.8,.8,.8), rough=.5, metal=0, tex=None, tint=(1,1,1), emit=None, estr=1):
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; N = m.node_tree.nodes; L = m.node_tree.links
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex:
        t = N.new('ShaderNodeTexImage'); t.image = D.images.load(os.path.abspath(f'{A}/tex/{tex}_Diffuse.jpg'), check_existing=True)
        mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = tint
        L.new(t.outputs[0], mx.inputs[0]); L.new(mx.outputs[0], b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m

def link(me, name, m=None):
    o = D.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True)
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)

def smooth(o, ang=35):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))

def boxuv(o, scale=1.0, rot=False):
    """proiezione a cubo in metri -> uv0"""
    me = o.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    M = o.matrix_world
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = M @ me.vertices[me.loops[li].vertex_index].co
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[a]
            if rot: u, v = v, u
            uv.data[li].uv = (u*scale, v*scale)

def box(name, size, loc, m, bevel=.002, seg=3, uvs=1.0, rot=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2])) + Vector(loc)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(me, name, m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.harden_normals = False
        apply_mods(o); smooth(o)
    boxuv(o, uvs, rot); return o

def rrect(w, h, r, n=6):
    r = min(r, w/2-1e-5, h/2-1e-5); pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n+1):
            a = math.radians(a0 + 90*i/n); pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return pts

def loft(name, rings, m, cap0=True, cap1=True, loc=(0,0,0), closed=False):
    bm = bmesh.new(); R = [[bm.verts.new(Vector(p)+Vector(loc)) for p in r] for r in rings]; n = len(R[0])
    pairs = list(zip(R, R[1:])) + ([(R[-1], R[0])] if closed else [])
    for a, b in pairs:
        for i in range(n): bm.faces.new((a[i], a[(i+1)%n], b[(i+1)%n], b[i]))
    if cap0 and not closed: bm.faces.new(list(reversed(R[0])))
    if cap1 and not closed: bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(me, name, m)

def slab(name, w, h, t, r, m, bev=.0015, seg=4, n=8):
    """lastra arrotondata nel piano XY, spessore Z centrato, con spigolo raggiato"""
    rings = []
    for i in range(seg+1):
        a = math.pi/2*i/seg; ins = bev*(1-math.sin(a)); z = -t/2 + bev*(1-math.cos(a))
        rings.append([(x, y, z) for x, y in rrect(w-2*ins, h-2*ins, max(r-ins, 1e-4), n)])
    top = [[(x, y, -z) for x, y, z in rr] for rr in reversed(rings)]
    o = loft(name, rings+top, m); smooth(o, 40); return o

# ---------- tastiera 75% ----------
U = .01905
ROWS = [  # (code, label, width)
 [('Escape','esc',1),('F1','F1',1),('F2','F2',1),('F3','F3',1),('F4','F4',1),('F5','F5',1),('F6','F6',1),('F7','F7',1),('F8','F8',1),('F9','F9',1),('F10','F10',1),('F11','F11',1),('F12','F12',1),('Print','stamp',1),('Delete','canc',1),('Home','⇱',1)],
 [('`','` ~',1)]+[(a,a+' '+b,1) for a,b in zip('1234567890-=','!@#$%^&*()_+')]+[('Backspace','←',2),('Ins','ins',1)],
 [('Tab','tab',1.5)]+[(c,c.upper(),1) for c in 'qwertyuiop']+[('[','[ {',1),(']','] }',1),('\\','\\ |',1.5),('PgUp','pg↑',1)],
 [('Caps','maiusc',1.75)]+[(c,c.upper(),1) for c in 'asdfghjkl']+[(';','; :',1),("'","' \"",1),('Enter','invio ↵',2.25),('PgDn','pg↓',1)],
 [('ShiftL','shift',2.25)]+[(c,c.upper(),1) for c in 'zxcvbnm']+[(',',', <',1),('.','. >',1),('/','/ ?',1),('ShiftR','shift',1.75),('Up','↑',1),('End','fine',1)],
 [('Ctrl','ctrl',1.25),('Win','⌘',1.25),('Alt','alt',1.25),(' ','',6.25),('AltGr','alt',1),('Fn','fn',1),('Left','←',1),('Down','↓',1),('Right','→',1)],
]
KB = dict(y=-.175, tilt=math.radians(5), z=.0185)
def keys():
    out = []; H = len(ROWS)
    for r, row in enumerate(ROWS):
        x = 0; y = (H/2-r-.5)*U + (.003 if r == 0 else 0)
        for code, lab, w in row:
            out.append(dict(c=code, l=lab, w=w, x=(x+w/2)*U, y=y, r=r)); x += w
    for k in out: k['x'] -= 16*U/2
    return out

def cap_mesh(w, m):
    W = w*U-.0011; Dp = U-.0011; h = .0088; ins = .0044
    n = 6; rings = []
    def ring(k, z, extra=0):  # k 0..1 altezza
        s = ins*(k**.8)
        return [(x, y+.0010*k, z) for x, y in rrect(W-s-extra, Dp-s-extra, .0016+.0014*k, n)]
    for k in (0, .06, .35, .7, .9): rings.append(ring(k, h*k if k else 0))
    for i in range(1, 5):
        a = math.pi/2*i/4; rings.append(ring(1, h*.9+.0009*math.sin(a), 2*.0010*(1-math.cos(a))))
    base = rings[-1]; cx = 0; cy = .0010
    tw = max(abs(p[0]) for p in base)
    for s in (.95, .87, .77, .66, .54, .42, .28, .14, .03):
        rr = []
        for x, y, z in base:
            X = x*s if w < 1.6 else math.copysign(max(abs(x)-(1-s)*Dp/2, 0), x)
            Y = cy+(y-cy)*s
            q = min(1, max(0, (1-s)/.55)); q = q*q*(3-2*q)
            dish = .00075*q if w < 5 else -.0006*q
            rr.append((X, Y, z-dish))
        rings.append(rr)
    o = loft(f'cap_{round(w*100)}', rings, m, cap0=False); smooth(o, 60)
    uv = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops:   # uv planare dall'alto, 1 = 1U
        c = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (c.x/U+.5, (c.y-.001)/(U)+.5)
    return o

def kb_matrix():
    return Matrix.Translation((0, KB['y'], KB['z'])) @ Matrix.Rotation(KB['tilt'], 4, 'X')

# ---------- set ----------
RM = dict(x0=-3.75, x1=2.25, y0=-3.0, y1=1.5, z0=-.75, z1=1.95, mod=1.5)  # stanza; il modulo di facciata e' 1,5 m
SCR = dict(w=.60, h=.375, y=.10, z=.35)
def build():
    S = {}
    M = dict(
      desk=mat('desk', (.70,.69,.67), .4), plaster=mat('plaster', (.62,.61,.59), .9), floor=mat('floor', (.10,.065,.045), .35), ceil=mat('ceil', (.72,.72,.71), .9),
      alu=mat('alu', (.70,.71,.72), .30, 1), blk=mat('blk', (.012,.012,.013), .3), frame=mat('frame', (.035,.036,.04), .4), mobile=mat('mobile', (.09,.06,.045), .5), libro=mat('libro', (.45,.43,.40), .8),
      capm=mat('capm', (.72,.72,.73), .5), rub=mat('rub', (.03,.03,.03), .8), strip=mat('strip_light', (1,1,1), .5, emit=(1,.70,.42), estr=1),
      led=mat('screen', (0,0,0), .2, emit=(1,1,1), estr=1))
    S['desk'] = box('desk', (1.9,.87,.03), (0,.015,-.015), M['desk'], .004, 4)
    x0, x1, y0, y1, z0, z1, md = [RM[k] for k in ('x0','x1','y0','y1','z0','z1','mod')]; W = []
    W.append(box('floor', (x1-x0+.3, y1-y0+.3, .06), ((x0+x1)/2, (y0+y1)/2, z0-.03), M['floor'], 0))
    W.append(box('ceil', (x1-x0+.3, y1-y0+.3, .06), ((x0+x1)/2, (y0+y1)/2, z1+.03), M['ceil'], 0))
    W.append(box('wl', (.1, y1-y0, z1-z0), (x0-.05, (y0+y1)/2, (z0+z1)/2), M['plaster'], 0)); W.append(box('wb', (x1-x0, .1, z1-z0), ((x0+x1)/2, y0-.05, (z0+z1)/2), M['plaster'], 0))
    S['wall'] = join(W, 'wall'); F = []
    for i in range(int((x1-x0)/md)+1): F.append(box(f'mx{i}', (.055,.16,z1-z0), (x1-i*md, y1+.02, (z0+z1)/2), M['frame'], .004, 2))
    for i in range(1, int((y1-y0)/md)+1): F.append(box(f'my{i}', (.16,.055,z1-z0), (x1+.02, y1-i*md, (z0+z1)/2), M['frame'], .004, 2))
    for z in (z0+.03, z1-.03): F.append(box(f'tx{z}', (x1-x0,.10,.06), ((x0+x1)/2, y1+.02, z), M['frame'], .004, 2)); F.append(box(f'ty{z}', (.10,y1-y0,.06), (x1+.02, (y0+y1)/2, z), M['frame'], .004, 2))
    # gambe del tavolo, madia con libri, lama di luce a soffitto
    for x in (-.86, .86): F.append(box(f'lg{x}', (.03,.74,-z0-.03), (x, .015, (z0-.03)/2), M['frame'], .003, 2))
    F.append(box('madia', (.42,2.4,.62), (x0+.24, -.55, z0+.36), M['mobile'], .004, 2))
    for i in range(9): h = .19+.05*((i*7)%4)/3; F.append(box(f'lb{i}', (.16,.030+.012*(i%3),h), (x0+.24, -1.45+.047*i, z0+.67+h/2), M['libro' if i%3 else 'frame'], .002, 1))
    F.append(box('strip', (1.9,.045,.02), (0, .10, z1-.03), M['strip'], 0)); F.append(box('strip2', (.045,3.2,.02), (x0+.55, -.75, z1-.03), M['strip'], 0))
    # monitor (origine al centro schermo)
    sw, sh, y, z = SCR['w'], SCR['h'], SCR['y'], SCR['z']
    body = slab('mon', sw+.016, sh+.016, .014, .012, M['alu'], .002)
    glass = slab('monglass', sw+.0125, sh+.0125, .003, .0105, M['blk'], .0006); glass.location.z = .0066
    hub = slab('monhub', .13, .13, .012, .02, M['alu'], .002); hub.location.z = -.012
    for o in (body, glass, hub):
        o.data.transform(o.matrix_world if False else Matrix.Translation(o.location)); o.location = (0,0,0)
    mon = join([body, glass, hub], 'monitor')
    mon.data.transform(Matrix.Rotation(math.pi/2, 4, 'X')); boxuv(mon); mon.location = (0, y, z)
    S['monitor'] = mon
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-sw/2,-.0086,-sh/2),(sw/2,-.0086,-sh/2),(sw/2,-.0086,sh/2),(-sw/2,-.0086,sh/2))]
    bm.faces.new(vs); me = D.meshes.new('screen'); bm.to_mesh(me); bm.free()
    scr = link(me, 'screen', M['led']); scr.location = (0, y, z); S['screen'] = scr
    P = F
    # piede e collo
    f = slab('foot', .24, .19, .007, .018, M['alu'], .0022); f.data.transform(Matrix.Translation((0, y+.055, .0036))); P.append(f)
    nk = slab('neck', .062, .012, z+.03, .0055, M['alu'], .001); nk.data.transform(Matrix.Translation((0, y+.055, (z+.03)/2+.006))); P.append(nk)
    ar = slab('arm', .062, .05, .062, .008, M['alu'], .002); ar.data.transform(Matrix.Translation((0, y+.034, z))); P.append(ar)
    # case tastiera
    K = kb_matrix(); cw, cd = 16*U+.014, 6*U+.003+.014
    outer = [(-1, .0)]
    rings = []
    bt = -.0135
    def rr(w, d, r, zz): return [(x, yy+.0015, zz) for x, yy in rrect(w, d, r, 8)]
    for w, d, r, zz in ((cw-.006,cd-.006,.005,bt),(cw-.001,cd-.001,.0075,bt+.0012),(cw,cd,.008,bt+.0035),(cw,cd,.008,.0032),(cw-.0006,cd-.0006,.0077,.0041),(cw-.002,cd-.002,.007,.0046),
                        (cw-.0115,cd-.0115,.003,.0046),(cw-.0122,cd-.0122,.0027,.0040),(cw-.0122,cd-.0122,.0027,-.0045)):
        rings.append(rr(w, d, r, zz))
    kc = loft('kbcase', rings, M['alu']); smooth(kc, 32); kc.data.transform(K); P.append(kc)
    for i, k in enumerate(((-.12,.04),(.12,.04))):
        ft = slab(f'kf{i}', .04, .012, .006, .004, M['rub'], .001); ft.data.transform(Matrix.Translation((k[0], KB['y']+k[1], .003))); P.append(ft)
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/models/potted_plant_04/potted_plant_04.gltf')   # Poly Haven, CC0
    for o in [o for o in D.objects if o not in before]:
        if o.type == 'MESH': o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.transform(Matrix.Translation((x0+.24, .25, z0+.67)) @ Matrix.Scale(1.7, 4)); P.append(o)
    S['props'] = P; S['M'] = M
    # tasti a riposo
    caps = {}; S['caps'] = caps; inst = []
    for k in keys():
        w = k['w']
        if w not in caps: caps[w] = cap_mesh(w, M['capm']); caps[w].hide_render = True; caps[w].location.z = -5
        o = D.objects.new('k', caps[w].data); bpy.context.collection.objects.link(o)
        o.matrix_world = K @ Matrix.Translation((k['x'], k['y'], 0)); inst.append(o)
    S['keyinst'] = inst
    return S

def join(objs, name):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    return o

# ---------- luci: tre set che si sommano (light mixing) ----------
LAMP = (0, .10, 1.88)
def lights(S, which):
    s = bpy.context.scene
    for o in [o for o in D.objects if o.type == 'LIGHT']: D.objects.remove(o)
    bg = s.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (1,1,1,1); bg.inputs[1].default_value = 0
    E = lambda m: S['M'][m].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    E('led').default_value = 1.6 if 'mon' in which else 0; E('strip').default_value = 14 if 'lamp' in which else 0
    if 'lamp' in which: bg.inputs[0].default_value = (.35,.50,.62,1); bg.inputs[1].default_value = .035   # nebbia della citta'
    if 'dawn' in which:   # alba in controluce, da dietro a destra
        d = Vector((-1.0, -.95, -.42)).normalized(); l = D.lights.new('sun', 'SUN'); l.energy = 6; l.color = (1,.66,.42); l.angle = math.radians(1.5); o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
        bg.inputs[0].default_value = (.92,.80,.80,1); bg.inputs[1].default_value = 1.5

def camera(loc, tgt, lens=35, res=(960,600)):
    s = bpy.context.scene; c = D.cameras.new('c'); c.lens = lens; o = D.objects.new('c', c); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.camera = o
    s.render.resolution_x, s.render.resolution_y = res; return o
