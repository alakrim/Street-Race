import bpy,bmesh,sys,os,math,numpy as np,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from malha import *
SRC=sys.argv[-2];OUT=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
SX,SY,SZ=.832,.8874,.915
CORTE=-1.70
def mapa_y(y):
    # porta do Gol duas portas: 25 cm mais longa que a da Saveiro
    a=-.45;b=-1.441;g=(CORTE-b);t=np.clip((y-a)/(b-a),0,1)
    return np.where(y>a,y,np.where(y<b,y+g,y+g*(t*t*(3-2*t))))
def real(co):
    co=np.asarray(co,float).reshape(-1,3);p=np.c_[co[:,0]*SX,(co[:,1]-1.64)*SY,(co[:,2]+.445)*SZ+.292]
    # a linha de cintura do Gol sobe para trás (medida na foto)
    a=np.clip((np.abs(p[:,0])-.45)/.17,0,1);t=np.clip((-.20-p[:,1])/1.10,0,1)*np.clip((.55-p[:,1])/.5,0,1);p[:,2]+=(.012+.023*t)*np.clip((.35-p[:,1])/.5,0,1)*a*a*(3-2*a)*np.exp(-((p[:,2]-.885)/.09)**2);return p
sc=bpy.context.scene
FORA=('Plane.018','Plane.016','Plane.017','Cylinder','Plane.002','Plane.003','Plane.004','Plane.008','logo volante.','Plane.011','Plane.012','Cube.002','farol draseiro','carro.004','carro.005')
logo=None;pecas=[]
for o in list(sc.objects):
    if o.type!='MESH': continue
    if o.name.startswith(('carro.004','carro.005')): pecas.append(('logo',o));continue
    if o.name.startswith(FORA): continue
    pecas.append(('corpo',o))
paint=[o for t,o in pecas if t=='corpo' and o.material_slots and o.material_slots[0].name.startswith('CAR_PAINT') and (o.name.startswith('carro_') or o.name.startswith('parabrisa.001'))]
# seção de referência no corte
V=[];F=[]
for o in paint:
    b=len(V);V+=[Vector(p) for p in real([o.matrix_world@v.co for v in o.data.vertices])];F+=[[b+i for i in p.vertices] for p in o.data.polygons]
bvh=BVHTree.FromPolygons(V,F)
Z0,ZE=.204,1.12;NZ,NF=44,30
def raios():
    r=[]
    for z in np.linspace(Z0,ZE,NZ): r.append((z,0.0))
    for a in np.linspace(0,math.pi/2,NF+1)[1:]: r.append((ZE,a))
    return r
R=raios()
yc=-1.452
sec=[]
for z,a in R:
    best=None
    for dy in (0,-.008,.008,-.02):
        h=bvh.ray_cast(Vector((0.0,yc+dy,z)),Vector((math.cos(a),0,math.sin(a))),3)
        # atravessa peças internas: fica com o último acerto
        org=Vector((0,yc+dy,z));d=Vector((math.cos(a),0,math.sin(a)));last=None;o2=org
        for _ in range(12):
            h=bvh.ray_cast(o2,d,3)
            if h[0] is None: break
            last=h[0];o2=h[0]+d*1e-4
        if last is not None:
            r=(last-org).length
            if best is None or r>best: best=r
    sec.append(best if best else np.nan)
sec=np.array(sec)
i=np.arange(len(sec));ok=~np.isnan(sec);sec=np.interp(i,i[ok],sec[ok])
zs=np.array([z for z,a in R[:NZ]]);xs=sec[:NZ]
topo=ZE+sec[-1]
print('secao',[(round(z,2),round(x,3)) for z,x in zip(zs[::6],xs[::6])],'topo',round(topo,3),'nan',int((~ok).sum()))
# campos da carroceria
def interp(p):
    p=sorted(p);a=np.array(p).T
    from numpy import interp as I
    def f(x):
        # hermite monotônico simples
        X,Y=a;h=np.diff(X);dl=np.diff(Y)/h;m=np.r_[dl[0],(dl[:-1]+dl[1:])/2,dl[-1]]
        m[1:-1]=np.where(dl[:-1]*dl[1:]<=0,0,m[1:-1])
        x=np.asarray(x,float);k=np.clip(np.searchsorted(X,x)-1,0,len(h)-1);t=(x-X[k])/h[k]
        r=(2*t**3-3*t**2+1)*Y[k]+(t**3-2*t**2+t)*h[k]*m[k]+(-2*t**3+3*t**2)*Y[k+1]+(t**3-t**2)*h[k]*m[k+1]
        r=np.where(x<X[0],Y[0]+(x-X[0])*m[0],r);return np.where(x>X[-1],Y[-1]+(x-X[-1])*m[-1],r)
    return f
