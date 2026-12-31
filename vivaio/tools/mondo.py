"""Il vivaio: cancello, viale dei bonsai, laghetto, bottega. Si cammina verso +Y."""
from bonsai import *
import base
from mathutils import Euler
RN = random.Random(7)
# sette bonsai: chiave, lato, y, nome sul cartellino, scala
EROI = [('sol', 1, 4.6, 'SOL Y MAR', 1.05), ('alu', -1, 8.0, 'ALUSONIC', 1.0), ('torre', 1, 11.4, 'TORRE SAN BARTOLO', .95), ('som', -1, 14.8, 'SOMMELIER.CLICK', 1.0), ('borgo', 1, 18.2, 'BORGO GERMOGLIO', .95), ('zen', -1, 21.6, 'PAN DI ZENZERO', 1.05), ('adl', 1, 25.0, 'HOTEL ADLON', 1.0)]
XE = .80
def alt_eroe(k): return {'adl': .86, 'torre': .56, 'borgo': .66}.get(k, .68)
def px(y):
    """asse del sentiero: serpeggia tra un bonsai e l'altro"""
    if y < 2.2: return 0.
    if y > 27.2: return -.25
    q = 0; w = 0
    for k, s, ye, *_ in EROI: g = math.exp(-((y-ye)/1.15)**2); q += -s*.55*g; w += g
    return q
LAGO = (.9, 33.2, 2.7, 2.6)
def lago(x, y): return ((x-LAGO[0])/LAGO[2])**2+((y-LAGO[1])/LAGO[3])**2+.22*rn((x*.55, y*.55, 3))
def quota(x, y):
    d = abs(x-px(y)); m = max(0, min(1, (d-.75)/1.1)); h = m*(.05+.07*rn((x*.7, y*.7, 1))+.03*rn((x*2.3, y*2.3, 5)))+max(0, abs(x)-4.6)**1.2*.10
    if y > 27:
        k = lago(x, y); 
        if k < 1.35: h = h*max(0, (k-1)/.35)-.55*max(0, min(1, (1.12-k)/.5))
    return h
