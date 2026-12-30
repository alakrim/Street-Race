# ferramentas dos carros mais novos: lente com o miolo fotografado do modelo original, lente fechada sobre um vão e emblemas
obj=lambda *c:np.any([np.char.find(OB_,x)>=0 for x in c],0)
def eixos(dr):
    f=np.array(dr,float);f/=np.linalg.norm(f);u=np.array([0,0,1.])-f*f[2];u/=np.linalg.norm(u);return f,u,np.cross(u,f)
def assado(nome,fundo=(.10,.10,.105),claro=1.0,contraste=1.0,borda=0,mexe=None):
    """imagem tirada por assa.py; devolve o desenho e a projeção que o encaixa na lente"""
    A_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assado',nome);j=json.load(open(A_+'.json'));im=Image.open(A_+'.png').convert('RGBA');a=np.array(im)/255.;al=a[...,3:];c=a[...,:3]*al+np.array(fundo)*(1-al);c=np.clip((c-.5)*contraste+.5,0,1)*claro
    if mexe: c=mexe(c,al[...,0])
    im=Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).convert('RGBA').resize(tuple(j['px']),Image.LANCZOS);C,R,U=map(np.array,(j['c'],j['r'],j['u']));folha.poe(nome,im)
    def f(p,n): q=p*np.where(p[...,:1]<0,[-1,1,1.],[1,1,1.])-C;return nome,np.stack([q@R/j['w']+.5,q@U/j['h']+.5],2)
    return f
def junta_novo(T,Nn,papel,cor,ob,espelho=True):
    """acrescenta malha ao carro antes do corte do que ninguém vê"""
    global P,N,CC_,UV_,PAP,MO,OB_,cen_
    T,Nn=np.array(T,float),np.array(Nn,float)
    if espelho: M=np.array([-1,1,1.]);T,Nn=np.concatenate([T,(T*M)[:,::-1]]),np.concatenate([Nn,(Nn*M)[:,::-1]])
    n=len(T);P=np.concatenate([P,T]);N=np.concatenate([N,Nn]);CC_=np.concatenate([CC_,np.broadcast_to(hexa(cor),(n,3,4))]);UV_=np.concatenate([UV_,np.zeros((n,3,2))]);PAP=np.concatenate([PAP,np.array([papel]*n,object)]);MO=np.concatenate([MO,np.array(['x']*n,object)]);OB_=np.concatenate([OB_,np.full(n,ob)]);cen_=P.mean(1)
