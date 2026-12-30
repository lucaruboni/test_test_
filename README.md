# Luca Ruboni presenta: il tuo sito

Portfolio statico, senza build: `index.html` + moduli ES. In locale: `npx serve .` (serve un server HTTP, non `file://`).

## Come funziona
- **Film**: un piano sequenza dalla strada alla finestra del grattacielo, coi titoli di testa (`js/main.js`, funzione `regia`).
- **Fuori** (`js/esterno.js`): la torre ricostruita dalla foto del vecchio portfolio, la città, la nebbia, i titoli 3D.
- **Dentro** (`js/scena.js`): suite d'angolo, luci, tasti, lastre dei progetti. `js/post.js`: post-produzione.
- **Le frasi** (`js/codice.js`): quello che la tastiera scrive e l'effetto sulla pagina nel monitor, che è DOM vero.
- Testi: `tools/contenuti.json`, poi `python3 tools/pagina.py` rigenera `index.html`.

## Rifare i modelli e le luci
`tools/scene.py` costruisce il set in Blender (`pip install bpy==5.0.1`, Python 3.11), `tools/bake.py export|lamp|mon|dawn CARTELLA` esporta la geometria e fa il baking, `tools/encode.py CARTELLA assets/lm` applica il denoise (`pyoidn`) e comprime. `tools/lastre.py` genera le mappe dei progetti, `tools/titoli.py` i titoli 3D, `tools/facciata.py` legge le finestre accese dalla foto.

## Glossario: i termini usati qui
| Termine | Dove | Che cosa fa |
|---|---|---|
| Path-traced lightmap baking | `bake.py` | luce indiretta calcolata raggio per raggio (Cycles) e salvata in texture |
| Light mixing additivo | `scena.js` | tre lightmap (luci della suite, monitor, alba) sommate con pesi e colori in tempo reale |
| Color bleeding / GI | lightmap `mon` | il colore dello schermo tinge scrivania e tasti |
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
| Photogrammetric rectification | `facciata.py` | omografia: la facciata della foto diventa piana e misurabile |
| Interior mapping | `esterno.js` | ogni finestra ha una stanza con profondità, senza geometria |
| Aerial perspective, height fog | `esterno.js` | la nebbia inghiotte la cima e i palazzi lontani |
| Match move della prima inquadratura | `main.js` | la camera parte dal punto di vista della foto |
| Color grading, split toning | `post.js` | ombre petrolio, luci ambra; neutro all'alba |
| Letterbox | `style.css` | bande nere che si aprono entrando nella stanza |
| Spline di Catmull-Rom, damping | `main.js` | la camera non si ferma mai tra una chiave e l'altra |

## Crediti
Modelli e texture di Poly Haven (CC0). three.js (MIT). I loghi in `tools/loghi` sono dei rispettivi clienti, presi dai loro siti. Font Geist e JetBrains Mono (OFL).