ks=np.polyfit(zs[zs>.92],xs[zs>.92],1);LX=xs.copy()
sx=interp([(z,x) for z,x in zip(zs[::4],xs[::4])]+[(1.40,ks[0]*1.40+ks[1])])
afina=interp([(-1.7,1.0),(-2.1,1.008),(-2.45,1.01),(-2.75,1.0),(-3.05,.975)])
estufa=interp([(-1.7,0.0),(-2.2,.008),(-2.65,.03),(-3.0,.06)])
ARCO=(-2.468,.300,.342)
def Xl(y,z):
    r=np.hypot(y-ARCO[0],z-ARCO[1]);w=np.clip((z-.88)/.4,0,1)
    return sx(z)*afina(y)-estufa(y)*w+.011*np.exp(-((r-ARCO[2])/.032)**2)*(z<.8)
zt=interp([(-1.7,topo),(-2.0,topo-.012),(-2.3,topo-.036),(-2.55,topo-.066),(-2.75,topo-.10)])
Rz=interp([(.50,-2.950),(.60,-2.952),(.70,-2.948),(.80,-2.938),(.88,-2.920),(.945,-2.888),(1.02,-2.828),(1.10,-2.760),(1.20,-2.672),(1.28,-2.602),(1.40,-2.50)])
def Fc(p):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
    lado=x-Xl(y,z);teto=(z-zt(y))+.050*(x/.55)**2.4
    tras=(Rz(z)+.085*(x/.78)**2.6-y)*.86
    return suave_max(suave_max(lado,teto,.045),tras,.050)
def grad(F,p,e=2e-3):
    g=np.stack([F(p+np.eye(3)[i]*e)-F(p-np.eye(3)[i]*e) for i in range(3)],1);return g/np.linalg.norm(g,axis=1)[:,None]
def raiz(F,o,d,m=1.6):
    a=np.zeros(len(o));b=np.full(len(o),m)
    # avança até fora
    for _ in range(46):
        c=(a+b)/2;f=F(o+d*c[:,None]);a=np.where(f<0,c,a);b=np.where(f<0,b,c)
    return o+d*((a+b)/2)[:,None]
YP=-2.42
ys=np.linspace(CORTE,YP,44);th=np.linspace(0,math.pi/2,64)[1:]
cols=[(y,0.0) for y in ys]+[(YP,t) for t in th]
O=[];D=[]
for y,t in cols:
    for z,a in R:
        O.append((0,y,z));D.append((math.cos(t)*math.cos(a),-math.sin(t)*math.cos(a),math.sin(a)))
O=np.array(O);D=np.array(D);P=raiz(Fc,O,D)
nr=len(R);nc=len(cols);P=P.reshape(nc,nr,3)
# costura exata na seção da porta
alvo=np.array([(math.cos(a)*s,CORTE,z+math.sin(a)*s) for (z,a),s in zip(R,sec)])
dif=alvo-P[0]
print('erro na costura (mm)',[int(1000*np.linalg.norm(x)) for x in dif[::6]])
for i in range(nc):
    w=np.clip(1-(CORTE-P[i,:,1])/.45,0,1);w=w*w*(3-2*w);P[i]+=dif*w[:,None]*(1 if i<len(ys) else 0)
idx=lambda i,j:i*nr+j
f=[]
for i in range(nc-1):
    for j in range(nr-1):
        a,b,c,d=idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)
        f+=[[a,b,c],[a,c,d]] if (i+j)%2 else [[a,b,d],[b,c,d]]
f=np.array(f);Q=P.reshape(-1,3)
A=Q[f];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1);f=f[ar>1e-9]
M=Malha(Q,f,['pintura']*len(f))
# polígonos do desenho (medidos na foto com entre-eixos e pneu como régua)
JAN=[(-1.728,.922),(-1.745,1.300),(-2.215,1.290),(-2.655,.985),(-2.662,.950)]
jan=arred(JAN,.030)
LAT=lambda p:np.maximum(p[:,1]-0.0,(-2.75-p[:,1]))
def fjan(p): return np.maximum(jan(p[:,[1,2]]),.42-np.abs(p[:,0]))
VID=[(-.612,.968),(-.485,1.262),(.485,1.262),(.612,.968)]
def atras(p,f=.012): return p[:,1]-(Rz(p[:,2])+.085*(np.abs(p[:,0])/.78)**2.6)-f
vid=arred(VID,.05)
def fvid(p): return np.maximum(vid(p[:,[0,2]]),atras(p,.06))
def flamp(p):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
    t=np.clip((z-.800)/.142,0,1);xi=.512+.150*(1-np.sqrt(np.maximum(1-t*t,0)))
    return np.max([xi-x,x-np.interp(z,[.60,.68,.80,.90,.96],[.756,.748,.726,.692,.662]),y+2.70,.680-z,z-.942],0)
