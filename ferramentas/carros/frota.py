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
ORC={'pintura':22000,'cor':22000 if NOME=='spazio' else 16000,'cromo':7000,'metal':3500,'vidro':1500,'pneu':1800,'fosco':1200,'freio':900,'pisca':500,'farol':900,'farol_novo':1200,'forro':3200 if NOME=='gol' else 1600,'reflexo':600,'espelhos':900,'volante':1500,'refletor':1200}
ORCR={'tex:roda':3600,'metal':3200,'pneu':1500,'cromo':1200,'cor':900}
imgs={};mats={}
def material(nome,src=None):
    ch=nome+(('|'+src) if src else '')
    if ch in mats: return mats[ch]
    m=bpy.data.materials.new('M_'+nome.replace(':','_'))
    if src:
        o=bpy.data.materials[src];m=o.copy();m.name='M_'+nome.replace(':','_')
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and max(n.image.size)>512:
                if n.image.name not in imgs:
                    im=n.image.copy();im.scale(512,512);im.pack();imgs[n.image.name]=im
                n.image=imgs[n.image.name]
    mats[ch]=m;return m
def malha(nome,p,n,c,u,pap,mo,orc):
    obs=[];tot={}
    for r in sorted(set(pap)):
        for s in (sorted(set(mo[pap==r])) if r.startswith('tex:') else [None]):
            k=(pap==r)&((mo==s) if s else True)
            q=p[k].reshape(-1,3);chv=np.round(q,5);un,ix=np.unique(chv,axis=0,return_inverse=True);ix=ix.reshape(-1,3)
            ok=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2]);ix=ix[ok];nk,ck,uk,pk=n[k][ok],c[k][ok],u[k][ok],p[k][ok]
            if not len(ix): continue
            me=bpy.data.meshes.new(nome+r)
            me.from_pydata(un.tolist(),[],ix.tolist());o=bpy.data.objects.new(nome+r,me);bpy.context.scene.collection.objects.link(o)
            lim=orc.get(r)
            vivos=len(me.polygons)
            if vivos!=len(ix): me.validate()
            if s and lim and len(ix)>lim:
                uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',uk.reshape(-1))
            red=lim and len(ix)>lim*1.1
            if red:
                d=o.modifiers.new('d','DECIMATE');d.ratio=lim/len(ix);d.use_collapse_triangulate=True
                m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=m2;me=m2
            me.calc_loop_triangles();nt=len(me.polygons)
            v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);f=np.empty(nt*3,int);me.loops.foreach_get('vertex_index',f);f=f.reshape(-1,3)
            if red:
                bv=BVHTree.FromPolygons(un.tolist(),ix.tolist());A=v[f];g=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);g/=np.linalg.norm(g,axis=1)[:,None]+1e-12
                NN=np.empty((nt,3,3));CC=np.empty((nt,3,4));ce=A.mean(1)
                for i in range(nt):
                    for j in range(3):
                        x=A[i,j]*.93+ce[i]*.07;h=bv.find_nearest(Vector(x));i0=h[2]
                        if i0 is None: NN[i,j]=g[i];CC[i,j]=ck[0,0];continue
                        a_,b_,c_=pk[i0];v0,v1,v2=b_-a_,c_-a_,np.array(h[0])-a_;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;de=d00*d11-d01*d01
                        if abs(de)<1e-18: w=np.array([1,0,0.])
                        else: b1=(d11*d20-d01*d21)/de;b2=(d00*d21-d01*d20)/de;w=np.clip([1-b1-b2,b1,b2],0,1);w/=w.sum()
                        q=w@nk[i0];q/=np.linalg.norm(q)+1e-9;NN[i,j]=q if q@g[i]>.15 else g[i];CC[i,j]=w@ck[i0]
            else: NN,CC=nk,ck
            if NOME=='gol' and r=='pintura' and nome=='corpo':
                # a frente (Saveiro) e a traseira (hatch) se encontram em yc: a normal passa de uma à outra sem degrau
                A=v[f];yc=-.466;q=A.reshape(-1,3);nq=NN.reshape(-1,3).copy();cy=np.repeat(A.mean(1)[:,1],3)
                def media(k): return nq[k].mean(0)
                te=(q[:,2]>1.30)&(nq[:,2]>.6)
                def casa(sel,larg):
                    # iguala por faixas ao longo da emenda, com queda suave para a frente
                    t_=np.where(te,q[:,0],q[:,2]);cor=np.zeros_like(nq)
                    fr=sel&(cy>yc)&(q[:,1]<yc+larg);at=sel&(cy<yc)&(q[:,1]>yc-.05);co=sel&(cy>yc)&(q[:,1]<yc+.05)
                    if at.sum()<6 or co.sum()<6: return
                    for i in np.where(fr)[0]:
                        wa=np.exp(-((t_[at]-t_[i])/.04)**2)+1e-9;wc=np.exp(-((t_[co]-t_[i])/.04)**2)+1e-9
                        cor[i]=(nq[at]*wa[:,None]).sum(0)/wa.sum()-(nq[co]*wc[:,None]).sum(0)/wc.sum()
                    w=np.clip(1-(q[:,1]-yc)/larg,0,1);w=w*w*(3-2*w);nq[fr]+=(cor*w[:,None])[fr]
                casa(te,.60)
                for s_ in(1,-1): casa((nq[:,0]*s_>.75)&(q[:,0]*s_>.6)&(q[:,2]<1.0),.45)
                nq/=np.linalg.norm(nq,axis=1)[:,None]+1e-9;NN=nq.reshape(-1,3,3)
            if len(NN)==nt: me.shade_smooth();me.normals_split_custom_set(NN.reshape(-1,3).tolist())
            if s:
                if not red: uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',uk.reshape(-1))
            elif r in('placa','farol_novo') or (r=='pintura' and NOME=='chevette'): uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',uk.reshape(-1))
            if not s and r!='placa':
                at=me.color_attributes.new('Cor','FLOAT_COLOR','CORNER');cl=np.c_[lin(np.clip(CC.reshape(-1,4)[:,:3],0,1)),np.ones(nt*3)];at.data.foreach_set('color',cl.reshape(-1));me.color_attributes.active_color=at
            me.materials.append(material(r,s));o.name=nome+'-'+r.replace('tex:','tex_');obs.append(o);tot[o.name]=nt
    return obs,tot
velhos=[o for o in bpy.context.scene.objects]
oc,tc=malha('corpo',P,N,CC_,UV_,PAP,MO,ORC)
tr_={}
for nm,(p,n,c,u,pap,mo) in rodas.items():
    o2,t2=malha(nm if nm!='roda' else 'roda',p,n,c,u,pap,mo,ORCR);oc+=o2;tr_[nm]=sum(t2.values())
for o in velhos: bpy.data.objects.remove(o)
meta={'dianteiro':EE/2,'traseiro':EE/2,'bitola':round(float(bit),4),'raio':RP}
json.dump(meta,open(f'{DIR}/{NOME}.json','w'))
bpy.ops.export_scene.gltf(filepath=f'{DIR}/{NOME}.glb',export_format='GLB',use_visible=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_image_format='JPEG',export_jpeg_quality=85,export_apply=False,export_yup=True,export_animations=False,export_materials='EXPORT')
print(NOME,'entrada',tris0,'corpo',sum(tc.values()),tc,'rodas',tr_,'arquivo',os.path.getsize(f'{DIR}/{NOME}.glb')//1024,'KB',meta)
