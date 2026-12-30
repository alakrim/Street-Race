# frente do Gol: para-choque, boca, saia, arco e grade modelados sobre as medidas da foto (y=0 no eixo dianteiro)
def dados(o):
    me=o.data;me.calc_loop_triangles();return np.array([v.co[:] for v in me.vertices]),np.array([t.vertices[:] for t in me.loop_triangles])
def troca(o,v,f):
    me=bpy.data.meshes.new(o.data.name+'_n');us,ix=np.unique(f,return_inverse=True);me.from_pydata([tuple(p) for p in v[us]],[],ix.reshape(-1,3).tolist());me.materials.append(o.data.materials[0]);o.data=me
ZT=.572;AF=(-.045,.300,.345);RB=.400
quem={o.name[2:].split('__')[0]:o for o in novos}
pin=quem['carro_0'];v_,f_=dados(pin);bs=BVHTree.FromPolygons(v_.tolist(),f_.tolist())
def lado(y,z):
    h=bs.ray_cast(Vector((1.5,y,z)),Vector((-1,0,0)),1.1);return None if h[0] is None else h[0][0]
def frente(x,z):
    h=bs.ray_cast(Vector((x,1.6,z)),Vector((0,-1,0)),1.3);return None if h[0] is None else h[0][1]
# limpa o que será refeito
m_=Malha(v_,f_,['p']*len(f_))
m_.pinta(lambda p:np.max([p[:,2]-ZT,.15-p[:,1]],0),'fora')
m_.pinta(lambda p:np.max([np.hypot(p[:,1]-AF[0],p[:,2]-AF[1])-RB,.45-np.abs(p[:,0])],0),'fora',['p']);m_.tira(m_.m=='fora')
# as barras da grade e o miolo antigo também saem
def corta_obj(nm,dentro):
    o=quem.get(nm)
    if o is None: print('sem',nm);return
    v,f=dados(o);k=dentro(v[f].mean(1));troca(o,v,f[~k]) if (~k).any() else (novos.remove(o),bpy.data.objects.remove(o))
troca(pin,m_.v,m_.f)
corta_obj('Cube.003_0',lambda c:c[:,1]>.20);corta_obj('Cube.012_0',lambda c:c[:,1]>.05)
corta_obj('carro_1',lambda c:(c[:,1]>.40)&(c[:,2]<.60)|((np.hypot(c[:,1]-AF[0],c[:,2]-AF[1])<RB)&(np.abs(c[:,0])>.60)&(c[:,1]>-.45)))
for n_ in('carro_3','carro_4','carro.001_0','carro.002_0','carro.002_1','carro.003_0','carro.006_0'): corta_obj(n_,lambda c:np.ones(len(c),bool))
# lábio do arco: segue a chapa em volta e engorda na beira
th_=np.radians(np.linspace(-15,195,64));base=[];inc=[]
for t in th_:
    dy,dz=-math.cos(t),math.sin(t);q=[lado(AF[0]+r*dy,AF[1]+r*dz) for r in(RB+.004,RB+.045)];base.append(q[0] if q[0] and q[0]>.55 else np.nan);inc.append((q[1]-q[0])/.041 if q[0] and q[1] and q[1]>.55 else np.nan)
def enche(a,n):
    a=np.array(a,float);i=np.arange(len(a));ok=~np.isnan(a);a=np.interp(i,i[ok],a[ok]);k=np.exp(-(np.arange(-n*2,n*2+1)/n)**2);k/=k.sum();return np.convolve(np.pad(a,2*n,'edge'),k,'valid')
base_=np.where(np.degrees(th_)>128,np.nan,base);base_=enche(base_,2);inc=enche(np.clip(np.where(np.degrees(th_)>128,np.nan,inc),-.25,.15),5)
def Xf(y,z):
    """lado do carro perto do arco dianteiro"""
    y,z=np.asarray(y,float),np.asarray(z,float);r=np.hypot(y-AF[0],z-AF[1]);t=np.arctan2(z-AF[1],-(y-AF[0]));t=np.where(t<-1.6,t+2*math.pi,t);return np.interp(t,th_,base_)+np.interp(t,th_,inc)*(r-RB)
