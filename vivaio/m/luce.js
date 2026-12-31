// Luce, ombre, cielo e nebbia: il pezzo di shader condiviso da tutto cio' che si vede.
export const COMUNE=/*glsl*/`
precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DArray;precision highp sampler2DShadow;
uniform vec3 uOcchio,uSole,uSoleC,uZen,uOri,uTerraC,uFoA,uFoB;uniform vec4 uFo; // densita', inizio, quanta nebbia nello shader, tempo
uniform mat4 uOmV,uOmL;uniform sampler2DShadow uOmVt,uOmLt;uniform vec4 uOmD; // texel vicino, lontano, 1 se le ombre ci sono, campioni
uniform sampler3D uVoA,uVoB,uRum;uniform vec3 uVoO,uVoN;uniform float uVoM,uQuadro,uTaglio;uniform vec4 uLamp[5];uniform vec3 uLampC;uniform samplerCube uSpec;uniform vec4 uSpecP;
#define PI 3.14159265
float ign(vec2 p){p+=mod(uQuadro,64.)*5.588238;return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec4 rum(vec3 p){return texture(uRum,p);}
float pcf(sampler2DShadow t,vec3 c,float r,int n,float g){float s=0.;for(int i=0;i<n;i++){float k=sqrt((float(i)+.5)/float(n)),a=float(i)*2.39996+g*6.28318;s+=texture(t,vec3(c.xy+vec2(cos(a),sin(a))*k*r,c.z));}return s/float(n);}
float ombra(vec3 P,vec3 N,float g){if(uOmD.z<.5)return 1.;float nl=clamp(dot(N,uSole),0.,1.);int n=int(uOmD.w);
 vec3 c=(uOmV*vec4(P+N*.012*(1.2-nl)+uSole*.006,1.)).xyz;vec3 d=(uOmL*vec4(P+N*.05*(1.2-nl)+uSole*.02,1.)).xyz;
 float e=max(abs(c.x-.5),abs(c.y-.5)),l=1.;if(e<.49&&c.z<1.)l=pcf(uOmVt,c,uOmD.x*2.2,n,g);if(e>.44){float f=max(abs(d.x-.5),abs(d.y-.5))<.495&&d.z<1.?pcf(uOmLt,d,uOmD.y*1.6,max(4,n/2),g):1.;l=e<.49?mix(l,f,(e-.44)/.05):f;}return l;}
float ombra1(vec3 P){if(uOmD.z<.5)return 1.;vec3 c=(uOmV*vec4(P,1.)).xyz;if(max(abs(c.x-.5),abs(c.y-.5))<.49&&c.z<1.)return texture(uOmVt,c);c=(uOmL*vec4(P,1.)).xyz;return max(abs(c.x-.5),abs(c.y-.5))<.495&&c.z<1.?texture(uOmLt,c):1.;}
vec3 cielo(vec3 d){float z=max(d.z,0.);vec3 c=mix(uOri,uZen,1.-exp(-z*3.2));float s=max(dot(d,uSole),0.);c+=uSoleC*(.010*pow(s,8.)+.05*pow(s,90.));return mix(c,uTerraC,smoothstep(.02,-.25,d.z));}
vec3 volUV(vec3 P){return (P-uVoO)/(.5*(uVoN))+.5/uVoN;}
// irradianza del cielo pesata da quanta volta si vede da li', e rimbalzo dei muri e del verde attorno
vec3 ambiente(vec3 P,vec3 N,float ao,float usaVol,out float vis){vec3 u=volUV(P);vec4 a=texture(uVoA,u);vec3 b=texture(uVoB,u).rgb;b*=b*uVoM;vis=clamp(a.r*.5+2.*dot(a.gba-.5,N),0.,1.);float v=mix(ao,ao*mix(vis,1.,.12),usaVol);
 vec3 sky=mix(uOri,uZen,clamp(N.z*.55+.35,0.,1.));return sky*v+(b*uSoleC*1.25+uTerraC*.10)*(.35+.65*ao);}
vec3 nebbia(vec3 c,vec3 P){float D=distance(P,uOcchio);vec3 d=(P-uOcchio)/D;float k=pow(max(dot(d,uSole),0.),6.);float q=1.-exp(-max(0.,D-uFo.y)*uFo.x*exp(-max(0.,(P.z+uOcchio.z)*.5)*.1));return mix(c,mix(uFoA,uFoB,k),q);}
float ggx(float nh,float r){float a=r*r;a*=a;float d=nh*nh*(a-1.)+1.;return a/(PI*d*d);}
float smi(float nl,float nv,float r){float a=r*r;a*=a;return .5/(nl*sqrt(nv*nv*(1.-a)+a)+nv*sqrt(nl*nl*(1.-a)+a)+1e-4);}
vec3 specAmb(vec3 R,float ru,float vis,vec3 P){vec3 s=cielo(normalize(R+vec3(0,0,ru*.25)))*mix(vis,1.,.1);if(uSpecP.w>0.){float w=uSpecP.w*smoothstep(3.2,1.8,distance(P.xy,uSpecP.xy))*smoothstep(.62,.35,ru);if(w>.01)s=mix(s,textureLod(uSpec,R,ru*7.).rgb,w);}return s;}
vec3 illumina(vec3 P,vec3 N,vec3 Ng,vec3 alb,float ru,float me,float lacca,float ao,float usaVol,float ombr){
 vec3 V=normalize(uOcchio-P);float nv=max(dot(N,V),.03),nl=max(dot(N,uSole),0.);vec3 H=normalize(V+uSole);float nh=max(dot(N,H),0.),vh=max(dot(V,H),0.);vec3 f0=mix(vec3(.04),alb,me),F=f0+(1.-f0)*pow(1.-vh,5.);vec3 dif=alb*(1.-me);
 float s=nl>0.?ombra(P,Ng,ombr):0.;vec3 c=uSoleC*nl*s*(dif+F*min(ggx(nh,ru)*smi(nl,nv,ru)*PI,60.));
 float vis;vec3 A=ambiente(P,N,ao,usaVol,vis);c+=dif*A;vec3 R=reflect(-V,N);float oc=clamp(ao*1.3,0.,1.)*mix(1.,vis,usaVol*.8);vec3 E=f0+(max(vec3(1.-ru),f0)-f0)*pow(1.-nv,5.);c+=specAmb(R,ru,oc,P)*E*oc*(1.-ru*.45);
 if(lacca>0.){float r2=.09,fc=.04+.96*pow(1.-nv,5.);c*=1.-fc*lacca*.6;c+=lacca*(specAmb(R,r2,oc,P)*fc+uSoleC*s*nl*min(ggx(nh,r2)*smi(nl,nv,r2)*PI,80.)*(.04+.96*pow(1.-vh,5.)));}
 for(int i=0;i<5;i++){if(uLamp[i].w<=0.)continue;vec3 L=uLamp[i].xyz-P;float d2=dot(L,L);if(d2>60.)continue;L/=sqrt(d2);float l=max(dot(N,L)*.85+.15,0.)*uLamp[i].w/(d2+.30)*ao;vec3 h=normalize(L+V);c+=uLampC*l*(dif+f0*min(ggx(max(dot(N,h),0.),max(ru,.2))*.6,8.));}
 return c;}
`;
// ---------- cose solide: un solo materiale, i parametri stanno in una tavola e le texture in un vettore di strati
export const solidoV=/*glsl*/`
in vec4 aP,aN,aQ;
#ifdef IST
in vec4 m0,m1,m2;
#endif
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec3 uMn,uD;uniform vec4 uUv,uFo;out vec3 vW,vN,vL,vNL;out vec2 vU;out vec2 vA;flat out int vM;
void main(){vec3 p=uMn+aP.xyz*uD,n=aN.xyz;vL=p;vNL=n;
#ifdef IST
 mat4 M=transpose(mat4(m0,m1,m2,vec4(0,0,0,1)));float w=sin(uFo.w*.7+M[3].x*1.7+M[3].y)*.0022*p.z*p.z;p.xy+=vec2(w,w*.6);
#else
 mat4 M=modelMatrix;
#endif
 vec4 q=M*vec4(p,1.);vW=q.xyz;vN=normalize(mat3(M)*n);vU=uUv.xz+aQ.xy*uUv.yw;vA=vec2(max(aN.w,0.),aQ.z);vM=int(aP.w*65535.+.5);gl_Position=projectionMatrix*viewMatrix*q;}`;
