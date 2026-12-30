# prepara um carro: python frota.py nome saida_dir
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from mathutils.bvhtree import BVHTree
NOME,DIR=sys.argv[-2:];RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G=os.path.join(os.environ.get('GIRO_FONTES','fontes'),'glb/')
def arq(u): return G+[f for f in os.listdir(G) if f.startswith(u) and f.endswith('.glb')][0]
R180=Matrix.Rotation(math.pi,4,'Z');ID=Matrix.Identity(4)
s_=lambda a:a.astype(str)
def tem(a,*ks): r=np.zeros(len(a),bool);x=s_(a);[r.__ior__(np.char.find(x,k)>=0) for k in ks];return r
sat=lambda c:c[:,:3].max(1)-c[:,:3].min(1)
hexa=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]+[1.0])
# cada regra devolve o papel do material de cada face; r['cor'] pode trocar a cor
def chevette(t):
    r=np.full(len(t.m),'cor',object);c=t.c;met=t.orm[:,0]>.5
    r[tem(t.m,'Lataria')&(sat(c)>.3)]='pintura'
    e=tem(t.m,'VariadasExternas');r[e&met&(c[:,:3].mean(1)>.42)]='cromo';r[e&met&(c[:,:3].mean(1)<=.42)]='metal'
    r[tem(t.o,'LanternasTrazeira')]='tex:lanterna';r[tem(t.o,'isFrontais')]='tex:farol'
    r[tem(t.m,'Vidros')]='vidro';r[tem(t.m,'LogoChevette')]='tex:emblema'
    a=tem(t.m,'Rodas');r[a]='metal';t.cc[a]=np.where(met[a][:,None,None],hexa('d8d8d6'),hexa('b9bcbd'));r[a&met]='cromo'
    r[tem(t.m,'Pneu')]='pneu';r[tem(t.m,'PonteirosAmarelo','PonteiroVel')]='cor'
    fora=tem(t.o,'Disco de Freio','PastilhaDeFreio')
    return r,tem(t.o,'Pneu_'),fora
def spazio(t):
    r=np.full(len(t.m),'cor',object);r[tem(t.m,'body')]='pintura';r[tem(t.m,'bodydown')]='fosco';r[tem(t.m,'mat_chrome')]='cromo'
    r[tem(t.m,'mat_glass')]='vidro';r[tem(t.m,'lights_147')]='tex:lente';r[tem(t.m,'tex_details')]='tex:emblema';r[tem(t.m,'mat_ruedas')]='tex:roda'
    r[tem(t.o,'escape')]='metal';t.cc[tem(t.m,'black_mate')]=hexa('26272a')
    r[tem(t.o,'wheel1','wheel_mat')]='pneu'
    return r,tem(t.o,'wheel'),tem(t.o,'screws')
def uno(t):
    r=np.full(len(t.m),'cor',object);c=t.c;claro=(c[:,:3].min(1)>.62)&(sat(c)<.14);verm=(c[:,0]-c[:,1]>.38);lar=(c[:,0]-c[:,2]>.30)&(c[:,0]>.6)&~verm
    a=tem(t.m,'Material.004');r[a&claro]='pintura';b=tem(t.m,'Material.002')
    r[(a|b)&verm]='freio';r[(a|b)&lar]='pisca';r[b&~verm&~lar&(c[:,:3].min(1)>.40)]='farol';t.cc[(a|b)&verm]=hexa('b3121a');t.cc[(a|b)&lar]=hexa('e07a1c')
    r[(a|b)&(t.orm[:,0]>.5)]='farol';r[tem(t.m,'Material.006')]='vidro'
    k=r=='cor';t.cc[k]=hexa('3a3b3d')
    w=tem(t.m,'Wheel');r[w]='tex:roda';kk=t.k[w];ii=np.where(w)[0]
    for sy in(0,1):
        for sx in(0,1):
            q=((kk[:,1]>np.median(kk[:,1]))==sy)&((kk[:,0]>np.median(kk[:,0]))==sx);pp=t.p[ii[q]].reshape(-1,3);ce=(pp.max(0)+pp.min(0))/2;R=np.ptp(pp[:,2])/2
            d=np.hypot(kk[q][:,1]-ce[1],kk[q][:,2]-ce[2])/R;r[ii[q][d>.70]]='pneu'
    t.cc[r=='pneu']=hexa('202122')
    return r,w,np.zeros(len(r),bool)
