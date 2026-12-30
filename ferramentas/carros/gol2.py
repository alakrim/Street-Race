# montagem: frente da Saveiro + traseira modelada
import bpy
FUS={'CAR_PAINT_2':'pintura','CAR_PAINT_1':'pintura','assoalho':'interior','aoalho':'plastico','botes':'plastico','VOLANTE':'plastico','grade_xenon':'plastico','xenon':'neblina','parabrisa':'vidro','farol_vidro':'vidro_farol','farol_dianteiro':'refletor','retorvisor':'espelho','metal':'cromo','lona':'plastico','lampara_interior':'plastico'}
partes=[] # (nome, verts, tris, mats, normais por canto ou None)
def cola(nome,v,f,m,n=None): partes.append((nome,np.asarray(v,float),np.asarray(f,int),np.asarray(m,object),n))
def relevo(m,F,mat,off,parede=None):
    """levanta a região `mat` por off e fecha as laterais; devolve malha com normais por canto"""
    k=m.m==mat;n=grad(F,m.v);fn=n[m.f]
    if not k.any(): return m.v,m.f,m.m,fn
    from collections import Counter
    ed=Counter();dirs={}
    for t in m.f[k]:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): ed[(min(a,b),max(a,b))]+=1;dirs[(min(a,b),max(a,b))]=(a,b)
    nv=len(m.v);V=np.r_[m.v,m.v+n*off];f=m.f.copy();f[k]+=nv
    W=[];WN=[]
    for e,c in ed.items():
        if c==1:
            a,b=dirs[e];W+=[[a,b,b+nv],[a,b+nv,a+nv]]
            w=np.cross(V[b]-V[a],n[a]);w/=np.linalg.norm(w)+1e-12;WN+=[[w,w,w]]*2
    return V,np.r_[f,np.array(W)],np.r_[m.m,np.array([parede or mat]*len(W),object)],np.r_[fn,np.array(WN)]
def espelha(nome,v,f,m,n):
    cola(nome,v,f,m,n);v2=v*[-1,1,1];cola(nome+'_e',v2,f[:,::-1],m,n[:,::-1]*[-1,1,1])
    return
# acerta o sentido: normal geométrica para fora
def sentido(m,F):
    A=m.v[m.f];g=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);n=grad(F,A.mean(1));k=(g*n).sum(1)<0;m.f[k]=m.f[k][:,::-1]
sentido(M,Fc);sentido(BM,Fb)
nM=grad(Fc,M.v);M.v=M.v-nM*(np.isin(np.arange(len(M.v)),np.setdiff1d(M.f[M.m=='fresta'],M.f[M.m!='fresta'])))[:,None]*.006
r=relevo(M,Fc,'friso',.007);espelha('traseira',*r)
r=relevo(BM,Fb,'friso',.006);espelha('parachoque',*r)
# forro interno: impede enxergar a rua através da chapa
k=np.isin(M.m.astype(str),['pintura','borracha','friso','plastico','fresta','lanterna','lanterna_fume'])
espelha('forro',M.v-nM*.03,M.f[k][:,::-1],np.array(['interior']*k.sum(),object),-nM[M.f[k][:,::-1]])
# lábio do arco e caixa de roda
def arco(yc,zc,r,x0f,x1,mat='interior'):
    a=np.linspace(-.25,math.pi+.25,40);V=[];F=[]
    for t in a:
        y,z=yc-r*math.cos(t),zc+r*math.sin(t);V+=[(x0f(y,z),y,z),(x1,y,z)]
    for i in range(len(a)-1): F+=[[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]
    b=len(V);V.append((x1,yc,zc))
    for i in range(len(a)-1): F.append([2*i+1,b,2*i+3])
    V=np.array(V);n=np.array([(0,yc,zc)]*len(V))-V;n[:,0]=0;n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    F=np.array(F);N=n[F];N[-(len(a)-1):]=[1,0,0]
    espelha('caixa',V,F,np.array([mat]*len(F),object),N)
arco(ARCO[0],ARCO[1],ARCO[2],lambda y,z:float(Xl(np.array([y]),np.array([z]))[0])-.001,.50)
def bloco(nome,c,t,mat,r=.02,rot=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*t[0],v.co.y*t[1],v.co.z*t[2]))
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=2,affect='EDGES',profile=.5)
    if rot: bmesh.ops.rotate(bm,verts=bm.verts,matrix=rot)
    bmesh.ops.translate(bm,verts=bm.verts,vec=c);de_bm(nome,bm,mat)