export const solidoF=COMUNE+/*glsl*/`
in vec3 vW,vN,vL,vNL;in vec2 vU,vA;flat in int vM;uniform sampler2D uTav;uniform sampler2DArray uTC,uTN;uniform float uVol,uSera,uSuoloM;uniform vec3 uCepC;out vec4 o;
vec3 sat(vec3 c,float s){float l=dot(c,vec3(.2126,.7152,.0722));return max(mix(vec3(l),c,s),0.);}
void main(){if(vW.z<uTaglio)discard;vec4 A=texelFetch(uTav,ivec2(0,vM),0),B=texelFetch(uTav,ivec2(1,vM),0),C=texelFetch(uTav,ivec2(2,vM),0),D=texelFetch(uTav,ivec2(3,vM),0);
 vec3 Gg=cross(dFdx(vW),dFdy(vW));if(dot(Gg,uOcchio-vW)<0.)Gg=-Gg;vec3 Ng=normalize(vN);if(dot(Ng,Gg)<0.)Ng=-Ng;vec3 N=Ng,alb;float ru,me=C.z,lac=C.w,ao=vA.y,g=ign(gl_FragCoord.xy);vec3 px=dFdx(vW),py=dFdy(vW);
 if(B.x>=0.){vec2 u,ux,uy;vec3 T,K;int st=int(B.x+.5);float sc=B.y;
  if(B.z>.5){vec3 b=vL;vec3 n=vNL,w=pow(abs(n),vec3(6.));w/=w.x+w.y+w.z;vec3 dx=dFdx(b),dy=dFdy(b);float h=fract(g*7.13+.37);if(h<w.x){u=b.yz;ux=dx.yz;uy=dy.yz;T=vec3(0,1,0);K=vec3(0,0,1);}else if(h<w.x+w.y){u=b.xz;ux=dx.xz;uy=dy.xz;T=vec3(1,0,0);K=vec3(0,0,1);}else{u=b.xy;ux=dx.xy;uy=dy.xy;T=vec3(1,0,0);K=vec3(0,1,0);}u*=sc;ux*=sc;uy*=sc;}
  else{u=vU*sc;if(st==12||st==10)u=u.yx;ux=dFdx(u);uy=dFdy(u);vec3 a=cross(py,Ng),b=cross(Ng,px);T=a*ux.x+b*uy.x;K=a*ux.y+b*uy.y;float m=inversesqrt(max(max(dot(T,T),dot(K,K)),1e-20));T*=m;K*=m;}
  vec4 c=textureGrad(uTC,vec3(u,B.x),ux,uy);vec3 t=textureGrad(uTN,vec3(u,B.x),ux,uy).rgb;vec4 r1=rum(vL*.9);
  if(vM==int(uSuoloM)){// terreno: ghiaia fine sul sentiero, muschio e foglie altrove, bordo spezzato dal rumore
   vec2 u2=vL.xy*.6,x2=dFdx(vL.xy)*.6,y2=dFdy(vL.xy)*.6;vec4 c2=textureGrad(uTC,vec3(u2,8.),x2,y2);vec3 t2=textureGrad(uTN,vec3(u2,8.),x2,y2).rgb;float a=clamp((vA.x*2.-1.+(rum(vL*2.7).r-.5)*.9+(dot(c.rgb,vec3(.5))-.3)*.5-.35)*4.,0.,1.);
   vec3 vr=vec3(vL.x*.86+vL.y*.51,vL.y*.86-vL.x*.51,vL.z);vec4 r2=rum(vr*3.7);float mu=smoothstep(.26,.46,rum(vL*.55).g*.65+r2.r*.35);vec3 ver=mix(vec3(.014,.026,.006),vec3(.098,.150,.026),smoothstep(.25,.75,rum(vr*1.13).b*.35+r2.g*.35+rum(vL*8.3).r*.3));vec3 s2=mix(min(c2.rgb*vec3(.55,.62,.32),vec3(.13,.12,.06)),ver,mu);
   alb=mix(s2,c.rgb*vec3(.70,.67,.61)*(.82+.36*r1.r),a);t=mix(mix(t2,vec3(.5,.5,.95),mu*.5),t,a);ru=mix(t2.b*mix(1.,1.1,mu),t.b*.82,a);D.w=1.;
  }else{alb=sat(c.rgb,A.w)*A.rgb*(.86+.28*r1.g);ru=C.x>=0.?C.x:t.b*(1.-C.y);
   if(vA.x>.02&&B.z<.5&&st==3){vec4 s=texture(uTC,vec3(vU,5.));alb=mix(alb,sat(s.rgb,.22)*2.1,vA.x);ru=mix(ru,.6,vA.x);}
   if(B.w>0.){float k=Ng.z*.8+rum(vL*1.1).r*.55+rum(vL*4.3).g*.45;float m=smoothstep(1.25-.55*B.w,1.42-.55*B.w,k);vec3 ver=mix(vec3(.014,.026,.006),vec3(.105,.145,.028),smoothstep(.3,.72,rum(vL*14.).b*.55+rum(vL*37.).r*.45));alb=mix(alb,ver,m);ru=mix(ru,.95,m);t.xy=mix(t.xy,vec2(.5)+(rum(vL*22.).rg-.5)*.9,m*.7);}}
  vec2 nn=(t.xy*2.-1.)*clamp(D.w,.3,1.2);N=normalize(Ng*sqrt(max(1.-dot(nn,nn),.05))+normalize(T-Ng*dot(T,Ng)+1e-5)*nn.x+normalize(K-Ng*dot(K,Ng)+1e-5)*nn.y);
 }else if(B.x<-2.5){float r=rum(vL*26.).r,k=rum(vL*70.).g;alb=mix(vec3(.018,.032,.006),vec3(.115,.155,.030),smoothstep(.3,.72,r*.5+k*.5));ru=.95;N=normalize(N+(rum(vL*48.).rgb-.5)*1.3);
 }else{alb=B.x<-1.5?mix(A.rgb,D.rgb,vA.x)*(.75+.5*rum(vL*vec3(6.,6.,1.5)).r):A.rgb;ru=C.x;float b=abs(D.w);if(b>0.){vec3 r=rum(vL*B.y*.12).rgb-.5;alb*=1.+r.r*b*.8;N=normalize(N+r*b*.45);ru=clamp(ru+r.g*b*.4,.05,1.);}
  if(D.w<0.){vec2 c=vec2(.8*sign(vW.x),8.+6.8*floor((vW.y-8.)/6.8+.5));float d=length(vW.xy-c)*(1.+.12*(rum(vW*.8).r-.5))*150.;alb=mix(vec3(.17,.105,.055),vec3(.40,.28,.16),.5+.5*sin(d+rum(vW*2.).g*5.));}}
 // riflessi piu' larghi dove la normale cambia in fretta: niente sfarfallio
 vec3 nx=dFdx(N),ny=dFdy(N);ru=clamp(sqrt(ru*ru+min(.12,.5*(dot(nx,nx)+dot(ny,ny))*.25)),.05,1.);
 vec3 c=illumina(vW,N,Ng,max(alb,0.),ru,me,lac,ao,uVol,g);if(B.x==-1.&&dot(D.rgb,vec3(1))>0.)c+=D.rgb*(uSera*(D.r>4.?.55:.30)+.02);
 if(uFo.z>0.)c=nebbia(c,vW);o=vec4(c,1.);}`;