def kadett(t):
    r=np.full(len(t.m),'cor',object);z=t.k[:,2]
    for k,p in(('jhackercar','cor'),('Matte__FF000000','preto'),('FFFFFFFF','pintura'),('FF808080__env_3','metal'),('etcwheels','pneu'),('etcdiamant','metal'),('Matte__FF808080__env_25','preto'),('B2333C33','vidro'),('stop__env','freio'),('farois__env','vidro_farol'),('farois__spec','cromo'),('RR','freio'),('RL','freio'),('FF7E7E7E','cromo'),('FFFFAC33','pisca')): r[tem(t.m,k)]=p
    t.cc[r=='preto']=hexa('232427');r[r=='preto']='cor'
    t.cc[r=='freio']=hexa('b0141c');t.cc[r=='pisca']=hexa('e07a1c');t.cc[r=='metal']=hexa('b4b7ba');t.cc[r=='pneu']=hexa('202122')
    i=tem(t.m,'jhackercar');t.cc[i]=hexa('3b3d42')
    return r,tem(t.m,'etcwheels','etcdiamant','FF808080__env_3'),np.zeros(len(r),bool)
def fusca(t):
    r=np.full(len(t.m),'cor',object);c=t.c;met=t.orm[:,0]>.5
    teal=(c[:,2]-c[:,0]>.18)&(c[:,2]>.35);m1=t.m=='material'
    r[teal]='pintura';r[m1&~teal&(c[:,:3].mean(1)>.5)]='pintura'
    r[met&(c[:,:3].mean(1)>.45)&~m1]='cromo';r[(c[:,3]<.6)&met]='vidro'
    q=(c[:,0]-c[:,1]>.35)&(c[:,2]<.4);r[q&(c[:,1]<.3)]='freio';r[q&(c[:,1]>=.3)]='pisca'
    w=tem(t.o,'Wheel');r[w]='tex:roda'
    return r,w,np.zeros(len(r),bool)
def gol(t):
    r=np.full(len(t.m),'cor',object)
    for a,b in(('pintura','pintura'),('vidro','vidro'),('cromo','cromo'),('cromo_int','metal'),('espelho','cromo'),('neblina','cromo'),('vidro_farol','vidro_farol'),('refletor','cromo'),('lanterna','freio'),('lanterna_fume','lente'),('brake_light','freio'),('placa','placa'),('vermelho','lente'),('aro','metal'),('calota','metal'),('disco','metal'),('pneu','pneu')): r[s_(t.m)==a]=b
    r[tem(t.o,'emb_16')]='emb_16';r[tem(t.o,'emb_turbo')]='emb_turbo'
    return r,tem(t.o,'roda_'),np.zeros(len(r),bool)
def palio(t):
    r=np.full(len(t.m),'cor',object);m=s_(t.m);o=s_(t.o)
    t.cc[:]=hexa('1d1e20')
    r[m=='Material.005']='pintura';r[m=='vidro_de_cima']='vidro';r[m=='vidro.001']='farol_novo'
    # o miolo do farol e da lanterna vira desenho na lente
    fora=np.isin(m,['Material.001','Material.010','Material.004'])|(o=='8_Material.002_0')|(o=='25_Material.002_0')|tem(o,'Cube.001','Cube.002','Cube.005','24.00','24_preto','2.002_','logo fiat.0','atraz.001')
    r[m=='vidro.002']='lant';r[m=='atraz']='lant';r[(m=='Material.002')&tem(o,'14_')]='reflexo';r[(m=='Material.002')&tem(o,'5_')]='pintura'
    r[m=='Material.007']='cor'
    w=tem(o,'13.002_','logo fiat_')&~tem(o,'logo_da_fiat');r[w]='pneu'
    return r,w,fora
def hilux(t):
    r=np.full(len(t.m),'cor',object);m=np.char.replace(s_(t.m),'vpc_v1_006_','')
    for k,p,c in(('05','cor','141517'),('07','cor','26272a'),('08','cor','26272a'),('04','cor','44454a'),('14','cor','8d9093'),('15','cor','202124'),('16','cor','1a1b1d'),('22','cor','333436'),('23','cor','333436'),('12','pisca','e07a1c'),('09','lant','b0141c'),('06','cromo','ffffff'),('17','cromo','ffffff'),('10','refl_i','ffffff'),('18','refl_i','ffffff'),('19','refl_i','ffffff'),('03','farol_novo','ffffff'),('13','vidro','ffffff'),('carpaint_1','pintura','ffffff'),('Color_M07','cor','202124')):
        k=m==k;r[k]=p;t.cc[k]=hexa(c)
    w=np.isin(m,['25','27']);r[w]='pneu';y=t.k[:,1];yy=(y-y.min())/np.ptp(y)
    # bancos, mecânica e miolo dos faróis ficam de fora: não aparecem ou viram desenho na lente
    return r,w,np.isin(m,['04','10','15','18','19','22','23'])|((m=='16')&(yy<.93))
