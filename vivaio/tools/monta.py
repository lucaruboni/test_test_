# monta.py ESPOSTI USCITA : sviluppa i fotogrammi, calcola i titoli dentro la scena e scrive dati.js + p/
import json, os, sys, subprocess, glob, re
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); IN, OUT = sys.argv[1:3]; SC = ['cancello', 'viale', 'laghetto', 'bottega']; os.makedirs(OUT+'/p', exist_ok=True)
# titolo: scena, fotogrammi, dissolvenze, y del piano, altezza sullo schermo (-1..1), colore, righe (verticale / orizzontale) x (it, en)
TIT = [dict(s='cancello', k=[0, 9], f=[-2, -1, 3.0, 4.7], y=-4.2, ny=.33, c='#1e2a66', v=[['LUCA', 'RUBONI']]*2, o=[['LUCA RUBONI']]*2)]
CA = {}; pr = {}; TI = []; ok = {}
for s in SC:
    if not os.path.exists(f'{IN}/{s}.json'): continue
    J = json.load(open(f'{IN}/{s}.json')); n = len(J); ok[s] = [i for i in range(n) if os.path.exists(f'{IN}/{s}{i:02d}.exr')]
    CA[s] = J
    if len(ok[s]) < n: print('provvisorio', s, len(ok[s]), 'su', n)
for t in TIT:
    J = CA[t['s']]; K = []
    for i in range(t['k'][0], t['k'][1]+1):
        m = np.array(J[i][:12]).reshape(3, 4); f = J[i][12]/18; R = m[:, :3]; c = m[:, 3]; ny = t['ny']
        d = R@np.array([0, ny/f, -1]); s = (t['y']-c[1])/d[1]; s = max(s, 1.2); p = c+d*s
        r = R[:, 0].copy(); r[2] = 0; r /= np.linalg.norm(r); pr.setdefault(t['s'], {})[str(i)] = round(float(s), 3)
        K.append([round(float(x), 4) for x in [*p, *r, 0, 0, 1, 2*s/f]])
    TI.append(dict(s=t['s'], k=t['k'], f=t['f'], v=t['v'], o=t['o'], c=t['c'], K=K))
json.dump(pr, open(IN+'/titoli.json', 'w'))
V = [subprocess.Popen([sys.executable, QUI+'/sviluppa.py', IN, OUT+'/p', s]) for s in CA]
if any(v.wait() for v in V): sys.exit('sviluppo non riuscito')
# ritratti dei sette alberi per le schede
from PIL import Image
os.makedirs(OUT+'/img', exist_ok=True)
for n, k in enumerate(['sol', 'alu', 'torre', 'som', 'borgo', 'zen', 'adl']):
    p = f'{OUT}/p/viale{4+8*n}.webp'
    if os.path.exists(p): a = Image.open(p); w = a.width; a.crop((0, int(w*.13), w, int(w*.13)+int(w*.625))).save(f'{OUT}/img/{k}.webp', quality=82, method=6)
LATO = json.load(open(IN+'/lato.json')) if os.path.exists(IN+'/lato.json') else [0]*59
for s in CA:  # fotogrammi mancanti (solo nelle prove): si rinumerano quelli presenti
    n = len(CA[s])
    if len(ok[s]) == n: continue
    for a, i in enumerate(ok[s]): os.replace(f'{OUT}/p/{s}{i}.webp', f'{OUT}/p/{s}{a}.webp')
    g = json.load(open(f'{OUT}/p/{s}.json')); json.dump([x for x in g if x], open(f'{OUT}/p/{s}.json', 'w'))
    if s == 'viale': LATO = [LATO[i] for i in ok[s]]
    for t in TI:
        if t['s'] == s: q = [i for i in ok[s] if i <= t['k'][1]]; t['K'] = [t['K'][i] for i in q]; t['f'] = [x*len(ok[s])/n if x > 0 else x for x in t['f']]; t['k'] = [0, len(q)-1]
    CA[s] = [CA[s][i] for i in ok[s]]
j = lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False)
CA = {s: [[round(x, 5) for x in r] for r in L] for s, L in CA.items()}
open(OUT+'/dati.js', 'w').write(f'const CA={j(CA)},TI={j(TI)},LATO={j(LATO)};\n')
print({s: len(v) for s, v in CA.items()}, sum(os.path.getsize(f) for f in glob.glob(OUT+'/p/*'))//1024, 'KB')
