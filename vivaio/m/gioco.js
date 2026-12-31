// I due modi di giocare: camminare liberi nel vivaio, girare attorno a un bonsai.
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mul=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
// testa: yaw attorno a z, pitch attorno a x; a yaw 0 si guarda verso y
export const testa=(yaw,pitch,rol=0)=>mul(mul([0,0,Math.sin(yaw/2),Math.cos(yaw/2)],[Math.sin(pitch/2+Math.PI/4),0,0,Math.cos(pitch/2+Math.PI/4)]),[0,0,Math.sin(rol/2),Math.cos(rol/2)]);
export const angoli=q=>{const[x,y,z,w]=q,fx=-2*(x*z+y*w),fy=-2*(y*z-x*w),fz=-(1-2*(x*x+y*y));return[Math.atan2(-fx,fy),Math.asin(cl(fz,-1,1))]};
export const fondi=(a,b,k)=>{let d=0;for(let i=0;i<4;i++)d+=a[i]*b[i];const s=d<0?-1:1,o=a.map((v,i)=>v+(b[i]*s-v)*k),l=Math.hypot(...o);return o.map(v=>v/l)};
const PIETRE=[];for(let y=29;y<36.7;y+=.2)PIETRE.push([.12*Math.sin(y*1.3)+.1,y]);
// dove si puo' stare: recinti, tavoli, laghetto, bottega
const urta=(x,y,eroi)=>{const R=.28;if(y<-11.5||y>37.25)return 1;if(y<-.5){if(Math.abs(x)>2.35)return 1}else if(y<.5){if(Math.abs(x)>1.0)return 1}else if(y<27){if(Math.abs(x)>1.95)return 1}else if(Math.abs(x)>5.6)return 1;
 for(const[a,b,r]of eroi)if(Math.hypot(x-a,y-b)<r+R)return 1;for(const[a,b]of[[-1.75,-1.35],[2.05,30.35],[-2.35,33.6]])if(Math.hypot(x-a,y-b)<.35+R)return 1;const p=Math.hypot((x-.9)/2.75,(y-33.2)/2.65);if(p<1&&Math.abs(x-.12)>.42)return 1;if(y>36.4&&(x<-3.2||x>3.9))return 1;return 0};
export const libero=(M,passo)=>{const G={x:0,y:0,z:1.5,yaw:0,pit:0,vx:0,vy:0,st:0,tasti:{},leva:[0,0]};const eroi=M.alberi.filter(a=>a.eroe).map(a=>[a.X.elements[12],a.X.elements[13],.36]);
 G.entra=(c,q)=>{[G.yaw,G.pit]=angoli(q);G.x=c[0];G.y=c[1];G.z=c[2];G.vx=G.vy=0;for(let i=0;i<60&&urta(G.x,G.y,eroi);i++){G.x*=.92;G.y-=.03}};
 G.guarda=(dx,dy)=>{G.yaw-=dx;G.pit=cl(G.pit-dy,-1.25,1.25)};
 G.passo=dt=>{const k=G.tasti,f=(k.w?1:0)-(k.s?1:0)-G.leva[1],l=(k.d?1:0)-(k.a?1:0)+G.leva[0],n=Math.max(1,Math.hypot(f,l)),v=k.corsa?4.2:2.1,c=Math.cos(G.yaw),s=Math.sin(G.yaw),tx=(-s*f+c*l)/n*v,ty=(c*f+s*l)/n*v,e=1-Math.exp(-dt*9);G.vx+=(tx-G.vx)*e;G.vy+=(ty-G.vy)*e;const X=G.x+G.vx*dt,Y=G.y+G.vy*dt;if(!urta(X,G.y,eroi))G.x=X;else G.vx=0;if(!urta(G.x,Y,eroi))G.y=Y;else G.vy=0;const sp=Math.hypot(G.vx,G.vy),b=Math.floor(G.st);G.st+=sp*dt/.72;if(Math.floor(G.st)!==b&&sp>.4)passo(G.y>36.6);
  let q=M.quotaT(G.x,G.y);if(G.y>36.75)q=.478;else if(Math.hypot((G.x-.9)/2.75,(G.y-33.2)/2.65)<1.05)q=Math.max(q,.02);const z=q+1.52;G.z+=(z-G.z)*(1-Math.exp(-dt*8));const a=cl(sp/2,0,1.4);return{c:[G.x+c*Math.sin(G.st*Math.PI)*.018*a,G.y+s*Math.sin(G.st*Math.PI)*.018*a,G.z-Math.cos(G.st*2*Math.PI)*.016*a],q:testa(G.yaw,G.pit,Math.sin(G.st*Math.PI)*.003*a),f:1.22}};return G};
export const giostra=M=>{const O={az:0,el:.12,d:2,vaz:.0,da:0,zo:1};const mis={};for(const a of M.alberi)if(a.eroe){const x=a.X.elements,b=a.L[0].boundingSphere,s=a.X.getMaxScaleOnAxis?.()||1;mis[a.eroe]={c:[a.c.x,a.c.y,a.c.z],r:b.radius*s,base:x[14]}}O.mis=mis;
 O.entra=(k,c)=>{O.k=k;const m=mis[k];O.az=Math.atan2(c[1]-m.c[1],c[0]-m.c[0]);O.el=.14;O.zo=1;O.vaz=.0;O.t=0};
 O.gira=(dx,dy)=>{O.az-=dx;O.vaz=cl(-dx*22,-2.5,2.5);O.el=cl(O.el+dy,-.10,1.15);O.t=0};
 O.zoom=k=>{O.zo=cl(O.zo*k,.42,1.35);O.t=0};
 O.passo=(dt,alto,fermo)=>{const m=mis[O.k];O.t+=dt;O.vaz+=((fermo||O.t<1.5?0:.11)-O.vaz)*(1-Math.exp(-dt*(O.t<1.5?2.2:.8)));O.az+=O.vaz*dt;const D=m.r*(alto?3.3:2.75)*O.zo;O.D=D;const ce=Math.cos(O.el),C=m.c,p=[C[0]+Math.cos(O.az)*ce*D,C[1]+Math.sin(O.az)*ce*D,Math.max(.25,C[2]+Math.sin(O.el)*D)],v=[C[0]-p[0],C[1]-p[1],C[2]-p[2]];return{c:p,q:testa(Math.atan2(-v[0],v[1]),Math.atan2(v[2],Math.hypot(v[0],v[1]))),f:1.72,fuoco:[Math.max(.2,D-m.r*.15),1]}};return O};
