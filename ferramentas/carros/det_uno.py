# Fiat Uno Mille da primeira frente (1990 a 1993): farol alto, grade lisa, um limpador só e retrovisor apenas do motorista
obj=lambda *c:np.any([np.char.find(OB_,x)>=0 for x in c],0)
PAINEIS=painel_de([('tampa','Plano.023'),('capo','Plano.001'),('porta','Plano.024'),('lado','Plano.025'),('paralama','Plano.021'),('teto','Plano.022')])
PAP[kz('farol_novo')&(cen_[:,1]>.3)&(cen_[:,1]<1.2)]='reflexo'
# retrovisor direito era opcional; as maçanetas de gancho dão lugar à vertical, na beira da porta
tira((obj('Plano.035','Plano.038')&(cen_[:,0]>0))|(obj('rculo.005')))
k=obj('rculo.003');PAP[k]='pisca';CC_[k]=hexa('e08327')
k=obj('rculo.004');PAP[k]='preto';CC_[k]=hexa('1c1d1f')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'uno3.py')).read())
folha.poe('farol',farol_uno());PLANOS['farol_novo']=plano('farol',.3905,.6540,Z0,Z1)
k=kz('pisca_t');q=P[k];a=np.abs(q[...,0])+np.abs(q[...,1]-q[...,1].max());folha.poe('pisca',pisca_ambar());PLANOS['pisca_t']=plano('pisca',a.min(),a.max(),Z0,Z1,q[...,1].max())
folha.poe('lanterna',lanterna_uno());k=kz('lant');q=P[k];y0=q[...,1].min();a=np.abs(q[...,0])+np.abs(q[...,1]-y0);PLANOS['lant']=plano('lanterna',a.min(),a.max(),Y0,Y1,y0)
folha.poe('uno',letreiro('Uno',80,30,'BoldItalic',(112,114,118),False));folha.poe('mille',letreiro('mille',110,34,'BoldItalic',(112,114,118),False))
def respiro():
    w,h=260,34;U,V=campo(w,h);u=(U*22)%1;j=ret(u,V,.20,.80,.08,.92,.26,.16);a=np.zeros(U.shape+(4,));a[...,:3]=(.03,.03,.033);a[...,3]=passo(-j,.35);return fim(a,w,h)
folha.poe('respiro',respiro());VIDROS=P[kz('vidro')].copy()
PORTA=max(borda(P[obj('Plano.024')&(cen_[:,0]>0)&kz('pintura','borr_p')]),key=len)
def desenha():
    frestas([x for x in PAINEIS if x[0]!='porta'])
    for q in GUARDA: fita(por_cima(np.r_[q,q[:1]]),.020,'0b0c0d',.97)
    # porta: contorno contínuo; em cima segue a moldura, embaixo é desenhado
    baixo=[(-.425,.915),(-.421,.80),(-.418,.68),(-.413,.56),(-.402,.47),(-.386,.40),(-.369,.352),(-.350,.3345),(-.31,.330),(.0,.329),(.30,.328),(.60,.327),(.655,.330),(.676,.344),(.688,.40),(.701,.50),(.709,.60),(.712,.72),(.712,.82),(.713,.90)]
    for f,s in(('D',1),('E',-1)):
        risco(baixo,f,.0048,passo_=.028)
        q=PORTA*[s,1,1];q=q[:-1] if np.allclose(q[0],q[-1]) else q;i=np.where(q[:,2]<.91)[0];j=i[np.argmax(np.diff(np.r_[i,i[0]+len(q)]))];q=np.roll(q,-j-1,0);q=q[:np.where(q[:,2]<.91)[0][0]];fita(por_cima(reparte(q,.035)),.0048)
    for f in 'DE':
        friso([(-.402,.768),(-.402,.855)],f,[(-.010,-.002),(-.008,.003),(.008,.003),(.010,-.002)],'preto','0e0f10',.03)
        c=projeta(-.392,.882,f);cupula(c[0],c[1],(0,0,1),.0095,.0095,.003,'preto',None,10,2,cor='2a2b2d')
    adesivo('respiro',(.225,1.035,.95),(0,.16,.98),.42,.046,cima=(0,-1,0),nx=8,nz=1)
    friso([(x,.985+.0*x) for x in np.linspace(.30,-.30,9)],'F',[(-.008,-.002),(-.006,.012),(.006,.012),(.008,-.002)],'preto','121314',.08)
    friso([(x,.968+(.30-x)*.03) for x in np.linspace(.32,.02,5)],'F',[(-.006,.006),(-.004,.020),(.004,.020),(.006,.006)],'preto','18191b',.08)
    adesivo('uno',(-.375,-1.62,.800),(0,-1,.12),.085,.032,cor='ffffff');adesivo('mille',(.365,-1.62,.800),(0,-1,.12),.120,.036)
pneu_folha([('PIRELLI',.25,.47,.27,.24),('P4',.46,.47,.24,.07),('145 SR 13  TUBELESS',.76,.47,.17,.29)],[(.08,.03),(.24,.03)]);RODA_NOVA['roda']=roda_uno3
