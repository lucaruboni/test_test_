"""I bonsai: tronco disegnato a mano, rami e palchi cresciuti dall'algoritmo, foglie istanziate."""
from base import *
import base
def rn(p, s=1.): return noise.noise(V(p)*s)
def ciuffi():
    """ciuffi di foglie, in una raccolta nascosta"""
    C = coll('ciuffi', True); T = {}; R = random.Random(3)
    def foglie(nome, n, forma, m, lung, apre, picc=.3, su=.5):
        P = Pezzi()
        for i in range(n):
            a = i*2.4+R.random(); e = R.uniform(*apre); d = np.array([math.cos(a)*math.sin(e), math.sin(a)*math.sin(e), math.cos(e)]); l = lung*R.uniform(.75, 1.2); base_ = d*l*picc*R.uniform(.4, 1.4)
            # la lamina tende all'orizzontale
            t = d*(1, 1, .35); t /= np.linalg.norm(t); s = np.cross(t, (0, 0, 1)); s /= np.linalg.norm(s)+1e-9; u = np.cross(s, t); ro = R.uniform(-.5, .5); s, u = s*math.cos(ro)+u*math.sin(ro), u*math.cos(ro)-s*math.sin(ro)
            v, f = forma; P.piu(np.array([base_+t*y*l+s*x*l+u*(-.35*y*y+.5*abs(x)*.5)*l for x, y in v]), f)
        o = P.fine(nome, m, dove=C); return o
    def palma(lobi, larg):
        v = [(0, 0)]; f = []
        for k, (a, l) in enumerate(lobi):
            a = math.radians(a); d = (math.sin(a), math.cos(a)); p = (d[1], -d[0]); b = len(v)
            v += [(d[0]*l*.38+p[0]*larg*l, d[1]*l*.38+p[1]*larg*l), (d[0]*l*.38-p[0]*larg*l, d[1]*l*.38-p[1]*larg*l), (d[0]*l, d[1]*l)]; f += [(0, b, b+2), (0, b+2, b+1)]
        return v, f
    ov = ([(0, 0), (.2, .25), (.24, .5), (.14, .8), (0, 1), (-.14, .8), (-.24, .5), (-.2, .25)], [(0, 1, 2, 3, 4), (0, 4, 5, 6, 7)])
    pal = palma([(-112, .5), (-62, .8), (0, 1), (62, .8), (112, .5)], .17); vit = palma([(-120, .62), (-58, .86), (0, 1), (58, .86), (120, .62)], .33)
    ver = lambda n, a, b, c=None, l=.5: foglia(n, a, b, l, .35, c)
    T['acero'] = foglie('acero', 9, pal, ver('fgAcero', (.10, .17, .018), (.24, .30, .035)), .026, (.3, 1.6))
    T['rosso'] = foglie('rosso', 9, pal, ver('fgRosso', (.46, .020, .014), (.74, .070, .025), (.70, .18, .04)), .026, (.3, 1.6))
    T['zelkova'] = foglie('zelkova', 11, ov, ver('fgZelkova', (.045, .10, .012), (.14, .22, .025)), .019, (.3, 1.6))
    T['azalea'] = foglie('azalea', 12, ov, ver('fgAzalea', (.03, .075, .012), (.09, .16, .02)), .015, (.3, 1.6))
    T['vite'] = foglie('vite', 3, vit, ver('fgVite', (.10, .17, .015), (.23, .30, .04), (.42, .22, .03)), .05, (.7, 1.5), .5)
    # aghi di pino
    P = Pezzi()
    for i in range(70):
        a = i*2.399; e = math.acos(1-R.random()*.95)*.95; d = np.array([math.cos(a)*math.sin(e), math.sin(a)*math.sin(e), math.cos(e)]); s = np.cross(d, (.3, .2, 1)); s /= np.linalg.norm(s); l = .034*R.uniform(.75, 1.15); w = .00075; q = d*.004*R.random()+np.array([0, 0, .008*R.random()])
        P.piu([q-s*w, q+s*w, q+d*l*.6+s*w+(0, 0, .0012), q+d*l*.6-s*w+(0, 0, .0012), q+d*l+(0, 0, .003)], [(0, 1, 2, 3), (3, 2, 4)])
    T['pino'] = P.fine('pino', ver('fgPino', (.045, .10, .020), (.15, .22, .035), l=.35), dove=C)
    # ginepro: dita di squame
    P = Pezzi()
    for i in range(16):
        a = i*2.399; e = R.uniform(.1, 1.25); d = np.array([math.cos(a)*math.sin(e), math.sin(a)*math.sin(e), math.cos(e)]); L_ = .024*R.uniform(.7, 1.2)
        P.tubo([d*L_*k+np.array([0, 0, .006*k*k]) for k in (0, .4, .75, 1)], [.0011, .0016, .0013, .0003], 4)
        for j in range(5):
            k = .25+.15*j; q = d*L_*k; g = d+np.array([R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.2, .9)])*.75; g /= np.linalg.norm(g); P.tubo([q, q+g*.0045, q+g*.0085], [.0009, .0012, .0002], 3)
    T['ginepro'] = P.fine('ginepro', ver('fgGinepro', (.085, .17, .06), (.24, .34, .10), l=.35), dove=C)
    # fiore di azalea
    P = Pezzi(); 
    for i in range(5):
        a = i*2*math.pi/5; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); z = lambda r: np.array([0, 0, .010*math.sin(min(1, r)*2.0)+.004])
        P.piu([z(0), d*.007+s*.0045+z(.35), d*.015+s*.0085+z(.75), d*.0215+s*.003+z(1), d*.0215-s*.003+z(1), d*.015-s*.0085+z(.75), d*.007-s*.0045+z(.35)], [(0, 1, 2, 3, 4, 5, 6)])
    T['fiore'] = P.fine('fiore', foglia('ptAzalea', (.72, .04, .22), (.90, .18, .42), .45, .5, (.94, .42, .58)), dove=C)
    # grappolo d'uva
    P = Pezzi(); ico = [(math.cos(t)*math.sin(p), math.sin(t)*math.sin(p), math.cos(p)) for p in np.linspace(.01, math.pi-.01, 6) for t in np.linspace(0, 2*math.pi, 8, endpoint=False)]; fi = [(i*8+j, i*8+8+j, i*8+8+(j+1) % 8, i*8+(j+1) % 8) for i in range(5) for j in range(8)]
    for i in range(34):
        z = -(i/34)**.8*.062; r = .017*(1-(i/34))**.6; a = i*2.4; P.piu(np.array(ico)*.0062*R.uniform(.9, 1.1)+(math.cos(a)*r, math.sin(a)*r, z-.01), fi)
    P.tubo([(0, 0, .012), (0, 0, -.01)], [.001, .001], 5); mu = tinta('uva', (.05, .010, .055), .34, coat=.25); T['uva'] = P.fine('uva', mu, dove=C)
    return T
