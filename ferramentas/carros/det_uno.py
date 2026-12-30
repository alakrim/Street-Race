# Fiat Uno Mille da primeira frente (1990 a 1993): farol alto, grade lisa, um limpador só e retrovisor apenas do motorista
obj=lambda *c:np.any([np.char.find(OB_,x)>=0 for x in c],0)
PAINEIS=painel_de([('tampa','Plano.023'),('capo','Plano.001'),('porta','Plano.024'),('lado','Plano.025'),('paralama','Plano.021'),('teto','Plano.022')])
PAP[kz('farol_novo')&(cen_[:,1]>.3)&(cen_[:,1]<1.2)]='reflexo'
# retrovisor direito era opcional; as maçanetas de gancho dão lugar à vertical, na beira da porta
tira((obj('Plano.035','Plano.038')&(cen_[:,0]>0))|(obj('rculo.005')))
k=obj('rculo.003');PAP[k]='pisca';CC_[k]=hexa('e08327')
k=obj('rculo.004');PAP[k]='preto';CC_[k]=hexa('1c1d1f')
k=kz('farol_novo')&(cen_[:,1]>1.2)&(cen_[:,2]<.8);x0,x1,z0,z1=faixa(k);folha.poe('farol',farol_uno());PLANOS['farol_novo']=plano('farol',x0,x1,z0,z1)
k=kz('pisca')&(cen_[:,1]>1.6);PAP[k]='pisca_t';q=P[k];a=np.abs(q[...,0])+np.abs(q[...,1]-q[...,1].max());folha.poe('pisca',pisca_ambar());PLANOS['pisca_t']=plano('pisca',a.min(),a.max(),q[...,2].min(),q[...,2].max(),q[...,1].max())
folha.poe('lanterna',lanterna_uno());t_=(kz('freio','pisca','farol_novo'))&(cen_[:,1]<-1.3)&(cen_[:,2]>.55)&(cen_[:,2]<.86);PAP[t_]='lant';q=P[t_];y0=q[...,1].min();a=np.abs(q[...,0])+np.abs(q[...,1]-y0);x0,x1=np.quantile(a,[.004,.996]);z0,z1=np.quantile(q[...,2],[.004,.996]);PLANOS['lant']=plano('lanterna',x0,x1,z0,z1,y0)
k=obj('Plano.029','Plano.031')&kz('cor');PAP[k]='grade';q=P[k];folha.poe('grade',grade_uno());x_,Z0,Z1=np.abs(q[...,0]).max(),q[...,2].min(),q[...,2].max();PLANOS['grade']=lambda p,n:('grade',np.stack([p[...,0]/x_*.5+.5,(p[...,2]-Z0)/(Z1-Z0)],2))
folha.poe('uno',letreiro('Uno',80,30,'BoldItalic',(66,68,72),False));folha.poe('mille',letreiro('mille',110,34,'BoldItalic',(66,68,72),False))
def respiro():
    w,h=260,34;U,V=campo(w,h);u=(U*22)%1;j=ret(u,V,.20,.80,.08,.92,.26,.16);a=np.zeros(U.shape+(4,));a[...,:3]=(.03,.03,.033);a[...,3]=passo(-j,.35);return fim(a,w,h)
folha.poe('respiro',respiro());VIDROS=P[kz('vidro')].copy()
def desenha():
    frestas(PAINEIS);borrachas(VIDROS)
    for f in 'DE':
        friso([(-.402,.768),(-.402,.855)],f,[(-.010,-.002),(-.008,.003),(.008,.003),(.010,-.002)],'preto','0e0f10',.03)
        c=projeta(-.392,.882,f);cupula(c[0],c[1],(0,0,1),.0095,.0095,.003,'preto',None,10,2,cor='2a2b2d')
    adesivo('respiro',(.225,1.035,.95),(0,.16,.98),.42,.046,cima=(0,-1,0),nx=8,nz=1)
    friso([(x,.985+.0*x) for x in np.linspace(.30,-.30,9)],'F',[(-.008,-.002),(-.006,.012),(.006,.012),(.008,-.002)],'preto','121314',.08)
    friso([(x,.968+(.30-x)*.03) for x in np.linspace(.32,.02,5)],'F',[(-.006,.006),(-.004,.020),(.004,.020),(.006,.006)],'preto','18191b',.08)
    adesivo('uno',(-.375,-1.62,.800),(0,-1,.12),.085,.032,cor='ffffff');adesivo('mille',(.365,-1.62,.800),(0,-1,.12),.120,.036)