def golf_original(t):
    # o duas portas de onde golf4.py tira as chapas: BRUTO=1 python frota.py golf_original saida
    r=np.full(len(t.m),'cor',object);m=s_(t.m);o=s_(t.o)
    for a,p,c in(('Paint2','pintura','ffffff'),('Paint','pintura','ffffff'),('FrontBumper','cor','1a1b1d'),('Rubber','cor','17181a'),('GlassBlack','cor','0e0f11'),('Glass','vidro','ffffff'),('GlassTinted','vidro','ffffff'),('GlassHeadlight','farol_novo','ffffff'),('GlassTaillight','lant','b0141c'),('GlassTaillightAmber','lant','b0141c'),('Chrome','cromo','ffffff'),('Mirror','cromo','ffffff'),('BlackGloss','cor','101113'),('PlasticBlack','cor','1d1e20'),('Black','cor','121315'),('Grill','cor','121315'),('Seat','cor','303236')):
        k=m==a;r[k]=p;t.cc[k]=hexa(c)
    w=np.isin(m,['Wheel','TyreWall','TyreTread','BrakeDisc','BrakeDiscInner','BrakeCaliber']);r[w]='pneu'
    return r,w,np.isin(m,['LicenseWhite','LicenseYellow','Exhaust','GlassHeater','TaillightInside','TaillightRedDeep','TaillightAmber','RedStripes','ChromeAmber','BrakeCaliber'])
def golf(t):
    # corpo pronto, feito por golf4.py: o material já é o papel
    r=t.m.copy();r[r=='pneu']='pneu';return r,t.m=='pneu',np.zeros(len(r),bool)
# nome: (arquivo, giro, regra, comprimento, largura, altura, entre-eixos, raio do pneu, orçamento pintura/geral)
C={'chevette':(lambda:arq('23221398'),R180,chevette,4.120,1.570,1.320,2.395,.293),
 'spazio':(lambda:arq('5d32df1a'),R180,spazio,3.742,1.545,1.350,2.225,.277),
 'uno':(lambda:arq('cf685e42'),R180,uno,3.692,1.548,1.445,2.361,.279),
 'kadett':(lambda:arq('ebfcbe8a'),R180,kadett,3.998,1.663,1.390,2.520,.290),
 'fusca':(lambda:arq('cb6e82e7'),ID,fusca,4.026,1.540,1.500,2.400,.312),
 'palio':(lambda:arq('7ee1eddd'),R180,palio,3.827,1.634,1.433,2.373,.277),
 'golf_original':(lambda:arq('8171332b'),R180,golf_original,4.149,1.735,1.439,2.511,.316),
 'golf':(lambda:os.path.join(os.path.dirname(os.path.abspath(__file__)),'golf_pronto.npz'),ID,golf,4.149,1.735,1.439,2.511,.316),
 'hilux':(lambda:arq('0234ebed'),R180,hilux,5.260,1.835,1.860,3.085,.384),
 'gol':(lambda:os.path.join(os.path.dirname(os.path.abspath(__file__)),'gol.blend'),ID,gol,3.883,1.621,1.415,2.468,.289)}
LP={'chevette':.170,'spazio':.150,'uno':.150,'kadett':.185,'fusca':.160,'gol':.185,'palio':.165,'hilux':.265,'golf':.205,'golf_original':.205}[NOME]
src,giro,regra,L,LG,H,EE,RP=C[NOME];src=src()
if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=src)
elif not src.endswith('.npz'): abre(src)
if src.endswith('.npz'):
    d_=np.load(src);t=Tri();n_=len(d_['p']);t.p,t.n,t.m,t.o=d_['p'],d_['n'],d_['r'].astype(object),d_['o'].astype(object);t.u=np.zeros((n_,3,2));q_,i_=np.unique(d_['c'],return_inverse=True);t.c=np.array([hexa(h) for h in q_])[i_.ravel()];t.cc=np.repeat(t.c[:,None],3,1);t.orm=np.zeros((n_,2));t.k=t.p.mean(1)
