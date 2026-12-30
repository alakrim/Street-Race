# Fiat Palio Fire 1.0 de 2008 (frente do Giugiaro): farol duplo, lanterna em pé, retrovisor e maçanetas pretos, calota de 13 polegadas
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mid.py')).read())
PRETO='1d1e20'
# retrovisor de plástico preto, como no Fire; lente do espelho já veio separada
ch=np.where(kz('pintura')&obj('14_Mat'))[0];so=soltas(P[ch]);k=np.zeros(len(P),bool)
for z in np.unique(so):
    q=P[ch[so==z]].reshape(-1,3)
    if np.abs(q[:,0]).max()>.84 and np.ptp(q[:,1])<.45: k[ch[so==z]]=True
PAP[k]='cor';CC_[k]=hexa('202123')
# farol: miolo fotografado do próprio modelo
clareia=lambda c,al:np.clip(c*1.06+.04,0,1)
PLANOS['farol_novo']=assado('palio_farol',(.16,.165,.17),.86,1.0,mexe=clareia)
# grade: tela preta que preenche o vão entre os faróis; atrás das aberturas, tudo preto
PAP[kz('pintura')&obj('18_Mat')]='pintura_f'
frente_=P[kz('pintura','pintura_f','farol_novo')&(cen_[:,1]>1.2)];bx,ci=vao('F',-.352,.352,.60,.80,1.60,bvh(frente_))
f0,u0,r0=eixos((0,1,0));GR=[(-a,b) for a,b in np.r_[bx[::4],ci[::-1][::4]]];PJ_G,BB_G,_=lente_vao(GR,(0,1,0),frente_,'tela','grade',.002,.006,.03);parede(.60,.36,.78,1.66,1);parede(.62,.37,.50,-1.66,-1)
# lanterna: sai a grelha original, entra uma lente lisa
tira(kz('lant'));f_,u_,r_=eixos((.62,-.78,.08));px=[(805,213),(705,219),(640,234),(580,254),(525,280),(480,310),(448,345),(424,388),(400,445),(372,505),(345,566),(325,630),(306,705),(287,791),(500,794),(700,792),(850,790),(912,789),(906,745),(893,680),(880,610),(866,530),(850,430),(835,340),(819,270)]
PJ_L,BB_L,PL_L=lente_vao([(x/2000-.8171070072686143,.9671934904194059-y/2000) for x,y in px],(.62,-.78,.08),P[kz('pintura','cor')&(cen_[:,1]<-1.2)&obj('5_Mat','2_Mat','20_Mat','5_ROD')],'lant','lanterna',.007)
def lanterna_palio():
    # de dentro para fora: pisca âmbar, freio e posição; embaixo a faixa cristal da ré
    from malha import sdf_pol
    w,h=250,int(250*(BB_L[1][1]-BB_L[0][1])/(BB_L[1][0]-BB_L[0][0]));k=3;U,V=campo(w,h,k);X=BB_L[0][0]+U*(BB_L[1][0]-BB_L[0][0]);Y=BB_L[0][1]+V*(BB_L[1][1]-BB_L[0][1]);Hh=BB_L[1][1]-BB_L[0][1]
    dentro_=PL_L[np.argsort(PL_L[:,1])];ye=np.linspace(BB_L[0][1],BB_L[1][1],60);xi=np.array([min([p[0]+((q[0]-p[0])*(y-p[1])/(q[1]-p[1]+1e-9)) for p,q in zip(PL_L,np.roll(PL_L,-1,0)) if min(p[1],q[1])<=y<=max(p[1],q[1])] or [np.nan]) for y in ye]);xo=np.array([max([p[0]+((q[0]-p[0])*(y-p[1])/(q[1]-p[1]+1e-9)) for p,q in zip(PL_L,np.roll(PL_L,-1,0)) if min(p[1],q[1])<=y<=max(p[1],q[1])] or [np.nan]) for y in ye]);ok=~np.isnan(xi)
    XI=np.interp(Y,ye[ok],xi[ok]);XO=np.interp(Y,ye[ok],xo[ok]);q=(X-XI)/(XO-XI+1e-6);a=np.zeros(U.shape+(3,))
    # freio: refletor facetado, com duas zonas mais claras
    g=lambda cx,cy,rx,ry:np.exp(-((U-cx)/rx)**2-((V-cy)/ry)**2);fac=(np.sin(U*62)*np.sin(V*70+np.sin(U*30)))*.5+.5
    t=.50+.26*V+.16*fac+.30*g(.66,.66,.17,.13)+.26*g(.66,.38,.18,.11);t=t*.80;a[:]=np.stack([.74*t+.06,.016+.10*(g(.66,.66,.10,.08)+g(.66,.38,.10,.07)),.028+.06*g(.66,.66,.10,.08)],2)
    am=passo((.265-q)*w*.7,2.2)*(V>.17);t=.62+.30*V+.18*(((V*20)%1)<.45)+.25*np.exp(-((q-.13)/.08)**2-((V-.45)/.13)**2);a=mistura(a,np.stack([.86*t,.245*t,.022*t],2),am)
    ba=passo((.185-V)*h,2.);t=.70+.22*(np.abs(((U*30)%1)-.5)*2)+.10*V/.185;a=mistura(a,np.stack([t*.80,t*.77,t*.76],2),ba)
    for d,l in((np.abs(V-.185)*h,1.3),(np.where(V>.185,np.abs(q-.265)*w*.7,99),1.2)): a=mistura(a,(.22,.015,.02),np.clip(1.6-d/l,0,1)*.75)
    b=np.minimum(np.minimum(q,1-q)*w*.7,np.minimum(V,1-V)*h);a*=(.30+.70*np.clip(b/5,0,1))[...,None];return fim(a,w,h)
