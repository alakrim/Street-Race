# última etapa: tira o que ninguém vê, reduz a malha e junta tudo em poucas superfícies
#   corpo  opaco, uma superfície   | cor.a: classe (0 lanterna de freio, .35 pintura, .70 comum) + .30 x luz ambiente que chega | uv2: metal, rugosidade
#   vidro  vidros, riscos e letras | cor.a: opacidade | uv2.x = 2 marca os riscos
#   sombra malha simples que só projeta sombra; roda (liga, calota) uma por carro
import hashlib,time
from PIL import Image
T0=time.time()
MAT={'pintura':(0,.16,1),'cor':(0,.72,2),'dentro':(0,.85,2),'cromo':(.94,.13,2),'metal':(.75,.33,2),'pneu':(0,.92,2),'fosco':(0,1,2),'forro':(0,.95,2),'espelhos':(0,.5,2),'reflexo':(1,.03,2),
 'freio':(0,.12,0),'pisca':(0,.12,2),'lente':(0,.12,2),'lanterna':(0,.12,0),'farol':(.25,.10,2),'placa':(0,.40,2),'preto':(0,.45,2),'volante':(0,.7,2),'emb_16':(.2,.3,2),'emb_turbo':(.2,.3,2),'roda':(.10,.38,2),
 'vidro':(0,.03,0),'vidro_farol':(0,.03,0),'risco':(2,.6,0),'letra':(.6,.3,0)}
VID=('vidro','vidro_farol','risco','letra')
FIXA={'cromo':'c9cccf','reflexo':'dfe6ea'}
ALFA={'vidro':(.16,.20,.20,.62),'vidro_farol':(.93,.95,.965,.16)}
def geo(p):
    g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(g,axis=1);return g/(a[:,None]+1e-15),a/2
def bvh(p): return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(len(p)*3).reshape(-1,3).tolist())
def fib(n,zmin):
    i=np.arange(n)+.5;z=1-2*i/n;a=i*2.399963;r=np.sqrt(1-z*z);d=np.c_[r*np.cos(a),r*np.sin(a),z];return d[d[:,2]>zmin]
def visto(p,vid,olho=None,n=44):
    """0 nunca aparece, 1 só pelo vidro, 2 à vista"""
    h=hashlib.sha1(p.astype(np.float32).tobytes()+vid.tobytes()+bytes(str(olho),'ascii')).hexdigest()[:12];arq_=f'cache_{NOME}_{h}.npy'
    if os.path.exists(arq_): return np.load(arq_)
    g,_=geo(p);c=p.mean(1)+g*6e-4;D=fib(n,-.22);op=bvh(p[~vid]);tudo=bvh(p) if vid.any() else op;S=g@D.T;O_=np.argsort(-S,axis=1);r=np.zeros(len(p),np.int8)
    Dv=[Vector(d) for d in D]
    for i in range(len(p)):
        o=Vector(c[i])
        for j in O_[i]:
            if S[i,j]<.03: break
            h1=tudo.ray_cast(o,Dv[j],9)[0]
            if h1 is None: r[i]=2;break
            if r[i]==0 and op.ray_cast(o,Dv[j],9)[0] is None: r[i]=1
        if olho is not None and r[i]==0:
            for e in olho:
                w=Vector(e)-o;L_=w.length
                if g[i]@np.array(w)>0 and op.ray_cast(o,w/L_,L_-.01)[0] is None: r[i]=1;break
    r[vid]=2
    # vizinhos de quem aparece também ficam
    _,ix=np.unique(np.round(p.reshape(-1,3),4),axis=0,return_inverse=True);ix=ix.reshape(-1,3);m=np.zeros(ix.max()+1,np.int8);np.maximum.at(m,ix.ravel(),np.repeat(r,3));r=np.maximum(r,np.where(r==0,np.minimum(m[ix].max(1),1),0)).astype(np.int8)
    np.save(arq_,r);return r
def desvira(k,minimo=4):
    """dobras do modelo que ficaram do avesso: se as costas da face enxergam o céu e a frente não, vira"""
    h=hashlib.sha1(P.astype(np.float32).tobytes()+k.tobytes()).hexdigest()[:12];arq_=f'cache_{NOME}_v{h}.npy'
    if os.path.exists(arq_): m=np.load(arq_)
    else:
        g,ar=geo(P);c=P.mean(1);D=fib(44,-.22);Dv=[Vector(d) for d in D];S=g@D.T;tudo=bvh(P);m=np.zeros(len(P),bool)
        for i in np.where(k&(ar>1e-10))[0]:
            at=fr=0
            for j in np.where(S[i]<-.12)[0]: at+=tudo.ray_cast(Vector(c[i]-g[i]*4e-4),Dv[j],9)[0] is None
            if at<minimo: continue
            for j in np.where(S[i]>.12)[0]: fr+=tudo.ray_cast(Vector(c[i]+g[i]*4e-4),Dv[j],9)[0] is None
            m[i]=at>fr*1.5
        np.save(arq_,m)
    P[m]=P[m][:,::-1].copy();N[m]=N[m][:,::-1].copy();CC_[m]=CC_[m][:,::-1].copy();UV_[m]=UV_[m][:,::-1].copy();g,_=geo(P);ru=(N*g[:,None]).sum(2)<.1;ru&=m[:,None];N[ru]=np.repeat(g[:,None],3,1)[ru];print('  desviradas',m.sum(),'de',k.sum())