def vaso(forma, lx, ly, h, m, x=0, y=0, z=0, rz=0, piedi=True, dove=None, smusso=.35):
    """ritorna quota del terriccio. forma: ovale | rett | tondo | alto | lastra"""
    n = 72; P = Pezzi(); a = np.linspace(0, 2*math.pi, n, endpoint=False)
    def giro(k, zz):
        e = {'ovale': 1., 'tondo': 1., 'alto': .55, 'rett': .22, 'lastra': .9}[forma]; c, s = np.cos(a), np.sin(a); X = np.sign(c)*abs(c)**e*lx/2*k; Y = np.sign(s)*abs(s)**e*ly/2*k
        if forma == 'lastra': j = np.array([1+.10*rn((math.cos(q)*1.6, math.sin(q)*1.6, 3.)) for q in a]); X, Y = X*j, Y*j
        return np.c_[X, Y, np.full(n, zz)]
    pf = [(.84, .10), (.88, .16), (.93, .5), (.97, .84), (1.05, .87), (1.06, .93), (1.05, 1.), (.97, 1.), (.95, .96), (.93, .82)] if forma != 'lastra' else [(.9, .0), (1., .3), (1.01, .7), (.97, 1.), (.9, .98), (.86, .9)]
    if forma == 'alto': pf = [(.78, .03), (.82, .06), (.9, .5), (.97, .9), (1.07, .92), (1.08, .97), (1.07, 1.), (.97, 1.), (.95, .97), (.92, .9)]
    g = [giro(k, zz*h) for k, zz in pf]; f = [tuple(reversed(range(n)))]+[(i*n+j, i*n+(j+1) % n, i*n+n+(j+1) % n, i*n+n+j) for i in range(len(g)-1) for j in range(n)]; P.piu(np.vstack(g), f)
    if piedi and forma != 'lastra':
        for sx in (-1, 1):
            for sy in (-1, 1): P.asse((lx*.16, ly*.16, h*.14), (sx*lx*.29, sy*ly*.27, h*.07))
    o = P.fine('vaso', m, dove=dove); o.location = (x, y, z); o.rotation_euler.z = rz; return h*(.86 if forma != 'lastra' else .95)
