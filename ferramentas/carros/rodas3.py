# rodas e pneus feitos por medida: malha limpa, furos com quina arredondada, lateral do pneu com letras em relevo pintado
# eixo da roda em x (para fora = +x); y para a frente, z para cima
import bpy,numpy as np,math
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
SEG=44
UV0=np.zeros((3,2))
class Roda:
    def __init__(s): s.L=[]
    def poe(s,papel,T,TN,TU=None,cor='ffffff'):
        T=np.array(T,float).reshape(-1,3,3);TN=np.array(TN,float).reshape(-1,3,3);TU=np.zeros((len(T),3,2)) if TU is None else np.array(TU,float).reshape(-1,3,2)
        TN/=np.linalg.norm(TN,axis=2,keepdims=True)+1e-12;g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);i=(g*TN.mean(1)).sum(1)<0
        for A in(T,TN,TU): A[i]=A[i][:,::-1].copy()
        k=np.linalg.norm(g,axis=1)>2e-9;s.L.append((papel,T[k],TN[k],TU[k],cor))
    def gira(s,papel,perfil,cor,seg=SEG,uv=None,quina=()):
        """perfil [(x,r)] percorrido com o lado de fora à esquerda; quina: índices onde a normal quebra"""
        p=np.array(perfil,float);m=len(p);d=np.diff(p,axis=0);nl=np.c_[-d[:,1],d[:,0]];nl/=np.linalg.norm(nl,axis=1)[:,None]+1e-12
        Na=np.empty((m-1,2,2))
        for j in range(m-1):
            Na[j,0]=nl[j] if j==0 or j in quina else nl[j]+nl[j-1];Na[j,1]=nl[j] if j==m-2 or j+1 in quina else nl[j]+nl[j+1]
        T=[];TN=[];TU=[];a=2*math.pi*np.arange(seg+1)/seg;c,z=np.cos(a),np.sin(a);v=np.r_[0,np.cumsum(np.linalg.norm(d,axis=1))];v/=v[-1]
        for i in range(seg):
            for j in range(m-1):
                q=[]
                for ii,jj,e in((i,j,0),(i+1,j,0),(i+1,j+1,1),(i,j+1,1)):
                    x,r=p[jj];nx,nr=Na[j,e];q.append(((x,r*c[ii],r*z[ii]),(nx,nr*c[ii],nr*z[ii]),uv(i,ii,v[jj]) if uv else (0,0)))
                for t in((0,1,2),(0,2,3)): T.append([q[w][0] for w in t]);TN.append([q[w][1] for w in t]);TU.append([q[w][2] for w in t])
        s.poe(papel,T,TN,TU,cor)
    def pneu(s,R,larg,aro,folga=0.0):
        """lateral de fora com letras, banda com desenho, lateral de dentro mais simples"""
        w=larg/2;h=R-aro
        lat=[(w*.70,aro-.004),(w*.86,aro+.004),(w*.95,aro+h*.22),(w*1.0,aro+h*.46),(w*.975,aro+h*.70),(w*.90,aro+h*.88),(w*.80,R-.0045)]
        rep=2;u=lambda i,ii,v:(1-(i%(SEG//rep)+(ii-i))/(SEG/rep),v)
        s.gira('pneu_l',lat[::-1],'ffffff',uv=lambda i,ii,v:u(i,ii,1-v))
        s.gira('pneu_l',[(-x,r) for x,r in(lat[1],lat[3],lat[5],lat[6])],'ffffff',uv=lambda i,ii,v:u(i,ii,v))
        ban=[(-w*.80,R-.0045),(-w*.62,R-.0008),(w*.0,R),(w*.62,R-.0008),(w*.80,R-.0045)]
        s.gira('pneu_b',ban,'ffffff',uv=lambda i,ii,v:(ii%2,v))
    def face(s,papel,f,re,furos,cor,fundo=.016,re_n=SEG,quina=.0028,ri=0,ri_n=20,aneis=(),papel_par=None,cor_par=None):
        """disco x=f(r) entre ri e re com furos [(r,ang)] recortados, borda arredondada e parede"""
        df=lambda r:(f(r+1e-4)-f(r-1e-4))/2e-4
        V=[];E=[]
        def laco(q): b=len(V);V.extend(q);E.extend([(b+i,b+(i+1)%len(q)) for i in range(len(q))])
        circ=lambda r,n,o=0:[(r*math.cos(2*math.pi*(i+o)/n),r*math.sin(2*math.pi*(i+o)/n)) for i in range(n)]
        laco(circ(re,re_n))
        if ri: laco(circ(ri,ri_n))
        P=[np.array([(r*math.cos(a),r*math.sin(a)) for r,a in q]) for q in furos];fora=[]
        for q in P:
            ar=sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)))
            if ar<0: q[:]=q[::-1]
            d=np.roll(q,-1,0)-np.roll(q,1,0);n=np.c_[d[:,1],-d[:,0]];n/=np.linalg.norm(n,axis=1)[:,None];fora.append((q,n));laco((q+n*quina).tolist())
        def dentro(p,q):
            x,y=p;c=False
            for i in range(len(q)):
                (x0,y0),(x1,y1)=q[i-1],q[i]
                if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
            return c
        for r,n,o in aneis:
            for p in circ(r,n,o):
                if all(not dentro(p,q+n_*quina*1.6) for q,n_ in fora): V.append(p)
        if not ri: V.append((0,0))
        vv,_,ff,_,_,_=delaunay_2d_cdt([Vector(p) for p in V],E,[],0,1e-6);vv=np.array([(p[0],p[1]) for p in vv]);T=[];TN=[]
        X=lambda p:np.array([f(np.hypot(*p)),p[0],p[1]])
        def NN(p): r=np.hypot(*p)+1e-9;k=df(r);n=np.array([1,-k*p[0]/r,-k*p[1]/r]);return n/np.linalg.norm(n)
        for t in ff:
            c=vv[list(t)].mean(0);r=np.hypot(*c)
            if r>re or (ri and r<ri*math.cos(math.pi/ri_n)) or any(dentro(c,q+n*quina) for q,n in fora): continue
            T.append([X(vv[i]) for i in t]);TN.append([NN(vv[i]) for i in t])
        s.poe(papel,T,TN,None,cor);T=[];TN=[];T2=[];TN2=[]
        for q,n in fora:
            m=len(q)
            for i in range(m):
                j=(i+1)%m;a,b=q[i]+n[i]*quina,q[j]+n[j]*quina;w=lambda k:np.array([0,-n[k][0],-n[k][1]]);A,B=X(a),X(b);C,D=X(q[j])-[quina,0,0],X(q[i])-[quina,0,0];G,H=C-[fundo,0,0],D-[fundo,0,0]
                T+=[[A,B,C],[A,C,D]];TN+=[[NN(a),NN(b),w(j)],[NN(a),w(j),w(i)]];T2+=[[D,C,G],[D,G,H]];TN2+=[[w(i),w(j),w(j)],[w(i),w(j),w(i)]]
        if T: s.poe(papel,T,TN,None,cor);s.poe(papel_par or papel,T2,TN2,None,cor_par or cor)
    def disco(s,papel,x,r,seg,cor,img=False):
        a=2*math.pi*np.arange(seg+1)/seg;T=[];TU=[]
        for i in range(seg): T.append([(x,0,0),(x,r*math.cos(a[i]),r*math.sin(a[i])),(x,r*math.cos(a[i+1]),r*math.sin(a[i+1]))]);TU.append([(.5,.5)]+[(.5+.5*math.cos(z),.5+.5*math.sin(z)) for z in(a[i],a[i+1])])
        s.poe(papel,T,np.tile([1.,0,0],(seg,3,1)),TU,cor)
    def paraf(s,n,r,x,raio,alt,papel,cor,fase=0,lados=6):
        for k in range(n):
            t=2*math.pi*k/n+fase;c=np.array([0,r*math.cos(t),r*math.sin(t)]);T=[];TN=[]
            for i in range(lados):
                a,b=2*math.pi*i/lados,2*math.pi*(i+1)/lados;v=lambda z,h,e=1:c+[x+h,raio*e*math.cos(z),raio*e*math.sin(z)];d=np.array([0,math.cos((a+b)/2),math.sin((a+b)/2)])
                T+=[[v(a,0),v(b,0),v(b,alt)],[v(a,0),v(b,alt),v(a,alt)],[v(a,alt),v(b,alt),c+[x+alt*1.25,0,0]]];TN+=[[d]*3]*2+[[(1,0,0)]*3]
            s.poe(papel,T,TN,None,cor)
    def aro(s,papel,ra,xf,cor,xd,rd,poco=.030,papel_d=None):
        """flange, assento e poço do aro, até encontrar o disco em (xd,rd)"""
        s.gira(papel,[(xf-.013,ra+.0015),(xf-.003,ra+.001),(xf,ra-.004),(xf-.0015,ra-.010),(xf-.010,ra-.0165),(xf-.022,ra-.019),(xd,rd)],cor)
    def pronto(s,hexa):
        P=np.concatenate([x[1] for x in s.L]);N=np.concatenate([x[2] for x in s.L]);U=np.concatenate([x[3] for x in s.L]);C=np.concatenate([np.tile(hexa(x[4]),(len(x[1]),3,1)) for x in s.L]);R=np.concatenate([np.full(len(x[1]),x[0],object) for x in s.L])
        return P,N,C,R,np.array(['x']*len(P),object),U
