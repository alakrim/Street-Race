# Uno: para-choques, arcos, faróis, grade, lanternas e guarnições refeitos sobre as medidas da carroceria.
# Roda dentro de det_uno.py, com P,N,CC_,UV_,PAP,MO,OB_,cen_ já em metros (y para a frente, z para cima).
from malha import sdf_pol
def atualiza(k,novos):
    """tira k e acrescenta sopas (P,N,cor,uv,papel,obj)"""
    global P,N,CC_,UV_,PAP,MO,OB_,cen_
    k=~k;novos=[x for x in novos if len(x[0])]
    P=np.concatenate([P[k]]+[x[0] for x in novos]);N=np.concatenate([N[k]]+[x[1] for x in novos]);CC_=np.concatenate([CC_[k]]+[x[2] for x in novos]);UV_=np.concatenate([UV_[k]]+[x[3] for x in novos])
    PAP=np.concatenate([PAP[k]]+[np.array([x[4]]*len(x[0]),object) if isinstance(x[4],str) else x[4] for x in novos]);OB_=np.concatenate([OB_[k]]+[np.array([x[5]]*len(x[0])) if isinstance(x[5],str) else x[5] for x in novos]);MO=np.concatenate([MO[k]]+[np.array(['x']*len(x[0]),object) for x in novos]);cen_=P.mean(1)
def divide(A,d):
    """corta a sopa A [n,3,c] onde d troca de sinal; devolve (negativa, positiva, origem de cada uma)"""
    d=np.where(np.abs(d)<1e-5,1e-5,d);ng=(d<0).sum(1);R=[[A[ng==3]],[A[ng==0]]];I=[[np.where(ng==3)[0]],[np.where(ng==0)[0]]]
    for q,s in((1,0),(2,1)):
        ii=np.where(ng==q)[0]
        if not len(ii): continue
        so=((d[ii]<0) if q==1 else (d[ii]>0)).argmax(1);o=(so[:,None]+np.arange(3))%3;a=A[ii[:,None],o];e=d[ii[:,None],o]
        t=e[:,0]/(e[:,0]-e[:,1]);u=e[:,0]/(e[:,0]-e[:,2]);X=a[:,0]+(a[:,1]-a[:,0])*t[:,None];Y=a[:,0]+(a[:,2]-a[:,0])*u[:,None]
        R[s]+=[np.stack([a[:,0],X,Y],1)];I[s]+=[ii];R[1-s]+=[np.stack([X,a[:,1],a[:,2]],1),np.stack([X,a[:,2],Y],1)];I[1-s]+=[ii,ii]
    return np.concatenate(R[0]),np.concatenate(R[1]),np.concatenate(I[0]),np.concatenate(I[1])
def fatia(k,fun,papel=None,cor=None):
    """corta as faces k por fun(p)<0; o lado negativo sai (papel None) ou muda de papel e cor"""
    A=np.concatenate([P[k],N[k],CC_[k],UV_[k]],2);a,b,ia,ib=divide(A,fun(P[k].reshape(-1,3)).reshape(-1,3));pk,ok_=PAP[k],OB_[k]
    f=lambda A,pp,oo:(A[...,:3],A[...,3:6]/(np.linalg.norm(A[...,3:6],axis=2,keepdims=True)+1e-9),A[...,6:10],A[...,10:12],pp,oo);n=[f(b,pk[ib],ok_[ib])]
    if papel is not None:
        x=f(a,np.array([papel]*len(a),object) if papel!='=' else pk[ia],ok_[ia])
        if cor: x[2][:]=hexa(cor)
        n.append(x)
    atualiza(k,n)
def normais(T,ang=38):
    """normais por canto, com quina viva onde as faces se dobram mais que ang"""
    g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=np.linalg.norm(g,axis=1)[:,None]+1e-15;u=g/a;_,ix=np.unique(T.reshape(-1,3).round(5),axis=0,return_inverse=True);ix=ix.reshape(-1,3);viz={};c=math.cos(math.radians(ang))
    for f in range(len(T)):
        for j in range(3): viz.setdefault(ix[f,j],[]).append(f)
    r=np.zeros_like(T)
    for f in range(len(T)):
        for j in range(3):
            q=np.array(viz[ix[f,j]]);q=q[u[q]@u[f]>c];s=g[q].sum(0);r[f,j]=s/(np.linalg.norm(s)+1e-15)
    return r