def terra(lx, ly, z0, dove, seme=0, cop='muschio', gobba=.02):
    """monticello di muschio con ciuffetti veri"""
    n = 40; v = []; f = []
    for i in range(n+1):
        r = i/n
        for j in range(64):
            a = j/64*2*math.pi; x, y = math.cos(a)*lx/2*r, math.sin(a)*ly/2*r; v.append((x, y, z0+gobba*(1-r*r)+.006*rn((x+seme, y, 0), 22)*(1-r**6)))
    f = [(i*64+j, i*64+(j+1) % 64, i*64+64+(j+1) % 64, i*64+64+j) for i in range(n) for j in range(64)]
    m = pbr('mossy_rock', 2.2, (.75, .95, .5), box=True, muschio=1.3) if cop == 'muschio' else pbr('farm_soil', 4, box=True); return obj('terra', v, f, m, dove=dove)
def radi_da(pad):
    return pad
class Albero:
    def __init__(s, nome, seme, scorza, dove): s.nome = nome; s.R = random.Random(seme); s.np = np.random.RandomState(seme); s.seme = seme; s.m = scorza; s.c = dove; s.rami = Pezzi(); s.fg = {}
    def tronco(s, P, r0, r1, lobi=6, flare=1.0, nodi=.10, uvs=(2, 9), conico=.8, secco=None, lati=44):
        n = 200; P = [np.array(P[0], float)-(0, 0, r0*1.0)]+[np.array(p, float) for p in P]; s.T = catmull(P, n); t = np.linspace(0, 1, n); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.T, axis=0), axis=1))]); s.r = r1+(r0-r1)*(1-t)**conico; F = flare*.8*np.exp(-np.maximum(0, L_-r0*.6)/(r0*1.0)); f0 = s.R.random()*6
        def sag(i, a):
            p = (math.cos(a)*1.1+s.seme, math.sin(a)*1.1, L_[i]/max(r0, .01)*.55); v = 1+nodi*2.0*rn(p)+nodi*.9*rn(p, 3.1); q = .5+.5*math.cos(a*lobi+f0+1.4*rn((s.seme, a, 0)))
            v *= 1+F[i]*(.25+1.15*q**1.6)
            return v
        s.rag = s.r*(1+F*.3); v, f, uv = tubo(s.T, s.r, lati, uvs, sag); n0 = lati; o = Pezzi(); o.piu(v, f, uv); s.o = o.fine(s.nome+'_tronco', s.m, dove=s.c)
        if secco:   # vena di legno morto (shari)
            at = s.o.data.attributes.new('secco', 'FLOAT', 'POINT'); w = []
            for i in range(n):
                for j in range(lati): a = j/lati*2*math.pi; w.append(max(0, min(1, (math.cos(a-secco[0]-2.6*t[i])-secco[1]+.35*rn((a, t[i]*9, 2)))*5)))
            at.data.foreach_set('value', w)
        # radici che entrano nel muschio
        for k in range(lobi):
            a = k*2*math.pi/lobi+s.R.uniform(-.3, .3); l = r0*s.R.uniform(2.0, 3.3); b = np.array(P[1]); d = np.array([math.cos(a), math.sin(a), 0]); w = np.array([-d[1], d[0], 0])*s.R.uniform(-.3, .3)*l
            s.rami.tubo(catmull([b+d*r0*.3+(0, 0, r0*.95), b+d*r0*1.05+(0, 0, r0*.42), b+d*l*.65+w*.5+(0, 0, r0*.12), b+d*l+w+(0, 0, -r0*.45)], 14), np.linspace(r0*.36, r0*.10, 14), 9, uvs)
        return s
    def a(s, t): i = min(len(s.T)-1, int(t*(len(s.T)-1))); return s.T[i], s.r[i]
    def palco(s, t, c, dim, tipo, n=150, sc=1., r=None, altri=(), giu=.25, piatto=.55):
        """un palco di fogliame in c (relativo al tronco in t se rel) alimentato da un ramo"""
        p0, r0 = s.a(t); c = np.array(c, float); dim = np.array(dim, float); d = c-p0; l = np.linalg.norm(d); r = r or min(r0*.62, .010+l*.045); w = s.np.normal(0, 1, 3)*l*.09
        if l > .02:
            C = catmull([p0, p0+d*.3+(0, 0, -l*giu*.35)+w*.6, p0+d*.68+(0, 0, -l*giu*.3)-w*.5, c+(0, 0, -dim[2]*.45)], 26)
            s.rami.tubo(C, np.linspace(r, r*.38, 26)*(1+.16*np.array([rn((i*.37, s.seme, l)) for i in range(26)])), 10, (1, 9)); nod = [*C[10:]]; rad = [r*.45]*16
        else: nod = [p0]; rad = [r0*.6]
        # punti su una cupola schiacciata, bordo irregolare
        u = s.np.uniform(0, 1, n)**.55; a = s.np.uniform(0, 2*math.pi, n); k = np.array([1+.5*rn((math.cos(q)*1.7+c[0]*9, math.sin(q)*1.7, c[2]*9+s.seme)) for q in a]); z = np.sqrt(np.maximum(0, 1-u*u))
        P = np.c_[np.cos(a)*u*k*dim[0], np.sin(a)*u*k*dim[1], (z-.35)*dim[2]*(.75+.35*s.np.uniform(0, 1, n))]; P[:, 2] += .38*dim[2]*np.array([rn(p*20) for p in P]); P += c
        o = np.argsort(np.linalg.norm(P-nod[-1], axis=1)); Q = [np.array(x) for x in nod]
        for i in o:
            q = np.array(Q); dd = np.linalg.norm(q-P[i], axis=1)+np.maximum(0, q[:, 2]-P[i][2])*1.5; j = int(np.argmin(dd)); b = q[j]; e = P[i]-b; le = np.linalg.norm(e); mm = b+e*.5+s.np.normal(0, 1, 3)*le*.13+(0, 0, -le*.08); rr = max(.0007, min(r*.3, .0007+le*.028))
            s.rami.tubo([b, mm, P[i]], [rr*1.35, rr, rr*.6], 4); Q += [mm, P[i]]
        N = (P-c)/dim*(1, 1, 1.0)+(0, 0, piatto*2); N /= np.linalg.norm(N, axis=1)[:, None]; S = sc*s.np.uniform(.75, 1.2, n); s.fg.setdefault(tipo, []).append((P, N, S))
        for tp, quota, sc2, dz, giuv in altri:
            m = s.np.rand(n) < quota; s.fg.setdefault(tp, []).append((P[m]+N[m]*dz, (np.tile((0, 0, 1.), (m.sum(), 1)) if giuv else N[m]), sc2*s.np.uniform(.8, 1.2, m.sum())))
        return s
    def fine(s, T):
        s.rami.fine(s.nome+'_rami', s.m2 if hasattr(s, 'm2') else s.m, dove=s.c); np.random.seed(s.seme)
        for k, L in s.fg.items(): semina(s.nome+'_'+k, T[k], np.vstack([x[0] for x in L]), np.vstack([x[1] for x in L]), np.concatenate([x[2] for x in L]), dove=s.c)
