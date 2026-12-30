"""Dalla foto del grattacielo alla facciata 3D: raddrizza il lato sinistro (omografia da 4 punti: due marcapiani, lo spigolo,
il bordo) e ne ricava, cella per cella, la luce delle finestre.  python facciata.py foto.png OUTDIR"""
import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED).astype(np.float32); im = im[..., :3]*(im[..., 3:]/255 if im.shape[2] == 4 else 1)
L = lambda p, q: np.cross([*p, 1.], [*q, 1.])
def X(a, b): c = np.cross(a, b); return c[:2]/c[2]
A = L((552,4364),(1796,3941)); B = L((1285,1970),(1780,1735)); S = L((400,3641),(1042,1300)); C = L((1796,3941),(1780,1735))
W, H, y0, y1 = 1700, 2400, 700, 1900
M = cv2.getPerspectiveTransform(np.float32([X(B,S),X(B,C),X(A,C),X(A,S)]), np.float32([[0,y0],[W,y0],[W,y1],[0,y1]]))
r = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_AREA)
P, Q, F0, NC, NR = 1700/16, 85.7, 25.0, 16, 17        # passo colonne, passo piani, fase
k0 = 5; top = F0+k0*Q; r = r[int(round(top)):int(round(top+NR*Q))]; r = cv2.resize(r, (NC*96, NR*96), interpolation=cv2.INTER_AREA)
b, g, d = r[..., 0], r[..., 1], r[..., 2]; warm = np.clip((d-b*1.12-10)/34, 0, 1); warm = cv2.GaussianBlur(warm, (0,0), 1.2)
neon = (r.min(2) > 215).astype(np.float32); neon[:6*96] = 0; warm = np.maximum(warm, cv2.dilate(neon, np.ones((3,3))))   # i neon bruciati a bianco non sono "caldi": si riprendono a parte
e = (r/255)**2.2*warm[..., None]; e = np.clip(e*2.2, 0, 1)**(1/2.2)*255
cv2.imwrite(sys.argv[2]+'/luci.webp', e.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82])