else: t=junta(giro)
papel,roda,fora=regra(t)
def fica(k):
    for a in('p','n','u','m','o','c','cc','orm','k'): setattr(t,a,getattr(t,a)[k])
BRUTO=os.environ.get('BRUTO')
if not BRUTO: k=~fora;fica(k);papel,roda=papel[k],roda[k];fora=np.zeros(k.sum(),bool)
# centro das rodas
med=~roda&~fora;cx=(t.p[med][...,0].max()+t.p[med][...,0].min())/2;t.p[...,0]-=cx;t.k=t.p.mean(1)
if NOME=='gol': W={'liga':roda&tem(t.o,'roda_liga'),'calota':roda&tem(t.o,'roda_calota')};yd,yt=0.0,-2.468;chao=0.0;bruto=2.468
else:
    ym=t.k[roda][:,1];meio=(ym.max()+ym.min())/2;fr=roda&(t.k[:,1]>meio);tr=roda&(t.k[:,1]<=meio)
    cen=lambda k:(t.p[k].reshape(-1,3).max(0)+t.p[k].reshape(-1,3).min(0))/2
    dd=fr&(t.k[:,0]>0);yd,yt=cen(dd)[1],cen(tr&(t.k[:,0]>0))[1];chao=t.p[roda][...,2].min();bruto=yd-yt;W={'roda':dd}
corpo=~roda
lat=med&(papel=='pintura')&(t.k[:,2]-chao<(t.p[corpo][...,2].max()-chao)*.55)
b=t.p[med];comp=np.ptp(b[...,1]);larg=np.ptp(t.p[lat][...,0]);alt=t.p[corpo&(papel=='pintura')][...,2].max()-chao
sy=L/comp;sx=LG/larg;sz=H/alt
if NOME in('gol','golf'): sx=sy=sz=1.0
print(f'{NOME}: escala x {sx:.4f} y {sy:.4f} z {sz:.4f}  entre-eixos {bruto*sy:.3f} (real {EE})  comprimento {comp*sy:.3f} largura {larg*sx:.3f} altura {alt*sz:.3f}')
S=np.array([sx,sy,sz]);O=np.array([0,(yd+yt)/2,chao]);tris0=len(papel)
bit=cen(fr&(t.k[:,0]>0))[0]*sx if NOME!='gol' else .690
def nn(n,e): m=n/e;return m/(np.linalg.norm(m,axis=-1,keepdims=True)+1e-12)
rodas={}
for nm,k in W.items():
    p=t.p[k].copy();lo=p.reshape(-1,3).min(0);hi=p.reshape(-1,3).max(0)
    if NOME!='gol':
        c=(lo+hi)/2;e=RP/((hi-lo)[2]/2);p=(p-c)*[LP/(hi-lo)[0],e,e]
    rodas[nm]=(p,t.n[k],t.cc[k],t.u[k],papel[k],t.m[k])
P=(t.p[corpo]-O)*S;N=nn(t.n[corpo],S)
if NOME!='gol':
    # entre-eixos exato: estica entre os eixos e compensa nos balanços
    h=bruto*sy/2;H2=EE/2;y=P[...,1];ymax,ymin=y.max(),y.min();a=(ymax-ymin-EE)/(ymax-ymin-2*h)
    P[...,1]=np.where(np.abs(y)<=h,y*H2/h,np.where(y>0,H2+(y-h)*a,-H2+(y+h)*a))
    print('  ajuste do entre-eixos %.3f, balanços %.3f'%(H2/h,a))
A_=P[:,1]-P[:,0];B_=P[:,2]-P[:,0];gg=np.cross(A_,B_);gg/=np.linalg.norm(gg,axis=1)[:,None]+1e-12
if NOME=='palio':
    k=np.isin(papel[corpo].astype(str),['vidro','farol_novo','lant']);P[k]=P[k][:,::-1].copy();N[k]=-N[k][:,::-1].copy()
ruim=np.linalg.norm(N,axis=2)<.5;N[ruim]=np.repeat(gg[:,None],3,1)[ruim]
if BRUTO: np.savez(f'bruto_{NOME}.npz',P=P,N=N,m=t.m[corpo].astype(str),o=t.o[corpo].astype(str),r=papel[corpo].astype(str),c=t.cc[corpo]);sys.exit(0)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extras.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'leve.py')).read())
