"""contenuti.json (testi del portfolio attuale, IT/EN) -> index.html statico"""
import json, html, os
D = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(D+'/contenuti.json')); it, en = C['dict']['it'], C['dict']['en']
e = lambda s: html.escape(s, quote=True)
def t(tag, a, b, attr=''): return f'<{tag}{" "+attr if attr else ""} data-en="{e(b)}">{e(a)}</{tag}>' if a != b else f'<{tag}{" "+attr if attr else ""}>{e(a)}</{tag}>'
def L(v, l): return v[l] if isinstance(v, dict) else v
P = {p['slug']: p for p in C['projects']}
ORD = ['whatsapp-reservation-bot','alusonic','torre-san-bartolo','sommelier-click','borgo-germoglio','hotel-pandizenzero','hotel-adlon']
MAT = {'whatsapp-reservation-bot':['emissiveMap: schermata,','roughness: 0.26,','metalness: 1,'],'alusonic':['color: alluminio,','roughness: satinatura,','metalness: 1, anisotropy: 0.85,'],
 'torre-san-bartolo':['map: pietra,','normalMap: scalpello,','metalness: 0,'],'sommelier-click':['map: etichetta,','roughness: [vetro, carta],','ior: 1.52,'],
 'borgo-germoglio':['map: rovere,','normalMap: incisione,','clearcoat: 0.18,'],'hotel-pandizenzero':['map: panDiZenzero,','normalMap: glassa,','sheen: 0.35,'],'hotel-adlon':['map: ottone,','roughness: spazzolato,','metalness: 1, anisotropy: 0.7,']}