// ---------- foglie: ciuffi istanziati, il numero cala con la distanza e la misura cresce per compensare
export const fogliaV=/*glsl*/`
in vec3 aV;in vec4 aF;in vec4 iA,iQ; // aF: normale, caso foglia
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec3 uMn,uD;uniform vec4 uI,uFo;uniform float uVento;out vec3 vW,vN,vC;out vec3 vK; // uI: misura massima, compenso, quanti, caso dell'albero
vec3 gira(vec3 v,vec4 q){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){float w=floor(iA.w*65535.+.5),sc=floor(w/256.)/255.*uI.x,ao=mod(w,256.)/255.;float id=float(gl_InstanceID);sc*=uI.y*clamp((uI.z-id)/(uI.z*.12+1.),0.,1.);
 vec4 q=normalize(iQ);vec3 c=uMn+iA.xyz*uD,p=c+gira(aV*sc,q),n=gira(aF.xyz,q);float h=fract(sin(id*12.9898+uI.w*78.2)*43758.5);mat3 R=mat3(modelMatrix);vec4 P=modelMatrix*vec4(p,1.);
 float t=uFo.w,l=length(aV);float on=sin(t*.9+P.x*.55+P.y*.4)*.6+sin(t*1.7+P.y*.8)*.4,ra=.5+.5*sin(t*.31+P.x*.12+P.y*.17);P.xyz+=vec3(on,on*.5,0.)*uVento*ra*.5*c.z*c.z*.02;P.xyz+=vec3(sin(t*4.3+h*40.),cos(t*3.7+h*50.),sin(t*5.1+h*30.))*l*sc*uVento*(.35+ra)*.35;
 vW=P.xyz;vN=normalize(R*n);vC=normalize(R*gira(vec3(0,0,1),q));vK=vec3(fract((h+aF.w+uI.w*.35)*.5),ao,l);gl_Position=projectionMatrix*viewMatrix*P;}`;