def reduz(p,n,c,u,lim,uv,dobras=0):
    """decima um papel e traz de volta normal e cor da malha original"""
    q=p.reshape(-1,3);un,ix=np.unique(np.round(q,5),axis=0,return_inverse=True);ix=ix.reshape(-1,3)
    ok=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2]);ix=ix[ok];p,n,c,u=p[ok],n[ok],c[ok],u[ok]
    if len(ix)<=lim*1.08 or not len(ix): return p,n,c,u
    me=bpy.data.meshes.new('r');me.from_pydata(un.tolist(),[],ix.tolist());o=bpy.data.objects.new('r',me);bpy.context.scene.collection.objects.link(o)
    if uv: me.uv_layers.new(name='UVMap').data.foreach_set('uv',u.reshape(-1))
    d=o.modifiers.new('d','DECIMATE');d.ratio=lim/len(ix);d.use_collapse_triangulate=True
    if dobras:
        # as dobras apertadas ficam por último na redução, para o reflexo não serrilhar
        fn,_=geo(un[ix]);mm=np.zeros((len(un),3));np.add.at(mm,ix.ravel(),np.repeat(fn,3,0));mm/=np.linalg.norm(mm,axis=1)[:,None]+1e-12;pi_=np.ones(len(un));np.minimum.at(pi_,ix.ravel(),(np.repeat(fn,3,0)*mm[ix.ravel()]).sum(1));pe=1-np.clip((1-pi_)/.03,0,1)
        if NOME=='palio':
            # a beira aberta das chapas também espera: é ela que desenha as frestas
            E_=np.sort(np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]),1);ue_,ct_=np.unique(E_,axis=0,return_counts=True);pe[np.unique(ue_[ct_==1])]=0
        vg=o.vertex_groups.new(name='g');[vg.add([i],float(w),'REPLACE') for i,w in enumerate(pe)]
        d.vertex_group='g';d.vertex_group_factor=dobras
    m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));nt=len(m2.polygons)
    v=np.empty(len(m2.vertices)*3);m2.vertices.foreach_get('co',v);f=np.empty(nt*3,int);m2.loops.foreach_get('vertex_index',f);A=v.reshape(-1,3)[f].reshape(-1,3,3)
    U=np.zeros((nt,3,2))
    if uv: a=np.empty(nt*6);m2.uv_layers[0].data.foreach_get('uv',a);U=a.reshape(-1,3,2)
    bpy.data.objects.remove(o);g,_=geo(A);ce=A.mean(1);bv=BVHTree.FromPolygons(un.tolist(),ix.tolist());gp,_=geo(p);NN=np.empty((nt,3,3));CC=np.empty((nt,3,4))
    for i in range(nt):
        for j in range(3):
            x=A[i,j]*.93+ce[i]*.07;h=bv.find_nearest(Vector(x));i0=h[2]
            if i0 is None: NN[i,j]=g[i];CC[i,j]=c[0,0];continue
            if gp[i0]@g[i]<0:
                for hh in bv.find_nearest_range(Vector(x),.012):
                    if gp[hh[2]]@g[i]>.3: h=hh;i0=hh[2];break
            a_,b_,c_=p[i0];v0,v1,v2=b_-a_,c_-a_,np.array(h[0])-a_;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;de=d00*d11-d01*d01
            if abs(de)<1e-18: w=np.array([1,0,0.])
            else: b1=(d11*d20-d01*d21)/de;b2=(d00*d21-d01*d20)/de;w=np.clip([1-b1-b2,b1,b2],0,1);w/=w.sum()
            q=w@n[i0];q/=np.linalg.norm(q)+1e-9;NN[i,j]=q if q@g[i]>.15 else g[i];CC[i,j]=w@c[i0]
    return A,NN,CC,U
class Folha:
    """uma imagem por carro; o canto branco serve às peças sem desenho"""
    def __init__(s,lado=1024): s.lado=lado;s.im=Image.new('RGBA',(lado,lado),(255,255,255,255));s.pos={};s.fila=[];s.troca={};s.outras={}
    def poe(s,nome,im): s.fila.append((nome,im.convert('RGBA')))
    def fecha(s):
        x=y=40;y=0;x=40;alt=40
        for nome,im in sorted(s.fila,key=lambda z:-z[1].size[1]):
            w,h=im.size;W_,H_=w+12,h+12
            if x+W_>s.lado: x=0;y+=alt;alt=0
            if y+H_>s.lado: raise SystemExit(f'folha cheia em {nome}')
            s.pos[nome]=(x+6,y+6,w,h);s.cola(s.im,nome,im);x+=W_;alt=max(alt,H_)
        for var,t in s.troca.items():
            s.outras[var]=s.im.copy();[s.cola(s.outras[var],n,i.convert('RGBA')) for n,i in t.items()]
        s.usado=y+alt
    def cola(s,onde,nome,im):
        x,y,w,h=s.pos[nome];a=np.array(im).astype(float);k=a[...,3:]/255
        if k.min()<1:
            # a cor das bordas transparentes acompanha a letra, para não criar halo
            m=(a[...,:3]*k).reshape(-1,3).sum(0)/max(k.sum(),1);a[...,:3]=np.where(k>.02,a[...,:3],m);im=Image.fromarray(a.astype('uint8'),'RGBA')
        onde.paste(im.resize((w+12,h+12),Image.BILINEAR),(x-6,y-6));onde.paste(im,(x,y))
    def uv(s,nome,u):
        """u em 0..1, v para cima"""
        if nome is None: return np.broadcast_to(np.array([16/s.lado,1-16/s.lado]),u.shape)
        x,y,w,h=s.pos[nome];return np.stack([(x+.5+np.clip(u[...,0],0,1)*(w-1))/s.lado,1-(y+.5+(1-np.clip(u[...,1],0,1))*(h-1))/s.lado],-1)