def arred_polar(q,raio,n=3):
    """arredonda os cantos de um polígono dado em (r,ang)"""
    c=[np.array([r*math.cos(a),r*math.sin(a)]) for r,a in q];o=[];m=len(c)
    rs=raio if hasattr(raio,'__len__') else [raio]*m
    for i in range(m):
        a,b,d=c[i-1],c[i],c[(i+1)%m];u=(a-b)/np.linalg.norm(a-b);v=(d-b)/np.linalg.norm(d-b);t=min(rs[i],.45*np.linalg.norm(a-b),.45*np.linalg.norm(d-b));p0,p2=b+u*t,b+v*t
        for k in np.linspace(0,1,n): p=(1-k)**2*p0+2*k*(1-k)*b+k*k*p2;o.append((float(np.hypot(*p)),float(math.atan2(p[1],p[0]))))
    return o
def roda_gol_liga(hexa):
    s=Roda();RA=.194;s.pneu(.289,.185,RA);cor='c6cacd';RE=.176
    f=lambda r:.0585-.018*np.clip(1-r/.075,0,1)**2*0-.022*np.clip((.120-r)/.12,0,1)**1.6+.004*np.clip((r-.150)/.026,0,1)
    F=[]
    for k in range(5):
        a=2*math.pi*k/5+math.pi/2;e=math.pi/5
        # vão grande entre os pares: lados paralelos aos raios
        m=a+e;meia=lambda r:e-math.asin(min(.99,(.0310+.004*(r-.07)/.1)/r));F.append(arred_polar([(.0790,m-meia(.0790)*.80),(.118,m-meia(.118)),(.1685,m-meia(.1685)),(.1720,m-meia(.172)*.5),(.1725,m),(.1720,m+meia(.172)*.5),(.1685,m+meia(.1685)),(.118,m+meia(.118)),(.0790,m+meia(.0790)*.80)],[.010,.001,.010,.001,.001,.001,.010,.001,.010],2))
        g=lambda r:math.asin((.0050+.0065*np.clip((r-.085)/.08,0,1))/r);F.append(arred_polar([(.0800,a-g(.080)),(.1600,a-g(.160)),(.1600,a+g(.160)),(.0800,a+g(.080))],[.004,.005,.005,.004],2))
    s.face('liga_',f,RE,F,cor,fundo=.026,re_n=SEG,quina=.0024,ri=.034,ri_n=20,aneis=[(.058,20,.5),(.105,30,0),(.142,40,0)],papel_par='liga_p',cor_par='8e9296')
    s.gira('liga_',[(.0585-.010,RA+.0015),(.0715,RA+.001),(.074,RA-.004),(.0725,RA-.0095),(.064,RA-.0145),(f(RE),RE)][::1],cor)
    s.gira('liga_p',[(.030,RE-.001),(-.070,RE-.006)],'6d7174',seg=22)
    s.gira('liga_p',[(.041,.0335),(.036,.0345)],'34373a',20);s.disco('vw',.0385,.0335,20,'ffffff');s.paraf(5,.050,f(.05)-.003,.0085,.003,'preto','303235',math.pi/2)
    s.disco('freio_d',-.004,.118,22,'ffffff');s.disco('preto',-.045,.176,22,'0a0b0c');return s