def lente_vao(pol,dr,corpo_,papel,ob,bojo=.006,rec=.002,passo_=.020,saia=.02):
    """fecha um vão da carroceria com uma lente lisa: a beira segue as chapas vizinhas, o meio é esticado como uma membrana"""
    from mathutils.geometry import delaunay_2d_cdt
    f,u,r=eixos(dr);bv=bvh(corpo_);q=np.array(pol,float);b=reparte(np.r_[q,q[:1]],.012,False)[:-1];m=len(b);cen=b.mean(0);d=np.roll(b,-1,0)-np.roll(b,1,0);nr=np.c_[d[:,1],-d[:,0]];nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12;nr*=np.sign((nr*(b-cen)).sum(1).sum())
    z=np.full(m,np.nan)
    for i in range(m):
        for e in(.004,.008,.013,.02):
            x=b[i]+nr[i]*e;h=bv.ray_cast(Vector(r*x[0]+u*x[1]+f*5),Vector(-f),9)
            if h[0] is not None: z[i]=np.array(h[0])@f;break
    # some com furos e saltos na leitura
    ok=~np.isnan(z);i_=np.arange(m);z=np.interp(i_,i_[ok],z[ok],period=m);md=np.array([np.median(np.take(z,range(i-3,i+4),mode='wrap')) for i in range(m)]);z=np.where(np.abs(z-md)>.012,md,z);z=(np.roll(z,1)+2*z+np.roll(z,-1))/4-rec
    gx,gy=np.meshgrid(np.arange(b[:,0].min(),b[:,0].max(),passo_),np.arange(b[:,1].min(),b[:,1].max(),passo_));g=np.c_[gx.ravel(),gy.ravel()]
    def dentro(p):
        c=False
        for i in range(m):
            (x0,y0),(x1,y1)=b[i-1],b[i]
            if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: c=not c
        return c
    ds=lambda p:np.sqrt(((b-p)**2).sum(1).min());g=np.array([p for p in g if dentro(p) and ds(p)>.010]);V=np.r_[b,g];vv,_,ff,_,_,_=delaunay_2d_cdt([Vector(p) for p in V],[(i,(i+1)%m) for i in range(m)],[],1,1e-6);assert len(vv)==len(V);ff=np.array(ff);Z=np.r_[z,np.full(len(g),z.mean())];E=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);E=np.r_[E,E[:,::-1]]
    for _ in range(400): s=np.bincount(E[:,0],Z[E[:,1]],len(V));c=np.bincount(E[:,0],minlength=len(V));Z[m:]=(s/c)[m:]
    Z[m:]+=bojo*(1-np.exp(-np.array([ds(p) for p in g])/.022));X=V[:,:1]*r+V[:,1:]*u+Z[:,None]*f;T=X[ff];gf,_=geo(T)
    if (gf@f).mean()<0: ff=ff[:,::-1];T=X[ff];gf=-gf
    nv=np.zeros_like(X);np.add.at(nv,ff.ravel(),np.repeat(gf*geo(T)[1][:,None],3,0));nv/=np.linalg.norm(nv,axis=1)[:,None]+1e-12;junta_novo(T,nv[ff],papel,'ffffff',ob)
    # parede preta em volta, para o vão nunca abrir
    W=[];WN=[]
    for i in range(m):
        j=(i+1)%m;o=lambda k:X[k]-f*saia+(nr[k][0]*r+nr[k][1]*u)*.004;W+=[[X[i],X[j],o(j)],[X[i],o(j),o(i)]];w=-(nr[i][0]*r+nr[i][1]*u);WN+=[[w]*3]*2
    junta_novo(W,WN,'cor','121315',ob+'_b');bb=(b.min(0),b.max(0));print('  lente',ob,len(ff),'triângulos',np.round(X[m:].min(0),3),np.round(X[m:].max(0),3))
    def proj(img):
        def fn(p,n): q=p*np.where(p[...,:1]<0,[-1,1,1.],[1,1,1.]);return img,np.stack([(q@r-bb[0][0])/(bb[1][0]-bb[0][0]),(q@u-bb[0][1])/(bb[1][1]-bb[0][1])],2)
        return fn
    return proj,bb,b
def emblema_fiat(n=96,cor=(150,22,30)):
    """redondo, com aro prateado e as quatro letras em ripas inclinadas"""
    k=6;S_=n*k;a=Image.new('RGBA',(S_,S_),(0,0,0,0));d=ImageDraw.Draw(a);d.ellipse((2,2,S_-3,S_-3),fill=(196,199,203,255));e=S_*.075;d.ellipse((e,e,S_-e,S_-e),fill=(92,95,100,255));e=S_*.10;d.ellipse((e,e,S_-e,S_-e),fill=cor+(255,))
    f=ImageFont.truetype(LIB+'Bold.ttf',int(S_*.30));w=S_*.60;t=Image.new('L',(S_,S_),0);q=ImageDraw.Draw(t)
    for i,l in enumerate('FIAT'):
        g=Image.new('L',(S_//3,S_//2),0);bb=f.getbbox(l);ImageDraw.Draw(g).text((-bb[0],-bb[1]),l,font=f,fill=255);g=g.crop(g.getbbox()).resize((int(S_*(.055 if l=='I' else .125)),int(S_*.34)),Image.LANCZOS);x=S_*(.235,.41,.505,.665)[i];t.paste(g,(int(x),int(S_*.33)))
    t=t.transform(t.size,Image.AFFINE,(1,.16,-S_*.08,0,1,0));a.paste((226,229,232,255),(0,0),t);return a.resize((n,n),Image.LANCZOS)
def bate(p,papeis,*caixa):
    """faces de certos papéis dentro de uma caixa |x|,y,z"""
    x0,x1,y0,y1,z0,z1=caixa;a=np.abs(cen_[:,0]);return kz(*papeis)&(a>x0)&(a<x1)&(cen_[:,1]>y0)&(cen_[:,1]<y1)&(cen_[:,2]>z0)&(cen_[:,2]<z1)

def vao(face,a0,a1,b0,b1,fundo,bv,n=60,m=160,quina=0):
    """contorno do buraco visto por F ou T: em cada coluna, a maior faixa onde o raio passa do plano `fundo`"""
    s=1 if face=='F' else -1;cima=[];baixo=[]
    for a in np.linspace(a0,a1,n):
        z=np.linspace(b0,b1,m);l=[]
        for w in z:
            h=bv.ray_cast(Vector((a,4*s,w)),Vector((0,-s,0)),9)[0];l.append(h is None or h.y*s<fundo)
        l=np.array(l);best=(0,0);i=0
        while i<m:
            if l[i]:
                j=i
                while j<m and l[j]: j+=1
                if j-i>best[1]-best[0]: best=(i,j)
                i=j
            else: i+=1
        if best[1]-best[0]>3: baixo.append((a,z[best[0]]));cima.append((a,z[best[1]-1]))
    return np.array(baixo),np.array(cima)
def parede(x,z0,z1,y,s,cor='0c0d0e'):
    """chapa preta atrás das aberturas"""
    T=[];nx,nz=16,5
    for i in range(nx):
        for j in range(nz):
            q=[(-x+2*x*a/nx,y,z0+(z1-z0)*b/nz) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))];T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    if s>0: T=[t[::-1] for t in T]
    junta_novo(T,[[(0,s,0)]*3]*len(T),'cor',cor,'parede',False)