def suolo():
    X = np.arange(-9, 9.01, .09); Y = np.arange(-15, 47, .09); v = [(x, y, quota(x, y)) for y in Y for x in X]; w = len(X); f = [(j*w+i, j*w+i+1, j*w+w+i+1, j*w+w+i) for j in range(len(Y)-1) for i in range(w-1)]
    m = D.materials.new('suolo'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    g = pbr('gravel_floor_02', .55, (.98, .95, .90), box=True, bump=1., umido=.25); u = pbr('brown_mud_leaves_01', .6, (.55, .62, .32), box=True, bump=.8, muschio=.72)
    # due materiali miscelati dall'attributo 'sent'
    for i in list(N): 
        if i.type != 'OUTPUT_MATERIAL': N.remove(i)
    def dentro(src):
        gr = D.node_groups.new('g_'+src.name, 'ShaderNodeTree'); gr.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); mp = {}
        for q in src.node_tree.nodes:
            if q.type == 'OUTPUT_MATERIAL': continue
            k = gr.nodes.new(q.bl_idname); mp[q] = k
            for a in ('image', 'projection', 'projection_blend', 'operation', 'data_type'):
                if hasattr(q, a):
                    try: setattr(k, a, getattr(q, a))
                    except Exception: pass
            for a, c in zip(q.inputs, k.inputs):
                if hasattr(a, 'default_value'):
                    try: c.default_value = a.default_value
                    except Exception: pass
            if q.type == 'VALTORGB':
                for a, c in zip(q.color_ramp.elements, k.color_ramp.elements): c.color = a.color; c.position = a.position
        o = gr.nodes.new('NodeGroupOutput')
        for l in src.node_tree.links:
            if l.to_node.type == 'OUTPUT_MATERIAL': gr.links.new(mp[l.from_node].outputs[0], o.inputs[0])
            else: gr.links.new(mp[l.from_node].outputs[list(l.from_node.outputs).index(l.from_socket)], mp[l.to_node].inputs[list(l.to_node.inputs).index(l.to_socket)])
        n = N.new('ShaderNodeGroup'); n.node_tree = gr; return n.outputs[0]
    at = nodo(m, 'ShaderNodeAttribute'); at.attribute_name = 'sent'; mx = nodo(m, 'ShaderNodeMixShader'); L.new(at.outputs['Fac'], mx.inputs[0]); L.new(dentro(u), mx.inputs[1]); L.new(dentro(g), mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    o = obj('suolo', v, f, m); a = o.data.attributes.new('sent', 'FLOAT', 'POINT')
    a.data.foreach_set('value', [max(0, min(1, (1.02+.35*rn((x*1.6, y*1.6, 9))-abs(x-px(y)))/.16)) if lago(x, y) > 1.3 or y < 27 else 0. for x, y, z in v])
def erbe():
    """ciuffi di muschio, felci, foglie cadute"""
    H = coll('erbe', True); R = np.random.RandomState(4); P = Pezzi()
    for i in range(26):
        a = R.rand()*6.28; r = R.rand()*.03; b = np.array([math.cos(a)*r, math.sin(a)*r, 0]); d = np.array([math.cos(a)*.35, math.sin(a)*.35, 1])*R.uniform(.012, .026); s = np.array([-math.sin(a), math.cos(a), 0])*.0011; P.piu([b-s, b+s, b+d], [(0, 1, 2)])
    mu = P.fine('ciuffo', foglia('fgMuschio', (.030, .052, .010), (.115, .145, .030), .4, .6), dove=H)
    n = 90000; x = R.uniform(-4.5, 4.5, n); y = R.uniform(-11, 44, n); k = np.array([abs(a-px(b)) > .98+.3*rn((a*1.6, b*1.6, 9)) and (b < 27 or lago(a, b) > 1.02) and rn((a*.8, b*.8, 2)) > -.18 for a, b in zip(x, y)]); x, y = x[k], y[k]
    semina('muschi', mu, np.array([(a, b, quota(a, b)) for a, b in zip(x, y)]), np.c_[R.normal(0, .15, len(x)), R.normal(0, .15, len(x)), np.ones(len(x))], R.uniform(.8, 1.9, len(x)))
    f = modello('fern_02', H); n = 150; x = R.uniform(1.7, 4.4, n)*R.choice([-1, 1], n); y = R.uniform(-11, 42, n); k = np.array([(b < 1.0 or b > 27.5) and (b < 27 or lago(a, b) > 1.15) and not(36.2 < b and abs(a) < 4) for a, b in zip(x, y)]); x, y = x[k], y[k]
    semina('felci', f, np.array([(a, b, quota(a, b)-.01) for a, b in zip(x, y)]), np.tile((0, 0, 1.), (len(x), 1)), R.uniform(.45, 1.0, len(x)))
    # foglie di acero cadute, rade
    pal = D.objects['rosso']; n = 260; x = R.uniform(-2.6, 2.8, n); y = np.where(R.rand(n) < .75, R.uniform(27.5, 37, n), R.uniform(-9, 2, n)); q = np.array([(a, b, max(quota(a, b), -.16)+.004) for a, b in zip(x, y)]); semina('cadute', foglia_sola(H), q, np.c_[R.normal(0, .12, n), R.normal(0, .12, n), np.ones(n)], R.uniform(.8, 1.4, n))
def foglia_sola(H):
    v = [(0, 0, 0)]; f = []
    for a, l in ((-112, .5), (-62, .8), (0, 1), (62, .8), (112, .5)):
        a = math.radians(a); d = (math.sin(a), math.cos(a)); p = (d[1], -d[0]); b = len(v); l *= .045; w = .17*l; v += [(d[0]*l*.38+p[0]*w, d[1]*l*.38+p[1]*w, .002), (d[0]*l*.38-p[0]*w, d[1]*l*.38-p[1]*w, .002), (d[0]*l, d[1]*l, .006)]; f += [(0, b, b+2), (0, b+2, b+1)]
    return obj('foglia1', v, f, D.materials['fgRosso'], dove=H)
def passi():
    """pietre del sentiero"""
    m = pbr('stone_pathway_02', .9, (.80, .82, .84), box=True, bump=.6, umido=.45); H = coll('pietre', True); T_ = []
    for i in range(6):
        o = roccia(f'passo{i}', (.33, .25, .055), i*3.1+1, m, H, 4, .22, 1.2); v = o.data.vertices
        for q in v: q.co.z = min(q.co.z, .030+.004*rn(q.co, 8))
        T_.append(o)
    y = -13.; i = 0
    while y < 28.6:
        s = (-1 if i % 2 else 1)*.10; o = T_[i % 6].copy(); o.location = (px(y)+s, y, .012); o.rotation_euler.z = RN.uniform(-.5, .5)+(3.14 if i % 3 else 0); o.scale = (1.05,)*3; bpy.context.scene.collection.objects.link(o); y += .60; i += 1
    # attraverso l'acqua fino alla bottega
    for i, (x, y) in enumerate(((-.30, 29.2), (-.18, 29.85), (.05, 30.45), (.02, 31.15), (.22, 31.85), (.10, 32.55), (.25, 33.25), (.12, 33.95), (.22, 34.65), (.05, 35.3), (.15, 35.95), (.05, 36.55))):
        g = lago(x, y) < 1.15; o = T_[(i*2) % 6].copy(); o.data = o.data; o.location = (x, y, -.035 if g else .015); o.scale = (1.15, 1.1, 2.6 if g else 1.); o.rotation_euler.z = RN.uniform(-.6, .6); bpy.context.scene.collection.objects.link(o)
def bambu_mat(nome='bambu', c=(.24, .17, .075), c2=(.42, .31, .14)):
    m = foglia(nome, c, c2, .0, .3); return m
def steccato(x0, y0, x1, y1, h=1.65):
    """kenninji-gaki: bambu' spaccato in piedi, tre correnti legati con corda nera"""
    P = Pezzi(); C = Pezzi(); n = int(math.hypot(x1-x0, y1-y0)/.043); d = np.array([x1-x0, y1-y0, 0])/n; u = d/np.linalg.norm(d); w = np.array([-u[1], u[0], 0])
    for i in range(n+1):
        b = np.array([x0, y0, 0])+d*i; z0 = quota(b[0], b[1]); hh = h+RN.uniform(-.02, .02); k = [0, .33, .345, .36, .68, .695, .71, 1]; r = .021*RN.uniform(.9, 1.08); P.tubo([b+w*RN.uniform(-.004, .004)+(0, 0, z0-.05+q*hh) for q in k], [r, r, r*1.16, r, r, r*1.16, r, r], 7)
    for z in (.32, .88, 1.42):
        for s in (-1, 1): P.tubo([np.array([x0, y0, z])+w*s*.032, np.array([x1, y1, z])+w*s*.032], [.026, .026], 8)
        for i in range(4, n, 9):
            b = np.array([x0, y0, z])+d*i
            for q in (-.012, 0, .012): C.tubo([b+u*q+w*.066*math.cos(a)+np.array([0, 0, .036*math.sin(a)]) for a in np.linspace(0, 6.283, 9)], [.004]*9, 5)
    for i in range(0, n+1, int(1.9/.043)): b = np.array([x0, y0, 0])+d*i; C.tubo([b+w*.05+(0, 0, -.1), b+w*.05+(0, 0, h+.10)], [.045, .043], 12)
    P.fine('steccato', bambu_mat()); C.fine('corde', tinta('corda', (.018, .014, .011), .8))
def cancello():
    LE = pbr('japanese_cedar_bark', 1.2, (.75, .62, .52), bump=.7); W = pbr('dark_wood', 1, (1.0, .92, .80), bump=.6, sat=.6); P = Pezzi()
    for x in (-1.28, 1.28):
        q = Pezzi(); q.tubo(catmull([(x, 0, -.1), (x*1.004, .01, .9), (x*.997, 0, 1.8), (x, 0, 2.62)], 24), np.linspace(.115, .10, 24), 22, (2, 1.6), lambda i, a, x=x: 1+.06*rn((math.cos(a), math.sin(a), i*.12+x))); q.fine('palo', LE)
        o = roccia('base', (.24, .24, .13), 5+x, pbr('mossy_rock', 1.6, box=True, muschio=.5), bpy.context.scene.collection, 4, .15); o.location = (x, 0, .02)
        P.asse((.075, 1.15, .09), (x, 0, 2.50)); P.asse((.055, .055, .7), (x, .28, 2.24), rx=-.75); P.asse((.055, .055, .7), (x, -.28, 2.24), rx=.75)
    P.asse((3.5, .13, .17), (0, 0, 2.42)); P.asse((3.9, .11, .11), (0, 0, 2.93)); P.asse((2.5, .06, .10), (0, 0, 2.16))
    for y in (-.52, .52): P.asse((3.7, .08, .08), (0, y, 2.60))
    for i in range(17):
        x = -1.84+i*.23
        for s in (-1, 1): P.asse((.045, .92, .055), (x, s*.40, 2.755), rx=-s*.42)
    P.fine('cancello', W, liscio=False)
    # tettuccio di scandole con muschio
    T_ = Pezzi()
    for s in (-1, 1):
        for j in range(8):
            y = .86-j*.115; z = 2.635+j*.0505
            for i in range(27): T_.asse((.148, .20, .014), (-1.95+i*.15+(j % 2)*.05, s*y, z+RN.uniform(0, .008)), rx=-s*(.42-.07), rz=RN.uniform(-.02, .02))
    T_.asse((4.05, .22, .05), (0, 0, 3.045)); T_.fine('scandole', pbr('wood_planks_grey', 1, (.62, .60, .55), bump=.8, muschio=.42))
    # noren: tre teli indaco con il segno di un bonsai
    for k in range(3):
        n, m_ = 26, 20; v = []; f = []; w = .76; x0 = -1.16+k*.78
        for j in range(m_+1):
            for i in range(n+1): u, t = i/n, j/m_; v.append((x0+u*w+.012*math.sin(t*3+k), .035*t*math.sin(u*9+k*2.1+t*1.5)+.05*t*t*(1 if k != 1 else .6), 2.13-t*.50-.006*math.sin(u*9+k)))
        f = [(j*(n+1)+i, j*(n+1)+i+1, j*(n+1)+n+2+i, j*(n+1)+n+1+i) for j in range(m_) for i in range(n)]
        o = obj('noren', v, f, NOREN(), [(i/n, 1-j/m_) for j in range(m_+1) for i in range(n+1)]); [setattr(o, 'pass_index', k)]; o.data.materials[0] = NOREN(k); 
    q = Pezzi(); q.tubo([(-1.22, 0, 2.125), (1.22, 0, 2.125)], [.015, .015], 10); q.fine('asta', bambu_mat())
def NOREN(k=0):
    n = f'noren{k}'
    if n in base._M: return base._M[n]
    m = D.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = nodo(m, 'ShaderNodeTexImage'); t.image = img(f'{A}/noren{k}.png'); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Sheen Weight'].default_value = .2
    tr = nodo(m, 'ShaderNodeBsdfTranslucent'); L.new(t.outputs[0], tr.inputs[0]); mx = nodo(m, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .4; L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); base._M[n] = m; return m
def scritta(t, dim, loc, rz, rx, m, larg=None, est=.0012, dove=None):
    c = D.curves.new('t', 'FONT'); c.font = D.fonts.load(f'{A}/font/ZenAntique-Regular.ttf', check_existing=True); c.body = t; c.size = dim; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = est; o = D.objects.new('t', c); (dove or bpy.context.scene.collection).objects.link(o); bpy.context.view_layer.update()
    if larg and o.dimensions.x > larg: c.size *= larg/o.dimensions.x
    o.location = loc; o.rotation_euler = (rx, 0, rz); c.materials.append(m); return o
def banco(x, y, lx, ly, h, rz=0):
    P = Pezzi(); n = 4; w = ly/n; C = Pezzi(); c, s = math.cos(rz), math.sin(rz); G = lambda a, b, z: (x+a*c-b*s, y+a*s+b*c, z)
    for i in range(n): P.asse((lx*RN.uniform(.985, 1.), w-.012, .042), G(0, -ly/2+w*(i+.5), h-.021+RN.uniform(-.003, .003)), rz)
    for a in (-lx*.36, lx*.36):
        P.asse((.07, ly*.94, .07), G(a, 0, h-.078), rz)
        for b in (-ly*.33, ly*.33):
            z0 = quota(*G(a, b, 0)[:2]); z = z0-.03
            hh = h-.113-z0+.03; C.asse((.085, .085, hh), G(a, b, z+hh/2), rz)
        C.asse((.05, ly*.7, .05), G(a, 0, h*.42), rz)
    P.fine('banco', pbr('weathered_planks', 1, (1.35, 1.25, 1.12), bump=.8, sat=.6), liscio=False); C.fine('gambe', pbr('dark_wood', 1, (.95, 1.0, .95), bump=.6, sat=.45), liscio=False)
def eroi(B):
    sc = tinta('inchiostro', (.012, .010, .009), .6); LG = pbr('hinoki_planks', 1.3, (2.3, 2.3, 2.2), bump=.3, sat=.65)
    for i, (k, s, y, nome, q) in enumerate(EROI):
        x = s*XE; h = alt_eroe(k); z0 = quota(x, y); verso = math.atan2(1.0, s*.95)-math.pi/2  # rivolto a chi arriva
        rz = -s*.62; D_ = np.array([math.sin(-rz)*-1, -math.cos(rz)]); fr = np.array([-math.sin(-rz), -math.cos(rz)])
        # piedistallo
        if k in ('sol', 'borgo'): banco(x, y, 1.0 if k == 'borgo' else .86, .58, h, rz)
        elif k in ('torre', 'adl'):
            o = roccia('masso', (.40 if k == 'torre' else .30, .33 if k == 'torre' else .28, .5), i*2.+1, pbr('mossy_rock', 1.3, (.85, .86, .86), box=True, bump=1., sat=.5, muschio=.4), bpy.context.scene.collection, 5, .16, 1.1); L_ = h
            for v in o.data.vertices: v.co.z = max(-.6, min(v.co.z*1.4, .30+.003*rn(v.co, 9)))
            o.location = (x, y, h-.30); o.scale = (1.0, 1.0, 1.0)
        else:
            q_ = Pezzi(); q_.tubo([(0, 0, -.1), (0, 0, .15), (0, 0, h-.10), (0, 0, h-.012), (0, 0, h), (0, 0, h+.0005)], [.36, .335, .315, .31, .298, .001], 60, (6, 3), lambda i_, a, i=i: 1+.05*rn((math.cos(a)*1.4, math.sin(a)*1.4, i*3.))+.012*math.sin(a*13+i)); o = q_.fine('ceppo', pbr('sakura_bark', 1, (.75, .66, .60), bump=.9)); o.location = (x, y, 0)
            t = [(math.cos(a)*r, math.sin(a)*r) for r in (.297,) for a in np.linspace(0, 6.283, 60, endpoint=False)]; o.data.materials.append(CEPPO()); 
            for p in o.data.polygons:
                if p.center.z > h-.004: p.material_index = 1; p.use_smooth = False
        ro = {'sol': .0, 'alu': .15, 'torre': .1, 'som': 0, 'borgo': 0, 'zen': 0, 'adl': .0}[k]
        sp = {'sol': -.12, 'adl': -.08}.get(k, 0); posa(B[k], (x+math.cos(rz)*sp, y+math.sin(rz)*sp, h), rz+ro, q, 'eroe_'+k)
        # cartellino di hinoki
        u = np.array([math.cos(rz), math.sin(rz)]); a = {'sol': (.10, .275), 'borgo': (0, .285), 'torre': (.02, .27), 'adl': (-.02, .20), 'alu': (0, .235), 'som': (0, .245), 'zen': (0, .235)}[k]; c = np.array([x, y])+u*a[0]+fr*a[1]; lw = .40 if len(nome) > 12 else .31; zc = h+.042
        P = Pezzi(); P.asse((lw, .014, .084), (c[0], c[1], zc), rz, -.18); P.fine('cartellino', LG); f = c+fr*.0086; scritta(nome, .052, (f[0], f[1], zc+.0015), rz, math.pi/2-.18, sc, lw*.88)
def CEPPO():
    if 'ceppo' in base._M: return base._M['ceppo']
    m = tinta('ceppo', (.30, .20, .11), .75, bump=.5, scala=30); N, L = m.node_tree.nodes, m.node_tree.links; co = nodo(m, 'ShaderNodeTexCoord'); w = nodo(m, 'ShaderNodeTexWave', wave_type='RINGS', rings_direction='Z'); w.inputs['Scale'].default_value = 26; w.inputs['Distortion'].default_value = 2.2; w.inputs['Detail Scale'].default_value = 1.4; r = nodo(m, 'ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.17, .105, .055, 1); r.color_ramp.elements[1].color = (.40, .28, .16, 1); L.new(co.outputs['Object'], w.inputs[0]); L.new(w.outputs[0], r.inputs[0]); L.new(r.outputs[0], N['Principled BSDF'].inputs['Base Color']); return m
def contorno(B):
    """file di banchi con gli altri bonsai del vivaio"""
    ks = ['sol', 'zen2', 'borgo', 'alu', 'adl', 'torre', 'rosso', 'zel']; i = 0
    for s in (-1, 1):
        for x, h, sc in ((2.35, .58, .80), (3.45, .98, .85)):
            y = 2.7+(x > 3)*.6
            while y < 26.5:
                L_ = 1.75; near = [e for e in EROI if abs(e[2]-y) < 1.0 and e[1] == s]
                banco(s*x, y+L_/2, .52, L_, h) if 0 else banco(s*x, y+L_/2, L_, .52, h, math.pi/2)
                for q in (.42, 1.30):
                    k = ks[(i*5+3) % len(ks)]; i += 1
                    if k == 'adl' and x < 3: k = 'zel'
                    if RN.random() < .93: posa(B[k], (s*x+RN.uniform(-.05, .05), y+q+RN.uniform(-.08, .08), h), RN.uniform(0, 6.28), sc*RN.uniform(.72, .95), 'altro')
                y += L_+.28
def alberoni(T):
    """alberi grandi: aceri, pini, zelkova; raccolte da istanziare"""
    R = {}; pr = base.COL[0]
    def g(nome, seme, sc, tr, r0, tipo, pads, leaf, n):
        c = coll('g_'+nome, True); a = Albero('G'+nome, seme, sc, c); a.tronco(tr, r0, r0*.22, 6, .7, .10, (3, .9)); w = np.random.RandomState(seme)
        for i in range(pads):
            t = .34+.64*i/(pads-1); an = i*2.4+w.rand()*.6; H = tr[-1][2]; l = (1.0-.72*t)*H*.52*(1 if t < .97 else .1); p, _ = a.a(t); q = H*.26*(1.1-.55*t); a.palco(t, (p[0]+math.cos(an)*l, p[1]+math.sin(an)*l, p[2]+H*.05+w.rand()*H*.06), (q, q, q*.42), tipo, n, leaf, r=r0*.42*(1.15-t), giu=-.35)
        a.fine(T); R[nome] = c
    MA = pbr('trident_maple_bark', 1, (.62, .60, .55), bump=.8, muschio=.0); PI = pbr('knotted_pine_bark', 1, bump=1.)
    g('acero', 3, MA, [(0, 0, 0), (.10, .05, 1.2), (-.12, .1, 2.4), (.1, 0, 3.6), (0, 0, 4.8)], .15, 'acero', 17, 3.0, 520)
    g('rosso', 6, MA, [(0, 0, 0), (-.16, .05, .8), (.12, .1, 1.5), (.02, 0, 2.3), (.05, 0, 3.1)], .12, 'rosso', 15, 2.5, 520)
    g('zelkova', 9, pbr('japanese_zelkova_bark', 1, (.8, .8, .75), bump=.7), [(0, 0, 0), (.06, 0, 2), (-.05, .1, 4), (.05, 0, 7.2)], .22, 'zelkova', 18, 4.2, 620)
    g('pino', 12, PI, [(0, 0, 0), (.25, .05, 1.2), (-.15, .1, 2.6), (.12, 0, 3.8), (.05, 0, 5.0)], .17, 'pino', 14, 3.4, 420)
    # canna di bambu'
    c = coll('g_bambu', True); w = random.Random(5); fo = Pezzi()
    for i in range(16):
        a = w.random()*6.28; d = np.array([math.cos(a), math.sin(a), w.uniform(-.6, .3)]); s = np.cross(d, (0, 0, 1)); b = d*w.uniform(0, .12); l = w.uniform(.09, .15); fo.piu([b, b+d*l*.35+s*.008, b+d*l+(0, 0, -.03), b+d*l*.35-s*.008], [(0, 1, 2, 3)])
    f = fo.fine('fogliaBambu', foglia('fgBambu', (.10, .17, .025), (.27, .32, .07), .55), dove=D.collections['ciuffi'])
    for v in range(3):
        cc = coll(f'g_bambu{v}', True); P = Pezzi(); H = 7.5+v; r = .040; pts = []; ra = []; z = -.1
        while z < H: b = max(0, z/H)**2.2; x = b*(.7+.5*v); pts += [(x, 0, z), (x, 0, z+.012), (x, 0, z+.024)]; ra += [r*(1-.6*z/H), r*1.12*(1-.6*z/H), r*(1-.6*z/H)]; z += .33
        P.tubo(pts, ra, 12); P.fine('canna', foglia('canna', (.06, .12, .025), (.17, .22, .06), 0, .22), dove=cc); q = []; 
        for i in range(330): z = w.uniform(.42, 1)*H; a = w.random()*6.28; l = w.uniform(.05, .9)*(1.25-z/H); q.append(((z/H)**2.2*(.7+.5*v)+math.cos(a)*l, math.sin(a)*l, z-l*.25))
        semina(f'fb{v}', f, np.array(q), np.random.RandomState(v).normal(0, .5, (330, 3))+(0, 0, 1), np.random.RandomState(v).uniform(.9, 1.5, 330), dove=cc); R[f'bambu{v}'] = cc
    base.COL[0] = pr; return R
def sfondo(G):
    r = random.Random(11)
    for i in range(210):   # boschetto di bambu' oltre gli steccati
        s = r.choice((-1, 1)); x = s*r.uniform(5.0, 8.8); y = r.uniform(-13, 27); posa(G[f'bambu{i % 3}'], (x, y, quota(max(-9, min(9, x)), y)), r.random()*6.28, r.uniform(.75, 1.1), 'canna')
    for k, x, y, sc in (('pino', -3.1, -2.2, .95), ('acero', 3.3, -4.6, .95), ('acero', -3.9, -7.5, 1.1), ('pino', 3.5, 1.6, .9), ('acero', -4.4, 27.4, 1.0), ('rosso', 3.15, 30.6, 1.15), ('pino', -3.9, 33.2, .95), ('acero', 4.7, 35.2, 1.1), ('rosso', -4.9, 38.8, 1.0), ('acero', -6.5, 30, 1.2), ('zelkova', 6.8, 29, 1.0), ('zelkova', -6.9, 35.5, 1.1), ('zelkova', 7.5, 38.0, 1.1)): posa(G[k], (x, y, quota(x, y)-.03), r.random()*6.28, sc, 'albero')
    for i in range(26): x = r.uniform(-15, 15); posa(G[r.choice(('zelkova', 'acero', 'zelkova'))], (x, r.uniform(45, 58), -.2), r.random()*6.28, r.uniform(1.0, 1.7), 'albero')
    H = coll('cespugli', True); az = Pezzi(); 
    # siepi tonde di azalea potata (karikomi)
    T = {'azalea': D.objects['azalea'], 'fiore': D.objects['fiore']}
    for j, (x, y, a, b, c, fi) in enumerate(((-2.0, -3.6, .62, .60, .52, .5), (2.05, -2.2, .55, .7, .46, .0), (-2.2, -6.0, .7, .8, .6, 0), (2.2, -6.6, .75, .7, .62, .45), (2.1, -9.4, .7, .8, .55, 0), (-2.1, -9.6, .75, .75, .6, .35), (-2.7, 29.4, .65, .75, .5, .5), (-2.9, 31.3, .8, .7, .62, 0), (3.7, 33.6, .7, .8, .5, .4), (-2.6, 35.2, .6, .6, .48, .0))):
        w = np.random.RandomState(j); n = 2600; u = w.normal(0, 1, (n, 3)); u[:, 2] = abs(u[:, 2]); u /= np.linalg.norm(u, axis=1)[:, None]; k = 1+.07*np.array([rn(q*2.2+j) for q in u]); p = u*k[:, None]*(a, b, c)+(x, y, quota(x, y)-.03); semina(f'siepe{j}', T['azalea'], p, u+(0, 0, .3), w.uniform(1.4, 2.2, n))
        if fi: m = w.rand(n) < fi*.55; semina(f'siepef{j}', T['fiore'], p[m]+u[m]*.02, u[m], w.uniform(1.0, 1.5, m.sum()))
        o = roccia(f'cuore{j}', (a*.93, b*.93, c*.93), j, tinta('ombra', (.012, .022, .006), 1), bpy.context.scene.collection, 3, .06); o.location = (x, y, quota(x, y)-.03)
def lanterna(x, y, sc=1., accesa=0, rz=.2):
    P = Pezzi(); m = pbr('japanese_stone_wall', 1.6, (.80, .80, .78), box=True, bump=.7, muschio=.5); q = lambda pts, n, k=1: P.tubo([(0, 0, z) for z, r in pts], [r for z, r in pts], n)
    q([(-.1, .24), (.10, .24), (.11, .22), (.12, .001)], 6); q([(.12, .13), (.16, .115), (.50, .10), (.54, .12), (.56, .125), (.565, .001)], 20); q([(.56, .10), (.64, .23), (.70, .235), (.705, .001)], 6)
    for i in range(6): a = i*math.pi/3; P.asse((.055, .055, .24), (math.cos(a)*.15, math.sin(a)*.15, .82), a)
    q([(.935, .001), (.94, .20), (.96, .36), (.985, .375), (1.06, .22), (1.14, .09), (1.145, .001)], 6); q([(1.14, .05), (1.17, .075), (1.21, .06), (1.26, .012), (1.265, .001)], 14); o = P.fine('lanterna', m, liscio=False); o.location = (x, y, quota(x, y)); o.scale = (sc,)*3; o.rotation_euler.z = rz
    c = Pezzi(); c.tubo([(0, 0, .71), (0, 0, .92)], [.10, .10], 12); e = c.fine('lume', tinta('lume', (1, .8, .5), .5, emi=(1, .50, .16), forza=16.*accesa)); e.location = o.location; e.scale = o.scale
def acqua():
    m = D.materials.new('acqua'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.10, .16, .11, 1); b.inputs['Roughness'].default_value = .015; b.inputs['IOR'].default_value = 1.33; b.inputs['Transmission Weight'].default_value = .82
    co = nodo(m, 'ShaderNodeTexCoord'); n = nodo(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 2; bu = nodo(m, 'ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; bu.inputs['Distance'].default_value = .05; L.new(co.outputs['Object'], n.inputs[0]); L.new(n.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    x, y, a, c = LAGO; obj('acqua', [(x-a*1.35, y-c*1.35, -.17), (x+a*1.35, y-c*1.35, -.17), (x+a*1.35, y+c*1.35, -.17), (x-a*1.35, y+c*1.35, -.17)], [(0, 1, 2, 3)], m)
    RO = pbr('mossy_rock', 1.5, (.80, .80, .78), box=True, bump=.9, muschio=.6, umido=.3); R = random.Random(2); i = 0
    for a_ in np.linspace(0, 6.283, 34, endpoint=False):
        for r in np.arange(.6, 1.7, .01):
            X, Y = x+math.cos(a_)*a*r, y+math.sin(a_)*c*r
            if lago(X, Y) > 1.04: break
        if min(math.hypot(X-p, Y-q) for p, q in ((0, 30.4), (.1, 36.1), (.0, 29.9))) < .5: continue
        s = R.uniform(.16, .40); o = roccia(f'riva{i}', (s*1.2, s*.9, s*.62), i*1.7, RO, bpy.context.scene.collection, 4, .30, 1.5); o.location = (X, Y, -.10); o.rotation_euler.z = R.random()*6; i += 1
def bottega(B, sera):
    LE = pbr('hinoki_planks', .9, (.62, .48, .36), bump=.5); SC = pbr('dark_wood', 1, (.70, .66, .58), bump=.6, sat=.55); P = Pezzi(); Q = Pezzi(); y0 = 37.3; h = .46
    for i in range(9): P.asse((7.4, .148, .035), (0, y0+.075+i*.152, h))
    for x in (-3.6, -1.75, 1.75, 3.6):
        Q.asse((.12, .12, 2.6), (x, y0+.12, h+1.2)); Q.asse((.10, .10, .5), (x, y0+.12, .2))
        o = roccia('piede', (.17, .17, .09), x, pbr('mossy_rock', 1.6, box=True), bpy.context.scene.collection, 3, .1); o.location = (x, y0+.12, .03)
    Q.asse((7.6, .13, .18), (0, y0+.12, h+2.42)); Q.asse((7.5, .06, .12), (0, y0+.02, h-.09))
    for i in range(26): Q.asse((.05, 2.3, .075), (-3.75+i*.30, y0+.35, h+2.62), rx=.30)
    T_ = Pezzi(); T_.asse((8.0, 2.6, .05), (0, y0+.42, h+2.70), rx=.30); o = T_.fine('sottotetto', LE)
    for r in range(11):   # coppi
        for i in range(34): 
            y = y0-.80+r*.23; P2 = None
    te = Pezzi(); 
    for i in range(41):
        x = -4+i*.2; te.tubo([(x, y0-.84+k*.21, h+2.39+k*.0652+(.012 if k % 2 else 0)) for k in range(13)], [.055+(.006 if k % 2 else 0) for k in range(13)], 10)
    te.fine('tegole', tinta('tegola', (.055, .06, .068), .45, bump=.3, scala=60)); T2 = Pezzi(); T2.asse((8.1, 2.62, .02), (0, y0+.42, h+2.745), rx=.30); T2.fine('piano', tinta('tegola', (.055, .06, .068), .45))
    # shoji
    yb = y0+1.45; ca = tinta('carta', (.86, .80, .68), .9, emi=(1, .68, .38), forza=1.15 if sera else .12); C = Pezzi()
    for i in range(8):
        x = -3.15+i*.90; ap = i in (4,)
        if ap: x -= .62
        C.asse((.84, .006, 1.55), (x, yb+(.05 if ap else 0), h+1.16)); yy = yb-.012+(.05 if ap else 0)
        for q in (-.42, .42): Q.asse((.035, .032, 2.02), (x+q, yy, h+1.03))
        for z in (.05, .38, 1.96): Q.asse((.86, .032, .05), (x, yy, h+z))
        for q in (-.21, 0, .21): Q.asse((.009, .014, 1.56), (x+q, yy-.004, h+1.16))
        for z in np.linspace(.62, 1.75, 6): Q.asse((.82, .014, .009), (x, yy-.004, h+z))
        P.asse((.82, .012, .33), (x, yy, h+.21))
    Q.asse((7.5, .10, .10), (0, yb, h+2.06)); P.asse((7.5, .03, .5), (0, yb+.02, h+2.32)); C.fine('shoji', ca, liscio=False); P.fine('assito', LE, liscio=False); Q.fine('travi', SC, liscio=False)
    # stanza dietro l'anta aperta
    obj('fondo', [(-4, yb+2, -.2), (4, yb+2, -.2), (4, yb+2, 3), (-4, yb+2, 3)], [(0, 1, 2, 3)], tinta('stanza', (.45, .30, .17), .9, emi=(1, .55, .25), forza=.16 if sera else .02))
    obj('kakemono', [(.36, yb+1.95, h+.62), (.80, yb+1.95, h+.62), (.80, yb+1.95, h+1.92), (.36, yb+1.95, h+1.92)], [(0, 1, 2, 3)], tinta('washi', (.80, .75, .64), .9, emi=(1, .78, .5), forza=.35 if sera else .05)); im_ = tinta('inchiostro', (.012, .010, .009), .6)
    for t_, z_ in (('盆', 1.52), ('栽', 1.14)): scritta(t_, .30, (.58, yb+1.94, h+z_), 0, math.pi/2, im_)
    # gradino di pietra
    o = roccia('gradino', (.62, .34, .16), 3, pbr('stone_pathway_02', .9, (.8, .82, .84), box=True), bpy.context.scene.collection, 5, .12); o.location = (.02, y0-.42, .06)
    for v in o.data.vertices: v.co.z = min(v.co.z, .125)
    # tavolo da lavoro
    tx, ty, tz = -.05, y0+.62, h+.30; W = Pezzi()
    for i in range(3): W.asse((1.42, .182, .038), (tx, ty-.185+i*.185, tz))
    for sx in (-1, 1): W.asse((.045, .50, .25), (tx+sx*.56, ty, tz-.145))
    W.fine('tavolo', pbr('hinoki_planks', 1.1, (.95, .84, .70), bump=.5), liscio=False); z = tz+.019
    posa(B['lavoro'], (tx-.27, ty+.05, z+.02), .1, .86, 'inlavoro'); W = Pezzi(); W.tubo([(tx-.27, ty+.05, z), (tx-.27, ty+.05, z+.018), (tx-.27, ty+.05, z+.02), (tx-.27, ty+.05, z+.0205)], [.20, .20, .195, .001], 48); W.fine('girello', SC)
    computer(tx+.30, ty+.07, z, -.22, sera); forbici(tx+.02, ty-.16, z, .5); forbici(tx+.17, ty-.19, z, 1.0, .8)
    R_ = Pezzi(); 
    for k in range(7): R_.tubo([(tx+.56+(.052+.003*math.sin(k*2))*math.cos(a), ty-.13+(.052+.003*math.sin(k*2))*math.sin(a), z+.003+k*.0034) for a in np.linspace(0, 6.283, 40)], [.0017]*40, 6)
    R_.tubo(catmull([(tx+.508, ty-.13, z+.02), (tx+.50, ty-.20, z+.03), (tx+.44, ty-.22, z+.004)], 14), [.0017]*14, 6); R_.fine('filo', tinta('rame', (.72, .30, .14), .28, 1))
    H = coll('te', True); te = modello('tea_set_01', H); print('te', [(o.name, tuple(round(v, 2) for v in o.dimensions)) for o in te])
    cu = Pezzi(); cu.tubo([(0, 0, 0), (0, 0, .006), (0, 0, .062), (0, 0, .064), (0, 0, .061), (0, 0, .055), (0, 0, .0551)], [.024, .030, .036, .0345, .0325, .031, .001], 36); o = cu.fine('tazza', tinta('raku', (.045, .10, .10), .25, coat=.8, bump=.2)); o.location = (tx+.60, ty+.12, z)
    for i, (x, zl, r) in enumerate(((-1.18, h+1.86, .15), (1.28, h+1.80, .17), (3.0, h+1.86, .15), (-2.9, h+1.82, .15))): lampion(x, y0+.42, zl, r, sera)
    cs = Pezzi(); v, f = [], []; n = 18
    for j in range(n+1):
        for i in range(n+1): u, w = i/n*2-1, j/n*2-1; e = (1-u**4)*(1-w**4); v.append((u*.27*(1-.05*w*w), w*.27*(1-.05*u*u), .012+.075*e**.6))
    f = [(j*(n+1)+i, j*(n+1)+i+1, j*(n+1)+n+2+i, j*(n+1)+n+1+i) for j in range(n) for i in range(n)]; o = obj('cuscino', v, f, pbr('denim_fabric', 3, (.45, .55, 1.0), bump=.5), [(a[0], a[1]) for a in v]); o.location = (tx+.05, ty+.0-.0+.56, h+.018)
def lampion(x, y, z, r, sera):
    P = Pezzi(); n = 30; pz = np.linspace(-1, 1, n); P.tubo([(0, 0, q*r*1.25) for q in pz], [r*(1-abs(q)**3.2*.42)*(1-.018*(i % 2)) for i, q in enumerate(pz)], 36); o = P.fine('lampion', tinta('carta2', (.90, .80, .62), .9, emi=(1, .50, .17), forza=5.0 if sera else .1)); o.location = (x, y, z)
    Q = Pezzi(); 
    for s in (-1, 1): Q.tubo([(0, 0, s*r*1.25-.012), (0, 0, s*r*1.25+.012)], [r*.62, r*.62], 24)
    Q.tubo([(0, 0, r*1.25), (0, 0, r*1.25+.5)], [.004, .004], 5); o = Q.fine('anelli', tinta('lacca', (.02, .015, .012), .3)); o.location = (x, y, z)
    if sera: l = D.lights.new('lam', 'POINT'); l.energy = 16; l.color = (1, .55, .22); l.shadow_soft_size = r; o = D.objects.new('lam', l); o.location = (x, y, z-r*1.7); bpy.context.scene.collection.objects.link(o)
def forbici(x, y, z, rz, sc=1.):
    P = Pezzi()
    for s in (-1, 1):
        P.tubo(catmull([(0, 0, 0), (s*.006, -.02, 0), (s*.034, -.045, 0), (s*.038, -.085, 0), (s*.016, -.105, 0), (s*.007, -.075, 0), (s*.004, -.03, 0)], 34), [.0032]*34, 8); P.piu([(s*.0, 0, .002), (s*.010, .008, .002), (s*.007, .045, .001), (s*.0005, .068, 0), (-s*.002, .02, .003)], [(0, 1, 2, 3, 4)])
    P.tubo([(0, 0, -.004), (0, 0, .005), (0, 0, .006)], [.006, .006, .001], 12); o = P.fine('forbici', tinta('ferro', (.10, .10, .105), .32, 1)); o.location = (x, y, z+.0045); o.rotation_euler.z = rz; o.scale = (sc*1.35,)*3
def computer(x, y, z, rz, sera):
    al = tinta('allu2', (.62, .63, .65), .32, 1); P = Pezzi(); P.asse((.31, .215, .013), (0, 0, .0075)); a = .30; P.asse((.31, .007, .205), (0, .108+math.sin(a)*.1025, .014+math.cos(a)*.1025), rx=-a); o = P.fine('portatile', al, liscio=False)
    K = Pezzi(); 
    for j in range(5):
        for i in range(13): K.asse((.0185, .0155, .002), (-.132+i*.022, .062-j*.0195, .0146))
    K.asse((.10, .058, .0006), (0, -.068, .0142)); k = K.fine('tasti', tinta('tasti', (.02, .02, .022), .5)); c, s = math.cos(a), math.sin(a); w, hh = .147, .094; G = lambda u, v: (u, .108+s*(.1025+v)-.0042*c, .014+c*(.1025+v)+.0042*s)
    m = D.materials.new('sch'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = nodo(m, 'ShaderNodeTexImage'); t.image = img(f'{A}/schermo.png'); b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .2; L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.1 if sera else 2.
    q = obj('schermo', [G(-w, -hh), G(w, -hh), G(w, hh), G(-w, hh)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], liscio=False)
    for e in (o, k, q): e.location = (x, y, z); e.rotation_euler.z = rz
def costruisci(sera=False):
    T = ciuffi(); B = tutti(T); pr = base.COL[0]
    # extra: vivaio e pianta in lavorazione
    ZE = base.pbr('japanese_zelkova_bark', 1, bump=.7)
    for nome, tipo, sm, col in (('rosso', 'rosso', 71, (.03, .05, .09)), ('zel', 'zelkova', 73, (.05, .09, .08)), ('lavoro', 'zelkova', 79, (.03, .045, .10)), ('zen2', 'azalea', 83, (.10, .07, .05))):
        c = coll('b_'+nome, True); z = vaso('ovale' if nome != 'zel' else 'rett', .42, .29, .08, tinta('v_'+nome, col, .3, coat=.7), dove=c); terra(.37, .25, z, c, sm); a = Albero(nome, sm, ZE, c); a.tronco([(0, 0, z), (.035, 0, z+.08), (-.02, .01, z+.16), (.01, 0, z+.24), (0, 0, z+.33)], .034, .009, 6, 1., .11)
        for t, p, d in ((.42, (-.16, -.04, z+.18), (.11, .09, .05)), (.52, (.17, -.03, z+.22), (.115, .09, .05)), (.68, (-.13, .05, z+.28), (.10, .085, .045)), (.76, (.12, .05, z+.31), (.10, .085, .045)), (.98, (0, 0, z+.38), (.13, .11, .07))): a.palco(t, p, d, tipo, 150, 1.0 if tipo != 'rosso' else .85)
        a.fine(T); B[nome] = c
    G = alberoni(T); base.COL[0] = pr
    suolo(); passi(); cancello(); erbe(); eroi(B); contorno(B); sfondo(G); acqua(); bottega(B, sera)
    for s in (-1, 1): steccato(s*1.42, .0, s*4.6, .0); steccato(s*4.6, .0, s*4.6, 27.); steccato(s*2.95, -13, s*2.95, -.1, 1.5)
    lanterna(-1.75, -1.35, 1.0, sera); lanterna(2.05, 30.35, 1.15, sera, .5); lanterna(-2.35, 33.6, .95, sera)