LAB=lambda r:.0075*np.exp(-(np.maximum(r-(AF[2]+.007),0)/.012)**2)
rs=[RB+.0015,.380,.366,.357,.351,.3465,.345,.345];av=[0,0,0,0,0,-.0012,-.005,-.045];gr=np.radians(np.linspace(-14.5,142,44));tt=[t for t in gr]
A_=np.array([[(float(Xf(AF[0]-r*math.cos(t),AF[1]+r*math.sin(t)))+float(LAB(r))+a,AF[0]-r*math.cos(t),AF[1]+r*math.sin(t)) for r,a in zip(rs,av)] for t in tt])
# até onde o para-choque começa
nr_=len(rs);F_=[]
for i in range(len(tt)-1):
    for j in range(nr_-1): a,b,c,d=i*nr_+j,(i+1)*nr_+j,(i+1)*nr_+j+1,i*nr_+j+1;F_+=[[a,b,c],[a,c,d]]
mA=Malha(A_.reshape(-1,3),F_,['p']*len(F_));mA.pinta(lambda p:np.maximum(p[:,2]-ZT,.05-p[:,1]),'fora');mA.tira(mA.m=='fora');AV,F_=mA.v,mA.f
g=np.cross(AV[F_[:,1]]-AV[F_[:,0]],AV[F_[:,2]]-AV[F_[:,0]]);
if g[:,0].sum()<0: F_=F_[:,::-1];g=-g
def suave(V,F):
    g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);n=np.zeros_like(V);np.add.at(n,F.ravel(),np.repeat(g,3,0));return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
NA=suave(AV,F_)[F_];espelha('arco_f',AV,F_,np.array(['pintura']*len(F_),object),NA)
arco(AF[0],AF[1],AF[2]+.002,lambda y,z:float(Xf(y,z))-.004,.44)
# para-choque: contornos exatos no plano (s,z) da casca, triangulados com o mínimo de pontos
from mathutils.geometry import delaunay_2d_cdt

Yc=interp([(.200,.792),(.225,.803),(.260,.811),(.300,.816),(.335,.826),(.40,.846),(.46,.852),(.515,.853),(.545,.849),(.575,.838),(.60,.829)])
def Xs(y,z):
    y,z=np.asarray(y,float),np.asarray(z,float);t=np.clip((z-.535)/.037,0,1);r=np.hypot(y-AF[0],z-AF[1]);return .7015-.150*(y-.466)-.30*np.clip(y-.62,0,1)**2-.0085*t*t*(3-2*t)-.012*np.clip((.30-z)/.1,0,1)**2+LAB(r)*(y>AF[0])
def Ff(p):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];k=.127-.013*np.clip((z-.53)/.045,0,1);return suave_max(x-Xs(y,z),(y-Yc(z)+k*(x/.60)**2.35)*.93,.062)
def casca(q):
    """(s,z) -> ponto: leque a partir de (0,.30) na frente, reto no lado"""
    s,z=q[:,0],q[:,1];t=np.maximum(math.pi/2-s,0);y0=.30-np.maximum(s-math.pi/2,0)*.68;return raiz(Ff,np.c_[0*s,y0,z],np.c_[np.cos(t),np.sin(t),0*s])
def s_de(x,z):
    x,z=np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(z,float));p=raiz(Ff,np.c_[x,0*x+.30,z],np.tile([0,1.,0],(len(x),1)));return math.pi/2-np.arctan2(p[:,1]-.30,x)