export const fogliaF=COMUNE+/*glsl*/`
in vec3 vW,vN,vC,vK;uniform vec3 uC1,uC2,uC3;uniform vec2 uLu;uniform float uVol,uRg;out vec4 o;
void main(){if(vW.z<uTaglio)discard;float r=vK.x;vec3 alb=mix(uC1,uC2,smoothstep(.1,.9,r));alb=mix(alb,uC3,smoothstep(.88,.98,r));vec3 V=normalize(uOcchio-vW),N=normalize(vN);if(dot(N,V)<0.)N=-N;vec3 G=normalize(mix(N,normalize(vC),.38));float g=ign(gl_FragCoord.xy),ao=vK.y*vK.y*.65+vK.y*.35;float cuore=mix(.42,1.,smoothstep(.05,.75,vK.z/uRg));alb*=mix(cuore,1.,.35);ao*=cuore;
 float s=ombra(vW,G,g),nl=dot(N,uSole),dv=max(nl,0.),ds=max(-nl,0.);vec3 cal=alb*vec3(1.2,1.45,.7);vec3 c=uSoleC*s*(alb*(1.-uLu.x)*mix(dv,max(dot(G,uSole),0.),.35)*1.12+cal*uLu.x*.8*(ds+.22*dv)*(1.+.9*pow(max(dot(-V,uSole),0.),4.)));
 float vis;vec3 A=ambiente(vW,G,mix(ao,1.,.06),uVol,vis);c+=alb*A;float v2;c+=cal*uLu.x*.35*ambiente(vW,-G,ao,uVol,v2);
 vec3 H=normalize(V+uSole);float nv=max(dot(N,V),.05),fr=.04+.96*pow(1.-max(dot(V,H),0.),5.);if(nl>0.)c+=uSoleC*s*nl*fr*min(ggx(max(dot(N,H),0.),uLu.y)*smi(nl,nv,uLu.y)*PI,12.);c+=cielo(reflect(-V,N))*(.04+.5*pow(1.-nv,5.))*ao*mix(1.,vis,uVol)*.45;
 for(int i=0;i<5;i++){if(uLamp[i].w<=0.)continue;vec3 L=uLamp[i].xyz-vW;float d2=dot(L,L);c+=uLampC*alb*uLamp[i].w/(d2+.05)*(.4+.6*abs(dot(N,L/sqrt(d2))))*(.45+.55*ao);}
 if(uFo.z>0.)c=nebbia(c,vW);o=vec4(c,1.);}`;
