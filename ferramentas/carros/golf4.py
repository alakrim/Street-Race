# Golf Mk4 GTI de quatro portas a partir de um modelo duas portas de para-choques esportivos:
# laterais refeitas com as linhas medidas em foto, para-choques, grade de baixo e soleiras de fábrica.
# BRUTO=1 python frota.py golf_original .; python golf4.py  ->  golf_pronto.npz
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from malha import *
A_=os.path.dirname(os.path.abspath(__file__));d=np.load(A_+'/bruto_golf_original.npz');P,N,r,o,m=d['P'],d['N'],d['r'].astype(object),d['o'].astype(str),d['m'].astype(str)
# o original é rebaixado: volta a proporção da altura e o teto sobe até a medida de fábrica
r[np.char.find(o,'Badge2_front.078')>=0]='fora';r[np.char.find(o,'WheelRimBack')>=0]='fora';P[...,2]*=.0110/.0116;P[...,2]+=1.439-P[...,2].max()
np.savez(A_+'/bruto_golf.npz',P=P,N=N,m=m,o=o,r=d['r'],c=d['c']) # para assa.py fotografar as lâmpadas
tem=lambda *c:np.any([np.char.find(o,x)>=0 for x in c],0);bvh=lambda p:BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(len(p)*3).reshape(-1,3).tolist())
SAI=[] # (P,N,papel,cor,objeto)
def geo(p): g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(g,axis=1);return g/(a[:,None]+1e-15),a/2
def poe(p,n,papel,cor,ob,espelho=True):
    p=np.asarray(p,float).reshape(-1,3,3);n=np.asarray(n,float).reshape(-1,3,3);SAI.append((p,n,papel,cor,ob))
    if espelho: M=np.array([-1,1,1.]);SAI.append(((p*M)[:,::-1],(n*M)[:,::-1],papel,cor,ob))
def normais(V,F,ang=35):
    """normal por canto: média das faces vizinhas dentro do ângulo"""
    g,a=geo(V[F]);viz={};c=math.cos(math.radians(ang));r=np.empty((len(F),3,3))
    for i,f in enumerate(F):
        for v in f: viz.setdefault(v,[]).append(i)
    for i,f in enumerate(F):
        for j,v in enumerate(f): k=np.array(viz[v]);k=k[g[k]@g[i]>c];s=(g[k]*a[k][:,None]).sum(0);r[i,j]=s/(np.linalg.norm(s)+1e-15)
    return r
def reparte(q,passo,fecha=False):
    q=np.asarray(q,float);q=np.r_[q,q[:1]] if fecha else q;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=max(int(round(s[-1]/passo)),2);t=np.linspace(0,s[-1],n+1);r=np.stack([np.interp(t,s,q[:,i]) for i in range(q.shape[1])],1);return r[:-1] if fecha else r
def cantos(q,raio,minimo=22,n=5):
    """arredonda os cantos vivos de um polígono fechado"""
    q=np.asarray(q,float);out=[]
    for i in range(len(q)):
        a,b,c=q[i-1],q[i],q[(i+1)%len(q)];u,w=a-b,c-b;lu,lw=np.linalg.norm(u),np.linalg.norm(w);u/=lu;w/=lw;ang=math.degrees(math.acos(np.clip(-u@w,-1,1)))
        if ang<minimo: out.append(b);continue
        t=min(raio*math.tan(math.radians(ang/2)),lu*.45,lw*.45);p0,p1=b+u*t,b+w*t
        for k in np.linspace(0,1,n): out.append((1-k)**2*p0+2*k*(1-k)*b+k*k*p1)
    return np.array(out)