def roda_gol_calota(hexa):
    s=Roda();RA=.194;s.pneu(.289,.185,RA);cor='b7bbbf';RE=.1835
    f=lambda r:.0600+.012*math.sin(min(max(r,0)/.175,1)*math.pi*.80)-.010*np.clip((r-.150)/.034,0,1)**2
    F=[];n=9
    for k in range(n):
        a=2*math.pi*k/n+math.pi/2;g=lambda r,l:math.asin(l/r);F.append(arred_polar([(.098,a-g(.098,.0085)),(.152,a-g(.152,.0245)),(.1575,a),(.152,a+g(.152,.0245)),(.098,a+g(.098,.0085))],[.007,.008,.002,.008,.007],3))
    s.face('calota_',f,RE,F,cor,fundo=.010,re_n=SEG,quina=.0030,ri=.030,ri_n=20,aneis=[(.055,20,.5),(.082,27,.5),(.170,44,.5)],papel_par='calota_',cor_par='7b7f83')
    s.gira('liga_p',[(.054,RA+.0015),(.064,RA+.001),(.067,RA-.004),(.0655,RA-.009),(.050,RE-.001)],'8b8f92')
    s.gira('calota_',[(f(RE)-.007,RE+.0025),(f(RE)-.002,RE+.0022),(f(RE),RE)],cor)
    s.gira('calota_',[(f(.030)-.003,.0305),(f(.030)-.0035,.0295)],'6a6d70',20);s.disco('vw',f(.030)-.0030,.0300,20,'ffffff')
    s.gira('preto',[(.036,.176),(.036,.090)],'111214',22);return s