s_arco=lambda z:math.pi/2+(.30-(AF[0]+np.sqrt(AF[2]**2-(np.asarray(z)-AF[1])**2)))/.68
def arr(pol,r,n=4):
    c=[np.array(p,float) for p in pol];o=[]
    for i in range(len(c)):
        a,b,d=c[i-1],c[i],c[(i+1)%len(c)];u=(a-b)/np.linalg.norm(a-b);v=(d-b)/np.linalg.norm(d-b);R=r[i] if hasattr(r,'__len__') else r;t=min(R,.48*np.linalg.norm(a-b),.48*np.linalg.norm(d-b))
        for k in(np.linspace(0,1,n) if R else [0]): o.append((1-k)**2*(b+u*t)+2*k*(1-k)*b+k*k*(b+v*t))
    return np.array(o)
def fino(q,d=.05,fecha=True):
    o=[]
    for i in range(len(q)-(0 if fecha else 1)):
        a,b=q[i],q[(i+1)%len(q)];n=max(1,int(np.ceil(np.linalg.norm(b-a)/d)));o+=[a+(b-a)*k/n for k in range(n)]
    if not fecha: o.append(q[-1])
    return np.array(o)
def cresce(q,d):
    ar=sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)));t=np.roll(q,-1,0)-np.roll(q,1,0);n=np.c_[t[:,1],-t[:,0]]/(np.linalg.norm(t,axis=1)[:,None]+1e-12);return q+n*d*(1 if ar>0 else -1)
BE=arr([(.352,.352),(.334,.436),(.560,.441),(.648,.430),(.678,.396),(.655,.362),(.560,.352)],[.022,.022,0,.030,.030,.030,0]);BC=arr([(-.286,.440),(-.236,.336),(.236,.336),(.286,.440)],[.016,.020,.020,.016])
BE=fino(BE,.05);BC=fino(BC,.06);BEm,BCm=cresce(BE,.009),cresce(BC,.009)
C_=[];E_=[]
def linha(q,fecha=True):
    q=np.asarray(q,float);b=len(C_);C_.extend(q.tolist());m=len(q);E_.extend([(b+i,b+(i+1)%m) for i in range(m if fecha else m-1)])
S=lambda q:np.c_[s_de(q[:,0],q[:,1]),q[:,1]]
ZI,ZL,ZA,ZB=.205,.298,.515,.558
zz=np.linspace(ZI,ZT,16);sa=np.c_[s_arco(zz),zz];ss=np.r_[np.linspace(0,.95,9),np.linspace(1.03,1.50,11)]
linha(np.concatenate([[(0,ZI)],sa,[(0,ZT)]]))
linha([(0,ZL),(float(s_arco(ZL)),ZL)],False);sf=lambda z:math.pi/2+(.30-(.392+(z-.5365)*.35))/.68
fr_=lambda y,z:s_de(Xs(y,z)-.004,z)[0]
e0,e1=1.415,1.440
linha([(0,ZA),(e0,ZA),(e1,ZB),(0,ZB)],False)
lE,lEm=S(BE),S(BEm);linha(lE);linha(lEm)
d_=lambda q:[(max(a,0.),b) for a,b in q]
meio=lambda q:np.array([(s_de(x,z)[0],z) for x,z in q if x>=-1e-6])
def meia(q):
    q=[tuple(p) for p in q if p[0]>1e-3];q.sort(key=lambda p:p[1]);z0,z1=q[0][1],q[-1][1];i=[k for k in q];o=S(np.array(i));return np.concatenate([[(0,z0)],o,[(0,z1)]])
def mc(q):
    # metade direita, na ordem de baixo para cima pela ponta de fora
    r=[p for p in q if p[0]>.02];a=max(r,key=lambda p:p[0]);bx=sorted([p for p in r if p[1]<.345],key=lambda p:p[0]);ci=sorted([p for p in r if p[1]>=.345],key=lambda p:(p[1],p[0]));cc=[p for p in ci if p[0]>=a[0]-.02 and p[1]<a[1]+1e-6 or False];lat=[p for p in ci if p not in []];top=sorted([p for p in r if p[1]>q[:,1].max()-.003],key=lambda p:-p[0]);lat=[p for p in ci if not any(p is t for t in top)]
    L=bx+lat+top;z0,z1=q[:,1].min(),q[:,1].max();o=S(np.array(L));return np.concatenate([[(0,z0)],o,[(0,z1)]])