def imagem_do(mat,maximo):
    im,_=no_tex(bpy.data.materials[mat],'Base Color')
    if im is None: return None
    a=pix(im);r=Image.fromarray((np.clip(a[::-1],0,1)*255).astype('uint8'),'RGBA')
    if max(r.size)>maximo: r=r.resize((max(8,r.size[0]*maximo//max(r.size)),max(8,r.size[1]*maximo//max(r.size))),Image.LANCZOS)
    if min(np.array(r)[...,3].min(),255)<255: f=Image.new('RGBA',r.size,(20,20,22,255));f.alpha_composite(r);r=f
    return r
folha=Folha(1024)
def lote(p,n,c,u,pap,mo,orc,planos,tam):
    """reduz papel por papel; devolve o que é opaco e o que é vidro, ainda com o nome da imagem de cada pedaço"""
    out=[]
    for r in sorted(set(pap)):
        for s in (sorted(set(mo[pap==r])) if r.startswith('tex:') else [None]):
            k=(pap==r)&((mo==s) if s else True);base_=r[4:] if s else r
            usa=bool(s) or r in UVPROPRIO
            P1,N1,C1,U1=reduz(p[k],n[k],c[k],u[k],orc.get(r,orc.get('*',2000)),usa,DOBRAS.get(r,0))
            if not len(P1): continue
            img=None
            if s:
                img='t_'+s
                if img not in [z[0] for z in folha.fila]:
                    I=imagem_do(s,tam.get(base_,384))
                    if I is None: img=None
                    else: folha.poe(img,I)
                U1=U1-np.floor(U1.min((1),keepdims=True)+1e-4)
            elif r in planos: img,U1=planos[r](P1,N1)
            elif r in UVPROPRIO: img=UVPROPRIO[r]
            if s and img: C1=np.ones_like(C1)
            if r in FIXA: C1=np.broadcast_to(hexa(FIXA[r]),C1.shape).copy()
            if r in ALFA: C1=np.broadcast_to(np.array(ALFA[r]),C1.shape).copy()
            if img and not s and r not in('pintura','letra','risco'): C1=np.ones_like(C1)
            out.append((r if not s else MATTEX.get(base_,'cor'),P1,N1,C1,U1,img))
    return out
def oclusao(p,n,ocl,chao=True,R=1.1,nr=36,folga=.012):
    """quanto do céu cada canto enxerga; mede um pouco para dentro da face e tira a média por vértice"""
    cen=p.mean(1,keepdims=True);pp=(p*.62+cen*.38).reshape(-1,3);nn_=n.reshape(-1,3);_,ar=geo(p);D=fib(nr*2,-2);Dv=[Vector(d) for d in D];S=nn_@D.T;v=np.zeros(len(pp))
    for i in range(len(pp)):
        o=Vector(pp[i]+nn_[i]*folga);a=b=0.
        for j in np.where(S[i]>.08)[0]:
            w=S[i,j];b+=w;h=ocl.ray_cast(o,Dv[j],R)
            if h[0] is None:
                if chao and D[j,2]<0 and o.z>0:
                    d=o.z/-D[j,2];a+=w*(.45 if d>1.4 else .18+.19*d)
                else: a+=w
            else: a+=w*.55*(h[3]/R)**1.5
        v[i]=a/max(b,1e-6)
    _,ix=np.unique(np.c_[p.reshape(-1,3).round(3),(nn_*2).round(0)],axis=0,return_inverse=True);ix=ix.ravel();w=np.repeat(np.sqrt(ar)+1e-5,3);m=np.bincount(ix,v*w)/np.bincount(ix,w);return m[ix].reshape(-1,3)
def solda(p,n,papel_n,ang=.88):
    """normais quase iguais no mesmo vértice viram uma só: metade dos vértices e reflexo mais liso"""
    _,ix=np.unique(np.c_[p.reshape(-1,3).round(4),np.repeat(papel_n,3)],axis=0,return_inverse=True);ix=ix.ravel();q=n.reshape(-1,3).copy();_,ar=geo(p);w=np.repeat(ar+1e-9,3)
    def media(g):
        m=np.zeros((g.max()+1,3));np.add.at(m,g,q*w[:,None]);m/=np.linalg.norm(m,axis=1)[:,None]+1e-15;return m[g]
    m=media(ix);d=(m*q).sum(1);pior=np.ones(ix.max()+1);np.minimum.at(pior,ix,d);k=pior[ix]>ang;r=np.where(k[:,None],m,q)
    _,g=np.unique(np.c_[ix,(q*1.4).round(0)],axis=0,return_inverse=True);m2=media(g.ravel());ok=(m2*q).sum(1)>.8;r=np.where(k[:,None],r,np.where(ok[:,None],m2,q));gf,_=geo(p);gf=np.repeat(gf,3,0);ruim=(r*gf).sum(1)<.05;r[ruim]=q[ruim];return r.reshape(-1,3,3),ix
def alisa(p,n,k,voltas=4,lim=.90):
    """nas chapas pintadas, tira o tremido do reflexo sem apagar os vincos"""
    q=n.reshape(-1,3).copy();kk=np.repeat(k,3);_,g=np.unique(np.c_[p.reshape(-1,3).round(4),(q*4).round(0)],axis=0,return_inverse=True);g=g.ravel();_,ar=geo(p);w=np.sqrt(ar)+1e-6
    for _ in range(voltas):
        f=q.reshape(-1,3,3);ac=np.zeros((g.max()+1,3))
        for i in range(3):
            for j in range(3):
                d=(f[:,i]*f[:,j]).sum(1);u=k&(d>lim);np.add.at(ac,g.reshape(-1,3)[u,i],f[u,j]*w[u,None])
        l=np.linalg.norm(ac,axis=1);m=(ac/(l[:,None]+1e-15))[g];q=np.where((kk&(l[g]>1e-9))[:,None],m,q)
    gf=np.repeat(geo(p)[0],3,0);ruim=(q*gf).sum(1)<.1;q[ruim]=n.reshape(-1,3)[ruim];return q.reshape(-1,3,3)
def estica(p,n,k,raio=.05,lim=.80):
    """para-choque: a normal muda devagar ao longo da largura do carro, então a média é tirada numa vizinhança comprida em x"""
    from mathutils.kdtree import KDTree
    E=np.array([.30,1,1.]);q=p[k].reshape(-1,3);m=n[k].reshape(-1,3).copy();w=np.repeat(np.sqrt(geo(p[k])[1])+1e-6,3);_,i0,g=np.unique(np.c_[q.round(4),(m*8).round(0)],axis=0,return_index=True,return_inverse=True);g=g.ravel();W=np.bincount(g,w);X=q[i0]*E;M=m[i0]
    t=KDTree(len(X))
    for i,x in enumerate(X): t.insert(x,i)
    t.balance();viz=[t.find_range(x,raio) for x in X]
    for _ in range(3):
        R=np.empty_like(M)
        for i,v in enumerate(viz):
            j=np.array([h[1] for h in v]);d=np.array([h[2] for h in v]);c=M[j]@M[i];u=W[j]*(1-d/raio)**2*np.clip((c-lim)/(1-lim),0,1);r=(M[j]*u[:,None]).sum(0);l=np.linalg.norm(r);R[i]=r/l if l>1e-9 else M[i]
        M=R
    r=n.copy();r[k]=M[g].reshape(-1,3,3);return r
def grava(nome,partes,vidro,ocl=None,chao=True):
    P1=np.concatenate([x[1] for x in partes]);N1=np.concatenate([x[2] for x in partes]);n=len(P1)
    U1=np.concatenate([x[4] if x[0]=='risco' else folha.uv(x[5],x[4]) for x in partes]);C1=np.concatenate([np.sqrt(lin(np.clip(x[3][...,:3],0,1))) for x in partes])
    M_=np.concatenate([np.tile(MAT[x[0]],(len(x[1]),1)) for x in partes]);A1=np.concatenate([x[3][...,3] for x in partes]) if vidro else np.repeat(M_[:,2:3],3,1)
    if not vidro: A1=A1*.35+.30*(np.clip(oclusao(P1,N1,ocl,chao)*1.12,0,1) if chao else np.clip(.45+.65*oclusao(P1,N1,ocl,False,.12,24,.004),0,1))
    N1=N1/(np.linalg.norm(N1,axis=2,keepdims=True)+1e-12);pn=np.concatenate([np.full(len(x[1]),i) for i,x in enumerate(partes)]);N1,iv=solda(P1,N1,pn)
    pk=np.concatenate([np.full(len(x[1]),x[0] in('pintura','pintura_f')) for x in partes])
    if pk.any(): N1=alisa(P1,N1,pk)
    pf=np.concatenate([np.full(len(x[1]),x[0]=='pintura_f') for x in partes])
    if pf.any(): N1=estica(P1,N1,pf)
    if not vidro:
        # cores quase iguais no mesmo vértice também viram uma só
        g_=np.unique(np.c_[iv,(N1.reshape(-1,3)*4).round(0),(C1.reshape(-1,3)*4).round(0)],axis=0,return_inverse=True)[1].ravel();ct=np.bincount(g_);C1=np.stack([np.bincount(g_,C1.reshape(-1,3)[:,i])/ct for i in range(3)],1)[g_].reshape(-1,3,3)
    if not vidro:
        # a luz ambiente é alisada entre vizinhos
        g_=np.unique(np.c_[iv,(N1.reshape(-1,3)*2).round(0)],axis=0,return_inverse=True)[1].ravel();cl=np.repeat(M_[:,2],3)*.35;ao=(A1.reshape(-1)-cl);tr=g_.reshape(-1,3)
        for _ in range(2 if chao else 1):
            m=np.bincount(g_,ao)/np.bincount(g_);m=m[g_];vz=m.reshape(-1,3).mean(1).repeat(3);viz=np.bincount(g_,vz)/np.bincount(g_);ao=viz[g_]
        A1=(cl+ao).reshape(-1,3)
    ch=np.concatenate([P1.reshape(-1,3).round(5)],1);un,ix=np.unique(ch,axis=0,return_inverse=True);ix=ix.reshape(-1,3);ok=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])
    # faces repetidas confundem a malha: guarda só a primeira
    so=np.sort(ix,1);_,pr=np.unique(so,axis=0,return_index=True)
    di=np.setdiff1d(np.arange(n),pr);V_=un.tolist();ix=ix.copy()
    for i in di:
        for j in range(3): V_.append(un[ix[i,j]].tolist());ix[i,j]=len(V_)-1
    ix,N1,U1,C1,M_,A1=ix[ok],N1[ok],U1[ok],C1[ok],M_[ok],A1[ok];n=len(ix)
    me=bpy.data.meshes.new(nome);me.from_pydata(V_,[],ix.tolist());assert len(me.polygons)==n
    o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o);me.shade_smooth();me.normals_split_custom_set(N1.reshape(-1,3).tolist())
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',U1.reshape(-1));u2=np.repeat(np.c_[M_[:,0],1-M_[:,1]][:,None],3,1);me.uv_layers.new(name='UV2').data.foreach_set('uv',u2.reshape(-1))
    at=me.color_attributes.new('Cor','FLOAT_COLOR','CORNER');at.data.foreach_set('color',np.concatenate([C1,A1[...,None]],2).reshape(-1));me.color_attributes.active_color=at
    o.name=nome;return n
