# compone index.html dai testi veri del portfolio (tools/contenuti.json)
import json, html, os
QUI = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(QUI+'/../../tools/contenuti.json')); P = {p['slug']: p for p in D['progetti']}
e = lambda s: html.escape(s, quote=True)
def t(tag, v, cls='', x=''):
    it, en = v if isinstance(v, (list, tuple)) else (v, v)
    a = f' class="{cls}"' if cls else ''; a += f' {x}' if x else ''
    return f'<{tag}{a}>{e(it)}</{tag}>' if it == en else f'<{tag}{a} data-en="{e(en)}">{e(it)}</{tag}>'
MAIL = 'mailto:lucaruboni@gmail.com'; LINK = 'https://www.linkedin.com/in/luca-ruboni/'
ALB = [('sol', 'whatsapp-reservation-bot', 'Sol y Mar', ('Pino piegato dal vento di mare', 'Pine bent by the sea wind'), '#5f8f4a'),
       ('alu', 'alusonic', 'Alusonic', ('Ginepro, vaso d’alluminio', 'Juniper, aluminium pot'), '#3f7d5c'),
       ('torre', 'torre-san-bartolo', 'Torre San Bartolo', ('Pino cresciuto sulla roccia', 'Pine grown on a rock'), '#7f9a5b'),
       ('som', 'sommelier-click', 'Sommelier.click', ('Vite, con la sua uva', 'Grapevine, with its grapes'), '#7b3f78'),
       ('borgo', 'borgo-germoglio', 'Borgo Germoglio', ('Un boschetto di aceri', 'A small maple grove'), '#9bb84c'),
       ('zen', 'hotel-pandizenzero', 'Pan di Zenzero', ('Azalea in fiore', 'Azalea in bloom'), '#e0668e'),
       ('adl', 'hotel-adlon', 'Hotel Adlon', ('Pino a cascata', 'Cascading pine'), '#2f9c97')]
VAI = ('Apri il sito', 'Open the site'); COME = ('Com’è nato', 'How it was made'); SCR = ('Scrivimi', 'Write to me')
STEMMA = '<svg class="st" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="45" fill="none" stroke="currentColor" stroke-width="5" pathLength="1"/><g fill="currentColor"><path d="M33 78h34l-4 8H37z"/><path d="M46 77c4-10-6-16-2-26 2-6 8-8 8-16l5 1c1 9-6 12-7 18-2 8 7 13 4 23z"/><ellipse cx="54" cy="29" rx="17" ry="7.5"/><ellipse cx="34" cy="45" rx="15" ry="6.5"/><ellipse cx="66" cy="53" rx="14" ry="6"/></g></svg>'
def ch(id, s, r, o, l, corpo, h=200, p='', cls='tx'):
    return f'<section class="ch" id="{id}" style="height:{h}vh" data-s="{s}" data-r="{r[0]:.4f},{r[1]:.4f}" data-o="{o[0]},{o[1]}" data-l="{e(l[0])}|{e(l[1])}"' + (f' data-p="{p}"' if p else '') + f'><div class="{cls}">{corpo}</div></section>\n'
M = ''
M += ch('inizio', 'cancello', (0, .40), (345, 362), ('L’ingresso', 'The gate'), '<h1>Luca Ruboni</h1>' + t('p', ('Siti e automazioni su misura. Ogni lavoro, un albero.', 'Websites and automations, made to measure. Every project is a tree.')) + '<div class="due">' + t('button', ('Inizia la passeggiata', 'Start the walk'), 'btn gr', 'id="inizia" type="button"') + t('button', ('Esplora liberamente', 'Explore freely'), 'btn gr se solo3', 'id="esplora" type="button"') + '</div>', 200, cls='tx hero')
M += ch('cura', 'cancello', (.40, 1), (362, 395), ('L’ingresso', 'The gate'), t('h2', ('Un sito si cura come un bonsai.', 'A website is tended like a bonsai.'), 'v') + t('p', ('Si cerca la forma, si toglie il superfluo, si torna a guardarlo. Entra: questi sono i miei.', 'You look for its shape, cut what is not needed, and come back to it. Come in, these are mine.')), 220)
for n, (k, slug, nome, alb, c) in enumerate(ALB):
    p = P[slug]; a = 8*n/58; b = 8*(n+1)/58 if n < 6 else 1
    b_ = f'<a class="btn" href="{p["url"]}" target="_blank" rel="noopener" data-en="{VAI[1]}">{VAI[0]}</a>' if p['url'] else ''
    M += ch('p-'+k, 'viale', (a, b), (405+n*62, 405+n*62+62), alb, f'<p class="oc">{e(nome)}</p>' + t('h2', p['titolo'], 'v') + t('p', p['testo']) + f'<div class="due">{b_}' + t('button', ('Giraci intorno', 'Look around it'), 'btn se solo3', f'type="button" data-gira="{k}"') + t('a', COME, 'lk', f'href="#d-{k}"') + '</div>', 230, k)