lC,lCm=mc(BC),mc(BCm);linha(lC);linha(lCm)
zg=[.235,.268,.325,.350,.375,.40,.425,.455,.48,.5365]
def perto_l(p,q,d):
    q=np.asarray(q);r=np.roll(q,-1,0);e=r-q;t=np.clip(((p-q)*e).sum(1)/((e*e).sum(1)+1e-12),0,1);return np.linalg.norm(q+e*t[:,None]-p,axis=1).min()<d
def dentro(p,q):
    x,y=p;c=False
    for i in range(len(q)):
        (x0,y0),(x1,y1)=q[i-1],q[i]
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
    return c
for z in zg:
    for s in np.r_[ss[1:],np.linspace(1.56,1.66,3)]:
        p=np.array([s,z])
        if s<s_arco(z)-.02 and not any(perto_l(p,q,.012) or dentro(p,q) for q in(lEm,lCm)): C_.append((s,z))
for z in(ZI,ZL,ZA,ZB,ZT):
    for s in ss[1:]:
        if z in(ZA,ZB) and s>e0-.03: continue
        C_.append((s,z))
vv,_,ff,_,_,_=delaunay_2d_cdt([Vector(p) for p in C_],E_,[],1,1e-6);vv=np.array([(p[0],p[1]) for p in vv]);ff=np.array([t for t in ff if len(t)==3]);ce=vv[ff].mean(1)
print('para-choque novo:',len(vv),'pontos',len(ff),'faces')
B=casca(vv);n=grad(Ff,B)
# em cima encosta na chapa que ficou
sg=np.linspace(0,1.98,60);tb=casca(np.c_[sg,0*sg+ZT]);dif=[]
for c in tb:
    m=np.array([c[0],c[1]-.30,0]) if c[1]>.30 else np.array([1.,0,0]);m/=np.linalg.norm(m);h=bs.ray_cast(Vector((*(c[:2]+m[:2]*.2),ZT+.004)),Vector(-m),.30);d=(np.array(h[0])-c)@m if h[0] is not None else np.nan;dif.append(d if abs(d)<.03 else np.nan)
dif=enche(dif,1);print('encosto do para-choque (mm)',(dif[::6]*1000).round(0).tolist())
w=np.clip((vv[:,1]-.520)/(ZT-.520),0,1);w=w*w*(3-2*w);m=np.c_[B[:,0],np.maximum(B[:,1]-.30,0),0*w];m/=np.linalg.norm(m,axis=1)[:,None]+1e-12;B=B+m*(np.interp(vv[:,0],sg,dif)*w)[:,None]
mat_=np.full(len(ff),'pintura',object)
for i,c in enumerate(ce):
    if dentro(c,lE) or dentro(c,lC): mat_[i]='boca'
    elif c[1]<ZL: mat_[i]='plastico'
    elif ZA<c[1]<ZB and c[0]<e0+(c[1]-ZA)/(ZB-ZA)*(e1-e0): mat_[i]='friso'
A3=B[ff];g=np.cross(A3[:,1]-A3[:,0],A3[:,2]-A3[:,0]);kk=(g*n[ff].mean(1)).sum(1)<0;ff[kk]=ff[kk][:,::-1]
# beira da boca: cai 7 mm para dentro com a normal virando para o furo
nn_=n.copy();V=B.copy();miolo=np.unique(ff[mat_=='boca'])
for i in miolo:
    q=lE if perto_l(vv[i],lE,.004) else lC;cx=q[:,0].mean() if q is lE else .0
    e=np.roll(q,-1,0)-np.roll(q,1,0);j=np.linalg.norm(q-vv[i],axis=1).argmin();t3=casca(np.array([q[j-1]]))[0]-casca(np.array([q[(j+1)%len(q)]]))[0]
    if vv[i][0]<1e-6: t3=np.array([1.,0,0])
    w=np.cross(t3,n[i]);w/=np.linalg.norm(w)+1e-12;c3=casca(np.array([[max(q[:,0].mean(),.05),q[:,1].mean()]]))[0]
    if w@(c3-B[i])<0: w=-w
    V[i]=B[i]-n[i]*.007;nn_[i]=n[i]*.5+w*.87