def grelha(V,fora=None):
    """V[linhas,colunas,3] -> triângulos virados para `fora` (função centro -> direção)"""
    a,b,c,d=V[:-1,:-1],V[:-1,1:],V[1:,1:],V[1:,:-1];T=np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)]);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T=T[np.linalg.norm(g,axis=1)>2e-9];g=g[np.linalg.norm(g,axis=1)>2e-9]
    if fora is not None:
        if (g*fora(T.mean(1))).sum()<0: T=T[:,::-1]
    return T
def mete(T,papel,cor,ob,n=None,espelho=True,ang=38):
    """acrescenta ao carro; com espelho, os dois lados"""
    n=normais(T,ang) if n is None else n
    if espelho: M=np.array([-1,1,1.]);T,n=np.concatenate([T,(T*M)[:,::-1]]),np.concatenate([n,(n*M)[:,::-1]])
    atualiza(np.zeros(len(P),bool),[(T,n,np.broadcast_to(hexa(cor),(len(T),3,4)).copy(),np.zeros((len(T),3,2)),papel,ob)])
class Planta:
    """contorno visto de cima, meio carro: frente quase reta, canto arredondado e lado reto"""
    def __init__(s,frente,lado,xc,yc,n=40):
        # frente(x)->y até xc; lado(y)->x a partir de yc; bézier no canto
        x=np.linspace(0,xc,30);a=np.c_[x,frente(x)];p0,p2=a[-1],np.array([lado(yc),yc]);e=1e-3;d0=np.array([e,frente(xc+e)-frente(xc)]);sg=np.sign(p2[1]-p0[1]);d2=np.array([lado(yc-sg*e)-lado(yc),-sg*e]);t=np.linalg.solve(np.c_[d0,-d2],p2-p0);c=p0+d0*t[0]
        k=np.linspace(0,1,14)[1:-1,None];b=(1-k)**2*p0+2*k*(1-k)*c+k*k*p2;y=np.linspace(yc,yc+sg*.45,24);s.q=np.r_[a,b,np.c_[lado(y),y]];s.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.q,axis=0),axis=1))];s.sf,s.sl=s.s[29],s.s[42]
        t=np.gradient(s.q,s.s,axis=0);n=np.c_[t[:,1],-t[:,0]];n*=1 if (n[0]@[0,1])*(-sg)>0 else -1;s.n=n/np.linalg.norm(n,axis=1)[:,None];s.sg=sg
    def p(s,a,off,z):
        a,off,z=np.broadcast_arrays(np.asarray(a,float),off,z);f=lambda v:np.interp(a,s.s,v);nx,ny=f(s.n[:,0]),f(s.n[:,1]);m=np.hypot(nx,ny);return np.stack([f(s.q[:,0])+nx/m*off,f(s.q[:,1])+ny/m*off,np.broadcast_to(z,a.shape)],-1)
    def s_x(s,x): return np.interp(x,s.q[:30,0],s.s[:30])
    def s_y(s,y): i=np.argsort(s.q[29:,1]);return np.interp(y,s.q[29:,1][i],s.s[29:][i])
esc=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
AY,AZ,AR,RB=EE/2,.288,.334,.452 # centro e raio do arco, e até onde a chapa velha sai
BVH0=bvh(P[kz('pintura')&(np.abs(cen_[:,0])>.5)]);PP0,NN0=P[kz('pintura')&(np.abs(cen_[:,0])>.5)],N[kz('pintura')&(np.abs(cen_[:,0])>.5)]
def lado(y,z):
    """x e normal da lateral original"""
    h=BVH0.ray_cast(Vector((1.5,y,z)),Vector((-1,0,0)),1.1)
    if h[0] is None or h[0][0]<.6: return None
    T=PP0[h[2]];p=np.array(h[0]);w=np.linalg.lstsq(np.r_[T.T,[[1,1,1]]],np.r_[p,1],rcond=None)[0];n=w@NN0[h[2]];n=n/np.linalg.norm(n);return p[0],n*(1 if n[0]>0 else -1)