# ---------- ferramentas de detalhe, usadas por detalhes.py ----------
fora_bvh=None
def perto(x,r=.05):
    h=fora_bvh.find_nearest(Vector(x),r);return (None,None) if h[0] is None else (np.array(h[0]),np.array(h[1]))
def raio_(o,d,alc=9):
    h=fora_bvh.ray_cast(Vector(o),Vector(d),alc);return (None,None) if h[0] is None else (np.array(h[0]),np.array(h[1])*(1 if np.dot(h[1],d)<0 else -1))
RUMO={'D':(1,0,0),'E':(-1,0,0),'F':(0,1,0),'T':(0,-1,0),'C':(0,0,1)}
def projeta(a,b,face):
    """acha a superfície: 'E','D' (lados; a=y,b=z), 'F','T' (frente, traseira; a=x,b=z), 'C' (cima; a=x,b=y)"""
    d=np.array(RUMO[face],float);o=np.array((0,a,b) if face in 'ED' else (a,0,b) if face in 'FT' else (a,b,0),float);return raio_(o+d*3,-d)
NOVO=[] # partes extras: (papel,p,n,c,u,img)
def poe(papel_,T,TN,TU=None,cor='ffffff',alfa=1.0,img=None):
    T=np.array(T,float).reshape(-1,3,3);TN=np.array(TN,float).reshape(-1,3,3);TU=np.zeros((len(T),3,2)) if TU is None else np.array(TU,float).reshape(-1,3,2)
    g,ar=geo(T);inv=(g*TN.mean(1)).sum(1)<0
    for A_ in(T,TN,TU): A_[inv]=A_[inv][:,::-1].copy()
    k=ar>1e-9;NOVO.append((papel_,T[k],TN[k],np.broadcast_to(np.r_[hexa(cor)[:3],alfa],(k.sum(),3,4)).copy(),TU[k],img));return k.sum()
def reparte(q,passo_=.035,suave=True):
    q=np.array(q,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,d[-1],max(2,int(d[-1]/passo_)+1))
    if not suave: t=np.unique(np.r_[t,d])
    return np.stack([np.interp(t,d,q[:,i]) for i in range(q.shape[1])],1)