def degrau(V,F,M,FN,k,n,off,mat_par,mat_f,eixo=True):
    """move a região k por off ao longo de n (positivo = para fora) e fecha as laterais; no eixo do carro não há parede"""
    from collections import Counter
    ed=Counter();di={}
    for t in F[k]:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): e=(min(a,b),max(a,b));ed[e]+=1;di[e]=(a,b)
    nv=len(V);V2=np.r_[V,V+n*off];F2=F.copy();F2[k]+=nv;M2=M.copy();M2[k]=mat_f;W=[];WN=[]
    for e,c in ed.items():
        if c==1:
            a,b=di[e]
            if eixo and max(abs(V[a][0]),abs(V[b][0]))<1e-4: continue
            w=np.cross(V[b]-V[a],n[a]);w/=np.linalg.norm(w)+1e-12
            if off<0: w=-w;W+=[[a,b+nv,b],[a,a+nv,b+nv]]
            else: W+=[[a,b,b+nv],[a,b+nv,a+nv]]
            WN+=[[w,w,w]]*2
    return V2,np.r_[F2,np.array(W,int).reshape(-1,3)],np.r_[M2,np.array([mat_par]*len(W),object)],np.r_[FN,np.array(WN,float).reshape(-1,3,3)]
FN=nn_[ff];FN[mat_=='boca']=n[ff][mat_=='boca']
V2,F2,M2,N2=degrau(V,ff,mat_,FN,mat_=='boca',np.tile([0,1.,0],(len(V),1)),-.050,'pintura','fosco')
V2,F2,M2,N2=degrau(V2,F2,M2,N2,M2=='friso',np.r_[n,n],.009,'friso','friso');print('faces do para-choque por lado',len(F2))
espelha('parachoque_f',V2,F2,M2,N2)
# saia do assoalho atrás do para-choque e fundo escuro
bloco('fundo_f',(0,.56,.40),(1.10,.05,.34),'fosco',0)
# grade: moldura, quatro lâminas largas sobre fundo preto, curvas como o nariz; o emblema é um disco desenhado
def nariz(x): return .812-.42*np.abs(x)**2.05
yn=lambda x,z:nariz(x)-(z-.62)*.42
BG=arr([(-.312,.729),(-.270,.650),(-.200,.6085),(.200,.6085),(.270,.650),(.312,.729)],[0,.05,.05,.05,.05,0],6);BG=fino(BG,.05)
pin=quem['carro_0'];v_,f_=dados(pin);m_=Malha(v_,f_,['p']*len(f_))
# as laterais entre a grade e os faróis não existem na malha antiga: sai o resto e entra um remendo liso
xh=lambda z:.327+(z-.61)*.27
RE_=np.array([(-.352,.7305),(-.324,.598),(-.200,.598),(-.200,.6085),(.200,.6085),(.200,.598),(.324,.598),(.352,.7305)])
fg=lambda p:np.max([sdf_pol(p[:,[0,2]],RE_),.60-p[:,1]],0)
am=[(x,frente(x,z),z) for z in(.578,.586,.594) for x in(.18,.21,.24,.27,.30,.33)]+[(x,y,z) for x,y,z in((.25,.7975,.605),(.262,.785,.625),(.272,.769,.645),(.287,.7535,.665),(.297,.739,.685),(.307,.7225,.705),(.323,.764,.610),(.332,.742,.662),(.350,.710,.709),(.20,.815,.608),(.23,.806,.612))]
am=np.array([a for a in am if a[1]]);bq=lambda x,z:np.stack([0*x+1,x,z,x*x,x*z,z*z,x**3,x*x*z],-1);cq=np.linalg.lstsq(bq(am[:,0]-.27,am[:,2]-.65),am[:,1],rcond=None)[0];yr=lambda x,z:bq(np.asarray(x)-.27,np.asarray(z)-.65)@cq;print('remendo da frente: erro máximo %.1f mm'%(np.abs(yr(am[:,0],am[:,2])-am[:,1]).max()*1000))
m_.pinta(fg,'fora');m_.tira(m_.m=='fora')
bd=BG[(BG[:,0]>.19)&((BG[:,1]<.7285)|(BG[:,0]>.3115))];bd=bd[np.argsort(bd[:,1]+bd[:,0]*1e-3)];hw=lambda z:float(np.interp(z,bd[:,1],bd[:,0]))
V=[];nl,ncx=11,6
for z in np.r_[.5975,.6085,np.linspace(.617,.7305,nl-2)]:
    a,b=(.198 if z<.6086 else hw(z)-.002),float(xh(z))+.004
    for x in np.linspace(a,b,ncx): V.append((x,float(yr(x,z))+(.0006 if z<.6 else 0),z))