# ---------- arcos ----------
def arco_novo(cy,s):
    """s=+1 dianteiro; refaz a chapa entre RB e a boca, com lábio e volta para dentro"""
    gr=np.radians(np.linspace(-9,189,56));B=[];Nn=[]
    for t in gr:
        y,z=cy+RB*math.cos(t),AZ+RB*math.sin(t);h=lado(y,z) if z>.335 else None
        if h is None and z<=.335: h=(.7245,np.array([1.,0,0]))
        B.append(h[0] if h else np.nan);Nn.append(h[1] if h else [np.nan]*3)
    B=np.array(B,float);Nn=np.array(Nn,float);i=np.arange(len(gr));ok=~np.isnan(B)
    # do lado do para-choque a chapa some atrás dele: continua a última medida
    B=np.interp(i,i[ok],B[ok]);Nn=np.stack([np.interp(i,i[ok],Nn[ok,j]) for j in range(3)],1);k=np.array([1,2,3,2,1])/9.;B=np.convolve(np.pad(B,2,'edge'),k,'valid')
    # inclinação da chapa na direção do centro
    ic=np.array([(Nn[a]@[0,math.cos(t),math.sin(t)])/max(Nn[a][0],.4) for a,t in enumerate(gr)]);ic=np.convolve(np.pad(np.clip(ic,-.12,.20),4,'edge'),np.ones(9)/9,'valid')
    rs=np.array([RB+.001,.415,.376,.362,.351,.3425,.337,AR,AR,AR+.034]);av=np.array([0,0,.0006,.0026,.0064,.0085,.0066,-.002,-.048,-.052])
    V=np.array([[(B[a]+ic[a]*(RB-r)*np.exp(-(RB-r)/.09)+o,cy+r*math.cos(t),AZ+r*math.sin(t)) for a,t in enumerate(gr)] for r,o in zip(rs,av)])
    T=grelha(V);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);c=T.mean(1);e=np.c_[np.ones(len(T)),0*c[:,0],0*c[:,0]];tz=np.abs(g[:,0])<.35*np.linalg.norm(g,axis=1);e[tz]=np.c_[0*c[tz,0],cy-c[tz,1],AZ-c[tz,2]]
    inv=(g*e).sum(1)<0;T[inv]=T[inv][:,::-1];n=normais(T,50)
    # na emenda a normal é a da chapa velha
    r=np.hypot(T[...,1]-cy,T[...,2]-AZ);w=esc((r-.372)/(RB-.372));ii=np.interp(np.arctan2(T[...,2]-AZ,T[...,1]-cy)%(2*math.pi) if False else np.where(np.arctan2(T[...,2]-AZ,T[...,1]-cy)<-1,np.arctan2(T[...,2]-AZ,T[...,1]-cy)+2*math.pi,np.arctan2(T[...,2]-AZ,T[...,1]-cy)),gr,i);nb=np.stack([np.interp(ii,i,Nn[:,j]) for j in range(3)],-1);n=n*(1-w[...,None])+nb*w[...,None];n/=np.linalg.norm(n,axis=2,keepdims=True)
    # acima do para-choque só: por baixo dele não aparece
    zs=.236 if s>0 else .247;zb=.500 if s>0 else .560;T[...,2]=np.maximum(T[...,2],zs);so=(geo(T)[1]>1e-9)&~((s*(c[:,1]-cy)>.12)&(T[...,2].max(1)<zb-.03));T,n=T[so],n[so]
    # tira fina por trás da emenda, junto da soleira: a redução da malha abria uma fresta ali
    q=[a for a,t in enumerate(gr) if s*math.cos(t)<-.72];L=[];M=[]
    for r in(RB-.014,RB+.004,RB+.020):
        for a in q:
            y,z=cy+r*math.cos(gr[a]),max(AZ+r*math.sin(gr[a]),.236);h=lado(y,z) if r>RB else None;x=B[a]+ic[a]*(RB-r)
            L.append((min(x,h[0] if h else x)-.0035,y,z));M.append(Nn[a])
    m=len(q);L=np.array(L);M=np.array(M);F=np.array([f for i in(0,1) for a in range(m-1) for f in((i*m+a,i*m+a+1,i*m+m+a+1),(i*m+a,i*m+m+a+1,i*m+m+a))])
    G=L[F];w=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]);G=G[np.linalg.norm(w,axis=1)>1e-9];H=M[F][np.linalg.norm(w,axis=1)>1e-9];w=w[np.linalg.norm(w,axis=1)>1e-9];v=w[:,0]<0;G[v]=G[v][:,::-1];H[v]=H[v][:,::-1]
    return np.concatenate([T,G]),np.concatenate([n,H])
