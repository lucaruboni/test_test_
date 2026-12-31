"""sviluppa.py CARTELLA_EXR USCITA [scene..]: foschia dalla profondita', colore AgX, webp, profondita' e maschere"""
import sys, glob, json, os, base64, io, numpy as np, OpenEXR; from PIL import Image, ImageFilter
I, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); GR = 128
# foschia: densita', colore, colore verso il sole, direzione sole, inizio; esposizione; contrasto, saturazione
FO = dict(cancello=(.040, (.62, .70, .72), (2.3, 1.5, .85), (-.36, 1, .34), 4, 1.5, 1.02, 1.28), viale=(.013, (.70, .80, .82), (1.3, 1.1, .85), (-.62, -.42, .80), 4, 1.62, 1.0, 1.30), laghetto=(.012, (.78, .66, .52), (1.7, 1.02, .52), (-.75, -.55, .5), 4, 1.7, 1.0, 1.30), bottega=(.020, (.05, .085, .16), (.05, .085, .16), (0, 1, 0), 3, 1.35, 1.12, 1.0))
def agx(c, con, sat):
    M = np.array([[.842479062253094, .0784335999999992, .0792237451477643], [.0423282422610123, .878468636469772, .0791661274605434], [.0423756549057051, .0784336, .879142973793104]]); c = np.maximum(c@M.T, 1e-10); c = np.clip((np.log2(c)+12.47393)/16.5, 0, 1); a = c*c; b = a*a
    c = 15.5*b*a-40.14*b*c+31.96*b-6.868*a*c+.4298*a+.1191*c-.00232; l = (c@np.array([.2126, .7152, .0722]))[..., None]; c = np.maximum(c, 0)**(con); c = l**con+(c-l**con)*sat
    N = np.array([[1.19687900512017, -.0980208811401368, -.0990297440797205], [-.0528968517574562, 1.15190312990417, -.0989611768448433], [-.0529716355144438, -.0980434501171241, 1.15107367264116]]); c = np.clip(c@N.T, 0, 1); return np.clip(c+(np.array([.030, .012, -.022])*l-np.array([.004, .0, -.008])*(1-l))*(1-l*l), 0, 1)
def leggi(p):
    ch = {f'{k}.{c}': v for k, q in enumerate(OpenEXR.File(p, separate_channels=True).parts) for c, v in q.channels.items()}; col = {}; z = None
    for k, v in ch.items():
        if 'Combined' in k and k[-2:] in ('.R', '.G', '.B'): col[k[-1]] = v.pixels
        if 'Depth' in k or k.split('.', 1)[1] in ('Z', 'V'): z = v.pixels
    if not col: col = {k[-1]: v.pixels for k, v in ch.items() if k.split('.', 1)[1] in 'RGB'}
    return np.maximum(0, np.nan_to_num(np.stack([col[q] for q in 'RGB'], -1).astype(np.float32), posinf=50)), z.astype(np.float32)
def sfoca(a):
    k = (.06, .24, .4, .24, .06)
    for x in (0, 1): a = sum(w*np.roll(a, i-2, x) for i, w in enumerate(k))
    return a
def fai(p, m):
    s = os.path.basename(p)[:-6]; c, z = leggi(p); n = c.shape[0]; d, a, b, so, z0, ev, con, sat = FO[s]; f = m[12]/18
    y, x = np.mgrid[0:n, 0:n]; R = np.stack([((x+.5)/n*2-1)/f, (1-(y+.5)/n*2)/f, -np.ones((n, n))], -1); di = R@np.array([m[0:3], m[4:7], m[8:11]]).T; le = np.linalg.norm(di, axis=-1); di /= le[..., None]; so = np.array(so)/np.linalg.norm(so); k = np.clip(di@so, 0, 1)
    zz = np.minimum(z*le, 90); alt = np.exp(-np.maximum(0, m[11]+di[..., 2]*zz*.5)*.10); q = 1-np.exp(-np.maximum(0, zz-z0)*d*alt); q = np.asarray(Image.fromarray(q.astype(np.float32)).filter(ImageFilter.GaussianBlur(.9)) if 0 else sfoca(q)); g = (k**6)[..., None]; fo = np.array(a)*(1-g)+np.array(b)*g; c = c*(1-q[..., None])+fo*q[..., None]
    # alone attorno alle luci
    L = Image.fromarray((np.clip(c-1.2, 0, 4)/4*255).astype(np.uint8)); L = sum(np.asarray(L.filter(ImageFilter.GaussianBlur(n*r)), np.float32)/255*4*w for r, w in ((.008, .20), (.03, .12), (.08, .07))); c = agx((c+L)*ev, con, sat); return s, c, z
def griglia(z):
    """1/z su 129x129: prende il piu' vicino attorno al nodo, cosi' i bordi del primo piano restano interi"""
    n = z.shape[0]; q = 1/np.maximum(z, .25); r = max(1, int(n/GR*.5)); o = np.empty((GR+1, GR+1), np.float32)
    for j in range(GR+1):
        for i in range(GR+1):
            y, x = min(n-1, int(j*n/GR)), min(n-1, int(i*n/GR)); w = q[max(0, y-r):y+r+1, max(0, x-r):x+r+1]; o[j, i] = np.percentile(w, 80)
    return o
if __name__ == '__main__':
    qual = int(os.environ.get('Q', 80))
    for s in sys.argv[3:]:
        J = json.load(open(f'{I}/{s}.json')); T = json.load(open(f'{I}/titoli.json')) if os.path.exists(f'{I}/titoli.json') else {}; G = []
        for i, m in enumerate(J):
            p = f'{I}/{s}{i:02d}.exr'
            if not os.path.exists(p): G.append(None); continue
            _, c, z = fai(p, m); Image.fromarray((c*255+.5).astype(np.uint8)).save(f'{O}/{s}{i}.webp', quality=qual, method=5); g = griglia(z); u = (np.sqrt(np.clip(g, 0, 3.4)/3.4)*65535).astype('<u2'); G.append([base64.b64encode(u.tobytes()).decode()])
            t = T.get(s, {}).get(str(i))
            if t:   # maschera: cio' che sta davanti al piano del titolo
                q = Image.fromarray(((z < t)*255).astype(np.uint8)).resize((560, 560), Image.LANCZOS); b = io.BytesIO(); q.save(b, 'WEBP', quality=60); G[-1].append(base64.b64encode(b.getvalue()).decode())
        json.dump(G, open(f'{O}/{s}.json', 'w')); print(s, len(G))