def ftampa(p):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
    t=np.clip((z-.800)/.154,0,1);xi=.501+.165*(1-np.sqrt(np.maximum(1-t*t,0)))+(z>.953)*1.0
    w=np.interp(z,[0,.93,1.00,1.10,1.28,1.5],[.720,.700,.668,.620,.545,.48])
    xo=np.minimum(xi,w)
    return np.max([x-xo,.618-z,y+2.50],0)
M.pinta(lambda p:np.hypot(p[:,1]-ARCO[0],np.maximum(p[:,2]-ARCO[1],0))-ARCO[2],'fora')
M.pinta(lambda p:np.maximum(p[:,1]+2.80,p[:,2]-.590),'fora')
M.pinta(lambda p:p[:,2]-.262,'plastico',['pintura'])
M.tira(M.m=='fora')
M.pinta(lambda p:np.maximum(np.abs(p[:,2]-.586)-.016,-2.79-p[:,1]),'friso',['pintura'])
M.pinta(lambda p:fjan(p)-.016,'borracha',['pintura']);M.pinta(fjan,'vidro',['borracha'])
M.pinta(lambda p:fvid(p)-.010,'borracha',['pintura','fresta']);M.pinta(fvid,'vidro',['borracha'])
M.pinta(lambda p:flamp(p)-.0035,'fresta',['pintura','fresta']);M.pinta(flamp,'lanterna',['fresta'])
TAN=arred([(-2.60,.70),(-2.60,.84),(-2.74,.84),(-2.74,.70)],.03)
ladoD=[]
# para-choque: casca própria
Yb=interp([(.225,-2.90),(.25,-2.945),(.29,-2.985),(.36,-3.008),(.44,-3.018),(.53,-3.026),(.565,-3.026),(.60,-3.020)])
def Fb(p):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
    lado=x-(Xl(np.maximum(y,-2.9),z)+.014-.07*np.clip((.30-z)/.1,0,1)**2)
    rec=.016*np.clip((.285-x)/.02,0,1)*np.clip((z-.375)/.02,0,1)*np.clip((.545-z)/.02,0,1)
    tras=(Yb(z)+rec+.105*(x/.80)**2.8-y)*.9
    return suave_max(lado,tras,.075)
zb=np.r_[np.linspace(.232,.36,9),np.linspace(.365,.395,5),np.linspace(.42,.51,5),np.linspace(.525,.555,5),np.linspace(.566,.602,4)]
yb=np.linspace(-2.70,-2.60,2);thb=np.r_[np.linspace(0,.9,16),np.linspace(.92,1.25,16),np.linspace(1.26,math.pi/2,34)]
colb=[(-2.70,0.0)]+[(-2.60,t) for t in thb]
O=np.array([(0,y,z) for y,t in colb for z in zb]);D=np.array([(math.cos(t),-math.sin(t),0) for y,t in colb for z in zb])
B=raiz(Fb,O,D).reshape(len(colb),len(zb),3)
order=np.argsort(-B[:,5,1],kind='stable');B=B[order]
nb=len(zb);tp=B[:,-1].copy();tp[:,0]*=.955;tp[:,1]+=.055*np.clip((-2.8-tp[:,1])/.15,0,1);tp[:,2]+=.004
B=np.concatenate([B,tp[:,None]],1);nb+=1
f=[]
for i in range(len(B)-1):
    for j in range(nb-1):
        a,b,c,d=i*nb+j,(i+1)*nb+j,(i+1)*nb+j+1,i*nb+j+1;f+=[[a,b,c],[a,c,d]]
BM=Malha(B.reshape(-1,3),f,['pintura']*len(f))
BM.pinta(lambda p:np.maximum(np.hypot(p[:,1]-ARCO[0],np.maximum(p[:,2]-ARCO[1],0))-ARCO[2],-2.9-p[:,1]),'fora');BM.tira(BM.m=='fora')
BM.pinta(lambda p:p[:,2]-.352,'plastico');BM.pinta(lambda p:np.maximum(np.abs(p[:,2]-.584)-.017,0*p[:,2]-1),'friso',['pintura'])
np.savez(OUT+'.npz',mv=M.v,mf=M.f,mm=M.m.astype(str),bv=BM.v,bf=BM.f,bm=BM.m.astype(str))
print('traseira',len(M.f),'parachoque',len(BM.f))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gol2.py')).read())
