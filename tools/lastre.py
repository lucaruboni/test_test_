"""Mappe PBR (colore, normale, rugosità) delle lastre dei progetti: incisioni, rilievi, satinature."""
import os, sys, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]; W, H = 1024, 640; rng = np.random.default_rng(7)
def tex(n, k, crop=1.0, off=(0,0), rot=False):
    a = cv2.imread(f'{SRC}/assets/tex/{n}_{k}.jpg')[..., ::-1].astype(np.float32)/255
    if rot: a = np.rot90(a).copy()
    h = int(1024*crop); w = min(1024, int(h*1.6)); h = int(w/1.6)
    a = np.roll(a, (-off[1], -off[0]), (0,1))[:h, :w]
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if h > H else cv2.INTER_CUBIC)
def text(lines, size, font='anton', y=None, gap=1.02, sp=0):
    im = Image.new('L', (W*2, H*2)); d = ImageDraw.Draw(im); f = ImageFont.truetype(f'{SRC}/{font}.ttf', size*2)
    L = [d.textbbox((0,0), l, font=f) for l in lines]; tot = size*2*gap*len(lines); yy = (H*2-tot)/2 if y is None else y*2
    for l, b in zip(lines, L): d.text((W-(b[0]+b[2])/2, yy+(size*2*gap-(b[3]-b[1]))/2-b[1]), l, font=f, fill=255); yy += size*2*gap
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
def logo(nome, cx, cy, w=None, h=None, taglio=None):
    """Logo ufficiale (tools/loghi, dai siti dei clienti) posato sulla lastra: colore RGB e maschera."""
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loghi', nome+'.png')).convert('RGBA')
    if taglio: im = im.crop(tuple(int(v*im.size[i%2]) for i, v in enumerate(taglio)))
    im = im.crop(im.getchannel('A').point(lambda v: 255*(v > 24)).getbbox()); k = w/im.width if w else h/im.height
    im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS); tela = Image.new('RGBA', (W, H)); tela.paste(im, (round(cx-im.width/2), round(cy-im.height/2)))
    a = np.asarray(tela).astype(np.float32)/255; return a[..., :3], a[..., 3]
def blur(a, s): return cv2.GaussianBlur(a, (0,0), s)
def nrm(h, k=1.0):
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)/8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)/8
    return np.dstack((-gx*k, gy*k, np.ones_like(h)))
def mix(n, base=None):
    if base is not None: b = base*2-1; n = np.dstack((n[...,0]+b[...,0], n[...,1]+b[...,1], n[...,2]*np.maximum(b[...,2],.2)))
    n /= np.linalg.norm(n, axis=2, keepdims=True); return n*.5+.5
def save(name, c, n, r, m=None):
    r = np.clip(r, 0, 1); m = np.zeros_like(r) if m is None else m
    for k, a, q in (('c', c, 86), ('n', n, 90), ('r', np.dstack((np.ones_like(r), r, m)), 84)):
        Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_{k}.webp', quality=q, method=6)
def lum(a): return a.mean(2)
def brush(s=60): 
    g = rng.normal(size=(H, W)).astype(np.float32); return cv2.GaussianBlur(g, (0,0), sigmaX=s, sigmaY=.55)*math.sqrt(s)
# Alusonic: satinatura orizzontale (cornice; lo screenshot è incassato a parte)
b = brush(); b /= b.std(); save('alu', np.full((H,W,3), .80, np.float32)+b[...,None]*.012, mix(nrm(b, .05)), .30+b*.035, np.ones((H,W), np.float32))
# Torre: pietra incisa a scalpello
t = logo('torre-san-bartolo', W/2, H/2, h=500)[1]; c = tex('yellow_stone_wall','Diffuse', .8); n = tex('yellow_stone_wall','nor_gl', .8); r = lum(tex('yellow_stone_wall','Rough', .8))
c = tex('marble_01','Diffuse', .215, (92,223)); n = tex('marble_01','nor_gl', .215, (92,223)); r = lum(tex('marble_01','Rough', .215, (92,223)))
pit = blur(rng.normal(size=(H,W)).astype(np.float32), 2.2); pit /= pit.std(); pits = np.clip(pit-1.7, 0, 1.2)*blur((rng.random((H,W))>.5).astype(np.float32), 30)*2
h = -blur(t, 1.8)*13 - blur(pits,.8)*3
save('torre', c*np.array([1.0,.93,.82])*(1-.62*blur(t,1.0))[...,None]*(1-.5*np.clip(pits,0,1))[...,None]*(1-.18*np.clip(blur(t,9)-t,0,1))[...,None], mix(nrm(h, 1.5), n), r*.5+.42)
# Borgo Germoglio: legno, incisione a fuoco e germoglio
t = text(['BORGO','GERMOGLIO'], 168, y=196); im = Image.new('L', (W*2,H*2)); d = ImageDraw.Draw(im); cx, cy = W, 372
d.line([(cx,cy),(cx-4,cy-110)], fill=255, width=16)
for s in (1,-1):
    P = [(cx, cy-95)]+[(cx+s*(190*math.sin(math.pi*.5*k/20)), cy-95-150*(k/20)**.6*1.0) for k in range(21)]
    Q = [(cx+s*190*math.sin(math.pi*.5*k/20)**1.9, cy-95-150*(k/20)**2.2) for k in range(20,-1,-1)]
    d.polygon(P+Q, fill=255)