folha.poe('lanterna',lanterna_palio());PLANOS['lant']=PJ_L('lanterna')
folha.poe('fiat',emblema_fiat());folha.poe('palio',letreiro('Palio',100,30,'BoldItalic',(206,209,212)));folha.poe('fire',letreiro('Fire',70,26,'BoldItalic',(206,209,212)))
def tela_palio():
    w,h=300,64;U,V=campo(w,h);X=U*w/7.5;Y=V*h/7.5;Y=Y+.5*(np.floor(X)%2);d=np.hypot((X%1)-.5,(Y%1)-.5);a=np.repeat((np.where(d<.33,.018,.12+.05*V))[...,None],3,2);return fim(beirada(a,U,V,w/h,.05),w,h)
folha.poe('tela',tela_palio());PLANOS['tela']=PJ_G('tela')
PAINEIS=painel_de([('frente','18_Mat')],('pintura_f',))+painel_de([('capo','7_Mat'),('porta_t','3_Mat'),('porta_d','14_Mat'),('tampa','5_Mat'),('para','2_Mat'),('corpo','20_Mat')])
PORTAS={(n,f):contorno(p[(p[...,0].mean(1)>0)==(f=='D')],1,2) for n,p in PAINEIS if n[:5]=='porta' for f in 'DE'}
def desenha():
    frestas([x for x in PAINEIS if x[0][:5]!='porta'],.014,larg=.0045,minimo=.35)
    for face in 'DE':
        ct=[PORTAS[n,face] for n in('porta_d','porta_t')];linha(ct[0],face)
        linha(ct[1],face,evita=lambda x:np.hypot(ct[0][:,0]-x[1],ct[0][:,1]-x[2]).min()<.016)
    # emblemas: grade e tampa
    y=projeta(0,.665,'F');adesivo('fiat',(0,1.9,.700),(0,1,.05),.082,.082,nx=4,nz=4)
    adesivo('fiat',(0,-1.9,.945),(0,-1,.25),.074,.074,nx=4,nz=4);adesivo('palio',(-.47,-1.75,.915),(0,-1,.2),.105,.032);adesivo('fire',(.46,-1.75,.915),(0,-1,.2),.072,.026)
    # refletores vermelhos nas pontas da fenda do para-choque
    # portinhola do tanque, só do lado direito
    risco(arco_pts(-1.475,.985,.030,90,180,5)+arco_pts(-1.475,.880,.030,180,270,5)+arco_pts(-1.385,.880,.030,270,360,5)+arco_pts(-1.385,.985,.030,0,90,5),'D',.004,fecha=True,suave=False,passo_=.03)
    for s in 'DE':
        c=projeta(.985,.735,s)
        if c[0] is not None: cupula(c[0],c[1],(0,0,1),.034,.013,.006,'pisca',None,14,2,cor='d9dbdc')
    # limpador traseiro
    c=projeta(-.02,1.055,'T')
    if c[0] is not None:
        cupula(c[0]-c[1]*.004,c[1],(0,0,1),.024,.024,.022,'preto',None,12,3,cor='1a1b1d');friso([(-.02,1.055),(.12,1.04),(.26,1.024),(.40,1.012)],'T',[(-.009,.004),(-.005,.024),(.005,.024),(.009,.004)],'preto','151618',.07)
pneu_folha([('PIRELLI',.25,.47,.27,.24),('P4',.46,.47,.24,.07),('165/70 R13 79T',.76,.47,.17,.25)],[(.08,.03),(.24,.03)],emblema_fiat());RODA_NOVA['roda']=roda_palio3