def de_bm(nome,bm,mat):
    bmesh.ops.triangulate(bm,faces=bm.faces);bm.verts.index_update()
    cola(nome,[v.co[:] for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces],[mat]*len(bm.faces));bm.free()
# assoalho, banco traseiro, tampão do porta-malas
bloco('piso',(0,-2.2,.30),(1.25,1.2,.04),'interior',0)
bloco('banco',(0,-2.02,.52),(1.20,.46,.18),'tecido',.05)
bloco('encosto',(0,-2.30,.78),(1.20,.14,.50),'tecido',.05,Matrix.Rotation(.30,3,'X'))
bloco('tampao',(0,-2.63,.885),(1.18,.46,.02),'interior',.005)
for x in(-.33,.33): bloco('apoio',(x,-2.375,1.06),(.24,.09,.13),'tecido',.03,Matrix.Rotation(.2,3,'X'))
# aerofólio com brake light
bm=bmesh.new();perf=[(-2.44,1.338),(-2.55,1.330),(-2.68,1.309),(-2.735,1.297),(-2.742,1.288),(-2.735,1.281),(-2.66,1.279),(-2.58,1.283)]
xsw=np.linspace(-1,1,31);rows=[]
for u in xsw:
    x=u*.545;c=abs(u)**5;rows.append([bm.verts.new((x*(1-.02*k/7),y+c*.055*(1 if k in(2,3,4,5,6) else .3),z-.030*abs(u)**2.6-(.006*c if k<4 else -.004*c))) for k,(y,z) in enumerate(perf)])
for a,b in zip(rows,rows[1:]):
    for k in range(len(perf)): bm.faces.new((a[k],b[k],b[(k+1)%len(perf)],a[(k+1)%len(perf)]))
