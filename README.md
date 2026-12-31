# Luca Ruboni presenta: il tuo sito

Portfolio statico, senza build: `index.html` + moduli ES. In locale: `npx serve .` (serve un server HTTP, non `file://`).

## Come funziona
- **Film**: un piano sequenza dalla strada alla finestra del grattacielo, coi titoli di testa (`js/main.js`, funzione `regia`).
- **Fuori** (`js/esterno.js`): la torre ricostruita dalla foto del vecchio portfolio, la città, la nebbia, i titoli 3D.
- **Attraverso lo schermo** (`js/scena.js` la suite, `js/main.js` la regia): la camera entra nel monitor e il bianco dello schermo diventa la pagina.
- **La pagina e i sette mondi** (`js/mondi.js`): il sito si costruisce frase dopo frase, poi ogni progetto occupa tutto lo schermo con il suo materiale. Un mondo è una funzione dello scroll: `fai({t, e, u, ora})`.
- **Le frasi** (`js/codice.js`): il testo dettato e la riga di codice che ne esce.
- **Lente** (`js/post.js`): profondità di campo, bloom, colore, grana. Può riprendere due mondi nello stesso fotogramma.
- Testi: `tools/contenuti.json`, poi `python3 tools/pagina.py` rigenera `index.html`.

## Rifare i modelli e le luci
`tools/scene.py` costruisce il set in Blender (`pip install bpy==5.0.1`, Python 3.11), `tools/bake.py export|lamp|mon|dawn CARTELLA` esporta la geometria e fa il baking, `tools/encode.py CARTELLA assets/lm` applica il denoise (`pyoidn`) e comprime. `tools/lastre.py` genera le mappe dei progetti, `tools/titoli.py` i titoli 3D, `tools/facciata.py` legge le finestre accese dalla foto.

## Glossario: i termini usati qui
| Termine | Dove | Che cosa fa |
|---|---|---|
| Path-traced lightmap baking | `bake.py` | luce indiretta calcolata raggio per raggio (Cycles) e salvata in texture |
| Light mixing additivo | `scena.js` | tre lightmap (luci della suite, monitor, alba) sommate con pesi e colori in tempo reale |
| Color bleeding / GI | lightmap `mon` | il colore dello schermo tinge la scrivania |
| Image-based lighting, PMREM | `scena.js` | riflessi da panorami HDR 360° renderizzati nella stessa stanza |
| PBR metalness/roughness | tutti i materiali | albedo, normal, roughness e metalness separati |
| Anisotropic specular | alluminio, ottone | riflesso stirato lungo la satinatura |
| Clearcoat, sheen, IOR | rovere, pan di zenzero, tasti, vetro | vernice, lanugine, indice di rifrazione |
| Specular occlusion | `scena.js` | niente riflessi dove la luce non arriva |
| Contact shadows | `scena.js` | ombra morbida sotto le lastre |
| Bevel / chamfer | `scene.py` | ogni spigolo è raggiato e cattura la luce |
| Raking light | Torre San Bartolo | luce radente che scorre sulla pietra e fa leggere l'incisione |
| Match cut | `main.js` | il bianco del monitor coincide con il bianco della pagina |
| Scissor wipe | `post.js` | due mondi nello stesso fotogramma, separati dal bordo della sezione |
| Ray-traced planar reflection, Fresnel | `mondi.js` | l'oggetto sospeso si riflette sulle onde |
| Caustics | Hotel Adlon | la luce che balla sul fondo dell'acqua |
| GPU instancing | conci, erba, bottiglie, zuccherini | migliaia di oggetti in poche chiamate |
| Shader warm-up | `scena.js` | materiali compilati in anticipo, per non scattare |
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

## Vivaio

`vivaio/` è un vivaio di bonsai in 3D in tempo reale: sette alberi, uno per progetto. Si percorre scorrendo, si esplora liberamente (WASD o due pollici) e si gira attorno a ogni albero. È una pagina statica, da servire con un qualsiasi server web.

- `app.js`: pagina, comandi, opzioni. `m/`: motore (`motore.js`), caricamento della scena (`mondo.js`), shader (`luce.js`, `lente.js`), cammino, gioco, suoni. `m/three.js` è three.js r170 e `m/decodifica.js` viene da meshoptimizer, entrambi con licenza MIT.
- `geometria.json` (il `mondo.bin` di `prepara.mjs` in base64), `mondo.json`, `ciuffi.json`, `t/`: geometria, luce precalcolata e texture. `p/`: immagini di riserva per chi non ha WebGL2.
- `tools/`: la scena in Blender; `tools/mondo3d/`: `esporta.py`, `prepara.mjs`, `tex.mjs`, `ciuffi.mjs` la trasformano nei file qui sopra (servono i pacchetti npm three, three-mesh-bvh, meshoptimizer, sharp). `tools/pagina.py` genera `index.html`.

Materiali e luci in parte di Poly Haven (CC0).