t = np.maximum(t, np.asarray(im.resize((W,H), Image.LANCZOS)).astype(np.float32)/255)
c = tex('oak_veneer_01','Diffuse', .62, rot=True); n = tex('oak_veneer_01','nor_gl', .62, rot=True); r = lum(tex('oak_veneer_01','Rough', .62, rot=True))
burn = np.clip(t*.86+np.clip(blur(t,7),0,1)*.28, 0, 1); save('borgo', c*np.array([.96,.86,.74])*(1-burn[...,None]*np.array([.86,.92,.96])), mix(nrm(-blur(t,1.8)*7, 1.4), n), r*.6+.25+.2*t)
# Hotel Pandizenzero: pan di zenzero con glassa in rilievo
_, scr = logo('pan-di-zenzero', W/2, 430, w=800, taglio=(.255,0,1,1)); ico, icm = logo('pan-di-zenzero', W/2, 215, h=220, taglio=(0,0,.255,1)); scr = np.clip(blur(cv2.dilate(scr, np.ones((3,3))), 1.0)*1.5, 0, 1); t = np.maximum(scr, icm); im = Image.new('L', (W*2,H*2)); d = ImageDraw.Draw(im); m = 76
per = [(x, m) for x in np.linspace(m+40, 2*W-m-40, 30)]+[(x, 2*H-m) for x in np.linspace(m+40, 2*W-m-40, 30)]+[(m, y) for y in np.linspace(m+40, 2*H-m-40, 18)]+[(2*W-m, y) for y in np.linspace(m+40, 2*H-m-40, 18)]
for x, y in per: d.ellipse((x-15,y-15,x+15,y+15), fill=255)
t = np.maximum(t, np.asarray(im.resize((W,H), Image.LANCZOS)).astype(np.float32)/255); t = np.clip(blur(t,2.0)*1.6-.3, 0, 1)
D = cv2.distanceTransform((t>.5).astype(np.uint8), cv2.DIST_L2, 5); dome = np.sqrt(np.clip(D/13, 0, 1))
cr = sum(blur(rng.normal(size=(H,W)).astype(np.float32), s)/blur(rng.normal(size=(H,W)).astype(np.float32), s).std()*w for s, w in ((1.2,.25),(3,.4),(9,.7),(40,.8)))
g = np.array([.50,.235,.085])*(1+cr[...,None]*.085)*(1-.35*np.clip(blur(t,8)-t,0,1))[...,None]
glassa = np.array([.93,.90,.84])*(1-icm[...,None])+ico*icm[...,None]
save('zenzero', g*(1-t[...,None])+glassa*t[...,None], mix(nrm(blur(dome,1.0)*11*t+cr*.9*(1-t), 1.3)), .78*(1-t)+.32*t+cr*.02)
# Hotel Adlon: targa in ottone, lettere incise e smaltate, viti
ad = logo('adlon', W/2, H/2, w=700)[1]; t = ad.copy(); im = Image.new('L', (W*2,H*2)); d = ImageDraw.Draw(im); d.rounded_rectangle((70,70,2*W-70,2*H-70), 26, outline=255, width=7)
t = np.maximum(t, np.asarray(im.resize((W,H), Image.LANCZOS)).astype(np.float32)/255); b = brush(90); b /= b.std()
h = -blur(t,1.2)*5; yy, xx = np.mgrid[0:H,0:W].astype(np.float32); sc = np.zeros((H,W), np.float32); slot = sc.copy()
for x, y, a in ((66,66,.6),(W-66,66,1.9),(66,H-66,2.6),(W-66,H-66,.2)):
    q = np.hypot(xx-x, yy-y); sc += np.clip(16-q, 0, 1); h += np.where(q<16, np.sqrt(np.clip(1-(q/16)**2,0,1))*7, 0); sl = np.abs((xx-x)*math.sin(a)-(yy-y)*math.cos(a)); slot += np.clip(2.6-sl,0,1)*(q<13)
t = t*(1-np.clip(blur(sc,2)*2,0,1)); h -= blur(slot,.8)*5; dk = np.clip(t+slot,0,1)[...,None]
save('adlon', (np.array([.90,.70,.40])+b[...,None]*.004)*(1-dk)+(np.array([.03,.026,.024])*(1-ad[...,None])+np.array([.10,.60,.56])*ad[...,None])*dk, mix(nrm(h+b*.012, 1.0)), (.25+b*.008)*(1-dk[...,0])+.22*dk[...,0], 1-dk[...,0])
# Sommelier: etichetta di carta su vetro scuro
im = Image.new('L', (W*2,H*2)); d = ImageDraw.Draw(im); d.rounded_rectangle((250,190,2*W-250,2*H-190), 10, fill=255); lab = np.asarray(im.resize((W,H), Image.LANCZOS)).astype(np.float32)/255
im = Image.new('L', (W*2,H*2)); d = ImageDraw.Draw(im); d.rectangle((290,230,2*W-290,2*H-230), outline=255, width=5); fr = np.asarray(im.resize((W,H), Image.LANCZOS)).astype(np.float32)/255
t = text(['SOMMELIER','.CLICK'], 136, y=170); pap = blur(rng.normal(size=(H,W)).astype(np.float32),1.1); pap /= pap.std(); ink = np.clip(t+fr,0,1)[...,None]
paper = np.array([.90,.85,.74])*(1+pap[...,None]*.012); paper = paper*(1-ink)+np.array([.30,.035,.075])*ink
save('sommelier', paper*lab[...,None]+np.array([.020,.030,.012])*(1-lab[...,None]), mix(nrm(blur(lab,1.0)*4+(pap*.22-blur(t,1)*1.6)*lab, 1.0)), .82*lab+.06*(1-lab))