def fita(X,larg=.005,cor='08080a',alfa=.85,alto=.0012,fecha=False):
    """fresta ou vinco: X é a lista de (ponto, normal); a borda sai suave no sombreador"""
    T=[];TN=[];TU=[];X=[x for x in X if x[0] is not None];L_=larg*2.4;m=len(X)
    if m<2: return
    W_=[]
    for i in range(m):
        a=X[i-1][0] if i or fecha else X[0][0];b=X[(i+1)%m][0] if i<m-1 or fecha else X[-1][0];e=b-a;w=np.cross(e,X[i][1]);W_.append(w/(np.linalg.norm(w)+1e-12)*L_/2)
    for i in range(m if fecha else m-1):
        j=(i+1)%m;(p0,n0),(p1,n1)=X[i],X[j]
        if np.linalg.norm(p1-p0)>.14: continue
        a0,a1=p0+n0*alto,p1+n1*alto;T+=[[a0-W_[i],a0+W_[i],a1+W_[j]],[a0-W_[i],a1+W_[j],a1-W_[j]]];TN+=[[n0,n0,n1],[n0,n1,n1]];TU+=[[(0,0),(1,0),(1,1)],[(0,0),(1,1),(0,1)]]
    if T: poe('risco',T,TN,TU,cor,alfa)
def risco(pts,face,larg=.005,cor='08080a',alfa=.85,fecha=False,suave=True,passo_=.035):
    q=reparte(np.r_[np.array(pts,float),np.array(pts[:1],float)] if fecha else pts,passo_,suave);X=[projeta(a,b,face) for a,b in q]
    if fecha: X=X[:-1]
    fita(X,larg,cor,alfa,fecha=fecha)
def lados(f):
    for s in 'ED': f(s)
def adesivo(img,centro,frente,w,h,cima=(0,0,1),papel_='letra',nx=6,nz=2,alto=.0016,cor='ffffff',alfa=1.0):
    """letreiro ou emblema aplicado na superfície vista de `frente`"""
    f=np.array(frente,float);f/=np.linalg.norm(f);c=np.array(centro,float);u=np.array(cima,float);u-=f*(u@f);u/=np.linalg.norm(u);r=np.cross(u,f);G={}
    for i in range(nx+1):
        for j in range(nz+1): G[i,j]=raio_(c+f*.25+r*(i/nx-.5)*w+u*(j/nz-.5)*h,-f,.6)
    T=[];TN=[];TU=[]
    for i in range(nx):
        for j in range(nz):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if any(G[z][0] is None for z in q): continue
            P4=[G[z][0]+f*alto for z in q]
            if max(np.linalg.norm(P4[a]-P4[b]) for a,b in((0,1),(1,2),(2,3),(3,0)))>max(w/nx,h/nz)*2.2: continue
            for k in((0,1,2),(0,2,3)): T.append([P4[z] for z in k]);TN.append([G[q[z]][1] for z in k]);TU.append([(q[z][0]/nx,q[z][1]/nz) for z in k])
    if not T: print('  sem apoio para',img);return
    poe(papel_,T,TN,TU,cor,alfa,img)
def friso(pts,face,perfil,papel_='preto',cor='17181a',passo_=.06,n3=None):
    """moldura em relevo: perfil = [(ao longo da altura, para fora)], de baixo para cima"""
    if isinstance(face,str): q=reparte(pts,passo_);X=[projeta(a,b,face) for a,b in q]
    else: X=pts
    X=[x for x in X if x[0] is not None];m=len(X)
    if m<2: print("  sem apoio para friso");return
    T=[];TN=[];pr=np.array(perfil,float);dp=np.gradient(pr,axis=0)
    for i in range(m-1):
        an=[]
        for k in(i,i+1):
            p,n=X[k];e=X[min(k+1,m-1)][0]-X[max(k-1,0)][0];w=np.cross(n,e);w/=np.linalg.norm(w)+1e-12;w*=1 if w[2]>=0 else -1
            an.append([(p+w*a+n*b,n*da-w*db) for (a,b),(da,db) in zip(pr,dp)])
        for j in range(len(pr)-1):
            a,b,c,d=an[0][j],an[1][j],an[1][j+1],an[0][j+1]
            for t in((a,b,c),(a,c,d)): T.append([z[0] for z in t]);TN.append([z[1]/(np.linalg.norm(z[1])+1e-12) for z in t])
    for k in(0,m-1):
        p,n=X[k];q_=X[1 if k==0 else m-2][0];e=(p-q_)/np.linalg.norm(p-q_);w=np.cross(n,e);w/=np.linalg.norm(w);w*=1 if w[2]>=0 else -1;V4=[p+w*a+n*b for a,b in pr];c=p+n*.0005
        for j in range(len(pr)-1): T.append([V4[j],V4[j+1],c]);TN.append([e]*3)
    poe(papel_,T,TN,None,cor)
def cupula(c,frente,cima,rx,ry,alt,papel_,img,an=20,ar_=4,giro_u=1,cor='ffffff'):
    """lente abaulada; a imagem cobre o retângulo que a contém"""
    f=np.array(frente,float);f/=np.linalg.norm(f);u=np.array(cima,float);u-=f*(u@f);u/=np.linalg.norm(u);r=np.cross(u,f);c=np.array(c,float);T=[];TN=[];TU=[]
    def pt(i,j):
        a=2*math.pi*i/an;s=j/ar_;x,y=math.cos(a)*s,math.sin(a)*s;p=c+r*x*rx+u*y*ry+f*alt*(1-s*s);n=f+(r*x/rx+u*y/ry)*alt*2;return p,n/np.linalg.norm(n),(.5+.5*x*giro_u,.5+.5*y)
    for i in range(an):
        for j in range(ar_):
            q=[pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)]
            for k in((0,1,2),(0,2,3)):
                if j==0 and k==(0,2,3): continue
                T.append([q[z][0] for z in k]);TN.append([q[z][1] for z in k]);TU.append([q[z][2] for z in k])
    poe(papel_,T,TN,TU,cor,1,img)
