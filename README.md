# Portfolio che si scrive da solo

Sito statico, senza build: `index.html` + moduli ES. In locale: `npx serve .` (serve un server HTTP, non `file://`).

## Come funziona
- `js/codice.js`: il codice digitato. È il sorgente vero: `main.js` lo passa così com'è al browser dentro il monitor.
- `js/main.js`: regia dello scroll (inquadrature, tasti, lastre), lingua, "riga di compilazione".
- `js/scena.js`: scena three.js, materiali, luci, tasti e lastre dei progetti.
- `js/post.js`: post-produzione.
- Testi: `tools/contenuti.json`, poi `python3 tools/pagina.py` rigenera `index.html`.

## Rifare i modelli e le luci
`tools/scene.py` costruisce il set in Blender (`pip install bpy==5.0.1`, Python 3.11), `tools/bake.py export|lamp|mon|dawn CARTELLA` esporta la geometria e fa il baking, `tools/encode.py CARTELLA assets/lm` applica il denoise (`pyoidn`) e comprime. `tools/lastre.py` genera le mappe dei progetti.

## Glossario: i termini usati qui
| Termine | Dove | Che cosa fa |
|---|---|---|
| Path-traced lightmap baking | `bake.py` | luce indiretta calcolata raggio per raggio (Cycles) e salvata in texture |
| Light mixing additivo | `scena.js` | tre lightmap (lampada, monitor, alba) sommate con pesi e colori in tempo reale |
| Color bleeding / GI | lightmap `mon` | il colore dello schermo tinge muro e scrivania |
| Image-based lighting, PMREM | `scena.js` | riflessi da panorami HDR 360° renderizzati nella stessa stanza |
| PBR metalness/roughness | tutti i materiali | albedo, normal, roughness e metalness separati |
| Anisotropic specular | alluminio, ottone | riflesso stirato lungo la satinatura |
| Clearcoat, sheen, IOR | rovere, pan di zenzero, tasti, vetro | vernice, lanugine, indice di rifrazione |
| Specular occlusion | `scena.js` | niente riflessi dove la luce non arriva |
| Contact shadows | `scena.js` | ombra morbida sotto le lastre |
| Bevel / chamfer | `scene.py` | ogni spigolo è raggiato e cattura la luce |
| Three-point still-life lighting | capitolo progetti | chiave radente, controluce, softbox |
| Bokeh depth of field, circle of confusion | `post.js` | sfocatura ottica con priorità al soggetto |
| HDR bloom, AgX tone mapping | `post.js` | alone delle alte luci e resa da pellicola |
| Film grain, vignette, chromatic aberration | `post.js` | difetti di lente, dosati |
| Scroll-driven camera, damping | `main.js` | camera a fotogrammi chiave con inerzia |

## Crediti
Modelli e texture di Poly Haven (CC0). three.js (MIT). Font Anton, Space Grotesk e JetBrains Mono (OFL).