export const NIENTE=/*glsl*/`precision highp float;void main(){}`;
// ---------- tele, schermo, carpe, acqua, scritta
export const telaF=COMUNE+/*glsl*/`
in vec3 vW,vN,vL,vNL;in vec2 vU,vA;flat in int vM;uniform sampler2D uT;uniform float uTipo;out vec4 o;
void main(){if(vW.z<uTaglio)discard;vec3 a=texture(uT,vU).rgb;if(uTipo>.5){vec3 N=normalize(vN),V=normalize(uOcchio-vW);o=vec4(a*1.35+cielo(reflect(-V,N))*.05,1.);}else{vec3 N=normalize(vN),V=normalize(uOcchio-vW);if(dot(N,V)<0.)N=-N;float g=ign(gl_FragCoord.xy),s=ombra(vW,N,g),nl=dot(N,uSole);a*=.9+.2*rum(vL*vec3(60.,8.,60.)).r;float v;vec3 c=a*2.6*(uSoleC*s*(max(nl,0.)*.75+max(-nl,0.)*.9)+ambiente(vW,N,.8,1.,v));c+=a*pow(1.-abs(dot(N,V)),3.)*.15*uOri;o=vec4(c,1.);}if(uFo.z>0.)o.rgb=nebbia(o.rgb,vW);}`;
export const carpaV=/*glsl*/`
in vec3 aV,aF;in vec4 iA;in vec4 iQ;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uFo;out vec3 vW,vN,vL;flat out float vH;
void main(){float t=uFo.w,s=iQ.x;vec3 p=aV;float k=smoothstep(.15,-.6,p.x);p.y+=sin(t*iQ.y-p.x*7.+iQ.z)*.10*k*k+sin(t*iQ.y*.5+iQ.z)*.02;vec2 d=vec2(cos(iA.w),sin(iA.w));p*=s;vec3 q=vec3(d.x*p.x-d.y*p.y,d.y*p.x+d.x*p.y,p.z);vN=vec3(d.x*aF.x-d.y*aF.y,d.y*aF.x+d.x*aF.y,aF.z);vW=q+iA.xyz;vL=aV;vH=iQ.z;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`;
export const carpaF=COMUNE+/*glsl*/`in vec3 vW,vN,vL;flat in float vH;out vec4 o;void main(){vec3 N=normalize(vN);float n=rum(vL*vec3(.9,1.1,.9)+vH*.37).r;vec3 a=mix(vec3(.86,.78,.68),fract(vH*3.7)<.35?vec3(.75,.33,.05):vec3(.78,.12,.03),smoothstep(.50,.56,n+max(0.,vL.z)*.25));if(fract(vH*5.3)<.3)a=mix(a,vec3(.02),smoothstep(.60,.64,rum(vL*1.6+vH).g));a*=.85+.3*rum(vL*9.).b;o=vec4(illumina(vW,N,N,a,.28,0.,.6,.9,0.,ign(gl_FragCoord.xy)),1.);}`;
export const acquaV=/*glsl*/`in vec3 aV;uniform mat4 viewMatrix,projectionMatrix,uRif;out vec3 vW;out vec4 vR;void main(){vW=aV;vR=uRif*vec4(aV,1.);gl_Position=projectionMatrix*viewMatrix*vec4(aV,1.);}`;
export const acquaF=COMUNE+/*glsl*/`
in vec3 vW;in vec4 vR;uniform sampler2D uRifT,uFondo;uniform float uRifSi;uniform vec4 uCerchi[4];out vec4 o;
vec2 onde(vec2 p,float t){vec2 a=rum(vec3(p*.23+vec2(t*.012,t*.007),t*.021)).rg-.5,b=rum(vec3(p*.71-vec2(t*.021,-t*.016),t*.045+.3)).gb-.5,c=rum(vec3(p*2.3+t*.05,t*.09)).rb-.5;vec2 n=a*.085+b*.05+c*.022;for(int i=0;i<4;i++){vec2 d=p-uCerchi[i].xy;float l=length(d),e=t-uCerchi[i].z;if(e>0.&&e<4.)n+=d/(l+.01)*sin((l-e*.55)*42.)*exp(-abs(l-e*.55)*9.)*exp(-e*1.1)*.16*uCerchi[i].w;}return n;}
void main(){vec3 V=normalize(uOcchio-vW);vec2 w=onde(vW.xy,uFo.w);vec3 N=normalize(vec3(w,1.));float nv=max(dot(N,V),.02),F=.02+.98*pow(1.-nv,5.);vec2 u=vR.xy/vR.w*.5+.5+w*vec2(.36,.62)*clamp(3./vR.w,.1,1.);vec3 R=reflect(-V,N);vec3 rf=uRifSi>.5?texture(uRifT,clamp(u,.001,.999)).rgb:cielo(vec3(R.xy,abs(R.z)));
 vec3 H=normalize(V+uSole);float s=ombra(vW,vec3(0,0,1),ign(gl_FragCoord.xy));rf+=uSoleC*s*min(ggx(max(dot(N,H),0.),.07)*.25,30.);float vis;vec3 A=ambiente(vW,vec3(0,0,1),1.,1.,vis);vec3 fondo=vec3(.030,.050,.028)*(A+uSoleC*s*.6);float prof=texture(uFondo,(vW.xy-vec2(.9,33.2))/7.4+.5).r;float op=mix(.40,.94,smoothstep(.0,.5,prof))/max(nv*1.2,.55);op=clamp(op,0.,.97);
 float al=F+(1.-F)*op;vec3 c=(rf*F*1.15+fondo*(1.-F)*op)/al;if(uFo.z>0.)c=nebbia(c,vW);o=vec4(c,al*smoothstep(-.02,.05,prof));}`;