V=np.array(V);F=[]
for i in range(nl-1):
    for j in range(ncx-1): a=i*ncx+j;F+=[[a,a+1,a+ncx+1],[a,a+ncx+1,a+ncx]]
F=np.array(F);nq=suave(V,F);
if nq[:,1].mean()<0: F=F[:,::-1];nq=-nq
espelha('remendo_f',V,F,np.array(['pintura']*len(F),object),nq[F])
# a testa do capô tem um recorte alto demais para o emblema deste carro
bo=.030*np.clip(1-(m_.v[:,0]/.062)**2,0,1);k=(m_.v[:,1]>.60)&(m_.v[:,2]>.7305)&(np.abs(m_.v[:,0])<.062);fa=np.clip(1-(m_.v[:,2]-.714-bo)/.045,0,1);m_.v[:,2]-=np.where(k,.92*bo*np.clip((m_.v[:,2]-.722)/(bo+1e-6),0,1)*fa*fa*(3-2*fa),0)
# lábio do capô: reto por cima da grade, no lugar do recorte
am=[(x,frente(x,z),z) for z in np.arange(.738,.812,.006) for x in np.linspace(0,.33,14) if not(x<.085 and z<.779)];am=np.array([a for a in am if a[1] and a[1]>.60],float)
bc=lambda x,z:np.stack([0*x+1,z,z*z,z**3,x*x,x*x*z,x*x*z*z,x**4,x**4*z],-1);cc_=np.linalg.lstsq(bc(am[:,0]*3,(am[:,2]-.77)*20),am[:,1],rcond=None)[0]
for _ in range(3):
    rs_=bc(am[:,0]*3,(am[:,2]-.77)*20)@cc_-am[:,1];o_=np.abs(rs_)<max(.003,2*np.std(rs_));am=am[o_];cc_=np.linalg.lstsq(bc(am[:,0]*3,(am[:,2]-.77)*20),am[:,1],rcond=None)[0]
yc=lambda x,z:bc(np.abs(np.asarray(x,float))*3,(np.asarray(z,float)-.77)*20)@cc_;print('lábio do capô: erro %.1f mm'%(np.abs(rs_[o_]).max()*1000),len(am))
m_.pinta(lambda p:np.max([np.abs(p[:,0])-.316,.60-p[:,1],p[:,2]-.779],0),'fora');m_.tira((m_.m=='fora')&(m_.v[m_.f][...,2].mean(1)>.7306))
xs_=np.linspace(-.317,.317,23);V=[]
for z,o in((.7800,0),(.770,0),(.758,0),(.747,0),(.7385,0),(.7325,-.0006),(.7290,-.0024),(.7270,-.0055),(.7265,-.030)): V+=[(x,float(yc(x,max(z,.7385)))+o+(z-.7385)*-.10*(z<.7385),z) for x in xs_]
V=np.array(V);F=[];nx_=len(xs_)
for i in range(8):
    for j in range(nx_-1): a=i*nx_+j;F+=[[a,a+1,a+nx_+1],[a,a+nx_+1,a+nx_]]
