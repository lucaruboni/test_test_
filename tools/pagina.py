"""contenuti.json (testi IT/EN, in parole semplici) -> index.html statico"""
import json, html, os
D = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(D+'/contenuti.json'))
e = lambda s: html.escape(s, quote=True)
def t(tag, v, attr=''): return f'<{tag}{" "+attr if attr else ""}' + (f' data-en="{e(v[1])}"' if v[0] != v[1] else '') + f'>{e(v[0])}</{tag}>'
def prog(i, p):
    s = p['slug']; go = f'<a class="btn vuoto" href="{e(p["url"])}" target="_blank" rel="noopener">{e(p["url"].split("//")[1].split("/")[0])}</a>' if p['url'] else ''
    fig = ''.join(f'<figure><img src="assets/shots/{x[0]}.webp" alt="{e(x[1])}" loading="lazy" width="1600" height="1000">{t("figcaption", x[1:])}</figure>' for x in p['foto'])
    return f'''<article class="prog{' dx' if i%2 else ''}" id="{s}" data-slug="{s}"><div class="fermo"><div class="scheda">
{t('p', p['nome'], 'class="sopra"')}
{t('h3', p['titolo'])}
{t('p', p['testo'])}
<div class="riga"><button class="btn apri" type="button" data-dlg="d-{s}" data-en="Learn more">Scopri di più</button>{go}</div>
</div></div></article>''', f'''<dialog id="d-{s}" aria-labelledby="h-{s}"><button class="x" type="button" data-en="Close">Chiudi</button>
{t('p', p['nome'], 'class="sopra"')}{t('h2', p['titolo'], f'id="h-{s}"')}{t('p', p['lead'], 'class="lead"')}<ul>{''.join(t('li', x) for x in p['punti'])}</ul>{('<div class="figs">'+fig+'</div>') if fig else ''}{t('p', p['ruolo'])}<p class="tec"><span data-en="Built with">Fatto con</span> {e(', '.join(p['tech']))}.</p>{('<p class="riga">'+go+'</p>') if go else ''}</dialog>'''
AR = [prog(i, p) for i, p in enumerate(C['progetti'])]
SW = ''.join(f'<label style="--c:{c}"><input type="radio" name="acc" value="{c}"{" checked" if not i else ""}>{t("span",[a,b])}</label>' for i, (c, a, b) in enumerate(C['colori']))
H = f'''<!DOCTYPE html>
<html lang="it" class="film">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Luca Ruboni, siti e automazioni su misura</title>
<meta name="claude:search" content="Portfolio di Luca Ruboni: siti web, prenotazioni automatiche su WhatsApp e gestionali su misura per ristoranti, hotel e marchi. Apertura cinematografica in 3D: un grattacielo di notte, si entra dalla finestra e un sito si costruisce da solo mentre scorri. Cinematic scroll-driven 3D WebGL portfolio.">
<meta name="description" content="Luca Ruboni realizza siti, prenotazioni automatiche e gestionali su misura per ristoranti, hotel e marchi, da Riccione al resto del mondo.">
<meta name="author" content="Luca Ruboni"><meta name="theme-color" content="#050607">
<meta property="og:type" content="website"><meta property="og:title" content="Luca Ruboni presenta: il tuo sito"><meta property="og:description" content="Siti e automazioni su misura, dalla prima idea al giorno in cui vai online."><meta property="og:image" content="assets/shots/locandina.webp"><meta property="og:locale" content="it_IT">
<link rel="preload" href="fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="salta" href="#progetti" data-en="Skip to the work">Vai ai lavori</a>
<header><a class="lr" href="#film">Luca Ruboni</a><nav>{t('a', ['Lavori','Work'], 'href="#progetti"')}{t('a', ['Cosa faccio','What I do'], 'href="#servizi"')}{t('a', ['Parliamone','Let’s talk'], 'href="#contatti"')}<button id="lang" type="button" aria-label="Switch to English">EN</button></nav></header>
<div id="schermo" aria-hidden="true" inert><div id="pagina"><b>Luca Ruboni</b>{t('p', C['monitor']['frase'])}{t('span', C['monitor']['bottone'])}<ul>{''.join(f'<li><img src="assets/shots/{x}.webp" alt=""></li>' for x in ('solymar-prenota-desktop','alusonic-home-desktop','alusonic-modelli-desktop'))}</ul></div></div>
<canvas id="gl" aria-hidden="true"></canvas>
<div id="bande" aria-hidden="true"></div>
<div id="voce" aria-hidden="true"><p></p><code></code></div>
<div id="carico" role="status"><b></b><span class="vh" data-en="Loading">Carico</span></div>
<main>
<section id="film" class="atto"><div class="fermo"><h1 class="vh" data-en="Luca Ruboni presents your site">Luca Ruboni presenta il tuo sito</h1><p class="invito" data-en="Scroll to go in">Scorri per entrare</p></div></section>
<section id="top" class="atto"><div class="fermo"><div class="detto alto">
{t('h2', C['top']['titolo'])}{t('p', C['top']['testo'])}
<div class="riga"><a class="btn" href="#progetti" data-en="See the work">Guarda i lavori</a><a class="btn vuoto" href="#contatti" data-en="Let’s talk">Parliamone</a></div>
</div></div></section>
<section id="html" class="atto">{t('h2', C['voce'][0], 'class="vh"')}</section>
<section id="css" class="atto">{t('h2', C['voce'][1], 'class="vh"')}</section>
<section id="prova" class="atto"><div class="fermo"><div class="detto basso">
{t('h2', C['prova']['titolo'])}
<fieldset><legend class="vh" data-en="Colour of the site">Colore del sito</legend>{SW}<label class="libero"><input type="color" id="acc" value="#d2601f"><span data-en="Yours">Il tuo</span></label></fieldset>
</div></div></section>
<section id="progetti"><div class="intro"><div class="fermo"><div class="detto centro">{t('h2', C['lavori']['titolo'])}</div></div></div>
{chr(10).join(a for a, _ in AR)}
</section>
<section id="alba" class="atto"><div class="tardi"><div class="fermo"><div class="detto alto">{t('h2', C['alba']['titolo'])}{t('p', C['alba']['testo'])}</div></div></div></section>
<div id="sito">
<section id="chi" class="fascia"><div class="col">{t('h2', C['chi']['titolo'])}{t('p', C['chi']['testo'], 'class="inchiostro"')}</div></section>
<section id="servizi" class="fascia"><div class="col">{t('h2', C['servizi']['titolo'])}<ul class="serv">{''.join(f'<li>{t("h3", x[0])}{t("p", x[1])}</li>' for x in C['servizi']['voci'])}</ul></div></section>
<section id="percorso" class="fascia"><div class="col">{t('h2', C['percorso']['titolo'])}<ol class="exp">{''.join(f'<li>{t("time", x[0])}<div>{t("h3", x[1])}{t("p", x[2])}</div></li>' for x in C['percorso']['voci'])}</ol>
<details><summary data-en="For the technically curious">Per chi vuole la parte tecnica</summary><p>{e(', '.join(C['strumenti']))}.</p></details></div></section>
</div>
<section id="contatti" class="atto"><div class="fermo"><div class="detto alto">{t('h2', C['contatti']['titolo'])}{t('p', C['contatti']['testo'])}
<div class="riga"><a class="btn" href="mailto:lucaruboni@gmail.com" data-en="Write to me">Scrivimi</a><a class="btn vuoto" href="https://www.linkedin.com/in/luca-ruboni/" target="_blank" rel="noopener">LinkedIn</a></div>
<p class="piede">© <span id="anno">2026</span> Luca Ruboni, lucaruboni@gmail.com</p></div></div></section>
</main>
{chr(10).join(d for _, d in AR)}
<script type="module" src="js/main.js"></script>
</body>
</html>
'''
open(D+'/../index.html','w').write(H)