export const scrittaF=/*glsl*/`precision highp float;in vec2 vU;uniform sampler2D uT;uniform vec4 uC;out vec4 o;uniform float uQuadro;void main(){float a=texture(uT,vU).a,g=fract(52.9829189*fract(dot(gl_FragCoord.xy+mod(uQuadro,64.)*5.588238,vec2(.06711056,.00583715))));if(a<.5||uC.a<g)discard;o=vec4(uC.rgb,0.);}`;
export const scrittaV=/*glsl*/`in vec3 aV;in vec2 aU;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uO,uX,uZ;out vec2 vU;void main(){vU=aU;gl_Position=projectionMatrix*viewMatrix*vec4(uO+uX*aV.x+uZ*aV.y,1.);}`;
// ---------- foglie che cadono, lucciole, vapore, polvere nel sole
export const particelleV=/*glsl*/`in vec2 aV;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uOcchio;uniform vec4 uFo,uParte;out vec2 vU;out vec4 vC;out vec3 vW;flat out float vT;
void main(){float t=uFo.w,ti=iB.w;vec3 c;float a=1.,r=iB.x;vU=aV;vT=ti;if(ti<1.5){float d=9.+iB.y*7.,f=fract(t/d+iB.z);vec3 k=vec3(6.5,9.,3.6);c=vec3(iA.xy,0.)*vec3(k.xy,0.)+vec3(sin(t*.7+iA.w)*.25+f*.9,cos(t*.5+iA.w)*.2,3.4-f*3.4);vec2 b=uOcchio.xy+vec2(0.,2.5);c.xy=b+mod(c.xy-b+k.xy*.5,k.xy)-k.xy*.5;a=min(1.,min(f*8.,(1.-f)*8.));float g=t*(1.+iB.y)+iA.w;vec3 x=vec3(cos(g),sin(g)*.6,sin(g)*.8),y=normalize(cross(x,vec3(sin(g*.7),cos(g*.7),.4)));c+=(x*aV.x+y*aV.y)*r;a*=ti<.5?uParte.x:uParte.y;}
 else{vec3 X=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),Y=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);if(ti<2.5){c=iA.xyz+vec3(sin(t*.4+iA.w),cos(t*.3+iA.w*2.),sin(t*.6+iA.w*3.)*.4)*.4;a=pow(max(0.,sin(t*(.9+iB.y*.5)+iA.w*2.)),3.)*uParte.z;}else if(ti<3.5){float f=fract(t*.16+iB.z);c=iA.xyz+vec3(sin(f*5.+iA.w+t*.4)*.018*f,0.,f*.26);r*=.4+f*1.6;a=sin(f*3.14)*uParte.w;}else{vec3 k=vec3(5.,6.,2.6);vec3 b=uOcchio+vec3(0.,2.2,.1);c=iA.xyz*k+vec3(sin(t*.11+iA.w)*.4,t*.03,cos(t*.13+iA.w)*.3);c=b+mod(c-b+k*.5,k)-k*.5;a=.5;}c+=(X*aV.x+Y*aV.y)*r;}
 vW=c;vC=vec4(iB.y,iB.z,iA.w,a);gl_Position=projectionMatrix*viewMatrix*vec4(c,1.);if(a<.003)gl_Position=vec4(2.,2.,2.,1.);}`;