bm.faces.new(rows[0][::-1]);bm.faces.new(rows[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);de_bm('aerofolio',bm,'pintura')
bloco('brake',(0,-2.728,1.284),(.34,.018,.012),'brake_light',0)
# limpador, fechadura, antena, escapamento
def tubo(nome,pts,r,mat,seg=10,oco=False):
    bm=bmesh.new();an=[]
    for i,p in enumerate(pts):
        p=Vector(p);d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized();u=d.orthogonal().normalized();w=d.cross(u);ri=r if not hasattr(r,'__len__') else r[i]
        an.append([bm.verts.new(p+(u*math.cos(t)+w*math.sin(t))*ri) for t in np.linspace(0,2*math.pi,seg,endpoint=False)])
    for a,b in zip(an,an[1:]):
        for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
    bm.faces.new(an[0][::-1]);bm.faces.new(an[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);de_bm(nome,bm,mat)
def Rv(z,x=0,o=.0):
    return float(Rz(np.array([z]))[0])+.085*(abs(x)/.78)**2.6-o
bloco('limp_base',(.02,Rv(.945,0,.012),.945),(.05,.03,.035),'plastico',.008)
tubo('limp_braco',[(.02,Rv(.945,0,.03),.95),(-.12,Rv(.985,.12,.028),.985),(-.30,Rv(1.015,.3,.022),1.015)],[.010,.007,.005],'plastico',6)
tubo('limp_palheta',[(-.02,Rv(.995,.02,.012),.995),(-.26,Rv(1.012,.26,.014),1.012),(-.46,Rv(1.03,.46,.012),1.03)],.006,'borracha',6)
tubo('fechadura',[(0,Rv(.735,0,-.01),.735),(0,Rv(.735,0,.004),.735)],.012,'cromo',14)
tubo('antena',[(0,-2.30,topo-.03),(0,-2.325,topo+.0),(0,-2.50,topo+.21)],[.016,.006,.002],'plastico',8)
ex=[(-.36,-2.80,.235),(-.36,-2.93,.235),(-.36,-3.035,.232)];tubo('escape',ex,.026,'cromo',18);tubo('escape_dentro',[(-.36,-3.02,.232),(-.36,-3.0365,.232)],.0215,'fosco',18)
bloco('silencioso',(-.05,-2.80,.27),(.62,.20,.13),'fosco',.04)
bloco('fundo_tras',(0,-2.88,.33),(1.36,.05,.20),'fosco',0)
# emblema VW da tampa (peça original da Saveiro, reduzida)
for t,o in pecas:
    if t!='logo': continue
    co=np.array([o.matrix_world@v.co for v in o.data.vertices]);c0=np.array([0,-2.415,.095])
    e=.098/.22;p=(co-c0)*[e,e,e];zc=.835;inc=math.atan2(Rv(.86)-Rv(.81),.05)
    q=np.c_[p[:,0],p[:,1]*math.cos(inc)+p[:,2]*math.sin(inc),p[:,2]*math.cos(inc)-p[:,1]*math.sin(inc)]+[0,Rv(zc,0,.004),zc]
    me=o.data;me.calc_loop_triangles();cola('emblema',q,[t.vertices[:] for t in me.loop_triangles],['cromo' if me.materials[0].name.startswith(('metal','orig_metal')) else 'fosco']*len(me.loop_triangles))
def texto(nome,s,x,z,h,mat='cromo',inclina=0.0,fonte=None,esc=1.0,ali='LEFT'):
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=h/.70;cu.extrude=.0015;cu.shear=inclina;cu.align_x=ali;cu.resolution_u=3
    if fonte: cu.font=bpy.data.fonts.load(fonte,check_existing=True)
    o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.calc_loop_triangles()
    p=np.array([v.co[:] for v in me.vertices]);xw=x-p[:,0]*esc
    y=np.array([Rv(z+b,a) for a,b in zip(xw,p[:,1])])-.0015-p[:,2]
    # olhando a traseira (de -Y para +Y) a esquerda do observador é -X
    xw=x+p[:,0]*esc;y=np.array([Rv(z+b,a) for a,b in zip(xw,p[:,1])])-.002-p[:,2]
    cola(nome,np.c_[xw,y,z+p[:,1]],[t.vertices[:] for t in me.loop_triangles],[mat]*len(me.loop_triangles));bpy.data.objects.remove(o)
FT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FT=FT if os.path.exists(FT) else None
texto('emb_gol','GOL',-.50,.665,.028,'cromo',0,FT,1.05)
texto('emb_16','1.6',.50,.665,.026,'cromo',0,FT,1.0,'RIGHT')
texto('emb_turbo','1.0 16V',.50,.690,.018,'cromo',0,FT,1.0,'RIGHT');texto('emb_turbo','TURBO',.50,.655,.024,'vermelho',.25,FT,1.05,'RIGHT')
def placa(nome,y,z,w=.40,h=.13,s=1):
    V=[(-w/2*s,y,z-h/2),(w/2*s,y,z-h/2),(w/2*s,y,z+h/2),(-w/2*s,y,z+h/2)];cola(nome,V,[[0,1,2],[0,2,3]],['placa']*2)
import roda as RD
for nm,pp in(('liga',RD.liga_gol()),('calota',RD.calota_gol())):
    for q,(v,f,m,n) in pp: cola('roda_'+nm+'_'+q,v,f,m,n)
placa('placa_t',-3.030,.462);placa('placa_d',.862,.0,s=-1)
bloco('placa_base',(0,-3.021,.462),(.412,.012,.142),'plastico',.004)
json.dump({'topo':topo},open(OUT+'.json','w'))
# frente
mats={}
for _m in list(bpy.data.materials): _m.name='orig_'+_m.name
def mat(n):
    if n not in mats: mats[n]=bpy.data.materials.new(n)
    return mats[n]
novos=[]
for t,o in pecas:
    if t!='corpo': continue
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    if o.name.startswith(('carro_','parabrisa','Cube.012','Cube.003')):
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,.0035,0),plane_no=(0,1,0),clear_inner=True)
    if not bm.faces: bm.free();continue
    # partes soltas pequenas andam rígidas; chapas grandes esticam
    vis=set()
    for v0 in bm.verts:
        if v0 in vis: continue
        pil=[v0];comp=[];vis.add(v0)
        while pil:
            v=pil.pop();comp.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in vis: vis.add(w);pil.append(w)
        p=real([v.co for v in comp]);ex=np.ptp(p[:,1])
        if ex<.30 or not o.name.startswith(('carro','parabrisa','Cube.012','Cube.003')):
            c=p[:,1].mean() if o.name.startswith(('carro','parabrisa')) else (real([o.matrix_world@v.co for v in o.data.vertices])[:,1].mean())
            p[:,1]+=float(mapa_y(np.array([c]))[0])-c
        else: p[:,1]=mapa_y(p[:,1])
        for v,q in zip(comp,p): v.co=Vector(q)
    me=bpy.data.meshes.new(o.name);bm.to_mesh(me);bm.free()
    src=o.material_slots[0].name.replace('orig_','').split('.')[0] if o.material_slots else ''
    role=FUS.get(src,'interior')
    if role=='pintura' and o.name.startswith('Cube.006'): role='pintura'
    if src.startswith('banco'): role='tecido'
    if o.name.startswith(('Cube.004','Cube.001','Cube.010','Circle','Cube_','volante','logo volante')): role='interior' if src not in('metal',) else 'cromo_int'
    if o.name.startswith(('Cube.005_2','Cube.009_2')): role='interior'
    me.materials.append(mat(role));n=bpy.data.objects.new('F_'+o.name+'__'+role,me);sc.collection.objects.link(n);novos.append(n)