def roda_fusca3(hexa):
    s=Roda();RA=.2065;s.pneu(.312,.150,RA);cor='ddd6c0'
    # aro creme de quinze polegadas, com friso do flange, poço e disco com rasgos
    s.gira('creme',[(.050,RA+.0015),(.061,RA+.001),(.0645,RA-.004),(.063,RA-.0095),(.052,RA-.0165),(.040,RA-.020),(.026,RA-.026),(.016,RA-.034),(.0135,.166)],cor)
    f=lambda r:.0135+.017*(1-np.clip((r-.128)/.038,0,1)**2)
    F=[]
    for k in range(12):
        a=2*math.pi*(k+.5)/12;F.append(arred_polar([(.1445,a-.105),(.1445,a+.105),(.1545,a+.100),(.1545,a-.100)],.0045,2))
    s.face('creme',f,.166,F,cor,fundo=.006,re_n=SEG,quina=.0016,ri=.112,ri_n=30,aneis=[(.132,40,0)],papel_par='creme',cor_par='8f8a7b')
    s.disco('preto',.004,.165,22,'0a0b0c')
    # calota cromada lisa, com degrau na borda e VW no centro
    s.gira('cromo',[(.0275,.1235),(.0325,.1238),(.0355,.121),(.0365,.116),(.0440,.108),(.0515,.092),(.0565,.072),(.0590,.050),(.0600,.0265)],'ffffff',40)
    s.gira('cromo',[(.0600,.0265),(.0590,.0245),(.0600,.0225)],'ffffff',20);s.disco('vw',.0600,.0230,20,'ffffff');return s
def roda_uno3(hexa):
    s=Roda();RA=.183;s.pneu(.279,.150,RA);cor='a9adb0'
    s.gira('aco',[(.050,RA+.0015),(.060,RA+.001),(.063,RA-.004),(.0615,RA-.009),(.051,RA-.0155),(.040,RA-.0185),(.028,RA-.023),(.019,RA-.031),(.017,.146)],cor)
    f=lambda r:.017+.0225*(1-np.clip((r-.100)/.046,0,1)**2)*np.clip(1-((.082-r)/.05)*.55*(r<.082),0,1)
    F=[]
    for k in range(8):
        a=2*math.pi*(k+.5)/8;g=lambda r,l:math.asin(l/r);F.append(arred_polar([(.103,a-g(.103,.0125)),(.129,a-g(.129,.0200)),(.132,a),(.129,a+g(.129,.0200)),(.103,a+g(.103,.0125))],[.008,.009,.002,.009,.008],3))
    s.face('aco',f,.146,F,cor,fundo=.007,re_n=SEG,quina=.0024,ri=.030,ri_n=20,aneis=[(.050,20,0),(.068,24,.5),(.084,32,0),(.094,32,.5)],papel_par='aco',cor_par='63676a')
    s.paraf(4,.049,f(.049)-.001,.0088,.0085,'aco','8a8e91',math.pi/4)
    s.gira('preto',[(f(.034)-.002,.0345),(f(.034)+.014,.0335),(f(.034)+.018,.0300),(f(.034)+.0195,.0002)],'1c1d1f',20)
    s.disco('preto',.002,.150,22,'0b0c0d');return s
