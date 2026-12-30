import * as T from '../vendor/three.module.min.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { RGBELoader } from '../vendor/RGBELoader.js';
import { RectAreaLightUniformsLib } from '../vendor/RectAreaLightUniformsLib.js';
import { Post } from './post.js';
import { esterno } from './esterno.js';
import { mondi } from './mondi.js';
const LM = 'assets/lm/', TX = 'assets/tex/', SETS = ['lamp', 'mon', 'dawn'];
const lerp = (a, b, t) => a + (b - a) * t, sat = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = sat((x-a)/(b-a)); return x*x*(3-2*x); };

export async function crea(canvas, { low, onProgress }) {
  const r = new T.WebGLRenderer({ canvas, alpha: true, antialias: false, powerPreference: 'high-performance', premultipliedAlpha: true });
  r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.LinearSRGBColorSpace; r.setClearColor(0x000000, 1);
  r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.info.autoReset = true;
  RectAreaLightUniformsLib.init();
  let done = 0, tot = 0; const tick = p => { tot++; return p.then(x => { done++; onProgress(done/tot); return x; }); };
  const TL = new T.TextureLoader(), an = Math.min(8, r.capabilities.getMaxAnisotropy());
  const tex = (u, { srgb = false, rep = null, flip = true } = {}) => tick(TL.loadAsync(u)).then(t => { t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = an; t.flipY = flip; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; return t; });
  const S = { r, T }, scene = S.scene = new T.Scene(), cam = S.cam = new T.PerspectiveCamera(30, 1, .07, 900);

  // ---- caricamento
  const names = ['desk', 'wall', 'props', 'monitor'], lmP = {};
  for (const n of names) for (const l of SETS) lmP[n+l] = tex(`${LM}${n}_${l}.webp`, { flip: false });
  const tP = tick(new GLTFLoader().loadAsync(LM + 'titoli.glb')), gP = tick(new GLTFLoader().loadAsync(LM + 'set.glb')), mP = tick(fetch(LM + 'set.json').then(x => x.json()));
  const eP = ['lamp', 'mon', 'dawn', 'box'].map(l => tick(new RGBELoader().setDataType(T.HalfFloatType).loadAsync(`${LM}env_${l}.hdr`)));
  const dP = Promise.all(['desk', 'wall'].flatMap(n => ['c', 'n', 'r'].map(k => tex(`${TX}${n}_${k}.webp`, { srgb: k === 'c', rep: 1, flip: false }))));
  const [glb, meta, envs, dt] = await Promise.all([gP, mP, Promise.all(eP), dP]); const lm = {}; for (const k in lmP) lm[k] = await lmP[k];
  S.meta = meta; const tgl = await tP; S.fuori = await esterno({ scene, tex, glb: tgl });

  // ---- ambiente: 4 PMREM miscelati linearmente in un unico target (una sola lettura per pixel nei materiali)
  const pm = new T.PMREMGenerator(r), pmr = envs.map(e => { e.mapping = T.EquirectangularReflectionMapping; const t = pm.fromEquirectangular(e).texture; e.dispose(); return t; });
  const eW = pmr[0].image.width, eH = pmr[0].image.height, envRT = new T.WebGLRenderTarget(eW, eH, { type: T.HalfFloatType, depthBuffer: false, magFilter: T.LinearFilter, minFilter: T.LinearFilter, generateMipmaps: false });
  envRT.texture.mapping = T.CubeUVReflectionMapping; scene.environment = envRT.texture;
  const wv = [0, 1, 2, 3].map(() => new T.Vector3()), mixM = new T.ShaderMaterial({ depthTest: false, depthWrite: false, blending: T.NoBlending, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy,0.,1.); }',
    fragmentShader: 'varying vec2 v; uniform sampler2D a,b,c,d; uniform vec3 w[4]; void main(){ gl_FragColor = vec4(texture2D(a,v).rgb*w[0]+texture2D(b,v).rgb*w[1]+texture2D(c,v).rgb*w[2]+texture2D(d,v).rgb*w[3], 1.); }', uniforms: { a: { value: pmr[0] }, b: { value: pmr[1] }, c: { value: pmr[2] }, d: { value: pmr[3] }, w: { value: wv } } });
  const mixS = new T.Scene(); const mq = new T.Mesh(new T.PlaneGeometry(2, 2), mixM); mq.frustumCulled = false; mixS.add(mq); const mixC = new T.Camera();

  // ---- materiali "baked": irradianza da 3 lightmap sommate, riflesso analitico dello schermo, ombre di contatto
  const NB = 1, sh = S.sh = { wl: { value: new T.Vector3(1, 1, 1) }, wm: { value: new T.Vector3(1, 1, 1) }, wd: { value: new T.Vector3() }, scr: { value: new T.Color() }, rect: { value: new T.Vector4() }, blob: { value: Array.from({ length: NB }, () => new T.Vector4(0, 9, .1, 0)) } };
  function bake(m, n, occK = 1) {
    m = m.clone(); m.onBeforeCompile = s => {
      Object.assign(s.uniforms, sh); SETS.forEach((l, i) => { s.uniforms['lm'+i] = { value: lm[n+l] }; }); s.uniforms.ls = { value: new T.Vector3(...SETS.map(l => meta.lm[`${n}_${l}`] * Math.PI)) };
      s.vertexShader = s.vertexShader.replace('#include <uv_pars_vertex>', '#include <uv_pars_vertex>\nattribute vec2 uv1; varying vec2 vLm; varying vec3 vWp;').replace('#include <project_vertex>', '#include <project_vertex>\nvLm = uv1; vWp = (modelMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec2 vLm; varying vec3 vWp; uniform sampler2D lm0, lm1, lm2; uniform vec3 ls, wl, wm, wd, scr; uniform vec4 rect; uniform vec4 blob[${NB}];
        vec3 sq(sampler2D t){ vec3 x = texture2D(t, vLm, ${occK < 1 ? '3.' : '0.'}).rgb; return x*x; }
        vec3 schermo(vec3 P, vec3 R, float ro){ if(R.z > -.02) return vec3(0.); float t = (rect.w-P.z)/R.z; if(t < 0.) return vec3(0.); vec2 d = rect.xy - abs(P.xy+R.xy*t-vec2(0.,rect.z)); float k = ro*ro*t*2.2+.004; vec2 a = smoothstep(-k, k, d); return scr*a.x*a.y; }`)
      .replace('#include <lights_fragment_begin>', `vec3 geometryPosition = -vViewPosition; vec3 geometryNormal = normal; vec3 geometryViewDir = normalize(vViewPosition); vec3 geometryClearcoatNormal = vec3(0.);
        vec3 iblIrradiance = vec3(0.), irradiance = vec3(0.), radiance = vec3(0.), clearcoatRadiance = vec3(0.);`)
      .replace('#include <lights_fragment_maps>', `irradiance = sq(lm0)*ls.x*wl + sq(lm1)*ls.y*wm + sq(lm2)*ls.z*wd;
        float ct = 1.; for(int i=0;i<${NB};i++){ vec4 b = blob[i]; vec2 q = vWp.xz-b.xy; q.x = max(abs(q.x)-b.z*.75, 0.); q.y *= 1.25; ct *= 1.-b.w*exp(-dot(q,q)/(b.z*b.z*.30))*step(vWp.y,.004); } irradiance *= ct;
        iblIrradiance = irradiance; float lu = dot(irradiance, vec3(.3,.6,.1)), rf = dot(wl*.22+wm*.30+wd*1.1, vec3(.3,.6,.1)); float occ = clamp(lu/max(rf*${occK.toFixed(2)},1e-3), .04, 1.);
        radiance = getIBLRadiance(geometryViewDir, geometryNormal, material.roughness)*occ;
        vec3 Rw = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); radiance += schermo(vWp, Rw, material.roughness)*ct*${n === 'desk' ? '1.' : '.5'};`);
      s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight = min(outgoingLight, vec3(1.6)+totalEmissiveRadiance);\n#include <opaque_fragment>');
    }; m.customProgramCacheKey = () => 'bk' + n + occK; return m;
  }
  const std = o => new T.MeshStandardMaterial(o), [dc, dn, dr, wc, wn, wr] = dt;
  const M = {
    'desk/desk': { color: new T.Color(.70, .69, .67), roughness: .42 }, 'wall/floor': { map: dc, normalMap: dn, roughnessMap: dr, normalScale: new T.Vector2(.4, .4), roughness: .62, color: new T.Color(.30, .23, .19) },
    'wall/plaster': { map: wc, normalMap: wn, roughnessMap: wr, normalScale: new T.Vector2(.6, .6), color: new T.Color(.80, .78, .75) }, 'wall/ceil': { color: new T.Color(.72, .72, .71), roughness: .95 },
    alu: { color: new T.Color(.70, .71, .72), roughness: .28, metalness: 1 }, rub: { color: 0x050505, roughness: .8 }, blk: { color: 0x030303, roughness: .3 }, frame: { color: new T.Color(.03, .031, .035), roughness: .42 } };
  const root = glb.scene, caps = {}; root.updateMatrixWorld(true); const mon = S.mon = new T.Group();
  const cache = {}; for (const n of names) {
    const o = root.getObjectByName(n); const ms = []; o.traverse(x => x.isMesh && ms.push(x));
    for (const x of ms) { const nm = x.material.name; { const k = n + nm, mm = M[n+'/'+nm] || M[nm], base = mm ? std(mm) : x.material; if (base.map) base.map.anisotropy = an; x.material = cache[k] ||= bake(base, n, nm === 'alu' ? .7 : 1); if (nm.endsWith('_light')) { x.material.emissive = new T.Color(1, .70, .42); x.material.emissiveMap = null; S.bulb = x.material; } } }
    if (n === 'monitor') { mon.position.copy(o.position); o.position.set(0, 0, 0); mon.add(o); scene.add(mon); } else scene.add(o);
  }
  for (const c of [...root.children]) if (c.name.startsWith('cap_')) caps[c.name.slice(4)] = c.geometry;

  // ---- vetro dello schermo: alpha 0 = foro verso il DOM, rgb = solo il riflesso
  const sc = meta.screen, hole = new T.Mesh(new T.PlaneGeometry(sc.w, sc.h), new T.ShaderMaterial({ blending: T.NoBlending, uniforms: { k: { value: new T.Color() } }, vertexShader: 'varying vec3 p; varying vec2 u; void main(){ vec4 w = modelMatrix*vec4(position,1.); p = w.xyz; u = uv; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: 'varying vec3 p; varying vec2 u; uniform vec3 k; void main(){ vec3 V = normalize(cameraPosition-p); float f = .04+.96*pow(1.-max(V.z,0.),5.); vec3 R = reflect(-V, vec3(0.,0.,1.)); float w = smoothstep(.0,.25,R.x-.18)*smoothstep(.95,.5,R.x)*smoothstep(-.05,.35,R.y); gl_FragColor = vec4(k*f*(.06+w), 0.); }' }));
  hole.position.z = .0088; mon.add(hole); S.hole = hole; sh.rect.value.set(sc.w/2, sc.h/2, sc.z, -sc.y + .0088);
  S.portrait = p => { mon.rotation.z = p ? -Math.PI/2 : 0; sh.rect.value.set(p ? sc.h/2 : sc.w/2, p ? sc.w/2 : sc.h/2, sc.z, -sc.y + .0088); rl.width = p ? sc.h : sc.w; rl.height = p ? sc.w : sc.h; };

  // ---- luci per ciò che si muove (tasti, lastre), nelle stesse unità del baking
  const [lx, ly, lz] = meta.lamp, spot = new T.SpotLight(new T.Color(1, .72, .46), 1.1, 0, .9, .9, 2); spot.position.set(lx, lz, -ly); spot.target.position.set(0, 0, .1);
  const dir = new T.DirectionalLight(new T.Color(1, .66, .42), 0); dir.position.set(1.0, .42, -.95).multiplyScalar(1.4); dir.target.position.set(0, .1, .1);
  for (const [l, a] of [[spot, .0006], [dir, .0008]]) { l.castShadow = true; l.shadow.mapSize.set(low ? 1024 : 2048, low ? 1024 : 2048); l.shadow.bias = -a; l.shadow.normalBias = .0012; l.shadow.radius = 5; scene.add(l, l.target); }
  Object.assign(spot.shadow.camera, { near: .3, far: 3 }); Object.assign(dir.shadow.camera, { left: -.75, right: .75, top: .55, bottom: -.55, near: .5, far: 4 });
  const rl = new T.RectAreaLight(0xffffff, 1.6, sc.w, sc.h); rl.position.set(0, sc.z, -sc.y + .0088); rl.lookAt(0, sc.z, 5); scene.add(rl);

  // ---- tasti: istanze per larghezza, legende in atlante, occlusione nelle fessure
  const K = meta.keys, cell = 96, cols = 10, cv = document.createElement('canvas'); cv.width = cell*cols; cv.height = cell*Math.ceil(K.length/cols); const g = cv.getContext('2d'); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  K.forEach((k, i) => { const x = (i % cols + .5)*cell, y = (Math.floor(i/cols) + .5)*cell, w = k.l.split(' '); if (k.l.length === 1) { g.font = '500 34px Geist,sans-serif'; g.fillText(k.l, x, y); } else if (w.length === 2 && w[0].length === 1) { g.font = '500 23px Geist,sans-serif'; g.fillText(w[1], x, y-12); g.fillText(w[0], x, y+14); } else { g.font = '500 17px Geist,sans-serif'; g.fillText(k.l, x, y); } });
  const at = new T.CanvasTexture(cv); at.anisotropy = an; at.colorSpace = T.NoColorSpace;
  const capM = new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: .52, sheen: .25, sheenRoughness: .5, sheenColor: new T.Color(.5, .5, .55) }); capM.onBeforeCompile = s => {
    s.uniforms.at = { value: at }; s.uniforms.gr = { value: new T.Vector2(cols, Math.ceil(K.length/cols)) };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float kid; varying float vK, vY; varying vec2 vU;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK = kid; vY = position.y; vU = uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vK, vY; varying vec2 vU; uniform sampler2D at; uniform vec2 gr;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 q = vU; float leg = 0.; vec2 e = fwidth(q); if(q.x>.04&&q.x<.96&&q.y>.04&&q.y<.96&&vY>.0072){ float id = floor(vK+.5); vec2 c = vec2(mod(id,gr.x), floor(id/gr.x)); vec2 uvv = (c+q)/gr; uvv.y = 1.-uvv.y; leg = textureGrad(at, uvv, dFdx(vU)/gr, dFdy(vU)/gr).r; } diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.07,.07,.075), leg);`)
      .replace('#include <opaque_fragment>', 'outgoingLight *= mix(.06, 1., smoothstep(-.001,.0085,vY));\n#include <opaque_fragment>'); };
  const kb = new T.Group(); kb.position.set(0, meta.kb.z, -meta.kb.y); kb.rotation.x = meta.kb.tilt; scene.add(kb); S.keys = {}; const groups = {};
  K.forEach((k, i) => (groups[Math.round(k.w*100)] ||= []).push([k, i])); S.im = [];
  for (const w in groups) { const L = groups[w], geo = caps[w].clone(), im = new T.InstancedMesh(geo, capM, L.length); geo.setAttribute('kid', new T.InstancedBufferAttribute(new Float32Array(L.map(x => x[1])), 1)); im.castShadow = im.receiveShadow = true; im.frustumCulled = false;
    L.forEach(([k], j) => { im.setColorAt(j, k.c === 'Enter' || k.c === 'Escape' ? new T.Color(.64, .105, .014) : (k.c.length > 1 ? new T.Color(.46, .47, .48) : new T.Color(.72, .72, .73))); S.keys[k.c] = { im, j, x: k.x, z: -k.y, d: 0, cur: -1 }; }); kb.add(im); S.im.push(im); }
  const mx = new T.Matrix4(); S.press = (code, d) => { const k = S.keys[code]; if (!k || k.cur === d) return false; k.cur = d; mx.makeTranslation(k.x, -.0034*d, k.z); k.im.setMatrixAt(k.j, mx); k.im.instanceMatrix.needsUpdate = true; return true; };
  for (const c in S.keys) S.press(c, 0);

  // ---- lastre dei progetti
  function lastra(w, h, t, rad, bev) {
    const seg = 5, n = 10, rings = [], P = [], N = [], uv = [], ix = []; const rr = (ww, hh, r0) => { const o = []; [[1, 1, 0], [-1, 1, 90], [-1, -1, 180], [1, -1, 270]].forEach(([sx, sy, a0]) => { for (let i = 0; i <= n; i++) { const a = (a0+90*i/n)*Math.PI/180; o.push([sx*(ww/2-r0)+r0*Math.cos(a), sy*(hh/2-r0)+r0*Math.sin(a), Math.cos(a), Math.sin(a)]); } }); return o; };
    for (const side of [1, -1]) for (let i = 0; i <= seg; i++) { const a = Math.PI/2*(side > 0 ? i : seg-i)/seg; const c = Math.cos(a), s = Math.sin(a), I = bev*(1-s), z = side*(t/2-bev*(1-c)); rings.push(rr(w-2*I, h-2*I, Math.max(rad-I, 1e-4)).map(([x, y, nx, ny]) => [x, y, z, nx*s, ny*s, side*c])); }
    const m = rings[0].length; const put = ([x, y, z, a, b, c]) => { P.push(x, y, z); N.push(a, b, c); uv.push(x/w+.5, y/h+.5); };
    rings.forEach(q => q.forEach(put)); for (let i = 0; i < rings.length-1; i++) for (let j = 0; j < m; j++) { const a = i*m+j, b = i*m+(j+1)%m, c = a+m, d = b+m; ix.push(a, c, b, b, c, d); }
    for (const [k, s] of [[0, 1], [rings.length-1, -1]]) { const c = P.length/3; put([0, 0, s*t/2, 0, 0, s]); for (let j = 0; j < m; j++) { const a = k*m+j, b = k*m+(j+1)%m; s > 0 ? ix.push(c, a, b) : ix.push(c, b, a); } }
    const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(P, 3)); geo.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); geo.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); geo.setIndex(ix); return geo;
  }
  const W = .272, H = .17, defs = {
    'whatsapp-reservation-bot': { w: .150, h: .247, t: .0088, r: .021, b: .0026, shot: 'solymar-prenota-mobile', in: [.1405, .2375, .0165], m: { color: new T.Color(.085, .088, .095), roughness: .26, metalness: 1 } },
    alusonic: { w: W, h: H, t: .013, r: .010, b: .0016, map: 'alu', shot: 'alusonic-home-desktop', in: [.250, .1484, .004], m: { roughness: 1, metalness: 1, anisotropy: .85, color: new T.Color(.72, .73, .75) } },
    'torre-san-bartolo': { w: W, h: H, t: .026, r: .005, b: .0022, map: 'torre', m: { roughness: 1 }, ns: 1.3 },
    'sommelier-click': { w: W, h: H, t: .020, r: .020, b: .006, map: 'sommelier', m: { roughness: 1, clearcoat: .0, ior: 1.52 } },
    'borgo-germoglio': { w: W, h: H, t: .022, r: .012, b: .004, map: 'borgo', m: { roughness: 1, clearcoat: .18, clearcoatRoughness: .35 }, ns: 1.2 },
    'hotel-pandizenzero': { w: W, h: H, t: .024, r: .026, b: .009, map: 'zenzero', m: { roughness: 1, sheen: .35, sheenRoughness: .6, sheenColor: new T.Color(.9, .45, .2) }, ns: 1.4 },
    'hotel-adlon': { w: W, h: H, t: .008, r: .011, b: .0014, map: 'adlon', m: { roughness: 1, metalness: 1, anisotropy: .7 } } };
  const geoT = {}; tgl.scene.traverse(o => { if (o.isMesh) geoT[o.name.slice(2)] = o.geometry; });
  S.lastre = {}; S.mondi = await mondi({ tex, env: pmr[3], geo: geoT, lastra, rs, low, lastre: S.lastre }); S.carica = async () => { for (const [k, d] of Object.entries(defs)) {
    const m = new T.MeshPhysicalMaterial(d.m), u = { value: new T.Vector3(1, 1, 1) };
    if (d.map) { const [c, n, ro] = await Promise.all(['c', 'n', 'r'].map(q => tex(`${TX}${d.map}_${q}.webp`, { srgb: q === 'c' }))); m.map = c; m.normalMap = n; m.normalScale.setScalar(d.ns || 1); m.roughnessMap = ro; if (d.m.metalness) m.metalnessMap = ro; }
    m.onBeforeCompile = s => { s.uniforms.uK = u; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uK;').replace('#include <normal_fragment_maps>', d.map ? '#include <normal_fragment_maps>\nnormal = normalize(mix(nonPerturbedNormal, normal, uK.y));' : '#include <normal_fragment_maps>').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\ndiffuseColor.rgb = mix(vec3(.46,.44,.42), diffuseColor.rgb, uK.x); roughnessFactor = mix(.92, roughnessFactor, uK.y); metalnessFactor *= uK.z;').replace('#include <opaque_fragment>', 'outgoingLight = min(outgoingLight, vec3(1.8));\n#include <opaque_fragment>'); };
    m.customProgramCacheKey = () => 'lastra' + !!d.map;
    const o = new T.Group(), b = new T.Mesh(lastra(d.w, d.h, d.t, d.r, d.b), m); b.castShadow = b.receiveShadow = true; o.add(b);
    if (d.shot) { const s = await tex(`assets/shots/${d.shot}.webp`, { srgb: true }); const [iw, ih, ir] = d.in, sg = new T.ShapeGeometry(rs(iw, ih, ir), 8), p = sg.attributes.position, uvs = sg.attributes.uv; for (let i = 0; i < p.count; i++) uvs.setXY(i, p.getX(i)/iw+.5, p.getY(i)/ih+.5);
      const f = new T.Mesh(sg, new T.MeshPhysicalMaterial({ color: 0x050505, roughness: .12, emissive: 0xffffff, emissiveMap: s, emissiveIntensity: 0, clearcoat: 1, clearcoatRoughness: .02 })); f.position.z = d.t/2+.0004; o.add(f); o.userData.shot = f.material; }
    o.visible = false; o.userData.k = u.value; o.userData.d = d; S.mondi.scene.add(o); S.lastre[k] = o; if (S.wake) S.wake(); }
    // shader e texture dei mondi pronti prima che servano: nessuno scatto la prima volta che si arriva a un progetto
    await r.compileAsync(S.mondi.scene, S.mondi.cam).catch(() => {}); const viste = new Set(); S.mondi.scene.traverse(o => { const m = o.material; if (m) for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) if (m[k]) viste.add(m[k]); });
    for (const t of viste) { await new Promise(f => setTimeout(f, 30)); r.initTexture(t); } S.pronto = true; };
  function rs(w, h, q) { const s = new T.Shape(), x = w/2, y = h/2; s.moveTo(-x+q, -y); s.lineTo(x-q, -y); s.absarc(x-q, -y+q, q, -Math.PI/2, 0); s.lineTo(x, y-q); s.absarc(x-q, y-q, q, 0, Math.PI/2); s.lineTo(-x+q, y); s.absarc(-x+q, y-q, q, Math.PI/2, Math.PI); s.lineTo(-x, -y+q); s.absarc(-x+q, -y+q, q, Math.PI, Math.PI*1.5); return s; }

  // ---- mixer luci. L = {lamp, mon:Color, dawn, box, exp}
  S.post = new Post(r, low); let last = '';
  S.luce = L => {
    const key = [L.lamp, L.mon.r, L.mon.g, L.mon.b, L.dawn, L.box].map(x => x.toFixed(3)).join(); if (key === last) return; last = key; const c = L.mon;
    sh.wl.value.setScalar(L.lamp); sh.wm.value.set(c.r, c.g, c.b).multiplyScalar(2.6); sh.wd.value.setScalar(L.dawn); sh.scr.value.copy(c).multiplyScalar(1.6);
    wv[0].setScalar(L.lamp); wv[1].set(c.r, c.g, c.b).multiplyScalar(1.7); wv[2].setScalar(L.dawn); wv[3].set(1, 1, 1).lerp(new T.Vector3(c.r, c.g, c.b).multiplyScalar(1.2), .30).multiplyScalar(L.box);
    spot.intensity = 2.2*L.lamp; S.fuori.cu.alba.value = L.dawn; dir.intensity = 5*L.dawn; rl.color.copy(c).multiplyScalar(1.5); S.bulb.emissiveIntensity = 9*L.lamp; S.post.u.scr.value.copy(c).multiplyScalar(.55);
    hole.material.uniforms.k.value.setRGB(.05*L.lamp+1.2*L.dawn, .035*L.lamp+.9*L.dawn, .025*L.lamp+.8*L.dawn);
    r.autoClear = false; r.setRenderTarget(envRT); r.render(mixS, mixC); r.setRenderTarget(null);
  };
  S.lerp = lerp; S.ss = ss; S.sat = sat; return S;
}
