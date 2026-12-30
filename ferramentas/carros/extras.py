# acréscimos por carro: placas, emblemas, interior e forro. Usa P,N,t,corpo,papel já em metros.
ex=[] # (tri, normal, cor, papel)
def soma(p,papel_,cor='26272a',n=None,uv=None):
    p=np.asarray(p,float).reshape(-1,3,3)
    if n is None:
        g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);g/=np.linalg.norm(g,axis=1)[:,None]+1e-12;n=np.repeat(g[:,None],3,1)
    ex.append((p,n,np.broadcast_to(hexa(cor),(len(p),3,4)).copy(),papel_,np.zeros((len(p),3,2)) if uv is None else np.asarray(uv,float)))
def caixa(c,tm,cor='26272a',papel_='cor',r=.02,rot=None,seg=2):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector([v.co[i]*tm[i] for i in range(3)])
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=seg,affect='EDGES',profile=.5)
    if rot: bmesh.ops.rotate(bm,verts=bm.verts,matrix=rot)
    bmesh.ops.translate(bm,verts=bm.verts,vec=c);bmesh.ops.triangulate(bm,faces=bm.faces);bm.normal_update()
    soma([[v.co[:] for v in f.verts] for f in bm.faces],papel_,cor,np.array([[(v.normal*.6+f.normal*.4).normalized()[:] for v in f.verts] for f in bm.faces]));bm.free()
def anel(c,eixo,R,r,cor='1b1c1e',papel_='cor',n1=28,n2=8):
    e=Vector(eixo).normalized();u=e.orthogonal().normalized();w=e.cross(u);T=[];NN=[]
    def pt(a,b):
        d=u*math.cos(a)+w*math.sin(a);n=d*math.cos(b)+e*math.sin(b);return (Vector(c)+d*R+n*r)[:],n[:]
    for i in range(n1):
        for j in range(n2):
            q=[pt(2*math.pi*x/n1,2*math.pi*y/n2) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            for k in((0,1,2),(0,2,3)): T.append([q[x][0] for x in k]);NN.append([q[x][1] for x in k])
    T=np.array(T);NN=np.array(NN);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);inv=(g*NN.mean(1)).sum(1)<0;T[inv]=T[inv][:,::-1];NN[inv]=NN[inv][:,::-1];soma(T,papel_,cor,NN)
todos=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
def toca(x,z,s):
    """y da superfície vista de frente (s=1) ou de trás (s=-1)"""
    h=todos.ray_cast(Vector((x,4*s,z)),Vector((0,-s,0)),8);return h[0].y if h[0] else None
def placa(z,s,w=.40,h=.13,folga=.012,base=True):
    ys=[toca(x,z+dz,s) for x in(-.17,-.09,0,.09,.17) for dz in(-.05,0,.05)];ys=[y for y in ys if y is not None];y=max(ys,key=lambda v:v*s)+s*folga
    if base: caixa((0,y-s*.007,z),(w+.012,.010,h+.012),'1c1d1f','cor',.003,None,1)
    d=s*.001;a=[(-w/2*-s,y+d,z-h/2),(w/2*-s,y+d,z-h/2),(w/2*-s,y+d,z+h/2),(-w/2*-s,y+d,z+h/2)]
    # visto de frente (s=1) a direita do observador é -X
    uv=[(0,0),(1,0),(1,1),(0,1)];soma([[a[0],a[1],a[2]],[a[0],a[2],a[3]]],'placa','ffffff',uv=[[uv[0],uv[1],uv[2]],[uv[0],uv[2],uv[3]]]);return y
def extruda(pol,x0,z0,y,s,esc,prof,papel_,cor,incl=0.0):
    """polígono 2D (x para a direita de quem olha) colado na face dianteira/traseira"""
    from mathutils.geometry import tessellate_polygon
    q=[Vector((a*esc,b*esc,0)) for a,b in pol];tr=tessellate_polygon([q]);T=[]
    f=lambda v,d:(x0-s*v[0],y+s*(d)+incl*v[1],z0+v[1])
    for a,b,c in tr: T.append([f(q[a],prof),f(q[b],prof),f(q[c],prof)])
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)];T+=[[f(a,-.004),f(b,-.004),f(b,prof)],[f(a,-.004),f(b,prof),f(a,prof)]]
    T=np.array(T);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);c=np.array([x0,y,z0]);ff=np.arange(len(T))<len(tr)
    inv=np.where(ff,g[:,1]*s<0,((T.mean(1)-c)*[1,0,1]*g).sum(1)<0);T[inv]=T[inv][:,::-1];soma(T,papel_,cor)