def roda_palio3(hexa):
    # calota cinza de seis pares de raios, com os quatro parafusos à mostra e o emblema no meio
    s=Roda();RA=.183;s.pneu(.277,.165,RA);cor='a4a8ab';RE=.1735
    f=lambda r:.0470+.013*np.clip(1-((r-.085)/.085)**2,0,1)-.006*np.clip((.066-r)/.012,0,1)
    F=[]
    for k in range(6):
        a=2*math.pi*k/6+math.pi/2;m=a+math.pi/6;g=lambda r,l:math.asin(l/r)
        # vão largo, em trapézio, e o rasgo estreito no meio do par
        F.append(arred_polar([(.1060,m-g(.106,.0120)),(.1300,m-g(.130,.0300)),(.1560,m-g(.156,.0440)),(.1595,m),(.1560,m+g(.156,.0440)),(.1300,m+g(.130,.0300)),(.1060,m+g(.106,.0120))],[.006,.012,.009,.001,.009,.012,.006],3))
        F.append(arred_polar([(.1140,a-g(.114,.0050)),(.1560,a-g(.156,.0085)),(.1560,a+g(.156,.0085)),(.1140,a+g(.114,.0050))],[.004,.004,.004,.004],2))
    for k in range(4):
        a=2*math.pi*k/4+math.pi/4;c=np.array([.0470*math.cos(a),.0470*math.sin(a)]);F.append([(float(np.hypot(*q)),float(math.atan2(q[1],q[0]))) for q in (c+.0125*np.array([math.cos(t),math.sin(t)]) for t in np.linspace(0,2*math.pi,11)[:-1])])
    s.face('calota_',f,RE,F,cor,fundo=.012,re_n=SEG,quina=.0026,ri=.0265,ri_n=20,aneis=[(.068,28,.5),(.078,28,0),(.094,30,.5),(.1665,44,.5)],papel_par='calota_',cor_par='5c6063')
    s.gira('calota_',[(.050,RA+.0015),(.058,RA+.001),(.0610,RA-.004),(.0585,RA-.0085),(f(RE),RE)],cor)
    s.gira('calota_',[(f(.0265)-.004,.0272),(f(.0265)-.0045,.0255)],'56595c',20);s.disco('vw',f(.0265)-.0035,.0262,20,'ffffff')
    s.gira('preto',[(.034,.170),(.034,.060)],'101113',24);s.paraf(4,.0470,.034,.0085,.010,'aco','6d7174',math.pi/4);return s