def scorza_secca():
    """corteccia di ginepro + vena di legno sbiancato"""
    m = pbr('japanese_cedar_bark', 1, (.95, .72, .58), bump=.9).copy(); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; a = nodo(m, 'ShaderNodeAttribute'); a.attribute_name = 'secco'
    mx = nodo(m, 'ShaderNodeMix', data_type='RGBA'); L.new(a.outputs['Fac'], mx.inputs[0]); L.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); t = nodo(m, 'ShaderNodeTexImage'); t.image = img(f'{A}/tex/rough_wood_c.jpg'); u = nodo(m, 'ShaderNodeTexCoord'); L.new(u.outputs['UV'], t.inputs[0])
    h = nodo(m, 'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .22; h.inputs['Value'].default_value = 2.1; L.new(t.outputs[0], h.inputs['Color']); L.new(h.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); return m
def roccia(nome, dim, seme, m, dove, liv=5, forza=.35, freq=1.6):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=liv, radius=1)
    for v in bm.verts:
        p = v.co.copy(); q = p*freq+V((seme, seme*.7, 0)); k = 1+forza*noise.noise(q)+forza*.5*abs(noise.noise(q*2.3))+forza*.22*noise.noise(q*6)+forza*.08*noise.noise(q*17); v.co = V((p.x*dim[0]*k, p.y*dim[1]*k, p.z*dim[2]*k))
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(m); o = D.objects.new(nome, me); dove.objects.link(o); return o
def tutti(T):
    """sette raccolte, ciascuna con un bonsai nell'origine (piano del vaso a z=0)"""
    R = {}; prima = base.COL[0]
    def nuovo(n): c = coll('b_'+n, True); R[n] = c; return c
    PI = pbr('knotted_pine_bark', 1, bump=1.); AC = pbr('trident_maple_bark', 1, (1, .95, .9), bump=.7); ZE = pbr('japanese_zelkova_bark', 1, bump=.7); AZ = pbr('chinese' if 0 else 'japanese_zelkova_bark', 1, (.85, .62, .5), bump=.8); VI = pbr('japanese_cedar_bark', 1, (.8, .62, .5), bump=1.); GI = scorza_secca()
    # 1. Sol y Mar: pino nero spinto dal vento del mare
    c = nuovo('sol'); z = vaso('ovale', .50, .34, .085, tinta('gres', (.10, .060, .040), .62, bump=.35, scala=90), dove=c); terra(.45, .29, z, c, 1)
    a = Albero('sol', 11, PI, c); a.tronco([(-.13, 0, z), (-.085, .01, z+.10), (-.005, -.015, z+.19), (.10, .01, z+.27), (.21, 0, z+.345), (.33, .01, z+.40)], .036, .008, 7, 1., .13)
    for t, p, d, n in ((.36, (.20, -.09, z+.185), (.10, .065, .035), 80), (.52, (.30, .07, z+.255), (.115, .07, .038), 90), (.66, (.40, -.045, z+.325), (.12, .075, .04), 95), (.82, (.46, .05, z+.41), (.11, .07, .036), 85), (.98, (.36, 0, z+.47), (.12, .085, .045), 100), (.62, (.17, .07, z+.38), (.085, .06, .035), 65)): a.palco(t, p, d, 'pino', n)
    a.fine(T)
    # 2. Alusonic: ginepro col legno vivo e quello d'argento, vaso in alluminio spazzolato
    c = nuovo('alu'); z = vaso('rett', .46, .31, .095, tinta('alluminio', (.80, .81, .83), .30, 1), dove=c); terra(.40, .26, z, c, 2)
    a = Albero('alu', 5, GI, c); a.m2 = pbr('japanese_cedar_bark', 1, (.95, .72, .58), bump=.9)
    a.tronco([(.03, 0, z), (.075, .02, z+.09), (.02, -.03, z+.18), (-.065, 0, z+.25), (-.03, .03, z+.34), (.05, .01, z+.42), (.055, 0, z+.50)], .044, .010, 6, .9, .16, secco=(-1.9, .25))
    for t, p, d, n in ((.36, (-.20, -.05, z+.20), (.105, .08, .045), 210), (.46, (.20, -.04, z+.27), (.115, .085, .045), 230), (.60, (-.21, .05, z+.34), (.095, .08, .04), 180), (.72, (.03, .15, z+.36), (.10, .08, .045), 170), (.80, (.17, .02, z+.43), (.09, .08, .04), 170), (.88, (-.085, -.02, z+.47), (.085, .075, .04), 160), (.99, (.045, 0, z+.56), (.10, .085, .055), 220)): a.palco(t, p, d, 'ginepro', n, 1.05)
    P = Pezzi(); J = a.a
    for t, d in ((.30, (-.12, -.09, .07)), (.55, (.10, -.12, .05)), (.93, (-.05, -.05, .16)), (.97, (.09, -.04, .14))):
        p, r = J(t); q = np.array(d); P.tubo(catmull([p, p+q*.4+(0, 0, .012), p+q*.75-(.01, 0, 0), p+q], 12), np.linspace(r*.42, .0012, 12), 7, (1, 8))
    P.fine('jin', pbr('rough_wood', 1, (2.0, 1.95, 1.85), sat=.2, bump=.8), dove=c); a.fine(T)
    # 3. Torre San Bartolo: aggrappato a una torre di roccia
    c = nuovo('torre'); z = vaso('lastra', .52, .36, .030, pbr('japanese_stone_wall', 2, (.55, .55, .58), box=True), dove=c); terra(.44, .29, z-.004, c, 3, gobba=.012)
    RO = pbr('mossy_rock', 2.4, (1.05, 1., .92), box=True, bump=.9, muschio=.55, sat=.7); r = roccia('rupe', (.095, .080, .27), 4.2, RO, c, 6, .42, 1.7); r.location = (-.02, 0, .21); r.rotation_euler = (0, .06, .5)
    r = roccia('rupe2', (.085, .07, .10), 9.1, RO, c, 5, .42); r.location = (.115, -.03, .07)
    a = Albero('torre', 21, PI, c); a.tronco([(-.02, -.02, .455), (.02, -.03, .52), (.01, 0, .59), (-.035, .01, .65), (-.02, 0, .73)], .026, .007, 6, .9, .14)
    for k, (x, y) in enumerate(((.05, -.075), (-.075, -.06), (-.09, .03), (.075, .01), (-.01, -.088))): a.rami.tubo(catmull([(-.02+x*.2, -.02+y*.2, .47), (-.02+x*.8, y*.8, .43), (-.02+x*1.25, y*1.12, .34), (-.02+x*1.32, y*1.2, .24), (-.02+x*1.3, y*1.15, .12)], 30), np.linspace(.0085, .003, 30), 8, (1, 9))
    for t, p, d, n in ((.42, (.15, -.03, .545), (.10, .07, .036), 85), (.55, (-.155, -.02, .60), (.095, .07, .034), 80), (.72, (.10, .03, .665), (.08, .065, .032), 65), (.8, (-.03, .09, .665), (.08, .06, .03), 50), (.98, (-.02, 0, .765), (.09, .08, .045), 95)): a.palco(t, p, d, 'pino', n, .85)
    a.fine(T); b = Albero('torre_b', 8, ZE, c); b.tronco([(.13, -.03, .15), (.155, -.045, .20), (.15, -.04, .26)], .010, .003, 5, .6, .1); b.palco(.6, (.195, -.05, .245), (.05, .045, .025), 'zelkova', 45, .8); b.palco(.98, (.15, -.04, .285), (.055, .05, .03), 'zelkova', 55, .8); b.fine(T)
    # 4. Sommelier.click: una vite vecchia con i suoi grappoli
    c = nuovo('som'); z = vaso('tondo', .36, .36, .13, tinta('bordeaux', (.115, .010, .020), .22, coat=1.), dove=c); terra(.32, .32, z, c, 4)
    a = Albero('som', 33, VI, c); a.tronco([(-.03, 0, z), (.02, .015, z+.08), (-.045, -.01, z+.17), (-.01, .02, z+.26), (.065, .0, z+.34), (.05, 0, z+.42)], .038, .013, 5, .8, .24)
    U = lambda q: (('uva', q, 1.05, -.035, True),)
    for t, p, d, n in ((.52, (-.20, -.05, z+.33), (.13, .10, .06), 62), (.66, (.22, -.03, z+.36), (.13, .10, .06), 66), (.80, (.0, .14, z+.42), (.12, .09, .06), 50), (.86, (-.10, -.04, z+.47), (.13, .11, .065), 66), (.98, (.10, 0, z+.50), (.14, .12, .075), 80)): a.palco(t, p, d, 'vite', n, 1.0, altri=U(.0))
    a.fine(T)
    pu = np.array([(-.225, -.105, z+.285), (-.13, -.125, z+.30), (.18, -.115, z+.30), (.285, -.075, z+.31), (.055, -.12, z+.385), (-.03, -.13, z+.405), (.02, .1, z+.35)]); semina('som_uva', T['uva'], pu, np.tile((0, 0, 1.), (len(pu), 1)), np.array([1.25, 1.05, 1.3, 1.0, 1.1, .9, 1.]), dove=c)
    # 5. Borgo Germoglio: un boschetto di aceri giovani
    c = nuovo('borgo'); z = vaso('lastra', .74, .44, .034, pbr('japanese_stone_wall', 2, (.42, .42, .44), box=True), dove=c); terra(.66, .38, z-.004, c, 5, gobba=.045)
    for k, (x, y, h, r) in enumerate(((-.03, .0, .52, .021), (.10, -.03, .45, .016), (-.15, .03, .43, .016), (.20, .03, .37, .012), (-.24, -.02, .33, .011), (.03, .09, .42, .013), (-.09, -.09, .31, .010), (.27, -.05, .26, .008), (-.18, .10, .33, .010), (.14, .09, .34, .010), (-.30, .05, .22, .007))):
        a = Albero(f'borgo{k}', 40+k, AC, c); s = 1 if x > 0 else -1; q = z+.045*(1-(x/.33)**2*.8)-.006; a.tronco([(x, y, q), (x*1.03+.004*s, y, q+h*.3), (x*1.10-.004*s, y*1.05, q+h*.6), (x*1.2, y*1.1, q+h*.92)], r, r*.25, 5, .7, .07, (1, 9), lati=20)
        for j, t in enumerate((.55, .68, .8, .97)): w = (j*2.4+k); l = h*(.17-.03*j)*(t < .95); a.palco(t, (x*1.15+math.cos(w)*l*1.2, y*1.08+math.sin(w)*l, q+h*(t+.02)), (h*.17, h*.15, h*.075), 'acero', int(26+h*70), .85, giu=-.3)
        a.fine(T)
    # 6. Pan di Zenzero: azalea in fiore, fitta come una glassa
    c = nuovo('zen'); z = vaso('ovale', .44, .32, .10, tinta('crema', (.72, .60, .42), .28, coat=.8), dove=c); terra(.40, .28, z, c, 6)
    a = Albero('zen', 52, AZ, c); a.tronco([(0, 0, z), (-.03, .01, z+.08), (.02, 0, z+.17), (.03, .01, z+.25), (.0, 0, z+.33), (.005, 0, z+.40)], .052, .012, 8, 1.2, .14)
    F = lambda q: (('fiore', q, .80, .013, False),)
    for t, p, d, n in ((.38, (-.18, -.05, z+.175), (.12, .095, .055), 200), (.44, (.185, -.05, z+.20), (.125, .095, .055), 210), (.58, (-.165, .05, z+.29), (.105, .09, .05), 170), (.62, (.0, -.13, z+.265), (.10, .07, .045), 150), (.68, (.16, .05, z+.315), (.10, .09, .05), 170), (.76, (.02, .14, z+.31), (.12, .09, .055), 150), (.98, (.0, -.01, z+.415), (.145, .125, .08), 300)): a.palco(t, p, d, 'azalea', n, 1.0, altri=F(.5))
    a.fine(T)
    # 7. Hotel Adlon: la cascata, dal vaso alto color turchese
    c = nuovo('adl'); z = vaso('alto', .23, .23, .30, tinta('turchese', (.010, .21, .22), .16, coat=1.), dove=c); terra(.19, .19, z, c, 7)
    a = Albero('adl', 64, PI, c); a.tronco([(-.03, 0, z), (-.015, -.01, z+.08), (.06, -.02, z+.13), (.15, -.03, z+.07), (.20, -.03, z-.04), (.255, -.02, z-.14), (.30, -.01, z-.235)], .033, .007, 6, .9, .14)
    for t, p, d, n in ((.28, (-.10, .02, z+.155), (.10, .08, .04), 90), (.34, (.03, .0, z+.225), (.115, .09, .05), 115), (.5, (.10, -.11, z+.10), (.085, .06, .032), 62), (.6, (.27, .03, z+.045), (.09, .07, .034), 72), (.74, (.17, -.10, z-.085), (.075, .055, .03), 52), (.8, (.34, .02, z-.085), (.085, .065, .032), 66), (.99, (.33, -.01, z-.24), (.095, .07, .036), 80)): a.palco(t, p, d, 'pino', n, .9)
    a.fine(T); base.COL[0] = prima; return R
def posa(c, loc, rz=0, sc=1., nome='i'):
    o = D.objects.new(nome, None); o.instance_type = 'COLLECTION'; o.instance_collection = c; o.location = loc; o.rotation_euler.z = rz; o.scale = (sc,)*3; (base.COL[0] or bpy.context.scene.collection).objects.link(o); return o