def interior(z_banco,yd_,yt_,larg,z_painel,y_painel,x_vol,tecido='3a3c42'):
    for x in(-larg*.27,larg*.27):
        caixa((x,yd_,z_banco),(larg*.36,.50,.16),tecido,'cor',.05);caixa((x,yd_-.30,z_banco+.33),(larg*.36,.13,.58),tecido,'cor',.05,Matrix.Rotation(.24,3,'X'));caixa((x,yd_-.40,z_banco+.70),(larg*.20,.08,.15),tecido,'cor',.03,Matrix.Rotation(.15,3,'X'))
    caixa((0,yt_,z_banco+.02),(larg*.92,.46,.16),tecido,'cor',.05);caixa((0,yt_-.27,z_banco+.32),(larg*.92,.13,.52),tecido,'cor',.05,Matrix.Rotation(.28,3,'X'))
    caixa((0,(yd_+yt_)/2-.1,z_banco-.14),(larg*.98,2.3,.03),'1b1b1d','cor',0)
    caixa((0,y_painel,z_painel-.10),(larg*.98,.34,.24),'222326','cor',.05);caixa((x_vol,y_painel-.12,z_painel+.03),(.36,.16,.07),'1c1d1f','cor',.025)
    anel((x_vol,y_painel-.32,z_painel-.02),(0,-1,.45),.185,.014);caixa((x_vol,y_painel-.30,z_painel-.03),(.32,.03,.05),'1b1c1e','cor',.01,Matrix.Rotation(-.42,3,'X'))
def forro(zmin,alvo=1600,ins=.018,xm=.812,ys=(-9,9),zc=.80):
    k=(papel[corpo]=='pintura')&(P.mean(1)[:,2]>zmin)&(np.abs(P.mean(1)[:,0])<xm)&(P.mean(1)[:,1]>ys[0])&(P.mean(1)[:,1]<ys[1]);p=P[k]-N[k]*ins
    if NOME in('palio','golf','hilux'):
        # chapa de parede dupla: só a de fora vira forro, e ele recua para o meio da cabine
        r=P.mean(1)*[1,0,1]-[0,0,zc];r/=np.linalg.norm(r,axis=1)[:,None]+1e-9;g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);g/=np.linalg.norm(g,axis=1)[:,None]+1e-12;k&=(g*r).sum(1)>.55;v=P[k]*[1,0,1]-[0,0,zc];v/=np.linalg.norm(v,axis=2)[...,None]+1e-9;p=P[k]-v*(ins+.012)
    soma(p[:,::-1],'forro','232427',-N[k][:,::-1])
def apaga(k):
    global P,N,corpo,papel_c
    papel_c[k]='nada'
papel_c=papel[corpo].copy();K=P.mean(1);mo_c=t.m[corpo];ob_c=t.o[corpo];cc_c=t.cc[corpo];c_c=t.c[corpo]
GRAV=[(-1,.30),(-.36,.30),(-.27,.52),(.33,.52),(.42,.30),(1.06,.30),(.94,-.24),(.31,-.24),(.22,-.46),(-.38,-.46),(-.47,-.24),(-1.12,-.24)]
def barras(x0,z0,s,esc=1.0,n=5):
    for i in range(n):
        x=(i-(n-1)/2)*.026*esc;y=toca(x0+(-s)*x,z0,s) or 0;extruda([(-.0075,-.055),(.0045,-.055),(.0215,.055),(.0095,.055)],x0-s*x,z0,y,s,esc,.012,'cromo','ffffff')
if NOME=='chevette':
    papel_c[np.char.find(mo_c.astype(str),'Lataria')>=0]='pintura'
    placa(.335,1);placa(.60,-1,folga=.004)
if NOME=='spazio':
    g_=(papel_c=='pintura')&(np.abs(K[:,0])<.37)&(K[:,2]>.485)&(K[:,2]<.672)&(K[:,1]>1.60);papel_c[g_]='cor';cc_c[g_]=hexa('141517')
    papel_c[np.char.find(ob_c.astype(str),'mirror_ext')>=0]='espelhos'
    placa(.355,1);placa(.60,-1);forro(.72);interior(.42,.02,-.80,1.22,.86,.60,-.33)
if NOME=='uno':
    # a carroceria do original senta demais sobre as rodas: sobe a caixa do arco sem mudar o teto
    forro(.78);interior(.46,.05,-.80,1.26,.92,.66,-.34)
if NOME=='kadett':
    op=(np.abs(K[:,0])<.10)&(np.char.find(mo_c.astype(str),'FF7E7E7E')>=0);print('  emblema opel',op.sum(),K[op].min(0) if op.any() else '',K[op].max(0) if op.any() else '')
    papel_c[op]='nada';extruda(GRAV,0,.548,1.955,1,.046,.020,'cromo','ffffff');papel_c[papel_c=='vidro_farol']='farol'
    y=toca(0,.83,-1);extruda(GRAV,0,.83,y,-1,.040,.006,'cromo','ffffff')
    placa(.36,1);placa(.66,-1)
if NOME=='fusca':
    papel_c[(papel_c=='vidro')&(K[:,1]>1.0)]='vidro_farol'
    # placas do original saem; entram as brasileiras
    placa(.40,1,folga=.02);placa(.62,-1,folga=.004)