novo=[arco_novo(AY,1),arco_novo(-AY,-1)]
k=kz('pintura','cor','preto','fosco')&(OB_!='x')&(np.abs(cen_[:,0])>.455)&(cen_[:,2]<.80);fatia(k,lambda p:np.minimum(np.hypot(p[:,1]-AY,p[:,2]-AZ),np.hypot(p[:,1]+AY,p[:,2]-AZ))-RB)
# para-choques, faróis, grade e lanternas velhos saem; a chapa atrás deles também
tira(obj('Plano.027','Plano.033','Plano.028','Plano.036','Plano.037','Plano.039','Plano.029','Plano.031','Plano.032','Plano.030','Esfera')|(kz('pintura')&(((cen_[:,1]>1.30)&(P[...,2].max(1)<.500))|((cen_[:,1]<-1.30)&(P[...,2].max(1)<.560)&(np.abs(cen_[:,0])>.60)))))
for T,n in novo: mete(T,'pintura_p','ffffff','arco',n)
# ---------- para-choques ----------
def parachoque(pl,prof,cols,fim_s,dobra,nome,recuo=None):
    """prof = [(z, para fora na frente, para fora no lado)], de cima para baixo"""
    Z=np.array([a[0] for a in prof]);fr=np.array([a[1] for a in prof]);ld=np.array([a[2] for a in prof]);C=list(cols);V=[]
    for z,a,b in zip(Z,fr,ld):
        f=float(fim_s(z));s=np.r_[C,np.linspace(max(C),f,4)[1:]];w=esc((s-dobra[0])/(dobra[1]-dobra[0]));off=a+(b-a)*w
        if recuo is not None: off=off+recuo(s,z)
        l=pl.p(s,off,z);V.append(np.r_[l,pl.p(np.array([f]),off[-1:]-.05,z)])
    V=np.array(V);T=grelha(V);c=T.mean(1);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);q=np.array([0,pl.sg*-1.2,.42]);d=c-q
    if (g*d).sum()<0: T=T[:,::-1]
    mete(T,'plast_p',CORP,nome,None,True,34)
CORP='393b3e'
PF=Planta(lambda x:1.934-.120*np.asarray(x)**2,lambda y:.7455-.135*(np.asarray(y)-1.5),.585,1.765)
s1=float(PF.s_x(.238));s2=float(PF.s_x(.2465))
def rec(s,z):
    # nicho da placa, no meio da parte de baixo
    return -.020*((s<=s1+1e-6)&(z<.3985)&(z>.2625))
prof=[(.5215,-.090,-.060),(.5215,-.034,-.024),(.5190,-.018,-.012),(.5125,-.0065,-.005),(.5020,-.001,-.001),(.4840,.0012,.0008),(.4480,.0012,.0008),(.4260,-.0010,0),(.4160,-.0050,-.0025),(.4095,-.0125,-.0065),(.4050,-.0165,-.0085),(.4000,-.0170,-.0090),(.3970,-.0174,-.0092),(.3450,-.0230,-.0105),(.3000,-.0310,-.013),(.2640,-.0400,-.017),(.2600,-.0412,-.018),(.2460,-.0490,-.022),(.2360,-.0600,-.028),(.2335,-.0720,-.036),(.2335,-.1300,-.080)]
fim_f=lambda z:PF.s_y(AY+math.sqrt((AR+.003)**2-(z-AZ)**2))
parachoque(PF,prof,np.r_[0,.08,.16,s1,s2,PF.s_x(np.array([.33,.42,.51])),np.linspace(PF.sf,PF.sl,7)],fim_f,(PF.sf-.05,PF.sl+.02),'parachoque_f',rec)
PT=Planta(lambda x:-1.748+.030*np.asarray(x)**2,lambda y:.7185+.075*(np.asarray(y)+1.5),.600,-1.625)
proft=[(.5830,-.075,-.045),(.5830,-.026,-.020),(.5800,-.012,-.009),(.5730,-.003,-.002),(.5620,0,0),(.5300,.0025,.0010),(.5000,.0020,.0010),(.4900,-.0005,0),(.4850,-.0060,-.0045),(.4800,-.0085,-.0065),(.4700,-.0100,-.0070),(.4250,-.0190,-.0085),(.4120,-.0235,-.0095),(.4020,-.0300,-.0115),(.3550,-.0620,-.020),(.3320,-.0780,-.026),(.3240,-.0880,-.034),(.3240,-.1500,-.080)]
fim_t=lambda z:PT.s_y(-AY-math.sqrt((AR+.003)**2-(z-AZ)**2))
parachoque(PT,proft,np.r_[0,.20,.40,.52,np.linspace(PT.sf,PT.sl,8)],fim_t,(PT.sf-.05,PT.sl+.02),'parachoque_t')
# fundo escuro, silencioso e ponta do escapamento
def cilindro(a,b,r,papel,cor,n=12,tampa=True,r2=None):
    a,b=np.array(a,float),np.array(b,float);e=(b-a)/np.linalg.norm(b-a);u=np.cross(e,[0,0,1.] if abs(e[2])<.9 else [1.,0,0]);u/=np.linalg.norm(u);w=np.cross(e,u);t=np.linspace(0,2*math.pi,n+1);c=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w
    V=[a+c*r,b+c*r]
    if tampa: V=[a+c*0]+V+[b+c*0]
    if r2: V=V+[b+c*r2,b+c*r2-e*.05,b+c*0-e*.05]
    T=grelha(np.array(V));m=T.mean(1);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);d=m-a-((m-a)@e)[:,None]*e;d=np.where(np.abs(g@e)[:,None]>.7*np.linalg.norm(g,axis=1)[:,None],np.sign((m-(a+b)/2)@e)[:,None]*e,d);inv=(g*d).sum(1)<0
    if r2: inv=np.where((np.linalg.norm(m-a-((m-a)@e)[:,None]*e,axis=1)<r*.93)&((m-b)@e<-.005)&((m-b)@e>-.045),~inv,inv)
    T[inv]=T[inv][:,::-1];mete(T,papel,cor,'escape',None,False,40)