def recua(q,e):
    """desloca um contorno fechado para dentro"""
    q=np.asarray(q,float);t=np.roll(q,-1,0)-np.roll(q,1,0);n=np.stack([-t[:,1],t[:,0]],1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;ar=(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum();return q+n*e*(1 if ar>0 else -1)
def cdt(contornos,pts,vale,eps=1e-6):
    V=[];E=[]
    for c in contornos: b=len(V);V+=[tuple(x) for x in c];E+=[(b+i,b+(i+1)%len(c)) for i in range(len(c))]
    V+=[tuple(x) for x in pts];vv,_,ff,_,_,_=delaunay_2d_cdt([Vector(x) for x in V],E,[],0,eps);vv=np.array([x[:] for x in vv]);ff=np.array(ff);k=vale(vv[ff].mean(1));return vv,ff[k]
# ---------------------------------------------------------------- lateral
lataria=bvh(P[tem('Doors','Quarter','FrontWing')&(r=='pintura')]);vidro=bvh(P[tem('Windows.','WindowsRear')]);bor=P[tem('WindowRubber')&(P.mean(1)[:,0]>0)]
RES=.01;Y0,Y1,Z0,Z1=-1.46,.90,.26,1.41;ny,nz=int(round((Y1-Y0)/RES))+1,int(round((Z1-Z0)/RES))+1;yy,zz=np.linspace(Y0,Y1,ny),np.linspace(Z0,Z1,nz);YG,ZG=np.meshgrid(yy,zz,indexing='ij')
def tiro(b): return np.array([[(lambda h:np.nan if h[0] is None else h[0].x)(b.ray_cast(Vector((2,y,z)),Vector((-1,0,0)),1.75)) for z in zz] for y in yy])
xl,xv=tiro(lataria),tiro(vidro);q=np.stack([YG.ravel(),ZG.ravel()],1)
def silhueta(p,res=.004):
    from PIL import Image,ImageDraw,ImageFilter
    a=p[...,[1,2]];o0=a.reshape(-1,2).min(0)-res*8;tm=((a.reshape(-1,2).max(0)-o0)/res+10).astype(int);im=Image.new('L',tuple(tm),0);dr=ImageDraw.Draw(im)
    for t in (a-o0)/res: dr.polygon([tuple(x) for x in t],fill=255,outline=255)
    # tampa o miolo: sobra só o contorno de fora
    M=np.pad(np.array(im)>127,1);f=Image.fromarray((M*255).astype('uint8')).copy();ImageDraw.floodfill(f,(0,0),128);M=np.array(f)!=128
    y,x=np.argwhere(M)[0];viz=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)];at=ini=(y,x);k0=0;c=[at]
    for _ in range(40000):
        for k in range(8):
            j=(k0+6+k)%8;z=(at[0]+viz[j][0],at[1]+viz[j][1])
            if M[z]: at=z;k0=j;break
        if at==ini: break
        c.append(at)
    c=np.array(c,float)[:,::-1]-1
    for _ in range(2): c=np.mean([np.roll(c,i,0) for i in range(-2,3)],0)
    return (c+.5)*res+o0
fr=bor[:,:,1].mean(1)>-.43;JV_D,JV_T=silhueta(bor[fr]),silhueta(bor[~fr])
dv=np.minimum(sdf_pol(q,JV_D[::3]),sdf_pol(q,JV_T[::3])).reshape(YG.shape);ygap=np.interp(ZG,[.30,.33,.45,.60,.75,.95,1.1,1.25,1.41],[-.34,-.375,-.425,-.443,-.446,-.442,-.455,-.473,-.50])
fora=(dv<.014)|((ZG>.545)&(ZG<.632)&(YG>-.80)&(YG<.815))|(np.abs(YG-ygap)<.022)|(np.abs(ZG-.312)<.012)&(YG>-.40)&(YG<.86)|(YG>.80)&(np.abs(YG-.84)<.035)|np.isnan(xl)|((ZG>1.3)&(np.nan_to_num(xl)<.50))
val=~fora;alvo=np.where(val,xl,0.);k=(dv<-.030)&~np.isnan(xv);val|=k;alvo[k]=xv[k]+.008
print('lateral: amostras',val.sum(),'de',val.size)
def chapa(alvo,w,lam=3.,it=1500):
    """superfície lisa que passa pelas amostras: mínimos quadrados com a curvatura como penalidade"""
    def L(u): v=np.zeros_like(u);v[1:-1]+=u[2:]-2*u[1:-1]+u[:-2];v2=np.zeros_like(u);v2[:,1:-1]+=u[:,2:]-2*u[:,1:-1]+u[:,:-2];return v,v2
    def LT(v,v2): u=np.zeros_like(v);u[2:]+=v[1:-1];u[1:-1]-=2*v[1:-1];u[:-2]+=v[1:-1];u[:,2:]+=v2[:,1:-1];u[:,1:-1]-=2*v2[:,1:-1];u[:,:-2]+=v2[:,1:-1];return u
    Af=lambda u:w*u+lam*LT(*L(u));x=np.where(w>0,alvo,alvo[w>0].mean())
    # começa com um preenchimento grosseiro, linha a linha
    for i in range(x.shape[0]):
        j=np.where(w[i]>0)[0]
        if len(j)>1: x[i]=np.interp(np.arange(x.shape[1]),j,alvo[i,j])
    b=w*alvo;rr=b-Af(x);p=rr.copy();rs=(rr*rr).sum()
    for _ in range(it):
        Ap=Af(p);a=rs/(p*Ap).sum();x+=a*p;rr-=a*Ap;r2=(rr*rr).sum()
        if r2<1e-14: break
        p=rr+p*r2/rs;rs=r2
    return x
