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
# nome: (arquivo, giro, regra, comprimento, largura, altura, entre-eixos, raio do pneu, orçamento pintura/geral)
C={'chevette':(lambda:arq('23221398'),R180,chevette,4.120,1.570,1.320,2.395,.293),
 'spazio':(lambda:arq('5d32df1a'),R180,spazio,3.742,1.545,1.350,2.225,.277),
 'uno':(lambda:arq('cf685e42'),R180,uno,3.692,1.548,1.445,2.361,.279),
 'kadett':(lambda:arq('ebfcbe8a'),R180,kadett,3.998,1.663,1.390,2.520,.290),
 'fusca':(lambda:arq('cb6e82e7'),ID,fusca,4.026,1.540,1.500,2.400,.312),
 'gol':(lambda:os.path.join(os.path.dirname(os.path.abspath(__file__)),'gol.blend'),ID,gol,3.883,1.621,1.415,2.468,.292)}
LP={'chevette':.170,'spazio':.150,'uno':.150,'kadett':.185,'fusca':.160,'gol':.185}[NOME]
src,giro,regra,L,LG,H,EE,RP=C[NOME];src=src()
if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=src)
else: abre(src)
t=junta(giro);papel,roda,fora=regra(t)
def fica(k):
    for a in('p','n','u','m','o','c','cc','orm','k'): setattr(t,a,getattr(t,a)[k])
k=~fora;fica(k);papel,roda=papel[k],roda[k]
# centro das rodas
cx=(t.p[~roda][...,0].max()+t.p[~roda][...,0].min())/2;t.p[...,0]-=cx;t.k=t.p.mean(1)
if NOME=='gol': W={'liga':roda&tem(t.o,'roda_liga'),'calota':roda&tem(t.o,'roda_calota')};yd,yt=0.0,-2.468;chao=0.0;bruto=2.468
else:
    ym=t.k[roda][:,1];meio=(ym.max()+ym.min())/2;fr=roda&(t.k[:,1]>meio);tr=roda&(t.k[:,1]<=meio)
    cen=lambda k:(t.p[k].reshape(-1,3).max(0)+t.p[k].reshape(-1,3).min(0))/2
    dd=fr&(t.k[:,0]>0);yd,yt=cen(dd)[1],cen(tr&(t.k[:,0]>0))[1];chao=t.p[roda][...,2].min();bruto=yd-yt;W={'roda':dd}
corpo=~roda
lat=corpo&(papel=='pintura')&(t.k[:,2]-chao<(t.p[corpo][...,2].max()-chao)*.55)
b=t.p[corpo];comp=np.ptp(b[...,1]);larg=np.ptp(t.p[lat][...,0]);alt=t.p[corpo&(papel=='pintura')][...,2].max()-chao
sy=L/comp;sx=LG/larg;sz=H/alt
if NOME=='gol': sx=sy=sz=1.0
print(f'{NOME}: escala x {sx:.4f} y {sy:.4f} z {sz:.4f}  entre-eixos {bruto*sy:.3f} (real {EE})  comprimento {comp*sy:.3f} largura {larg*sx:.3f} altura {alt*sz:.3f}')
S=np.array([sx,sy,sz]);O=np.array([0,(yd+yt)/2,chao]);tris0=len(papel)
bit=cen(fr&(t.k[:,0]>0))[0]*sx if NOME!='gol' else .712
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
ruim=np.linalg.norm(N,axis=2)<.5;N[ruim]=np.repeat(gg[:,None],3,1)[ruim]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extras.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'leve.py')).read())