F=np.array(F);nq=suave(V,F)
if nq[:nx_*4,1].mean()<0: F=F[:,::-1];nq=-nq
cola('remendo_f_capo',V,F,np.array(['pintura']*len(F),object))
troca(pin,m_.v,m_.f)
corta_obj('carro_1',lambda c:(c[:,1]>.55)&(np.abs(c[:,0])<.34)&(c[:,2]<.735))
bs2=BVHTree.FromPolygons(m_.v.tolist(),m_.f.tolist());ys=[]
qo=cresce(BG,.006);qo[:,1]=np.minimum(qo[:,1],.7268)
for x,z in qo:
    if abs(x)>.198: ys.append(float(yr(abs(x),z)));continue
    h=bs2.ray_cast(Vector((x,1.6,z)),Vector((0,-1,0)),1.1);ys.append(h[0][1] if h[0] is not None and h[0][1]>.62 else np.nan)
ys=np.array(ys);i_=np.arange(len(ys));ok=~np.isnan(ys)&(qo[:,1]<.728);ys=np.interp(i_,i_[ok],ys[ok],period=len(ys));V=[];F=[]
for (a,b),y in zip(qo,ys): V+=[(a,y-.004,b),(a,y+.0025,b)]
for (a,b),y in zip(cresce(BG,-.004),ys): V+=[(a,y+.0025,b)]
for (a,b),y in zip(cresce(BG,-.004),ys): V+=[(a,y-.045,b)]
m=len(qo);ix=lambda c,i:(2*(i%m)+c) if c<2 else 2*m+(i%m) if c==2 else 3*m+(i%m)
V=np.array(V)
for i in range(m):
    if min(qo[i][1],qo[(i+1)%m][1])>.7262: continue
    for a in(0,1,2): F+=[[ix(a,i),ix(a,i+1),ix(a+1,i+1)],[ix(a,i),ix(a+1,i+1),ix(a+1,i)]]
F=np.array(F);c0=np.array([0,.70,.66]);g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ce=V[F].mean(1);t=np.array([0,1,2]*0+[0]);fr2=np.abs(g[:,1])>.7*np.linalg.norm(g,axis=1);inv=np.where(fr2,g[:,1]<0,((ce-c0)*g*[1,0,1]).sum(1)>0);k0=np.arange(len(F))//2%3==0;inv=np.where(k0,((ce-c0)*g*[1,0,1]).sum(1)<0,inv);F[inv]=F[inv][:,::-1];cola('grade_moldura',V,F,np.array(['plastico']*len(F),object))
ysl=lambda x,z:yn(x,z)+(float(yr(abs(x),z))-yn(x,z))*np.clip((abs(x)-.18)/.08,0,1)
for zc_,hx in((.6275,.226),(.6485,.256),(.6695,.273),(.6905,.285),(.7115,.296)):
    xs_=np.linspace(-hx,hx,13);pf=[(-.0065,-.034),(-.0065,-.010),(-.002,-.006),(.0055,-.008),(.0065,-.034)];V=[];F=[]
    for x in xs_:
        for a,b in pf: V.append((x,ysl(x,zc_)+b,zc_+a))
    k=len(pf)
    for i in range(len(xs_)-1):
        for j in range(k-1): a=i*k+j;F+=[[a,a+1,a+k+1],[a,a+k+1,a+k]]
    V=np.array(V);F=np.array(F);g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if g[:,1].sum()<0: F=F[:,::-1]
    cola('grade_f',V,F,np.array(['plastico']*len(F),object))
V=[];xs_=np.linspace(-.315,.315,9)
for x in xs_: V+=[(x,ysl(x,.600)-.045,.600),(x,ysl(x,.742)-.045,.742)]
F=[];[F.extend([[2*i,2*i+3,2*i+1],[2*i,2*i+2,2*i+3]]) for i in range(8)];V=np.array(V);F=np.array(F);g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=F if g[:,1].sum()>0 else F[:,::-1];cola('grade_fundo',V,F,np.array(['fosco']*len(F),object))