def copia(papel_,V,F,FN,cor,img=None,U=None): poe(papel_,V[F],FN,None if U is None else U,cor,1,img)
# frestas: onde a borda de uma chapa encontra outra
def frestas(paineis,dist=.012,larg=.005,quem=None,zmin=0,alfa=.88,minimo=.05):
    """paineis = [(nome,pontos p[n,3,3])]; percorre a borda de cada um e guarda o trecho vizinho a outro ainda não tratado"""
    B=[(n,p,bvh(p)) for n,p in paineis];feitas=0
    for a,(na,p,_) in enumerate(B):
        if quem and na not in quem: continue
        un,ix=np.unique(p.reshape(-1,3).round(4),axis=0,return_inverse=True);ix=ix.reshape(-1,3);E=np.sort(np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]),1);E=E[E[:,0]!=E[:,1]];ue,ct=np.unique(E,axis=0,return_counts=True);bo=ue[ct==1];viz={}
        outros=[z for b,z in enumerate(B) if b!=a and not (b<a and (not quem or z[0] in quem))]
        pt={}
        for v in np.unique(bo):
            m=None
            for z in outros:
                h=z[2].find_nearest(Vector(un[v]),dist)
                if h[0] is not None and (m is None or h[3]<m[1]): m=(np.array(h[0]),h[3])
            if m is not None: pt[v]=(un[v]+m[0])/2
        for x,y in bo:
            if x in pt and y in pt: viz.setdefault(x,[]).append(y);viz.setdefault(y,[]).append(x)
        usada=set()
        for ini in sorted(viz,key=lambda v:len(viz[v])):
            while True:
                cam=[ini];at=ini
                while True:
                    pr=[w for w in viz[at] if (min(at,w),max(at,w)) not in usada]
                    if not pr: break
                    if len(cam)>1: d0=un[at]-un[cam[-2]];pr.sort(key=lambda w:-(d0@(un[w]-un[at]))/(np.linalg.norm(un[w]-un[at])+1e-9))
                    usada.add((min(at,pr[0]),max(at,pr[0])));at=pr[0];cam.append(at)
                if len(cam)<2: break
                q=np.array([pt[v] for v in cam]);l=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
                if l<minimo: continue
                q=reparte(q,.03);X=[]
                for x in q:
                    if x[2]<zmin: X.append((None,None));continue
                    v=np.zeros(3)
                    for h in fora_bvh.find_nearest_range(Vector(x),.045): v+=np.array(h[1])*AREA_[h[2]]*max(.05,1-h[3]/.045)
                    if np.linalg.norm(v)<1e-9: X.append((None,None));continue
                    v/=np.linalg.norm(v);h=raio_(x+v*.05,-v,.075);X.append((x,v) if h[0] is None else (h[0],v))
                # só o que olha para fora
                fita(X,larg,alfa=alfa);feitas+=l
    print('  frestas %.1f m'%feitas)
def arco_pts(cx,cy,r,a0,a1,n=16): return [(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def cilindros():
    c_=[]
    for sx in(-1,1):
        for ey in(EE/2,-EE/2):
            a=np.linspace(0,2*math.pi,13);x0,x1=sx*(bit-LP/2+.01),sx*(bit+LP/2-.085);R_=RP-.012;q=lambda t,x:(x,ey+R_*math.cos(t),RP+R_*math.sin(t))
            for i,j in zip(a,a[1:]): c_+=[[q(i,x0),q(j,x0),q(j,x1)],[q(i,x0),q(j,x1),q(i,x1)],[q(i,x0),q(j,x0),(x0,ey,RP)],[q(i,x1),q(j,x1),(x1,ey,RP)]]
    return np.array(c_,float)
TRANSP=True
def borda(p):
    """arestas de um só lado: a beira aberta de cada peça, em linhas contínuas"""
    un,ix=np.unique(p.reshape(-1,3).round(4),axis=0,return_inverse=True);ix=ix.reshape(-1,3);E=np.sort(np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]),1);E=E[E[:,0]!=E[:,1]];ue,ct=np.unique(E,axis=0,return_counts=True);viz={}
    for x,y in ue[ct==1]: viz.setdefault(x,[]).append(y);viz.setdefault(y,[]).append(x)
    us=set();r=[]
    for ini in viz:
        while True:
            cam=[ini];at=ini
            while True:
                pr=[w for w in viz[at] if (min(at,w),max(at,w)) not in us]
                if not pr: break
                us.add((min(at,pr[0]),max(at,pr[0])));at=pr[0];cam.append(at)
            if len(cam)<2: break
            r.append(un[cam])
    return r
def por_cima(q,alt=.05,r=.045):
    """leva pontos quaisquer até a superfície externa mais próxima"""
    X=[]
    for x in q:
        v=np.zeros(3)
        for h in fora_bvh.find_nearest_range(Vector(x),r): v+=np.array(h[1])*AREA_[h[2]]*max(.05,1-h[3]/r)
        if np.linalg.norm(v)<1e-9: X.append((None,None));continue
        v/=np.linalg.norm(v);h=raio_(x+v*alt,-v,alt*1.6);X.append((x,v) if h[0] is None else (h[0],v))
    return X
def borrachas(vidros,larg=.013,cor='0b0c0d',minimo=.5):
    """guarnição preta em volta de cada vidro"""
    c=soltas(vidros)
    for z in np.unique(c):
        for l in borda(vidros[c==z]):
            if np.linalg.norm(np.diff(l,axis=0),axis=1).sum()>minimo: fita(por_cima(reparte(l,.03)),larg,cor,.96)
def soltas(p):
    """número da peça solta a que cada triângulo pertence"""
    _,ix=np.unique(p.reshape(-1,3).round(4),axis=0,return_inverse=True);ix=ix.reshape(-1,3);pa=np.arange(ix.max()+1)
    while True:
        m=pa[ix].min(1);q=pa.copy();np.minimum.at(q,ix.ravel(),np.repeat(m,3));q=q[q]
        if (q==pa).all(): return pa[ix[:,0]]
        pa=q
def tira(k):
    global P,N,CC_,UV_,PAP,MO,OB_,cen_
    k=~k;P,N,CC_,UV_,PAP,MO,OB_,cen_=P[k],N[k],CC_[k],UV_[k],PAP[k],MO[k],OB_[k],cen_[k]