c0, c1 = D['chi']['testo']; ci = c0.index('Oggi faccio'); ce = c1.index('Today I build')
M += ch('chi', 'laghetto', (0, .5), (930, 975), ('Il laghetto', 'The pond'), t('h2', D['chi']['titolo'], 'v') + t('p', (c0[:ci].strip(), c1[:ce].strip()), 'lu'), 230)
M += ch('oggi', 'laghetto', (.5, 1), (975, 1040), ('Il laghetto', 'The pond'), t('p', (c0[ci:], c1[ce:]), 'gd'), 200)
M += ch('bottega', 'bottega', (0, .55), (1165, 1185), ('La bottega', 'The workshop'), t('h2', D['top']['titolo'], 'v') + t('p', D['top']['testo']), 220)
M += ch('banco', 'bottega', (.55, 1), (1185, 1210), ('La bottega', 'The workshop'), t('h2', ('Il prossimo può essere il tuo.', 'The next one could be yours.'), 'v') + '<div class="due">' + f'<a class="btn gr" href="{MAIL}" data-en="{SCR[1]}">{SCR[0]}</a>' + t('a', ('Come lavoro', 'What I do'), 'btn gr se', 'href="#servizi"') + '</div>', 220)
IMG = {k: s for k, s, *_ in ALB}
SCH = ''
for k, slug, nome, alb, c in ALB:
    p = P[slug]; u = f'<a class="btn" href="{p["url"]}" target="_blank" rel="noopener" data-en="{VAI[1]}">{VAI[0]}</a>' if p['url'] else ''
    SCH += f'<article id="d-{k}" style="--c:{c}"><img src="img/{k}.webp" width="1040" height="650" loading="lazy" alt="{e(alb[0])}: l’albero di {e(nome)}" data-aen="{e(alb[1])}: the {e(nome)} tree"><div><h3>{e(nome)}</h3>' + t('p', p['lead']) + '<ul>' + ''.join(t('li', x) for x in p['punti']) + '</ul>' + t('p', p['ruolo'], 'ru') + f'<div class="due">{u}<a class="tr" href="#p-{k}" data-en="Back to its tree">Torna al suo albero</a></div></div></article>\n'
SERV = ''.join('<li>' + t('h3', a) + t('p', b) + '</li>' for a, b in D['servizi']['voci'])
ANNI = {'2024, oggi': ('Dal 2024', 'Since 2024'), '2023, 2024': ('2023 e 2024', '2023 to 2024'), '2017, 2023': ('Dal 2017 al 2023', '2017 to 2023')}
PERC = ''.join('<li>' + t('b', ANNI.get(a[0], a)) + '<div>' + t('h3', b) + t('p', c) + '</div></li>' for a, b, c in D['percorso']['voci'])
X = [6, 20.5, 35, 49.5, 64, 78.5, 93]; Y = [9, 24, 6, 21, 5, 19, 7]
FO = ''.join(f'<button type="button" data-p="{k}" style="left:{X[i]}%;top:{Y[i]}px;--c:{c}" aria-label="{e(nome)}"><i></i><span>{e(nome)}</span></button>' for i, (k, s, nome, a, c) in enumerate(ALB))
GRA = ''.join(f'<label class="ri"><input type="radio" name="gr" value="{v}"{" checked" if v == "auto" else ""}><span><b data-en="{b[1]}">{b[0]}</b><small data-en="{c[1]}">{c[0]}</small></span></label>' for v, b, c in [
    ('auto', ('Automatica', 'Automatic'), ('Si adatta per restare fluida', 'Adapts to stay smooth')), ('leggera', ('Leggera', 'Light'), ('Per telefoni e portatili', 'For phones and laptops')),
    ('alta', ('Alta', 'High'), ('Riflessi, raggi di sole, ombre fini', 'Reflections, sun rays, fine shadows')), ('ultra', ('Ultra', 'Ultra'), ('Per una scheda video potente', 'For a powerful graphics card'))])