cilindro((-.30,-1.44,.345),(.28,-1.44,.345),.070,'cor','232221',12);cilindro((-.43,-1.42,.312),(-.43,-1.712,.292),.0185,'metal','77736d',12,False,.0155)
def chapa(q,papel,cor,ob,fora):
    T=np.array([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],float);g=np.cross(T[0,1]-T[0,0],T[0,2]-T[0,0]);T=T if g@np.array(fora,float)>0 else T[:,::-1];mete(T,papel,cor,ob,None,False)
chapa([(-.60,-1.60,.315),(.60,-1.60,.315),(.60,-1.62,.42),(-.60,-1.62,.42)],'fosco','0b0b0c','fundo',(0,-1,0));chapa([(-.60,1.74,.245),(.60,1.74,.245),(.60,1.76,.42),(-.60,1.76,.42)],'fosco','0b0b0c','fundo',(0,1,0))
# ---------- faróis e pisca dianteiro ----------
FL=Planta(lambda x:1.9275-.148*np.asarray(x),lambda y:.7065-.150*(np.asarray(y)-1.6),.640,1.765)
def lente(pl,s0,s1,z0,z1,papel,cor,ob,n=8,nz=6,off=0.,bojo=.004,quina=.004,topo=None):
    """vidro com a beira virada para dentro; s0 e s1 são funções de z; topo(s) baixa a beira de cima"""
    zz=np.linspace(0,1,nz);zz=np.r_[0,.018,zz[1:-1],.982,1];uu=np.linspace(0,1,n);uu=np.r_[0,.012,uu[1:-1],.988,1];V=[];D_=[]
    for a,w in enumerate(zz):
        z=z0+(z1-z0)*w;l=s0(z)+(s1(z)-s0(z))*uu;zt=z-(topo(l)*w if topo else 0);b=(uu<=0)|(uu>=1)|(a==0)|(a==len(zz)-1);V.append(pl.p(l,off+bojo*(1-(2*w-1)**2)-quina*b,zt));D_.append(pl.p(l,off-quina-.016,zt))
    volta=lambda V:np.r_[V[0],V[1:,-1],V[-1,::-1][1:],V[::-1,0][1:]];V=np.array(V);bo=volta(V);mi=pl.p((s0(z0)+s1(z0))/2,-1,z0);n0=pl.p(np.array([0.]),0,z0)
    T=grelha(V);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);q=np.array([0,-pl.sg*1.2,0]);d=T.mean(1)*[1,1,0]-q
    if (g*d).sum()<0: T=T[:,::-1]
    # parede para dentro
    dn=volta(np.array(D_));W=grelha(np.array([bo,dn]));g=np.cross(W[:,1]-W[:,0],W[:,2]-W[:,0]);c=bo.mean(0);inv=((W.mean(1)-c)*g*[1,.2,1]).sum(1)<0;W[inv]=W[inv][:,::-1]
    mete(T,papel,cor,ob,None,True,60);mete(W,'cor','1a1b1d',ob+'_b',None,True,60)