SH = {'alusonic':['alusonic-modelli-desktop','alusonic-modello-django-supreme-carbon-desktop','alusonic-artisti-desktop'],'whatsapp-reservation-bot':['solymar-prenota-desktop']}
def art(i, s):
    p = P[s]; ti = p['title']; A = {x['src'].split('/')[-1][:-5]: x['alt'] for x in p['shots']}
    pts = ''.join(t('li', a, b) for a, b in zip(p['points']['it'], p['points']['en']))
    fig = ''.join(f'<figure><img src="assets/shots/{x}.webp" alt="{e(A[x]["it"])}" loading="lazy" width="1600" height="1000">{t("figcaption", A[x]["it"], A[x]["en"])}</figure>' for x in SH.get(s, []))
    link = f'<a class="go" href="{e(p["url"])}" target="_blank" rel="noopener">{e(p["url"].split("//")[1].strip("/"))}</a>' if p['url'] else ''
    return f'''<article class="prog{' dx' if i%2 else ''}" id="{s}" data-slug="{s}"><div class="fermo"><div class="scheda">
<p class="tag">{t('span', L(p['tag'],'it'), L(p['tag'],'en'))}</p>
{t('h3', L(ti,'it'), L(ti,'en'))}
{t('p', p['desc']['it'], p['desc']['en'])}
<pre class="mat" aria-hidden="true" data-mat="{e('|'.join(MAT[s]))}"></pre>
<p class="tec">{e(' · '.join(p['tech']))}</p>
<div class="riga">{link}<button class="apri" type="button" data-dlg="d-{s}" data-en="How I built it">Come l’ho fatto</button></div>
</div></div></article>''', f'''<dialog id="d-{s}" aria-labelledby="h-{s}"><button class="x" type="button" data-en="Close">Chiudi</button>
{t('h2', L(ti,'it'), L(ti,'en'), f'id="h-{s}"')}{t('p', p['lead']['it'], p['lead']['en'], 'class="lead"')}<ul>{pts}</ul>{t('p', p['role']['it'], p['role']['en'])}{('<div class="figs">'+fig+'</div>') if fig else ''}{('<p>'+link+'</p>') if link else ''}</dialog>'''
AR = [art(i, s) for i, s in enumerate(ORD)]
sv = ''.join(f'<li>{t("h3",a["ti"],b["ti"])}{t("p",a["de"],b["de"])}</li>' for a, b in zip(it['services']['items'], en['services']['items']))
ex = ''.join(f'<li>{t("time",a["k"],b["k"])}<div>{t("h3",a["ti"],b["ti"])}{t("p",a["or"],b["or"],"class=dove")}{t("p",a["de"],b["de"])}</div></li>' for a, b in zip(it['exp']['items'], en['exp']['items']))
sw = [('#d2601f','Arancio','Orange'),('#e9e6df','Osso','Bone'),('#1f6f8b','Adriatico','Adriatic'),('#b3202e','Lambrusco','Lambrusco'),('#d9a400','Ottone','Brass')]
SW = ''.join(f'<label style="--c:{c}"><input type="radio" name="acc" value="{c}"{" checked" if not i else ""}>{t("span",a,b)}</label>' for i, (c, a, b) in enumerate(sw))
H = f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Luca Ruboni, sviluppatore full-stack</title>
<meta name="claude:search" content="Portfolio di Luca Ruboni, sviluppatore full-stack. Un sito 3D fotorealistico che si costruisce scorrendo: una tastiera digita HTML e CSS veri, il monitor li applica, la luce della stanza cambia col colore di sfondo e i progetti escono come lastre di pietra, ottone, legno e alluminio. Scroll-driven WebGL developer portfolio.">
<meta name="description" content="Luca Ruboni, full stack developer freelance in Romagna: Laravel, Vue.js, PHP, WordPress e Python. Siti su misura, CMS, integrazioni e bot WhatsApp per attività locali e brand internazionali come Alusonic.">
<meta name="author" content="Luca Ruboni"><meta name="theme-color" content="#0b0a09">
<meta property="og:type" content="website"><meta property="og:title" content="Luca Ruboni, sviluppatore full-stack"><meta property="og:description" content="Laravel, Vue.js, PHP e WordPress: siti su misura, CMS, integrazioni e bot WhatsApp."><meta property="og:locale" content="it_IT">
<link rel="preload" href="fonts/anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="salta" href="#progetti" data-en="Skip to projects">Vai ai progetti</a>
<header><a class="lr" href="#top" aria-label="Luca Ruboni">LR</a><nav>{''.join(t('a', it['nav'][k], en['nav'][k], f'href="#{i}"') for k, i in (('work','progetti'),('services','servizi'),('experience','percorso'),('contact','contatti')))}<button id="lang" type="button" aria-label="Switch to English">EN</button></nav></header>
<div id="schermo" aria-hidden="true" inert><div class="ide"><div class="tabs"><span data-f="html">index.html</span><span data-f="css">style.css</span><span data-f="sh">terminale</span></div><div class="code"><pre></pre></div></div><div class="prev"><div class="url"><u></u><span>localhost:5173</span></div><div id="pagina"></div></div></div>
<canvas id="gl" aria-hidden="true"></canvas>
<div id="carico" role="status"><b></b><span data-en="Loading the scene">Carico la scena</span></div>
<main>
<section id="top" class="atto"><div class="fermo"><div class="eroe">
<h1>Luca Ruboni</h1>
{t('p', it['hero']['tag'], en['hero']['tag'])}
<div class="riga"><a class="btn" href="#progetti" data-en="{e(en['hero']['cta1'])}">{e(it['hero']['cta1'])}</a><a class="btn vuoto" href="#contatti" data-en="{e(en['hero']['cta2'])}">{e(it['hero']['cta2'])}</a></div>
<p class="giu" data-en="Scroll: the site writes itself">Scorri: il sito si scrive da solo</p>
</div></div></section>
<section id="html" class="atto"><div class="tratto"><div class="fermo"><div class="nota">
<h2 data-en="Structure first">Prima la struttura</h2>
<p data-en="Every key that goes down writes a character. The browser inside the monitor reads that same text, still unstyled: Times, blue links, a bulleted list.">Ogni tasto che si abbassa scrive un carattere. Il browser dentro il monitor legge quello stesso testo, ancora senza stile: Times, link blu, elenco puntato.</p>
</div></div></div></section>
<section id="css" class="atto"><div class="tratto"><div class="fermo"><div class="nota">
<h2 data-en="Then the style">Poi lo stile</h2>
<p data-en="Each rule applies as soon as it is typed. When the background arrives, the light on the desk changes too.">Ogni regola vale appena è scritta. Quando arriva lo sfondo, cambia anche la luce sulla scrivania.</p>
</div></div></div></section>
<section id="prova" class="atto"><div class="fermo"><div class="nota larga">
<h2 data-en="Pick the colour yourself">Scegli tu il colore</h2>
<p data-en="It rewrites --accento in the CSS on the monitor and relights the room.">Riscrive --accento nel CSS sul monitor e illumina di nuovo la stanza.</p>
<fieldset><legend class="vh" data-en="Accent colour">Colore d’accento</legend>{SW}<label class="libero"><input type="color" id="acc" value="#d2601f"><span data-en="Yours">Il tuo</span></label></fieldset>
</div></div></section>
<section id="progetti"><div class="intro"><div class="nota">{t('h2', it['work']['title'], en['work']['title'])}{t('p', it['work']['sub'], en['work']['sub'])}</div></div>
{chr(10).join(a for a, _ in AR)}
</section>
<section id="alba" class="atto"><div class="fermo"><div class="nota">
<h2 data-en="Enter, and it’s live">Invio, ed è online</h2>
<p data-en="A night of work, one push. Everything you just saw stays on the desk.">Una notte di lavoro, un push. Tutto quello che hai visto resta sulla scrivania.</p>
</div></div></section>
<div id="sito">
<section id="chi" class="fascia osso"><div class="col due">{t('h2', it['about']['title'], en['about']['title'])}<div>{t('p', it['about']['p1'], en['about']['p1'])}{t('p', it['about']['p2'], en['about']['p2'])}</div></div></section>
<section id="servizi" class="fascia inch"><div class="col">{t('h2', it['services']['title'], en['services']['title'])}<ul class="serv">{sv}</ul></div></section>
<section id="percorso" class="fascia osso"><div class="col">{t('h2', it['exp']['title'], en['exp']['title'])}<ol class="exp">{ex}</ol><h2 class="min" data-en="{e(en['skills']['title'])}">{e(it['skills']['title'])}</h2><ul class="skill">{''.join(f'<li>{e(s)}</li>' for s in C['skills'])}</ul></div></section>
</div>
<section id="contatti" class="atto"><div class="fermo"><div class="nota larga">{t('h2', it['cta']['title'], en['cta']['title'])}{t('p', it['cta']['sub'], en['cta']['sub'])}
<div class="riga"><a class="btn" href="mailto:lucaruboni@gmail.com">lucaruboni@gmail.com</a><a class="btn vuoto" href="https://www.linkedin.com/in/luca-ruboni/" target="_blank" rel="noopener">LinkedIn</a></div>
<p class="piede">© <span id="anno">2026</span> Luca Ruboni</p></div></div></section>
</main>
{chr(10).join(d for _, d in AR)}
<script type="module" src="js/main.js"></script>
</body>
</html>
'''
open(D+'/../index.html','w').write(H)