for t,o in pecas: bpy.data.objects.remove(o)
for o in [o for o in sc.objects if o not in novos and o.type in('MESH','EMPTY')]: bpy.data.objects.remove(o)
for o in novos:
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=.7)
for nome,v,f,m,n in partes:
    if len(f)==0: continue
    us=sorted(set(map(str,m)));me=bpy.data.meshes.new(nome);me.from_pydata([tuple(p) for p in v],[],[tuple(map(int,t)) for t in f])
    for u in us: me.materials.append(mat(u))
    me.polygons.foreach_set('material_index',[us.index(str(x)) for x in m]);me.update()
    if 'placa'==us[0] and len(f)==2:
        uv=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for l in p.loop_indices: uv.data[l].uv=[(0,0),(1,0),(1,1),(0,1)][me.loops[l].vertex_index]
    if nome.startswith('roda_calota'): me.transform(Matrix.Translation((0,0,0)))
    if n is not None: me.shade_smooth();me.normals_split_custom_set([tuple(x) for x in n.reshape(-1,3)])
    o=bpy.data.objects.new(nome,me);sc.collection.objects.link(o)
    if n is None and not nome.startswith('placa'):
        with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=.7)
CORES={'pintura':((.012,.012,.014),.0,.18),'vidro':((.02,.03,.03),0,.02),'borracha':((.012,.012,.012),0,.7),'plastico':((.022,.022,.024),0,.55),'fosco':((.008,.008,.008),0,.9),'friso':((.02,.02,.022),0,.5),'fresta':((.002,.002,.002),0,1),'lanterna':((.55,.008,.012),0,.08),'lanterna_fume':((.06,.045,.05),0,.08),'brake_light':((.25,.0,.01),0,.2),'cromo':((.8,.8,.8),1,.12),'cromo_int':((.4,.4,.4),1,.3),'interior':((.03,.03,.032),0,.85),'tecido':((.055,.055,.06),0,.95),'neblina':((.8,.8,.8),.6,.1),'vidro_farol':((.8,.85,.9),0,.03),'refletor':((.75,.75,.75),.9,.15),'espelho':((.5,.55,.6),1,.03),'placa':((.55,.56,.57),0,.4),'aro':((.62,.62,.63),.85,.28),'calota':((.50,.51,.52),.5,.38),'pneu':((.016,.016,.017),0,.85),'disco':((.3,.29,.28),1,.35),'vermelho':((.7,.01,.01),0,.3)}
for n,m in mats.items():
    c,me_,ro=CORES.get(n,((1,0,1),0,.5));m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me_;b.inputs['Roughness'].default_value=ro
    if n=='vidro': b.inputs['Alpha'].default_value=.62
    if n=='vidro_farol': b.inputs['Alpha'].default_value=.22
    if n=='pintura': b.inputs['Coat Weight'].default_value=1
from collections import Counter
c=Counter()
for o in sc.objects:
    if o.type=='MESH':
        for p in o.data.polygons: c[o.data.materials[p.material_index].name]+=len(p.vertices)-2
print(dict(c),sum(c.values()))
bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend')