CSS = open(QUI+'/stile.css').read()
H = f'''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Luca Ruboni, vivaio di siti</title>
<meta name="claude:search" content="Portfolio 3D di Luca Ruboni: un vivaio di bonsai in Giappone in tempo reale, come un videogioco. Scorrendo si cammina dall'alba nella nebbia alla sera in bottega, oppure si esplora liberamente e si gira attorno a ogni albero. Sette progetti web, ognuno un albero diverso: Sol y Mar, Alusonic, Torre San Bartolo, Sommelier.click, Borgo Germoglio, Pan di Zenzero, Hotel Adlon. Poi chi è, servizi, percorso e contatti. Italiano e inglese. Portfolio, web developer, siti su misura, automazioni WhatsApp, Riccione.">
<link rel="preload" href="font/zen-antique.woff2" as="font" type="font/woff2" crossorigin>
<style>
{CSS}</style></head><body>
<div id="fx" aria-hidden="true"><canvas id="cv"></canvas></div>
<div id="ld" aria-hidden="true">{STEMMA}</div>
<header><a class="lg" href="#inizio">{STEMMA}<span>Luca Ruboni</span></a><button id="li" type="button" aria-label="Read in English">EN</button><button id="au" type="button" aria-pressed="false" aria-label="Suono" data-aen="Sound"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.6L12 5.5v13l-4.4-4H4z" fill="currentColor"/><path class="on" d="M15 9c1.7 1.700 1.700 4.300 0 6M17.6 6.5c3.200 3.200 3.200 7.800 0 11"/><path class="no" d="M15.5 9.5l5 5M20.5 9.5l-5 5"/></svg></button><button id="op" type="button" aria-label="Opzioni" data-aen="Options"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.6"/><circle cx="8" cy="17" r="2.6"/></svg></button><a class="btn" href="#contatti" data-en="{SCR[1]}">{SCR[0]}</a></header>
<div id="tocco"></div><p id="fps" hidden></p>
<div id="gioco" hidden><p id="aiuto" role="status"></p><div id="leva" aria-hidden="true"><i></i></div>
<div id="carta"><h2 id="cn"></h2><p id="cs"></p><div class="due"><a id="ca" class="btn" target="_blank" rel="noopener" href="#"></a><a id="cd" class="lk" href="#lavori" data-en="{COME[1]}">{COME[0]}</a></div></div>
<button id="qui" class="btn gr" type="button" hidden></button>
<div id="giu"><button id="pre" class="btn se" type="button" data-en="Previous tree">Albero prima</button><button id="suc" class="btn se" type="button" data-en="Next tree">Albero dopo</button><button id="esci" class="btn se" type="button" data-en="Back to the walk">Torna al percorso</button></div></div>
<dialog id="foglio" aria-labelledby="fo"><form method="dialog"><h2 id="fo" data-en="Options">Opzioni</h2><fieldset><legend data-en="Graphics">Grafica</legend>{GRA}</fieldset><label class="ri"><input type="checkbox" id="cf"><span data-en="Show frames per second">Mostra i fotogrammi al secondo</span></label><button class="btn" data-en="Done">Fatto</button></form></dialog>
<div id="hud"><button id="va" type="button">Continua</button><button id="es2" class="solo3" type="button" data-en="Explore">Esplora</button><div class="rg"><p aria-hidden="true"><b id="or">5:45</b> <span id="lu"></span></p><nav id="ramo" aria-label="I sette lavori" data-aen="The seven projects"><svg viewBox="0 0 700 44" preserveAspectRatio="none" aria-hidden="true"><path d="M0 34C60 30 90 20 150 27S260 32 330 24S460 14 520 24S640 30 700 18"/><path id="rp" pathLength="1" d="M0 34C60 30 90 20 150 27S260 32 330 24S460 14 520 24S640 30 700 18"/></svg>{FO}</nav></div></div>
<main id="m">
{M}</main>
<section class="b" id="lavori"><div class="in">{t('h2', D['lavori']['titolo'])}{SCH}</div></section>
<section class="b" id="servizi"><div class="in">{t('h2', D['servizi']['titolo'])}<ul>{SERV}</ul></div></section>
<section class="b" id="percorso"><div class="in">{t('h2', D['percorso']['titolo'])}<ol>{PERC}</ol></div></section>
<section class="b" id="contatti"><div class="in">{STEMMA}{t('h2', D['contatti']['titolo'])}{t('p', D['contatti']['testo'])}<div class="due"><a class="btn gr" href="{MAIL}">lucaruboni@gmail.com</a><a class="btn gr se" href="{LINK}" target="_blank" rel="noopener">LinkedIn</a></div></div></section>
<footer>{t('p', ('Il vivaio non esiste: è costruito in 3D, albero per albero, e disegnato dal tuo dispositivo mentre cammini. I siti invece sono veri.', 'The nursery does not exist: it is built in 3D, tree by tree, and drawn by your device as you walk. The websites are real.'))}{t('p', ('Alcuni materiali e luci sono di Poly Haven, di pubblico dominio.', 'Some materials and lighting come from Poly Haven, in the public domain.'))}</footer>
<script src="dati.js"></script><script type="module" src="app.js"></script></body></html>
'''
open(QUI+'/../index.html', 'w').write(H); print(len(H))