Z0,Z1=.5085,.6975;xi=lambda z:.3905+.020*(z-Z0)/(Z1-Z0);xm=.6555;cai=lambda s:.010*esc((s-FL.s_x(.40))/(FL.sl-FL.s_x(.40)))
lente(FL,lambda z:float(FL.s_x(xi(z))),lambda z:float(FL.s_x(xm-.0015)),Z0,Z1,'farol_novo','ffffff','farol',7,6,.0,.0045,topo=cai)
lente(FL,lambda z:float(FL.s_x(xm-.0015))+.003,lambda z:float(FL.s_y(1.7105)),Z0,Z1,'pisca_t','ffffff','pisca_d',9,6,.0,.0045,topo=cai)
# caixa preta por trás: vira o contorno escuro
lente(FL,lambda z:float(FL.s_x(xi(z)-.006)),lambda z:float(FL.s_y(1.7065)),Z0-.006,Z1+.004,'cor','121314','farol_c',14,3,-.007,0,0,topo=cai)
# ---------- grade: fundo, lâminas e as cinco barras ----------
gy=lambda x:1.8585-.030*np.asarray(x)**2;gx=.3925
def laminas():
    xs=np.linspace(-gx,gx,11);V=np.array([[(x,gy(x)-.026,z) for x in xs*1.06] for z in(Z0-.006,Z1+.008)]);mete(grelha(V,lambda c:np.tile([0,1.,0],(len(c),1))),'cor','0a0a0b','grade_x',None,False)
    for sx in(1,-1): x=sx*(gx-.004);chapa([(x,gy(x)-.05,Z0-.006),(x,gy(x)-.0045,Z0-.006),(x+sx*.018,gy(x)-.0045,Z1+.006),(x+sx*.018,gy(x)-.05,Z1+.006)],'cor','0a0a0b','grade_x',(-sx,0,0))
    n=9;pz=(Z1-Z0-.004)/n
    for i in range(n):
        z=Z0+.002+pz*(i+.5);pf=[(-.0062,-.022),(-.0062,-.0045),(-.0045,-.0015),(.0030,-.0030),(.0062,-.0100),(.0062,-.022)];lx=xs*np.where(np.abs(xs)>.38,(gx+.018*(z-Z0)/(Z1-Z0))/gx,1)
        T=grelha(np.array([[(x,gy(x)+b,z+a) for x in lx] for a,b in pf]),lambda c:np.tile([0,1.,.0],(len(c),1)));mete(T,'cor','202224','grade_x',None,False,30)
    # cinco barras inclinadas da Fiat
    for i in range(5):
        x0=(i-2)*.0245;h=.0780;zc=(Z0+Z1)/2;l=.0066;q=[]
        for a,b in((-l,.000),(-l+.0012,.0075),(l-.0012,.0075),(l,.000)): q.append([(x0+a-.0060,gy(0)+b-.002,zc-h),(x0+a+.0060,gy(0)+b-.002,zc+h)])
        T=grelha(np.array(q),lambda c:np.tile([0,1.,0],(len(c),1)));t=np.array([[(x0+s*.0060-l,gy(0)-.002,zc+s*h),(x0+s*.0060+l,gy(0)-.002,zc+s*h),(x0+s*.0060,gy(0)+.0052,zc+s*h)] for s in(1,-1)],float);t[1]=t[1][::-1]
        g=np.cross(t[0,1]-t[0,0],t[0,2]-t[0,0]);t=t if g[2]>0 else t[:,::-1];mete(np.concatenate([T,t]),'barra','c9ccce','barras',None,False,30)
