"""esporta.py USCITA: il vivaio di Blender in dati grezzi per il motore in tempo reale (poi rifiniti da prepara.mjs)"""
import sys, os, json; sys.path.insert(0, os.environ.get('VIV', os.path.dirname(os.path.abspath(__file__))))
from mondo import *
import base, bonsai, mondo
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); reset(); np.random.seed(1)
# parametri dei materiali, raccolti mentre si costruisce
MAT = {}
def avvolgi(nome, f):
    if nome == 'pbr':
        def g(tex, scala=1., tinta=(1,1,1), rug=None, bump=.6, box=False, sat=1., chiave=None, umido=0., muschio=0.):
            m = f(tex, scala, tinta, rug, bump, box, sat, chiave, umido, muschio); MAT[m.name] = dict(t='pbr', tex=tex, sc=scala, col=tinta, rug=rug, bump=bump, box=box, sat=sat, umido=umido, mu=muschio); return m
    elif nome == 'tinta':
        def g(n, c, rug=.5, met=0, coat=0, emi=None, forza=1, bump=0, scala=40):
            m = f(n, c, rug, met, coat, emi, forza, bump, scala); MAT.setdefault(m.name, dict(t='tinta', col=c, rug=rug, met=met, coat=coat, emi=emi, forza=forza, bump=bump, sc=scala)); return m
    else:
        def g(n, c1, c2, luce=.55, lucido=.35, c3=None):
            m = f(n, c1, c2, luce, lucido, c3); MAT.setdefault(m.name, dict(t='foglia', c1=c1, c2=c2, c3=c3, luce=luce, luc=lucido)); return m
    return g
for n in ('pbr', 'tinta', 'foglia'):
    w = avvolgi(n, getattr(base, n))
    for M in (base, bonsai, mondo): setattr(M, n, w)
# il testo basta sottile, niente spessore
_s = mondo.scritta
def scr(*a, **k): o = _s(*a, **{**k, 'est': 0}); o.data.resolution_u = 5; return o
mondo.scritta = scr
mondo.costruisci(False)
from mathutils import Matrix
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); BIN = open(f'{OUT}/grezzo.bin', 'wb'); J = dict(mat=MAT, mesh=[], alberi={}, posa=[], statici=[], semine=[], ciuffi={})
def scrivi(a): a = np.ascontiguousarray(a); p = BIN.tell(); BIN.write(a.tobytes()); BIN.write(b'\0'*((-a.nbytes) % 4)); return p
def mesh(me, M=None, nome=''):
    """una voce per materiale: posizioni, normali, uv, attributo a, indici; vertici sdoppiati agli spigoli"""
    me.calc_loop_triangles(); nl = len(me.loops); R = []
    if not len(me.loop_triangles): return R
    co = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', vi); no = np.empty(nl*3, 'f4'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    uv = np.zeros((nl, 2), 'f4'); 
    if me.uv_layers: q = np.empty(nl*2, 'f4'); me.uv_layers[0].data.foreach_get('uv', q); uv = q.reshape(-1, 2)
    at = np.zeros(len(me.vertices), 'f4')
    for k in ('sent', 'secco'):
        if k in me.attributes: me.attributes[k].data.foreach_get('value', at)
    if M is not None: m = np.array(M); co = co@m[:3, :3].T+m[:3, 3]; no = no@np.linalg.inv(m[:3, :3]); no /= np.linalg.norm(no, axis=1)[:, None]+1e-9
    T = np.empty(len(me.loop_triangles)*3, 'i4'); me.loop_triangles.foreach_get('loops', T); T = T.reshape(-1, 3); mi = np.empty(len(T), 'i4'); me.loop_triangles.foreach_get('material_index', mi)
    if M is not None and np.linalg.det(np.array(M)[:3, :3]) < 0: T = T[:, ::-1]
    A_ = np.c_[co[vi], np.round(no, 3), np.round(uv, 5), at[vi]].astype('f4')
    for k in np.unique(mi):
        t = T[mi == k]; u, inv = np.unique(t, return_inverse=True); V_ = A_[u]; w, i2 = np.unique(V_.view([('', 'f4')]*9).ravel(), return_inverse=True); W = w.view('f4').reshape(-1, 9); ix = i2.ravel()[inv.ravel()].astype('u4')
        mt = me.materials[k].name if len(me.materials) and me.materials[k] else ''; R.append(dict(nome=nome, m=mt, nv=len(W), ni=len(ix), v=scrivi(W), i=scrivi(ix)))
    return R
def semi(o):
    g = o.modifiers['s'].node_group.name[4:]; me = o.data; n = len(me.vertices); p = np.empty(n*3, 'f4'); me.vertices.foreach_get('co', p); r = np.empty(n*3, 'f4'); me.attributes['rot'].data.foreach_get('vector', r); s = np.empty(n, 'f4'); me.attributes['sc'].data.foreach_get('value', s); q = np.array([tuple(__import__('mathutils').Euler(e).to_quaternion()) for e in r.reshape(-1, 3)], 'f4').reshape(-1, 4)
    a = np.c_[p.reshape(-1, 3), q[:, 1:], q[:, :1], s].astype('f4'); M = np.array(o.matrix_world); a[:, :3] = a[:, :3]@M[:3, :3].T+M[:3, 3]; return dict(tipo=g, n=n, p=scrivi(a[np.random.permutation(n)]))
nasc = {c.name for c in bpy.context.view_layer.layer_collection.children if c.exclude}
for c in D.collections:
    if not c.name.startswith(('b_', 'g_')): continue
    a = dict(parti=[], fg=[])
    for o in c.objects:
        if o.type != 'MESH': continue
        if 's' in o.modifiers: a['fg'].append(semi(o))
        else: M = Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); a['parti'] += mesh(o.data, M, o.name)
    J['alberi'][c.name] = a
for o in D.collections['ciuffi'].objects: J['ciuffi'][o.name] = mesh(o.data, None, o.name)
for n in ('ciuffo', 'foglia1'): J['ciuffi'][n] = mesh(D.objects[n].data, None, n)
for o in bpy.context.scene.objects:
    if any(c.name in nasc for c in o.users_collection) or o.name not in bpy.context.view_layer.objects: continue
    if o.type == 'EMPTY' and o.instance_collection: J['posa'].append(dict(a=o.instance_collection.name, n=o.name.split('.')[0], M=[round(x, 5) for r in o.matrix_world for x in r]))
    elif o.type == 'MESH' and 's' in o.modifiers:
        if o.name.startswith('felci'): continue
        J['semine'].append(dict(nome=o.name, **semi(o)))
    elif o.type == 'MESH': J['statici'] += mesh(o.data, o.matrix_world, o.name)
    elif o.type == 'FONT': e = o.evaluated_get(dg); me = e.to_mesh(); J['statici'] += mesh(me, o.matrix_world, 'testo'); e.to_mesh_clear()
json.dump(J, open(f'{OUT}/grezzo.json', 'w')); print('MB', BIN.tell()/1e6, 'statici', len(J['statici']), 'posa', len(J['posa']), {k: v['ni']//3 for k, L in J['ciuffi'].items() for v in L})
for k, v in MAT.items(): print(k, v)