def roda_hilux(hexa):
    # liga de 17 polegadas, seis pares de raios e seis porcas
    s=Roda();RA=.2215;s.pneu(.384,.265,RA);cor='c3c7ca';RE=.203
    f=lambda r:.0640-.026*np.clip((.150-r)/.15,0,1)**1.7+.004*np.clip((r-.170)/.03,0,1)
    F=[]
    for k in range(6):
        a=2*math.pi*k/6+math.pi/2;m=a+math.pi/6;g=lambda r,l:math.asin(min(.95,l/r))
        F.append(arred_polar([(.092,m-g(.092,.0115)),(.140,m-g(.140,.0300)),(.1930,m-g(.193,.0525)),(.1975,m),(.1930,m+g(.193,.0525)),(.140,m+g(.140,.0300)),(.092,m+g(.092,.0115))],[.006,.004,.010,.001,.010,.004,.006],3))
        F.append(arred_polar([(.1050,a-g(.105,.0045)),(.1880,a-g(.188,.0165)),(.1900,a),(.1880,a+g(.188,.0165)),(.1050,a+g(.105,.0045))],[.004,.007,.001,.007,.004],2))
    s.face('liga_',f,RE,F,cor,fundo=.030,re_n=SEG,quina=.0028,ri=.040,ri_n=20,aneis=[(.066,24,.5),(.082,24,0),(.120,36,.5),(.165,48,0)],papel_par='liga_p',cor_par='85898d')
    s.gira('liga_',[(.0720,RA+.0015),(.0840,RA+.001),(.0870,RA-.004),(.0850,RA-.010),(.0740,RA-.0155),(f(RE),RE)],cor)
    s.gira('liga_p',[(.036,RE-.001),(-.090,RE-.008)],'63676a',seg=22)
    s.gira('liga_',[(f(.040)-.002,.0405),(f(.040)+.012,.0385),(f(.040)+.0145,.0335)],'b4b8bb',20);s.disco('vw',f(.040)+.0140,.0338,20,'ffffff');s.paraf(6,.0615,f(.0615)-.002,.0092,.012,'aco','9b9fa2')
    s.disco('freio_d',-.010,.150,22,'ffffff');s.disco('preto',-.060,.200,22,'0a0b0c');return s
def roda_golf(hexa):
    # liga de 16 polegadas com seis raios em Y, cinco parafusos e tampa preta
    s=Roda();RA=.2085;s.pneu(.316,.205,RA);cor='c4c8cb';RE=.190
    f=lambda r:.0560-.016*np.clip((.135-r)/.135,0,1)**1.5+.003*np.clip((r-.160)/.03,0,1)
    F=[];g=lambda r,l:math.asin(min(.95,l/r))
    for k in range(6):
        m=2*math.pi*k/6+math.pi/2;a=m+math.pi/6
        # entre as pernas do mesmo Y: em V, com a ponta para o cubo
        F.append(arred_polar([(.1080,m-g(.108,.0035)),(.1780,m-g(.178,.0335)),(.1840,m),(.1780,m+g(.178,.0335)),(.1080,m+g(.108,.0035))],[.004,.008,.001,.008,.004],3))
        # entre um Y e outro: em U, fundo redondo perto do cubo
        F.append(arred_polar([(.0740,a-g(.074,.0145)),(.1200,a-g(.120,.0225)),(.1780,a-g(.178,.0350)),(.1840,a),(.1780,a+g(.178,.0350)),(.1200,a+g(.120,.0225)),(.0740,a+g(.074,.0145))],[.013,.001,.008,.001,.008,.001,.013],4))
    s.face('liga_',f,RE,F,cor,fundo=.026,re_n=SEG,quina=.0026,ri=.0335,ri_n=20,aneis=[(.056,24,.5),(.066,24,0),(.098,36,.5),(.1865,44,.5)],papel_par='liga_p',cor_par='80858a')
    s.gira('liga_',[(.0640,RA+.0015),(.0750,RA+.001),(.0780,RA-.004),(.0760,RA-.0095),(.0670,RA-.0145),(f(RE),RE)],cor)
    s.gira('liga_p',[(.032,RE-.001),(-.080,RE-.008)],'63676a',seg=22)
    s.gira('preto',[(f(.0335)-.002,.0340),(f(.0335)+.006,.0330),(f(.0335)+.0075,.0290)],'1b1c1e',20);s.disco('vw',f(.0335)+.0072,.0292,20,'ffffff');s.paraf(5,.0500,f(.05)-.003,.0085,.004,'preto','303235',math.pi/2)
    s.disco('freio_d',-.006,.140,22,'ffffff');s.disco('preto',-.052,.188,22,'0a0b0c');return s