laminas()
# ---------- lanternas ----------
LT=Planta(lambda x:-1.7165+.004*np.asarray(x)**2,lambda y:.6850+.012*(np.asarray(y)+1.6),.630,-1.655)
Y0,Y1=.5895,.8330;xl=lambda z:float(np.interp(z,[.583,.64,.76,.833],[.450,.4555,.4680,.4960]))
lente(LT,lambda z:float(LT.s_x(xl(z))),lambda z:float(LT.s_y(-1.5745)),Y0,Y1,'lant','ffffff','lanterna',12,7,.0,.0030)
lente(LT,lambda z:float(LT.s_x(xl(z)-.010)),lambda z:float(LT.s_y(-1.5705)),Y0-.006,Y1+.005,'cor','121314','lanterna_c',14,5,-.007,0,0)
# ---------- borracha dos vidros: cortada na chapa, com contorno exato ----------
def contorno(ch,ix,so=lambda c:c[:,0]>.3):
    k=(np.char.find(OB_,ch)>=0)&so(cen_);b=max(borda(P[k]),key=len);return b[:-1][:,ix] if np.allclose(b[0],b[-1]) else b[:,ix]
GUARDA=[]
def em_volta(ch,so,d):
    """linha em volta do vidro, d para fora, no plano dele"""
    k=(np.char.find(OB_,ch)>=0)&so(cen_);b=max(borda(P[k]),key=len);b=b[:-1] if np.allclose(b[0],b[-1]) else b;b=reparte(np.r_[b,b[:1]],.03,False)[:-1];b=b[np.linalg.norm(b-np.roll(b,1,0),axis=1)>1e-4]
    c=b.mean(0);n=np.linalg.svd(b-c,full_matrices=False)[2][2];e=np.roll(b,-1,0)-np.roll(b,1,0);o=np.cross(e,n);o/=np.linalg.norm(o,axis=1)[:,None]+1e-12
    if (o*(b-c)).sum()<0: o=-o
    return b+o*d
def vedo(ch,ix,obs,larg,so=lambda c:c[:,0]>.3,cond=lambda c:np.abs(c[:,0])>.42):
    q=contorno(ch,ix,so);k=obj(*obs)&kz('pintura')&cond(cen_);fatia(k,lambda p:sdf_pol(np.abs(p[:,ix]) if False else p[:,ix],q)-larg,'borr_p','0d0e0f')
vedo('Plano.017',[1,2],['Plano.024'],.0165);vedo('Plano.018',[1,2],['Plano.025'],.0165)
for ch in('Plano.017','Plano.018'):
    for sx in(1,-1): GUARDA.append(em_volta(ch,lambda c:c[:,0]*sx>.3,.0085))
vedo('Plano.005',[0,2],['Plano.023'],.0175,lambda c:c[:,1]<-1,lambda c:c[:,1]<-1.2);vedo('Plano.016',[0,2],['Plano.022'],.0130,lambda c:c[:,1]>.2,lambda c:(c[:,1]>.15)&(c[:,2]>.93))
# ---------- capô: painel central levemente alto, entre dois vincos ----------
xe=lambda y:np.interp(y,[.70,.95,1.30,1.60,1.84],[.560,.535,.480,.430,.392]);ho=lambda y:.0065*esc((1.845-y)/.10)*esc((y-.80)/.14)
k=obj('Plano.001')&kz('pintura')
for d in(-.018,-.009,0,.009,.018): fatia(obj('Plano.001')&kz('pintura'),lambda p:np.abs(p[:,0])-xe(p[:,1])-d,'=')
k=obj('Plano.001')&kz('pintura');hh=lambda p:ho(p[...,1])*(1-esc((np.abs(p[...,0])-xe(p[...,1])+.018)/.036));q=P[k];e=5e-4;hx=(hh(q+[e,0,0])-hh(q-[e,0,0]))/(2*e);hy=(hh(q+[0,e,0])-hh(q-[0,e,0]))/(2*e);n=N[k];cima=n[...,2]>.3;q=q+np.stack([0*hx,0*hx,hh(q)*cima],-1);n=n-np.stack([hx*n[...,2],hy*n[...,2],0*hx],-1)*cima[...,None];P[k]=q;N[k]=n/np.linalg.norm(n,axis=2,keepdims=True);cen_=P.mean(1);PAP[k]='capo'
for sx in(1,-1): chapa([(sx*.36,-1.655,.565),(sx*.52,-1.655,.565),(sx*.52,-1.655,.64),(sx*.36,-1.655,.64)],'fosco','070708','fundo',(0,-1,0))
# placas no lugar novo
todos=bvh(P);ex.clear();placa(.3345,1,folga=.008);placa(.660,-1)
atualiza(np.zeros(len(P),bool),[(np.array(e[0]),e[1],e[2],e[4],e[3],'placa') for e in ex])