MEDIOS=('palio','hilux','golf')
UVPROPRIO={'placa':'placa','pneu_l':'pneu_l','pneu_b':'pneu_b','vw':'vw','freio_d':'freio_d'};DOBRAS={'pintura_f':.02,'pintura_p':.03,'capo':.03,**({'pintura':.04} if NOME in MEDIOS else {})};MATTEX={'roda':'cor','lente':'lanterna','lanterna':'lanterna','farol':'farol','emblema':'cor'};PLANOS={};TAM={}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'desenhos.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'detalhes.py')).read())
# ---------- visibilidade ----------
vid=np.isin(PAP.astype(str),VID);olho=None
if NOME in('palio','golf'): desvira(kz('pintura','pintura_f','cor'))
if NOME=='gol': olho=[(x,-.30+dy,1.13+dz) for x in(-.31,-.40,-.22) for dy in(0,.06) for dz in(0,.05)]
V_=visto(P,vid,olho)
def ceu(k,nd=26):
    """quantas direções do céu cada face enxerga pela frente, medidas em quatro pontos dela"""
    arq_=f"cache_{NOME}_c{hashlib.sha1(P.astype(np.float32).tobytes()+k.tobytes()).hexdigest()[:12]}.npy"
    if os.path.exists(arq_): return np.load(arq_)
    g,_=geo(P);c=P.mean(1);pts=np.stack([c]+[c*.3+P[:,j]*.7 for j in range(3)],1)+g[:,None]*5e-4;D=fib(nd,-.35);Dv=[Vector(d) for d in D];S=g@D.T;tudo=bvh(P);r=np.zeros(len(P))
    for i in np.where(k)[0]:
        js=np.where(S[i]>.12)[0]
        for o in pts[i]:
            o=Vector(o)
            for j in js: r[i]+=tudo.ray_cast(o,Dv[j],9)[0] is None
    np.save(arq_,r);return r
if NOME=='hilux':
    # o modelo traz cada chapa dobrada, uma cópia para cada lado: fica só a que mais vê o céu; na caçamba, que se vê pelos dois lados, ficam as duas
    _,ix=np.unique(P.reshape(-1,3).round(4),axis=0,return_inverse=True);so=np.sort(ix.reshape(-1,3),1);_,g_=np.unique(so,axis=0,return_inverse=True);g_=g_.ravel();vm=np.zeros(g_.max()+1,int);np.maximum.at(vm,g_,V_);V_=vm[g_]
    ce_=ceu((np.bincount(g_)[g_]>1)&(V_>0));K_=P.mean(1);cac=(K_[:,1]<-.98)&(K_[:,2]>.62)&(np.abs(K_[:,0])<.86)&(K_[:,1]>-2.6);nota=np.where(cac&(ce_>=6),999,ce_);mx=np.full(g_.max()+1,-1.);np.maximum.at(mx,g_,nota);V_[nota<mx[g_]]=0
    gf_,_=geo(P);k=V_>0;id_=np.where(k)[0];_,pr=np.unique(g_[id_],return_index=True);dono=np.full(len(vm),-1);dono[g_[id_][pr]]=id_[pr];par=np.zeros(len(P),bool);par[id_]=(gf_[id_]*gf_[dono[g_[id_]]]).sum(1)<0
    _,pv=np.unique(np.c_[g_[id_],par[id_]],axis=0,return_index=True);q=np.ones(len(id_),bool);q[pv]=False;V_[id_[q]]=0;P[par]+=gf_[par][:,None]*3e-4;
    # protetor de caçamba preto: tudo que olha para dentro dela
    dp=[0,-1.80,1.15]-K_;cb=(np.abs(K_[:,0])<.86)&(K_[:,1]<-.98)&(K_[:,1]>-2.62)&(K_[:,2]>.60)&(K_[:,2]<1.262)&((gf_*dp).sum(1)>.02)&kz('pintura','cor');PAP[cb]='cacamba';CC_[cb]=hexa('1b1c1e')
    print('  folhas únicas',(V_>0).sum(),'dos dois lados',(par&(V_>0)).sum(),'%.0f s'%(time.time()-T0))
k=V_>0;print('  vistos %d de %d (%d só pelo vidro)  %.0f s'%(k.sum(),len(k),(V_==1).sum(),time.time()-T0))
P,N,CC_,UV_,PAP,MO,V_=P[k],N[k],CC_[k],UV_[k],PAP[k],MO[k],V_[k]
PAP[(V_==1)&np.isin(PAP.astype(str),['cor','fosco','preto'])]='dentro'
partes=lote(P,N,CC_,UV_,PAP,MO,ORC_[NOME],PLANOS,TAM)
print('  %.0f s malha'%(time.time()-T0));fora_=np.concatenate([x[1] for x in partes if x[0] not in('dentro','forro','volante')]);fora_bvh=bvh(fora_);AREA_=geo(fora_)[1];desenha();partes+=NOVO
if NOME=='gol':
    # a frente (Saveiro) e a traseira (hatch) se encontram em yc: a normal passa de uma à outra sem degrau
    for z,x in enumerate(partes):
        if x[0]!='pintura': continue
        yc=-.466;A=x[1];q=A.reshape(-1,3);nq=x[2].reshape(-1,3).copy();cy=np.repeat(A.mean(1)[:,1],3);te=(q[:,2]>1.30)&(nq[:,2]>.6)
        def casa(sel,larg):
            t_=np.where(te,q[:,0],q[:,2]);cor=np.zeros_like(nq);fr=sel&(cy>yc)&(q[:,1]<yc+larg);at=sel&(cy<yc)&(q[:,1]>yc-.05);co=sel&(cy>yc)&(q[:,1]<yc+.05)
            if at.sum()<6 or co.sum()<6: return
            for i in np.where(fr)[0]:
                wa=np.exp(-((t_[at]-t_[i])/.04)**2)+1e-9;wc=np.exp(-((t_[co]-t_[i])/.04)**2)+1e-9;cor[i]=(nq[at]*wa[:,None]).sum(0)/wa.sum()-(nq[co]*wc[:,None]).sum(0)/wc.sum()
            w=np.clip(1-(q[:,1]-yc)/larg,0,1);w=w*w*(3-2*w);nq[fr]+=(cor*w[:,None])[fr]
        casa(te,.60)
        for s_ in(1,-1): casa((nq[:,0]*s_>.75)&(q[:,0]*s_>.6)&(q[:,2]<1.0),.45)
        nq/=np.linalg.norm(nq,axis=1)[:,None]+1e-9;partes[z]=(x[0],x[1],nq.reshape(-1,3,3))+x[3:]