# ---------- desenhos do pneu ----------
def lateral_pneu(textos,w=820,h=104,claro=(66,66,67)):
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    k=2;W,H=w*k,h*k;yy=(np.arange(H)+.5)/H # 0 no ombro, 1 no aro
    b=np.full(H,25.);b+=5*np.exp(-((yy-.30)/.16)**2);b-=9*np.clip((yy-.90)/.1,0,1);b-=7*np.clip((.10-yy)/.1,0,1)
    for y,a,l in((.185,13,.007),(.205,-10,.006),(.735,15,.008),(.760,-10,.008),(.82,9,.006),(.87,8,.005)): b+=a*np.exp(-((yy-y)/l)**2)
    a=np.repeat(b[:,None],W,1);x=np.arange(W);s=((x/W*66)%1)<.30;m=np.clip((.115-yy)/.02,0,1)[:,None];a-=16*m*s[None]
    im=Image.fromarray(np.clip(np.stack([a,a,a*1.02],2),0,255).astype('uint8'),'RGB')
    F='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
    for t,cx,cy,al,lg in textos:
        f=ImageFont.truetype(F,int(al*H*1.38));bb=f.getbbox(t);tw,th=bb[2]-bb[0],bb[3]-bb[1];g=Image.new('L',(tw+8,th+8),0);ImageDraw.Draw(g).text((4-bb[0],4-bb[1]),t,font=f,fill=255);g=g.resize((max(4,int(lg*W)),int(al*H)),Image.LANCZOS);x0,y0=int(cx*W-g.size[0]/2),int(cy*H-g.size[1]/2)
        im.paste((13,13,14),(x0+2,y0+2),g);im.paste(claro,(x0,y0),g)
    return im.resize((w,h),Image.LANCZOS)
def banda_pneu(sulcos,w=44,h=168,bloco=.13,reto=False):
    """um gomo da banda; repete espelhado ao longo da volta"""
    from PIL import Image
    k=3;W,H=w*k,h*k;X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H-.5);a=np.full((H,W),36.)
    d=np.full((H,W),9.)
    for y,l in sulcos:
        for sy in((1,-1) if y else (1,)): d=np.minimum(d,(np.abs(Y-sy*y)-l/2)*H)
    ab=np.abs(Y);inc=.0 if reto else .55;f=np.abs(((X+ab*inc*4)%1)-.5)
    fora=ab>sulcos[-1][0]+sulcos[-1][1]/2;d=np.where(fora,np.minimum(d,(np.abs(((X*2+ab*1.2)%1)-.5)-bloco)*W/2),np.minimum(d,np.where(ab>.05,(f-.06)*W,9)))
    a=9+(a-9)*np.clip(d/2.5+.5,0,1);return Image.fromarray(np.clip(np.stack([a,a,a*1.02],2),0,255).astype('uint8'),'RGB').resize((w,h),Image.LANCZOS)
def emblema_vw(n=84,fundo=(150,154,158),letra=(232,235,238),escuro=False):
    from PIL import Image,ImageDraw
    k=6;N=n*k;im=Image.new('RGB',(N,N),fundo);d=ImageDraw.Draw(im);c=N/2;R=N/2
    if escuro: d.ellipse([0,0,N,N],fill=(38,40,43))
    d.ellipse([c-R*.90,c-R*.90,c+R*.90,c+R*.90],fill=letra);d.ellipse([c-R*.77,c-R*.77,c+R*.77,c+R*.77],fill=(38,40,43) if escuro else tuple(int(v*.62) for v in fundo))
    q=lambda *p:[(c+R*x,c-R*y) for x,y in p];l=int(R*.155)
    cl=Image.new('L',(N,N),0);dd=ImageDraw.Draw(cl)
    for s in(q((-.34,.80),(0,.09),(.34,.80)),q((-.74,.36),(-.31,-.70),(0,.02),(.31,-.70),(.74,.36))): dd.line(s,fill=255,width=l,joint='curve')
    m=Image.new('L',(N,N),0);ImageDraw.Draw(m).ellipse([c-R*.80,c-R*.80,c+R*.80,c+R*.80],fill=255)
    from PIL import ImageChops
    im.paste(letra,(0,0),ImageChops.multiply(cl,m));return im.resize((n,n),Image.LANCZOS)
def disco_freio(n=96):
    from PIL import Image
    Y,X=np.mgrid[0:n*2,0:n*2]/(n*2)*2-1;r=np.hypot(X,Y);a=np.where(r>.62,92+10*np.sin(r*90),40);a=np.where((r>.60)&(r<.64),24,a);return Image.fromarray(np.clip(np.stack([a*1.02,a,a*.96],2),0,255).astype('uint8'),'RGB').resize((n,n),Image.LANCZOS)
