"""lightmap .npy -> webp (radice quadrata + scala) e ambienti .hdr orientati per three.js"""
import sys, json, numpy as np, cv2, os
from PIL import Image
from pyoidn.denoise import denoise
S, OUT = sys.argv[1], sys.argv[2]; meta = json.load(open(S+'/set.json')); meta['lm'] = {}
def den(a, fire):  # via le "lucciole" (mediana), poi rete neurale di OIDN addestrata sulle lightmap
    a = np.ascontiguousarray(a.astype(np.float32))
    if fire:
        m = np.dstack([cv2.medianBlur(a[..., i].copy(), 5) for i in range(3)]); bad = a.max(2) > m.max(2)*1.6+.004; a[bad] = m[bad]
    return np.maximum(denoise(a, filter_type='RTLightmap'), 0)
for l in ('lamp','mon','dawn'):
    for n in ('desk','wall','props','monitor'):
        f = f'{S}/{n}_{l}.npy'
        if not os.path.exists(f): print('manca', f); continue
        a = np.load(f)[::-1]; a = den(a, n in ('desk','wall'))
        sc = float(np.percentile(a, {'wall': 98.8, 'props': 99}.get(n, 99.95)))   # la lampada non deve mangiarsi la gamma delle pareti; a = a*np.minimum(1, sc/np.maximum(a.max(2, keepdims=True), 1e-6))   # taglio che conserva la tinta
        q = np.sqrt(np.clip(a/sc, 0, 1))
        q = q*255 + np.random.default_rng(1).random(q.shape)-.5+.0; Image.fromarray(np.clip(q+.5,0,255).astype(np.uint8)).save(f'{OUT}/{n}_{l}.webp', quality=93, method=6); meta['lm'][f'{n}_{l}'] = round(sc, 5)
    e = np.load(f'{S}/env_{l}.npy')[::-1].copy()
    if l == 'mon': m = cv2.dilate((e.min(2) > 1.3).astype(np.uint8), np.ones((5,5))); e[m > 0] = .01   # lo schermo è riflesso analiticamente
    e = np.roll(e, -e.shape[1]//4, 1); e = cv2.resize(e, (512,256), interpolation=cv2.INTER_AREA); e = np.minimum(e, 60)
    cv2.imwrite(f'{OUT}/env_{l}.hdr', e[..., ::-1].astype(np.float32))
# softbox da studio: due pannelli morbidi, usati quando arrivano i progetti
e = np.zeros((256,512,3), np.float32); u, v = np.meshgrid((np.arange(512)+.5)/512, (np.arange(256)+.5)/256)
az = (u-.75)*360; el = (.5-v)*180   # azimut 0 = dietro la camera (+Z)
def box(a, b, w, h, s, c):
    d = np.minimum((w/2-np.abs((az-a+180)%360-180))/s, (h/2-np.abs(el-b))/s); e[...] += np.clip(d, 0, 1)[..., None]*np.array(c)
box(40, 34, 74, 50, 16, (3.6,3.45,3.2)); box(-58, 14, 18, 90, 8, (3.4,3.7,4.2)); box(-14, 8, 34, 60, 24, (.9,.88,.85)); box(0, -28, 150, 12, 12, (.4,.36,.32))
cv2.imwrite(f'{OUT}/env_box.hdr', e[..., ::-1]); json.dump(meta, open(OUT+'/set.json','w'), ensure_ascii=False)