XG=chapa(alvo,val.astype(float));e=np.abs(XG-alvo)[val];print('  desvio da chapa: média %.2f mm, 99%% %.2f mm'%(e.mean()*1e3,np.quantile(e,.99)*1e3))
MAC=[(-.980,.853),(-.092,.818)] # maçanetas
def Xs(p,bolso=True):
    p=np.asarray(p,float);a=np.clip((p[...,0]-Y0)/RES,0,ny-1.001);b=np.clip((p[...,1]-Z0)/RES,0,nz-1.001);i,j=a.astype(int),b.astype(int);a,b=a-i,b-j;x=(XG[i,j]*(1-a)+XG[i+1,j]*a)*(1-b)+(XG[i,j+1]*(1-a)+XG[i+1,j+1]*a)*b
    if bolso:
        for y,z in MAC: h=np.clip(1-((p[...,0]-y+.004)/.060)**2-((p[...,1]-z+.004)/.043)**2,0,1);x=x-.017*h*h*(3-2*h)
    return x
def ponto(p,e=0.,bolso=True):
    """ponto e normal da chapa em (y,z), afastado e"""
    p=np.asarray(p,float);h=.004;gy=(Xs(p+[h,0],bolso)-Xs(p-[h,0],bolso))/(2*h);gz=(Xs(p+[0,h],bolso)-Xs(p-[0,h],bolso))/(2*h);n=np.stack([np.ones_like(gy),-gy,-gz],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return np.stack([Xs(p,bolso),p[...,0],p[...,1]],-1)+n*np.asarray(e)[...,None],n
# região trocada, vidros e portas medidos em foto
REG=np.array([(.800,.285),(.800,.62),(.803,.80),(.800,.885),(.785,.935),(.735,.985),(.65,1.048),(.54,1.140),(.42,1.232),(.30,1.307),(.20,1.345),(.10,1.366),(0,1.379),(-.10,1.388),(-.25,1.396),(-.45,1.400),(-.80,1.398),(-1.0,1.388),(-1.10,1.373),(-1.20,1.345),(-1.27,1.26),(-1.345,1.12),(-1.375,1.03),(-1.37,.955),(-1.30,.90),(-1.10,.80),(-.95,.70),(-.85,.56),(-.81,.45),(-.80,.285)])
print('contornos',len(JV_D),JV_D.min(0),JV_D.max(0),len(JV_T),JV_T.min(0),JV_T.max(0));e2=np.where(val,np.abs(XG-alvo),0);w=np.argwhere(e2>.006);print('  desvios em y',np.unique((yy[w[:,0]]*10).round()/10,return_counts=True),'z',np.unique((zz[w[:,1]]*10).round()/10,return_counts=True))
yl=lambda z:np.interp(z,[.93,1.345],[-.158,-.262]);JD=JV_D[::4];JD=JD[JD[:,0]>yl(JD[:,1])];i=np.argmax(np.linalg.norm(np.roll(JD,-1,0)-JD,axis=1));JD=np.roll(JD,-i-1,0)
# fecha o corte da coluna e arredonda os dois cantos novos
c0,c1=JD[0],JD[-1];JD=cantos(np.r_[JD[1:-1],[[yl(c1[1]),c1[1]]],[[yl(c0[1]),c0[1]]]],.035,40);JD=reparte(JD,.014,True)
JT=reparte(cantos([(-.383,1.341),(-1.010,1.341),(-1.100,1.225),(-1.166,1.085),(-1.180,1.025),(-1.140,.985),(-.302,.944),(-.338,1.165)],.030,14,6),.014,True)
print('  vidro da frente',JD.min(0).round(3),JD.max(0).round(3),' de trás',JT.min(0).round(3),JT.max(0).round(3))
REGf=reparte(REG,.016,True);dr=lambda p:sdf_pol(p,REG);dj=lambda p:np.minimum(sdf_pol(p,JD),sdf_pol(p,JT))
gx,gz=np.meshgrid(np.arange(-1.4,.82,.030),np.arange(.29,1.40,.026));gx=gx+.015*(np.arange(gx.shape[0])%2)[:,None];g=np.stack([gx.ravel(),gz.ravel()],1);perto_m=np.any([(((g-np.array(c))/[.075,.056])**2).sum(1)<1 for c in MAC],0);g=g[~perto_m]
for c in MAC: a,b=np.meshgrid(np.arange(-.078,.079,.0155),np.arange(-.060,.061,.013));h=np.stack([a.ravel(),b.ravel()],1);h=h[((h/[.078,.060])**2).sum(1)<1];g=np.r_[g,h+c]
g=g[(dr(g)<-.010)&(dj(g)>.008)];vv,ff=cdt([REGf,JD,JT],g,lambda c:(dr(c)<0)&(dj(c)>0));V,Nv=ponto(vv);gg,_=geo(V[ff]);inv=gg[:,0]<0;ff[inv]=ff[inv][:,::-1];kb=np.any([(((vv[ff].mean(1)-np.array(c))/[.074,.057])**2).sum(1)<1 for c in MAC],0);poe(V[ff[~kb]],Nv[ff[~kb]],'pintura','ffffff','lateral');poe(V[ff[kb]],Nv[ff[kb]],'pintura','ffffff','bolso');print('  chapa nova',len(ff),'triângulos por lado')
# aba por baixo da chapa vizinha, para não abrir fresta na emenda
b0,n0=ponto(REGf);b1,_=ponto(recua(REGf,-.010),-.0016);T=[];Tn=[]
for i in range(len(REGf)): j=(i+1)%len(REGf);T+=[[b0[i],b0[j],b1[j]],[b0[i],b1[j],b1[i]]];Tn+=[[n0[i],n0[j],n0[j]],[n0[i],n0[j],n0[i]]]
T,Tn=np.array(T),np.array(Tn);inv=geo(T)[0][:,0]<0;T[inv]=T[inv][:,::-1];Tn[inv]=Tn[inv][:,::-1];poe(T,Tn,'pintura','ffffff','lateral')
def tira_(linhas,papel,cor,ob,fecha,ang=40):
    """malha entre linhas paralelas de pontos"""
    n=len(linhas[0]);V=np.concatenate(linhas);F=[]
    for a in range(len(linhas)-1):
        for i in range(n if fecha else n-1): j=(i+1)%n;p,q,r_,s=a*n+i,a*n+j,(a+1)*n+j,(a+1)*n+i;F+=[[p,q,r_],[p,r_,s]]
    F=np.array(F);g,ar=geo(V[F])
    if (g[:,0]*ar).sum()<0: F=F[:,::-1]
    F=F[ar>1e-10];poe(V[F],normais(V,F,ang),papel,cor,ob)
for J,ob in((JD,'d'),(JT,'t')):
    tira_([ponto(recua(J,a),b)[0] for a,b in((-.0035,-.001),(-.0025,.0022),(.002,.0040),(.011,.0036),(.0165,.0008),(.0180,-.0085))],'cor','141517','borracha_'+ob,True)
    G=recua(J,.0165);gx,gz=np.meshgrid(np.arange(-1.3,.8,.09),np.arange(.9,1.35,.07));g=np.stack([gx.ravel(),gz.ravel()],1);g=g[sdf_pol(g,G)<-.03];vv,ff=cdt([G],g,lambda c:sdf_pol(c,G)<0);V,Nv=ponto(vv,-.0075);inv=geo(V[ff])[0][:,0]<0;ff[inv]=ff[inv][:,::-1];poe(V[ff],Nv[ff],'vidro','ffffff','vidro_'+ob)
# coluna do vidrinho fixo da porta de trás
dva=lambda t:np.array([-.893+.024*t,1.335-.350*t]);l=np.array([dva(t) for t in np.linspace(0,1,8)]);tira_([ponto(l+[a,0],b)[0] for a,b in((-.0165,-.0075),(-.0150,-.0010),(.0150,-.0010),(.0165,-.0075))],'cor','141517','divisa',False)
# maçaneta: barra arredondada da cor do carro sobre o bolso
for y,z in MAC:
    s=np.linspace(-1,1,15);L=[]
    for a in np.linspace(0,2*math.pi,11)[:-1]:
        w=np.sqrt(np.clip(1-np.abs(s)**5,0,1));L.append(np.stack([Xs(np.stack([y+s*.092,np.full(15,z)],1),False)+.0125+.0085*math.cos(a)*w+.004*(1-s**2),y+s*.092,z+.0128*math.sin(a)*w*(1-.12*s)+.002*s],1))
    L.append(L[0]);n=15;V=np.concatenate(L);F=[]
    for i in range(10):
        for j in range(n-1): p=i*n+j;F+=[[p,p+1,p+n+1],[p,p+n+1,p+n]]
    F=np.array(F);g,ar=geo(V[F]);c=np.array([Xs(np.array([y,z]),False)+.0125,0,z]);k=((V[F].mean(1)-c)*[1,0,1]*g).sum(1);F=F if (k*ar).sum()>0 else F[:,::-1];ar=geo(V[F])[1];F=F[ar>1e-9];poe(V[F],normais(V,F,60),'pintura','ffffff','macaneta')
# friso da lateral, da porta da frente à de trás
FR=lambda y:np.interp(y,[-.86,.82],[.5865,.5575])
for ya,yb in((-.856,-.222),(-.206,.812)):
    ys=np.linspace(ya,yb,14);c=np.stack([ys,FR(ys)],1);w=np.ones(14);pf=[(-.0165,-.001),(-.0155,.0045),(-.012,.0062),(.012,.0062),(.0155,.0045),(.0165,-.001)];tira_([ponto(c+[0,a],b,False)[0] for a,b in pf],'pintura','ffffff','friso',False,30)
    for yy_,s in((ya,-1),(yb,1)):
        a=np.array([ponto(np.array([yy_,FR(yy_)+z]),x,False)[0] for z,x in pf]);T=[[a[0],a[i],a[i+1]] for i in range(1,5)];nr=np.array([0,s,0.]);T=np.array(T);inv=geo(T)[0][:,1]*s<0;T[inv]=T[inv][:,::-1];poe(T,np.broadcast_to(nr,(4,3,3)),'pintura','ffffff','friso')
# ---------------------------------------------------------------- para-choques
def varre(sent,cy,base_z,edge,perfil,colx,faixa_min,ob,abertos,preto_z):
    """para-choque varrido: a curva da base do original, vista de cima, com o perfil de fábrica embaixo"""
    fonte=bvh(P[tem('BumperFront_Cut.034','FrontWing') if sent>0 else tem('BumperBack','Quarter')])
    # beira da caixa de roda, lida do lado
    def beira_(z):
        for y in np.arange(cy,cy+sent*.5,sent*.002):
            h=fonte.ray_cast(Vector((2,y,z)),Vector((-1,0,0)),1.3)[0]
            if h is not None: return sent*y,h.x
    zb=np.arange(.26 if sent<0 else .22,base_z+.001,.02);bb_=[beira_(z) for z in zb];zb=np.array([z for z,b in zip(zb,bb_) if b]);yb=np.array([b[0] for b in bb_ if b]);xb=np.array([b[1] for b in bb_ if b]);yb=np.convolve(np.r_[yb[:1],yb,yb[-1:]],[.25,.5,.25],'valid');print('  beira',ob,np.stack([zb,yb,xb],1)[::4].round(3).tolist())
    edge=lambda z:sent*np.interp(z,zb,yb);xe_=lambda z:np.interp(z,[.2,.42,base_z],[np.interp(base_z,zb,xb)-.014,np.interp(base_z,zb,xb)-.003,np.interp(base_z,zb,xb)])
    c0=lambda x:(lambda h:None if h[0] is None else h[0].y)(fonte.ray_cast(Vector((x,4*sent,base_z)),Vector((0,-sent,0)),4))
    xs=np.array(colx);ys=np.array([c0(x) for x in xs]);th=np.arctan2(xs,(ys-cy)*sent);R=np.hypot(xs,ys-cy);
    ye0=edge(base_z);xe=xe_(base_z);the=lambda z:math.atan2(xe_(z),(edge(z)-cy)*sent);t0=the(base_z)
    tt=np.r_[th[th<t0-.03],t0];RR=np.r_[R[th<t0-.03],np.hypot(xe,ye0-cy)];n=len(tt);X=[]
    for z,e in perfil:
        f=the(z)/t0;t=tt*(1+(f-1)*np.clip((tt/t0-.80)/.20,0,1)**2);larg=RR*np.sin(tt);tem_f=larg>faixa_min;ee=np.where(tem_f|(np.abs(np.asarray(e))<.0001),e,0.) if (abs(e)<.006 and z>.47) else np.full(n,e);ee=ee*np.where(tt>t0*.985,.35,1.);r_=RR+ee;X.append(np.stack([r_*np.sin(t),cy+sent*r_*np.cos(t),np.full(n,z)],1))
    X=np.array(X);m_=len(perfil);V=X.reshape(-1,3);zs=np.array([p[0] for p in perfil]);lx=X[...,0]
    F={'pintura':[],'preto':[]};BUR=[]
    for i in range(m_-1):
        for j in range(n-1):
            zc=(zs[i]+zs[i+1])/2;xc=(lx[i,j]+lx[i,j+1]+lx[i+1,j]+lx[i+1,j+1])/4;q=[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j]
            if any(a<xc<b and c<zc<d for a,b,c,d in abertos): BUR.append((i,j));continue
            F['preto' if zc<preto_z else 'pintura']+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    def fecha(F): F=np.array(F);g,a=geo(V[F]);ra=V[F].mean(1)-[0,cy,.45];F=F if ((g*ra).sum(1)*a).sum()>0 else F[:,::-1];return F
    Fp,Fk=fecha(F['pintura']),fecha(F['preto']);poe(V[Fp],normais(V,Fp,38),'pintura','ffffff',ob);poe(V[Fk],normais(V,Fk,38),'cor','1c1d1f',ob+'_saia')
    # vãos da grade: paredes para dentro, fundo preto e aletas
    if BUR:
        rec=lambda v,e:v-np.array([0,sent*e,0.]);T=[];B=set(BUR)
        for i,j in BUR:
            a,b,c,d_=X[i,j],X[i,j+1],X[i+1,j+1],X[i+1,j];T+=[[rec(a,.035),rec(b,.035),rec(c,.035)],[rec(a,.035),rec(c,.035),rec(d_,.035)]]
            for viz,(p,q) in(((i-1,j),(a,b)),((i+1,j),(d_,c)),((i,j-1),(a,d_)),((i,j+1),(b,c))):
                if viz not in B and not(viz[1]<0): T+=[[p,q,rec(q,.035)],[p,rec(q,.035),rec(p,.035)]]
        T=np.array(T);g,_=geo(T);cb=T.mean(1);
        for k in range(len(T)):
            alv=np.array([0,sent,0.]) if abs(g[k][1])>.6 else None
            if alv is not None: s=g[k]@alv
            else:
                # parede olha para o meio do vão
                a=[x for x in abertos if x[0]-.02<cb[k][0]<x[1]+.02 and x[2]-.02<cb[k][2]<x[3]+.02][0];s=g[k]@(np.array([(max(a[0],0)+a[1])/2,cb[k][1],(a[2]+a[3])/2])-cb[k])
            if s<0: T[k]=T[k][::-1]
        poe(T,np.repeat(geo(T)[0][:,None],3,1),'cor','0b0c0d',ob+'_vao')
        for a,b,c,d_ in abertos:
            na=max(1,int(round((d_-c)/.024))-1)
            for z in c+(d_-c)*(np.arange(na)+1)/(na+1):
                xs_=np.linspace(max(a,0),b,9);cur=[]
                for x in xs_: i=np.argmin(np.abs(zs-z));o_=np.argsort(X[i,:,0]);zz_=[np.interp(x,X[i2,:,0][np.argsort(X[i2,:,0])],X[i2,:,1][np.argsort(X[i2,:,0])]) for i2 in range(m_)];cur.append((x,np.interp(-z,-zs,zz_)-sent*.007,z))
                cur=np.array(cur);L=[cur+[0,-sent*q0,q1] for q0,q1 in((.022,.0045),(.002,.0045),(0,.002),(0,-.003),(.022,-.0045))];n_=9;W=np.concatenate(L);G=[]
                for i in range(4):
                    for j in range(n_-1): p=i*n_+j;G+=[[p,p+1,p+n_+1],[p,p+n_+1,p+n_]]
                G=np.array(G);g,ar=geo(W[G]);G=G if (g[:,1]*sent*ar).sum()>0 else G[:,::-1];poe(W[G],normais(W,G,30),'cor','222326',ob+'_aleta')
    return X
colf=[0,.08,.16,.232,.236,.3165,.3385,.40,.47,.54,.617,.655,.69,.72,.745,.765,.785,.805,.822,.836,.846,.854]
ab=[(-.3165,.3165,.291,.383),(.3385,.617,.291,.383),(.3385,.617,.216,.260),(-.3165,.3165,.216,.260)]
varre(1,1.35,.557,lambda z:np.interp(z,[.2,.35,.45,.557],[1.592,1.592,1.582,1.5795]),[(.557,0),(.5475,0),(.5450,-.0045),(.5415,-.0045),(.5385,.004),(.4905,.004),(.4875,-.0045),(.4840,-.0045),(.4810,0),(.44,-.001),(.41,-.003),(.383,-.007),(.360,-.010),(.337,-.0135),(.314,-.0175),(.291,-.022),(.2835,-.0235),(.2815,-.0205),(.260,-.026),(.238,-.034),(.216,-.046),(.204,-.058),(.198,-.085)],colf,.234,'pc_d',ab,.2825)
colt=[0,.10,.20,.30,.352,.356,.42,.50,.57,.63,.68,.715,.745,.77,.79,.805,.82,.834,.846,.855]
varre(-1,-1.35,.617,lambda z:np.interp(z,[.24,.42,.52,.617],[-1.602,-1.600,-1.575,-1.527]),[(.617,0),(.6120,0),(.6095,-.0045),(.6060,-.0045),(.6030,.003),(.5545,.003),(.5515,-.0045),(.5480,-.0045),(.5450,0),(.50,-.002),(.45,-.007),(.41,-.013),(.3785,-.020),(.3765,-.017),(.34,-.024),(.30,-.038),(.265,-.060),(.245,-.090),(.238,-.13)],colt,.354,'pc_t',[],.3775)
# ---------------------------------------------------------------- o que fica do modelo original
fica=~tem('Badge2_front.078','WheelRimBack','BadgeR32','Exhaust','License','Cube.065','WindowRubber','Windows.','WindowsRear','BumperFront_Cut.030','BumperFront_Cut.032','GlassHeater')&(r!='fora')&~(tem('TailLightInner')&(np.char.find(m,'GlassTaillight')<0))
def solda_m(k):
    un,ix=np.unique(P[k].reshape(-1,3).round(6),axis=0,return_inverse=True);return un,ix.reshape(-1,3)
def corta_grupo(k,sdf):
    """corta as faces do grupo pela curva e devolve (triângulos, normais) do lado positivo"""
    p,n=P[k],N[k];M=Malha(np.r_[p.reshape(-1,3)],np.arange(len(p)*3).reshape(-1,3),np.array(['x']*len(p),object))
    # as normais viajam junto como coordenadas extras
    M.v=np.c_[p.reshape(-1,3),n.reshape(-1,3)];dd=sdf(M.v[:,:3]);dd=M.corta(dd);T=M.v[M.f];kk=dd[M.f].max(1)>1e-9;return T[kk][...,:3],T[kk][...,3:]
lat=tem('Doors','Quarter','FrontWing')&(r=='pintura')&(np.abs(P[...,0]).min(1)>.30);a=corta_grupo(lat,lambda v:np.where(np.abs(v[:,0])>.30,dr(v[:,1:]),1.));T,Tn=a
# soleira de fábrica: mais curta e virada para dentro
s=(T[...,2]<.285)&(np.abs(T[...,1])<.94)&(np.abs(T[...,0])>.60);h=np.clip((.285-T[...,2])/.098,0,1);T[...,2]=np.where(s,.285-(.285-T[...,2])*.52,T[...,2]);T[...,0]=np.where(s,T[...,0]-np.sign(T[...,0])*.024*h**1.6,T[...,0]);poe(T,Tn,'pintura','ffffff','carroceria',False)
for nome,z in(('BumperFront_Cut.034',.557),('BumperBack',.617)):
    k=tem(nome);T,Tn=corta_grupo(k,lambda v:v[:,2]-z);poe(T,Tn,'pintura','ffffff','pc_cima',False)
# o aerofólio esportivo vira só a beira pintada da tampa, rente ao vidro
q=P[tem('WindscreenRear')].reshape(-1,3);pl_=np.polyfit(q[q[:,2]>1.15][:,2],q[q[:,2]>1.15][:,1],1);ab_=np.array([[abs(x) for x in q[:,0]]]);sp=tem('Spoiler');yl_=np.polyval(pl_,P[sp][...,2])+.085*np.abs(P[sp][...,0])**2-.004;P[sp,:,1]=np.maximum(P[sp][...,1],yl_);g_,_=geo(P[sp]);N[sp]=np.where(((N[sp]*g_[:,None]).sum(2)>.7)[...,None],N[sp],g_[:,None])
k=fica&~lat&~tem('BumperFront_Cut.034','BumperBack');cc=d['c'] if d['c'].ndim==3 else None
for z in np.unique(o[k]):
    for p_ in np.unique(r[k&(o==z)].astype(str)):
        q=k&(o==z)&(r==p_);c=d['c'][q];co=c.reshape(-1,4)[:,:3].mean(0) if c.size else np.ones(3);poe(P[q],N[q],p_,''.join('%02x'%int(round(x*255)) for x in np.clip(co,0,1)),z.replace('.0','_'),False)
# rodas só para marcar o lugar: a roda nova entra no lugar delas
for sx in(1,-1):
    for y in(1.2555,-1.2555):
        t=np.linspace(0,2*math.pi,25);V=np.array([(sx*.7565+e,y+.316*math.cos(a),.316+.316*math.sin(a)) for e in(-.1,.1) for a in t[:-1]]);F=np.array([f for i in range(24) for f in([i,(i+1)%24,24+(i+1)%24],[i,24+(i+1)%24,24+i])]);poe(V[F],normais(V,F),'pneu','202122','roda_',False)
# ponteira dupla do escapamento, do lado esquerdo
for x in(-.415,-.475):
    t=np.linspace(0,2*math.pi,15)[:-1];q=lambda y,R:np.array([(x+R*math.cos(a),y,.232+R*math.sin(a)) for a in t]);V=np.concatenate([q(-1.80,.026),q(-1.985,.026),q(-1.985,.022),q(-1.90,.021)]);F=np.array([f for a in range(3) for i in range(14) for f in([a*14+i,a*14+(i+1)%14,(a+1)*14+(i+1)%14],[a*14+i,(a+1)*14+(i+1)%14,(a+1)*14+i])]);g,ar=geo(V[F]);ra=(V[F].mean(1)-[x,0,.232])*[1,0,1];sg=(g*ra).sum(1);inv=np.where(np.arange(len(F))<28,sg<0,np.where(np.arange(len(F))<56,g[:,1]>0,sg>0));F[inv]=F[inv][:,::-1];poe(V[F][:56],normais(V,F,40)[:56],'cromo','ffffff','ponteira',False);poe(V[F][56:],normais(V,F,40)[56:],'cor','101112','ponteira',False)
p=np.concatenate([x[0] for x in SAI]);n=np.concatenate([x[1] for x in SAI]);rr=np.concatenate([[x[2]]*len(x[0]) for x in SAI]);cr=np.concatenate([[x[3]]*len(x[0]) for x in SAI]);ob=np.concatenate([[x[4]]*len(x[0]) for x in SAI]);k=geo(p)[1]>1e-10;np.savez(A_+'/golf_pronto.npz',p=p[k],n=n[k],r=rr[k],c=cr[k],o=ob[k]);print('pronto',k.sum(),'triângulos')