export const particelleF=COMUNE+/*glsl*/`in vec2 vU;in vec4 vC;in vec3 vW;flat in float vT;out vec4 o;
void main(){float s=ombra1(vW);if(vT<1.5){vec2 p=vU;float m,b;if(vT<.5){float a=atan(p.x,p.y),l=length(p);b=abs(a);m=l-(.24+.74*max(max(1.-b/.40,.92*(1.-abs(b-.86)/.38)),.62*(1.-abs(b-1.75)/.42)));m=min(m,max(abs(p.x)-.035,abs(p.y+.45)-.45));}else m=length(p*vec2(1.5,1.)+vec2(0,.1*p.x))-.8;if(m>0.)discard;vec3 a=vT<.5?mix(vec3(.55,.05,.02),vec3(.75,.28,.04),vC.x):mix(vec3(.85,.45,.55),vec3(.8,.2,.35),vC.x);float v;vec3 c=a*(uSoleC*s*.8+ambiente(vW,vec3(0,0,1),1.,1.,v));o=vec4(c,vC.a);}
 else{float d=length(vU),g=exp(-d*d*5.);if(vT<2.5)o=vec4(vec3(.9,1.,.35)*6.*(g*.35+exp(-d*d*60.)*2.),g*vC.a);else if(vT<3.5)o=vec4(uOri*.8+uLampC*.25,g*vC.a*.10);else o=vec4(uSoleC*(.4+1.6*pow(max(dot(normalize(vW-uOcchio),uSole),0.),3.))*s,g*.22*vC.a);}}`;