def emblema_toyota(n=84,fundo=(168,171,175),cor=(236,238,241)):
    k=6;S_=n*k;a=Image.new('RGB',(S_,S_),fundo);d=ImageDraw.Draw(a);c=S_/2
    def elipse(cx,cy,rx,ry,w,co): d.ellipse((c+cx*c-rx*c,c-cy*c-ry*c,c+cx*c+rx*c,c-cy*c+ry*c),outline=co,width=int(w*c))
    for dz,co in((.035,(96,99,103)),(0,cor)): elipse(0,-dz,.80,.56,.105,co);elipse(0,.20-dz,.60,.27,.085,co);elipse(0,.0-dz,.235,.52,.085,co)
    return a.resize((n,n),Image.LANCZOS)
def contorno(p,a,b,res=.004,fecha=3):
    """silhueta de uma peça vista ao longo do eixo que sobra; a e b são os eixos do desenho (0 x, 1 y, 2 z)"""
    q=p[...,[a,b]];o=q.reshape(-1,2).min(0)-res*8;tm=((q.reshape(-1,2).max(0)-o)/res+10).astype(int);im=Image.new('L',tuple(tm),0);d=ImageDraw.Draw(im)
    for t in (q-o)/res: d.polygon([tuple(x) for x in t],fill=255,outline=255)
    n=2*fecha+1;im=im.filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.MinFilter(n));m=np.pad(np.array(im)>127,1)
    # contorno externo, andando com a mão na parede
    y,x=np.argwhere(m)[0];ini=(y,x);viz=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)];at=ini;dr_=0;c=[at]
    for _ in range(40000):
        for k in range(8):
            j=(dr_+6+k)%8;z=(at[0]+viz[j][0],at[1]+viz[j][1])
            if m[z]: at=z;dr_=j;break
        if at==ini: break
        c.append(at)
    c=np.array(c,float)[:,::-1]-1;w=5
    for _ in range(2): c=np.mean([np.roll(c,i,0) for i in range(-w//2+1,w//2+1)],0)
    c=(c+.5)*res+o;return c
def linha(c,face,larg=.0045,passo_=.03,salto=.03,alfa=.88,evita=None):
    """deita um contorno fechado sobre a superfície vista por `face`; onde a chapa some ou dá um salto, a linha para"""
    q=reparte(np.r_[c,c[:1]],passo_);X=[projeta(a,b,face) for a,b in q];r=[]
    for i,x in enumerate(X):
        if x[0] is None or (evita is not None and evita(x[0])) or (r and np.linalg.norm(x[0]-r[-1][0])>passo_*1.05+salto):
            if len(r)>2: fita(r,larg,alfa=alfa)
            r=[] if x[0] is None or (evita is not None and evita(x[0])) else [x];continue
        r.append(x)
    if len(r)>2: fita(r,larg,alfa=alfa)