if NOME=='gol':
    vo=(np.char.find(ob_c.astype(str),'volante')>=0);q=P[vo].reshape(-1,3);aro=q[np.abs(q[:,2]-.855)<.18];aro=aro[np.hypot(aro[:,0]+.30,aro[:,2]-.855)>.155]
    ce=(aro.max(0)+aro.min(0))/2;ei=np.linalg.svd(aro-aro.mean(0),full_matrices=False)[2][2];ei*=np.sign(ei[1]);dd=(K-ce)@ei;vo&=(dd<.055)&(np.linalg.norm(K-ce,axis=1)<.21)
    papel_c[vo]='volante';print('  volante',vo.sum(),'centro',ce.round(3),'eixo',ei.round(3))
    forro(.26,1800,.012)
    es=np.char.find(mo_c.astype(str),'espelho')>=0;print('  espelho',es.sum());papel_c[es]='reflexo'
    fr=(np.char.find(ob_c.astype(str),'F_carro_003')>=0)|(np.char.find(ob_c.astype(str),'F_carro.003')>=0)|(np.char.find(ob_c.astype(str),'F_carro.002')>=0);print('  grade',fr.sum());fr|=(np.char.find(ob_c.astype(str),'F_carro_0')>=0)&(np.abs(K[:,0])<.19+(K[:,2]-.62)*.5)&(K[:,1]-0>.72-1.234+1.234*2-1.234)&(K[:,2]>.628)&(K[:,2]<.742)
    papel_c[fr]='cor';cc_c[fr]=hexa('17181a')
    pv=(papel_c=='placa')&(K[:,2]<.1);papel_c[pv]='nada';placa(.415,1)
    rf=np.char.find(mo_c.astype(str),'refletor')>=0;papel_c[rf]='refletor'
if NOME=='palio':
    placa(.405,1,folga=.006);placa(.765,-1,folga=.004,base=False);forro(.80);interior(.46,.10,-.72,1.28,.92,.72,-.33)
if NOME=='hilux':
    placa(.60,1,folga=.006);placa(.555,-1,folga=.004);forro(1.0,xm=.90,ys=(-1.02,1.1),zc=1.1);interior(.80,.22,-.62,1.46,1.24,.86,-.38)
    # parafusos do cubo original, que a roda nova cobre
    papel_c[(np.abs(np.abs(K[:,1])-EE/2)<.17)&(np.abs(K[:,2]-RP)<.17)&(np.abs(K[:,0])>.60)&(papel_c!='pintura')]='nada'
if NOME=='golf':
    placa(.472,1,folga=.006);placa(.522,-1,folga=.004);forro(.80);interior(.46,.10,-.75,1.32,.94,.74,-.34)
def caixas_roda(r,x0,x1,zc):
    for ey in(EE/2,-EE/2):
        for sx in(1,-1):
            a=np.linspace(.06 if NOME=='palio' and ey>0 else -.12,math.pi+(-.16 if NOME=='uno' and ey<0 else .12),22);T=[]
            q=lambda t,x:(sx*x,ey+r*math.cos(t),zc+r*math.sin(t))
            for u,v in zip(a,a[1:]): T+=[[q(u,x0),q(v,x0),q(v,x1)],[q(u,x0),q(v,x1),q(u,x1)],[q(u,x0),q(v,x0),(sx*x0,ey,zc)]]
            T=np.array(T);g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);c=np.array([sx*(x0+.12),ey,zc]);inv=((c-T.mean(1))*g).sum(1)<0;T[inv]=T[inv][:,::-1];soma(T,'cor','101113')
if NOME!='gol': caixas_roda({'hilux':.474,'palio':.335,'golf':.352,'uno':.362,'spazio':.325,'chevette':.325,'kadett':.33,'fusca':.36}[NOME],.50 if NOME=='hilux' else .46,{'hilux':.80,'palio':.755,'golf':.80,'uno':.700,'spazio':.72,'chevette':.735,'kadett':.76,'fusca':.70}[NOME],RP)
ucorpo=t.u[corpo].copy()
if NOME in('gol','uno','kadett'):
    fila=('gol','uno','kadett').index(NOME);z_='refletor' if NOME=='gol' else 'farol';papel_c[papel_c==z_]='farol_novo'
    f_=papel_c=='farol_novo';q=P[f_];ax=np.abs(q[...,0]);x0,x1=np.quantile(ax,[.004,.996]);z0,z1=np.quantile(q[...,2],[.004,.996]);print('  farol',f_.sum(),x0.round(3),x1.round(3),z0.round(3),z1.round(3))
    uu=np.clip((ax-x0)/(x1-x0),.004,.996);vv=np.clip((q[...,2]-z0)/(z1-z0),.01,.99);ucorpo[f_]=np.stack([uu,1-(fila+1)/3+vv/3],2)
k=papel_c!='nada'
P=np.concatenate([P[k]]+[e[0] for e in ex]);N=np.concatenate([N[k]]+[e[1] for e in ex]);CC_=np.concatenate([cc_c[k]]+[e[2] for e in ex]);UV_=np.concatenate([ucorpo[k]]+[e[4] for e in ex])
PAP=np.concatenate([papel_c[k]]+[np.array([e[3]]*len(e[0]),object) for e in ex]);MO=np.concatenate([mo_c[k]]+[np.array(['x']*len(e[0]),object) for e in ex])
