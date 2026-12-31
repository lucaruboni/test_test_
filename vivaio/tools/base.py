"""Attrezzi comuni: materiali da scansioni, tubi, istanze, legno, pietra. Metri, Z in alto."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector, noise
A = os.environ['ASSETS']; D = bpy.data; V = Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.world = D.worlds.new('w'); s.world.use_nodes = True
    c = s.cycles; c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 12
    c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False
    return s
_M = {}
def nodo(m, t, **k):
    n = m.node_tree.nodes.new(t)
    for a, b in k.items(): setattr(n, a, b)
    return n
def img(p, dati=False):
    i = D.images.load(p, check_existing=True)
    if dati: i.colorspace_settings.name = 'Non-Color'
    return i
def pbr(tex, scala=1., tinta=(1,1,1), rug=None, bump=.6, box=False, sat=1., chiave=None, umido=0., muschio=0.):
    """materiale da scansione. box: proiezione in coordinate oggetto (metri); altrimenti UV. muschio: verde sulle facce in alto."""
    k = (tex, scala, tinta, rug, bump, box, sat, umido, muschio)
    if k in _M: return _M[k]
    m = D.materials.new(tex); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    co = nodo(m, 'ShaderNodeTexCoord'); mp = nodo(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scala,)*3; mp.inputs['Rotation'].default_value = (0, 0, math.pi/2 if tex in ('hinoki_planks',) and not box else 0)
    L.new(co.outputs['Object' if box else 'UV'], mp.inputs[0])
    def T(s, dati):
        p = f'{A}/tex/{tex}_{s}.jpg'
        if not os.path.exists(p) or not os.path.getsize(p): return None
        t = nodo(m, 'ShaderNodeTexImage'); t.image = img(p, dati)
        if box: t.projection = 'BOX'; t.projection_blend = .25
        L.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    c = T('c', 0); h = nodo(m, 'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; L.new(c, h.inputs['Color'])
    x = nodo(m, 'ShaderNodeVectorMath', operation='MULTIPLY'); x.inputs[1].default_value = tinta; L.new(h.outputs[0], x.inputs[0]); col = x.outputs[0]
    r = T('r', 1); d = T('d', 1)
    if d and bump:
        bu = nodo(m, 'ShaderNodeBump'); bu.inputs['Strength'].default_value = min(1, bump); bu.inputs['Distance'].default_value = .02/scala*bump
        L.new(d, bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    if muschio:
        g = nodo(m, 'ShaderNodeNewGeometry'); se = nodo(m, 'ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], se.inputs[0])
        no = nodo(m, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 9; no.inputs['Detail'].default_value = 8; L.new(co.outputs['Object'], no.inputs['Vector'])
        a = nodo(m, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = .8; L.new(se.outputs[2], a.inputs[0]); L.new(no.outputs[0], a.inputs[2])
        cr = nodo(m, 'ShaderNodeMapRange'); cr.inputs[1].default_value = 1.25-.55*muschio; cr.inputs[2].default_value = 1.42-.55*muschio; L.new(a.outputs[0], cr.inputs[0])
        mv = nodo(m, 'ShaderNodeMix', data_type='RGBA'); L.new(cr.outputs[0], mv.inputs[0]); L.new(col, mv.inputs[6])
        n2 = nodo(m, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 160; L.new(co.outputs['Object'], n2.inputs['Vector'])
        rr = nodo(m, 'ShaderNodeValToRGB'); rr.color_ramp.elements[0].color = (.014,.026,.006,1); rr.color_ramp.elements[1].color = (.105,.145,.028,1); rr.color_ramp.elements[0].position=.3; rr.color_ramp.elements[1].position=.72
        L.new(n2.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], mv.inputs[7]); col = mv.outputs[2]
    L.new(col, b.inputs['Base Color'])
    if rug is not None: b.inputs['Roughness'].default_value = rug
    elif r:
        q = nodo(m, 'ShaderNodeMath', operation='MULTIPLY'); q.inputs[1].default_value = 1-umido; L.new(r, q.inputs[0]); L.new(q.outputs[0], b.inputs['Roughness'])
    _M[k] = m; return m
def tinta(nome, c, rug=.5, met=0, coat=0, emi=None, forza=1, bump=0, scala=40):
    if nome in _M: return _M[nome]
    m = D.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; L = m.node_tree.links
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if emi: b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = forza
    if bump:
        co = nodo(m, 'ShaderNodeTexCoord'); no = nodo(m, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scala; no.inputs['Detail'].default_value = 6; L.new(co.outputs['Object'], no.inputs[0])
        bu = nodo(m, 'ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .004; L.new(no.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    _M[nome] = m; return m
def foglia(nome, c1, c2, luce=.55, lucido=.35, c3=None):
    """foglia: diffusa + luce che passa attraverso, tinta diversa per ogni ciuffo"""
    if nome in _M: return _M[nome]
    m = D.materials.new(nome); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; out = N['Material Output']; N.remove(N['Principled BSDF'])
    oi = nodo(m, 'ShaderNodeObjectInfo'); g = nodo(m, 'ShaderNodeNewGeometry'); a = nodo(m, 'ShaderNodeMath', operation='ADD'); L.new(oi.outputs['Random'], a.inputs[0]); L.new(g.outputs['Random Per Island'], a.inputs[1])
    f = nodo(m, 'ShaderNodeMath', operation='MULTIPLY'); f.inputs[1].default_value = .5; L.new(a.outputs[0], f.inputs[0])
    r = nodo(m, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*c1, 1); e[1].color = (*c2, 1); e[0].position = .15; e[1].position = .85
    if c3: q = e.new(.97); q.color = (*c3, 1)
    L.new(f.outputs[0], r.inputs[0])
    d = nodo(m, 'ShaderNodeBsdfDiffuse'); t = nodo(m, 'ShaderNodeBsdfTranslucent'); gl = nodo(m, 'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = lucido
    L.new(r.outputs[0], d.inputs[0]); br = nodo(m, 'ShaderNodeVectorMath', operation='MULTIPLY'); br.inputs[1].default_value = (1.5, 1.45, .8); L.new(r.outputs[0], br.inputs[0]); L.new(br.outputs[0], t.inputs[0])
    m1 = nodo(m, 'ShaderNodeMixShader'); m1.inputs[0].default_value = luce; L.new(d.outputs[0], m1.inputs[1]); L.new(t.outputs[0], m1.inputs[2])
    m2 = nodo(m, 'ShaderNodeMixShader'); fr = nodo(m, 'ShaderNodeFresnel'); fr.inputs[0].default_value = 1.4; L.new(fr.outputs[0], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(gl.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], out.inputs[0])
    _M[nome] = m; return m
COL = [None]
def coll(nome, nascosta=False):
    c = D.collections.new(nome); bpy.context.scene.collection.children.link(c)
    if nascosta: bpy.context.view_layer.layer_collection.children[c.name].exclude = True
    return c
def obj(nome, v, f, m=None, uv=None, liscio=True, dove=None):
    me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in v], [], [tuple(map(int, q)) for q in f]); 
    if uv is not None:
        u = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
        uv = np.asarray(uv, float); u.data.foreach_set('uv', (uv if len(uv) == len(idx) else uv[idx]).ravel())
    if liscio: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    me.update(); o = D.objects.new(nome, me); (dove or COL[0] or bpy.context.scene.collection).objects.link(o)
    if m: me.materials.append(m)
    return o
def catmull(P, n):
    P = np.asarray(P, float); P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); m = len(P)-3; o = []
    for t in np.linspace(0, m-1e-6, n):
        i = int(t); u = t-i; a, b, c, d = P[i:i+4]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
def tubo(pts, rag, lati=8, uvs=(1,1), sag=None):
    """tubo lungo pts; sag(i, ang) moltiplica il raggio. Restituisce v, f, uv(per loop)"""
    pts = np.asarray(pts, float); n = len(pts); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9
    a = np.array([1., 0, 0]) if abs(T[0][0]) < .9 else np.array([0, 1., 0]); N0 = np.cross(T[0], a); N0 /= np.linalg.norm(N0)
    ang = np.linspace(0, 2*math.pi, lati, endpoint=False); vs = []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    for i in range(n):
        N0 = N0-T[i]*np.dot(N0, T[i]); N0 /= np.linalg.norm(N0)+1e-9; B = np.cross(T[i], N0)
        r = rag[i]*(np.array([sag(i, x) for x in ang]) if sag else 1); vs.append(pts[i]+(np.cos(ang)*r)[:, None]*N0+(np.sin(ang)*r)[:, None]*B)
    v = np.vstack(vs); f = []; uv = []
    for i in range(n-1):
        for j in range(lati):
            k = (j+1) % lati; f.append((i*lati+j, i*lati+k, (i+1)*lati+k, (i+1)*lati+j))
            uv += [(j/lati*uvs[0], L[i]*uvs[1]), ((j+1)/lati*uvs[0], L[i]*uvs[1]), ((j+1)/lati*uvs[0], L[i+1]*uvs[1]), (j/lati*uvs[0], L[i+1]*uvs[1])]
    return v, f, uv
class Pezzi:
    """accumula tante forme in una sola mesh"""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.n = 0
    def piu(s, v, f, uv=None):
        s.v.append(np.asarray(v, float)); s.f += [tuple(np.array(q)+s.n) for q in f]; s.uv += uv if uv is not None else [(0, 0)]*sum(len(q) for q in f); s.n += len(v)
    def tubo(s, *a, **k): s.piu(*tubo(*a, **k))
    def asse(s, dim, pos, rz=0, rx=0, ry=0, uvr=None):
        """tavola di legno: venatura lungo il lato lungo, uv spostati a caso cosi' ogni tavola e' diversa"""
        d = np.array(dim)/2; b = min(dim)*.08; c = []
        q = [(-1,-1),(1,-1),(1,1),(-1,1)]; lungo = int(np.argmax(dim)); o = [i for i in range(3) if i != lungo]
        for e, r in ((-1, b), (-1+2*b/dim[lungo], 0), (1-2*b/dim[lungo], 0), (1, b)):
            for x, y in q:
                p = np.zeros(3); p[lungo] = e*d[lungo]; p[o[0]] = x*(d[o[0]]-r); p[o[1]] = y*(d[o[1]]-r); c.append(p)
        c = np.array(c); f = [(3,2,1,0),(12,13,14,15)]+[(i*4+j, i*4+(j+1)%4, i*4+4+(j+1)%4, i*4+4+j) for i in range(3) for j in range(4)]
        u0, v0 = uvr or (random.random()*7, random.random()*7); uv = []
        for q_ in f:
            nn = np.cross(c[q_[1]]-c[q_[0]], c[q_[2]]-c[q_[0]]); a = int(np.argmax(abs(nn))); k = [i for i in range(3) if i != a]
            if lungo in k and k[0] == lungo: k = k[::-1]
            uv += [(c[i][k[0]]+u0, c[i][k[1]]+v0) for i in q_]
        R = np.array((__import__('mathutils').Euler((rx, ry, rz))).to_matrix()); s.piu(c@R.T+np.array(pos), f, uv)
    def fine(s, nome, m, liscio=True, dove=None): return obj(nome, np.vstack(s.v), s.f, m, s.uv, liscio, dove)
_G = {}
def semina(nome, tipo, P, Nrm, S, giro=None, dove=None):
    """istanze di 'tipo' (oggetto o lista) sui punti P, orientate con Z lungo Nrm"""
    if isinstance(tipo, (list, tuple)):
        k = np.random.randint(0, len(tipo), len(P)); return [semina(nome+str(i), t, P[k == i], Nrm[k == i], S[k == i], None if giro is None else giro[k == i], dove) for i, t in enumerate(tipo) if (k == i).any()]
    P = np.asarray(P, float); n = len(P); me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in P], [], [])
    giro = np.random.rand(n)*6.283 if giro is None else giro; e = np.empty((n, 3))
    for i in range(n):
        q = V(Nrm[i]).to_track_quat('Z', 'Y') @ __import__('mathutils').Quaternion((0, 0, 1), giro[i]); e[i] = q.to_euler()
    a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', e.ravel()); a = me.attributes.new('sc', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(S, float))
    o = D.objects.new(nome, me); (dove or COL[0] or bpy.context.scene.collection).objects.link(o)
    if tipo.name not in _G:
        g = D.node_groups.new('sem_'+tipo.name, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        N, L = g.nodes, g.links; i = N.new('NodeGroupInput'); u = N.new('NodeGroupOutput'); p = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = tipo; oi.inputs['As Instance'].default_value = True
        r = N.new('GeometryNodeInputNamedAttribute'); r.data_type = 'FLOAT_VECTOR'; r.inputs[0].default_value = 'rot'; s = N.new('GeometryNodeInputNamedAttribute'); s.data_type = 'FLOAT'; s.inputs[0].default_value = 'sc'
        er = N.new('FunctionNodeEulerToRotation'); L.new(r.outputs[0], er.inputs[0])
        L.new(i.outputs[0], p.inputs['Points']); L.new(oi.outputs['Geometry'], p.inputs['Instance']); L.new(er.outputs[0], p.inputs['Rotation']); L.new(s.outputs[0], p.inputs['Scale']); L.new(p.outputs[0], u.inputs[0]); _G[tipo.name] = g
    o.modifiers.new('s', 'NODES').node_group = _G[tipo.name]; return o
def modello(nome, dove):
    """modello di Poly Haven come lista di oggetti a terra nell'origine"""
    pr = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/mod/{nome}/{nome}.gltf'); R = []
    for o in list(set(D.objects)-pr):
        if o.type != 'MESH': D.objects.remove(o); continue
        o.data.transform(o.matrix_world); o.parent = None; o.matrix_world.identity()
        v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); c = (v.min(0)+v.max(0))/2; o.data.transform(__import__('mathutils').Matrix.Translation((-c[0], -c[1], -v[:, 2].min())))
        for cc in list(o.users_collection): cc.objects.unlink(o)
        dove.objects.link(o); R.append(o)
    return sorted(R, key=lambda o: o.name)