prod={};
def grandes(p):
    # peças soltas pequenas (placa, emblema, friso) não fazem sombra ambiente na chapa
    _,ix=np.unique(p.reshape(-1,3).round(4),axis=0,return_inverse=True);ix=ix.reshape(-1,3);pa=np.arange(ix.max()+1)
    while True:
        m=pa[ix].min(1);q=pa.copy();np.minimum.at(q,ix.ravel(),np.repeat(m,3));q=q[q]
        if (q==pa).all(): break
        pa=q
    c=pa[ix[:,0]];_,ar=geo(p);tot=np.bincount(c,ar);tam=np.array([0.]*len(tot))
    for z in np.unique(c): b=p[c==z].reshape(-1,3);tam[z]=np.sort(np.ptp(b,0))[1]
    return p[(tam[c]>.12)]
ocl=bvh(np.concatenate([grandes(np.concatenate([x[1] for x in partes if x[0] not in VID and x[0] not in('risco','letra','placa','cromo')])),cilindros()]))
for nm,(p,n,c,u,pap,mo) in rodas.items():
    if nm in RODA_NOVA:
        p,n,c,pap,mo,u=RODA_NOVA[nm](hexa).pronto(hexa);prod[nm]=lote(p,n,c,u,pap,mo,ORCR_,PLANOS_R,TAM);continue
    gx,_=geo(p);vr=visto(p,np.zeros(len(p),bool),n=30);ce_=p.mean(1);rr=np.hypot(ce_[:,1],ce_[:,2]);eb=(pap.astype(str)=='pneu')|(rr>RP*.72);kk=(vr>0)&~((gx[:,0]<-.5)&(ce_[:,0]<0)&(rr<RP*.70)&~eb);prod[nm]=lote(p[kk],n[kk],c[kk],u[kk],pap[kk],mo[kk],ORCR_,PLANOS_R,TAM)
    # tampa escura fecha a roda por dentro
    q_=(p[eb] if eb.any() else p).reshape(-1,3);r0=np.hypot(q_[:,1],q_[:,2]).min()*1.03;xi=q_[:,0].min()*.72;a_=np.linspace(0,2*math.pi,21);D_=np.array([[(xi,0,0),(xi,r0*math.cos(j),r0*math.sin(j)),(xi,r0*math.cos(i),r0*math.sin(i))] for i,j in zip(a_,a_[1:])]);g_,_=geo(D_);D_=D_ if g_[0,0]<0 else D_[:,::-1]
    prod[nm].append(('preto',D_,np.tile([-1.,0,0],(len(D_),3,1)),np.broadcast_to(hexa('141517'),(len(D_),3,4)).copy(),np.zeros((len(D_),3,2)),None))
print('  %.0f s rodas'%(time.time()-T0));folha.fecha();cont={}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sep={'emb_16','emb_turbo','volante'}
cont['corpo']=grava('corpo',[x for x in partes if x[0] not in VID and x[0] not in sep],False,ocl);cont['vidro']=grava('vidro',[x for x in partes if x[0] in VID],True)
for r in sep:
    q=[x for x in partes if x[0]==r]
    if q: cont[r]=grava(r,q,False,ocl)
for nm,q in prod.items(): cont[nm]=grava(nm,q,False,bvh(np.concatenate([x[1] for x in q])),False)
# sombra: casco reduzido mais quatro cilindros
ca=np.concatenate([x[1] for x in partes if x[0] in('pintura','pintura_f','pintura_p','capo','cor','cromo','preto')]);g_,ar=geo(ca);ca=ca[ar>2e-6]
sm=reduz(ca,np.zeros_like(ca),np.ones((len(ca),3,4)),np.zeros((len(ca),3,2)),1500,False)[0]
sm=sm*[.93,.975,.955]+[0,0,.0135];cil=cilindros()
# assoalho e teto fecham o casco para o sol não vazar por dentro
zz=.30;hx=LG/2*.86;pis=[[(-hx,-L/2*.86,zz),(hx,-L/2*.86,zz),(hx,L/2*.86,zz)],[(-hx,-L/2*.86,zz),(hx,L/2*.86,zz),(-hx,L/2*.86,zz)]]
sm=np.concatenate([sm,cil,np.array(pis)]);un,ix=np.unique(sm.reshape(-1,3).round(4),axis=0,return_inverse=True);ix=ix.reshape(-1,3);ix=ix[(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])]
me=bpy.data.meshes.new('sombra');me.from_pydata(un.tolist(),[],ix.tolist());me.validate();me.shade_smooth();bpy.context.scene.collection.objects.link(bpy.data.objects.new('sombra',me));cont['sombra']=len(me.polygons)
folha.im.convert('RGB').save(f'{DIR}/{NOME}_folha.png') if not TRANSP else folha.im.save(f'{DIR}/{NOME}_folha.png')
for v_,i_ in folha.outras.items(): i_.save(f'{DIR}/{v_}_folha.png')
print('  folha ocupada até',folha.usado)
json.dump({'dianteiro':EE/2,'traseiro':EE/2,'bitola':round(float(bit),4),'raio':RP},open(f'{DIR}/{NOME}.json','w'))
bpy.ops.export_scene.gltf(filepath=f'{DIR}/{NOME}.glb',export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_yup=True,export_animations=False,export_materials='NONE')
print(f'{NOME}: entrada {tris0}  saída {cont}  {os.path.getsize(f"{DIR}/{NOME}.glb")//1024} KB  {time.time()-T0:.0f} s')
from collections import defaultdict
d_=defaultdict(int)
for x in partes: d_[x[0]]+=len(x[1])
print('  papéis',dict(d_))
