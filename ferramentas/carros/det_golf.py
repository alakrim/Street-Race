# VW Golf GTI de 2004, quatro portas: farol de dois refletores, lanterna fumê, frisos da cor do carro, roda de seis raios em Y
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mid.py')).read())
PLANOS['farol_novo']=assado('golf_farol',(.10,.105,.11),1.02,1.28)
k=kz('vidro')&obj('FrontWing');PAP[k]='pisca';CC_[k]=hexa('d9dbdc')
q=P[kz('lant')];fl,ul,rl=eixos((.45,-.89,.05));q=q*np.where(q[...,:1]<0,[-1,1,1.],[1,1,1.]);LX0,LX1,LZ0,LZ1=(q@rl).min(),(q@rl).max(),(q@ul).min(),(q@ul).max()
def lanterna_golf():
    """de cima para baixo: pisca atrás da lente vermelha, faixa fumê com a ré, freio e posição"""
    w=230;h=int(w*(LZ1-LZ0)/(LX1-LX0));U,V=campo(w,h);g=lambda x,c,l:np.exp(-((x-c)/l)**2);a=np.zeros(U.shape+(3,))
    cel=.93+.07*np.sign(np.sin(U*2*np.pi*24)*np.sin(V*2*np.pi*20))
    topo=np.stack([.80+.12*V,.030+.05*g(U,.42,.16),.035+.03*g(U,.42,.16)],2)*(cel*(.80+.30*g(V,.90,.10)+.22*g(U,.42,.15)))[...,None]
    baixo=np.stack([.70+.10*V,.022+0*V,.030+0*V],2)*(cel*(.86+.40*g(V,.17,.07)*(U>.16)-.16*g(U,.56,.03)+.22*(U>.57)))[...,None]
    q=(U<.17)[...,None];baixo=np.where(q,np.array([.62,.20,.22])*(.72+.40*(((V*34)%1)<.45))[...,None],baixo)
    fu=np.stack([.115+.05*V,.040+.035*V,.040+.030*V],2)*(.80+.55*g(U,.46,.13))[...,None];fu+=np.array([.16,.060,.008])*((V>.60)*(g(U,.22,.14)+.9*g(U,.76,.13)))[...,None];fu+=np.array([.06,.05,.05])*((V<.60)*g(U,.40,.10))[...,None]
    a=np.where((V>.775)[...,None],topo,np.where((V>.325)[...,None],fu,baixo))
    for y,l,c in((.775,1.4,(.05,.008,.01)),(.325,1.4,(.05,.008,.01)),(.555,1.2,(.34,.22,.22))): a=mistura(a,c,np.clip(1.5-np.abs(V-y)*h/l,0,1)*.7)
    return fim(a,w,h)
folha.poe('lanterna',lanterna_golf());PLANOS['lant']=lambda p,n:('lanterna',np.stack([((p*np.where(p[...,:1]<0,[-1,1,1.],[1,1,1.]))@rl-LX0)/(LX1-LX0),(p@ul-LZ0)/(LZ1-LZ0)],2))
folha.poe('golf',letreiro('Golf',86,30,'BoldItalic',(206,209,212)));folha.poe('gti',letreiro('GTI',70,26,'BoldItalic',(206,209,212)));folha.poe('freio_d',disco_freio())
PAP[kz('pintura')&obj('bolso','macaneta')]='pintura_p'
LANT=P[kz('lant')].copy();FAR=P[kz('farol_novo')].copy()
PAINEIS=painel_de([('capo','Bonnet'),('tampa','Tailgate'),('para','FrontWing'),('corpo','carroceria')])
COL=[(-.345,1.402),(-.330,1.26),(-.275,1.09),(-.237,.93),(-.225,.80),(-.213,.70),(-.212,.55),(-.216,.41),(-.212,.308)]
PT=[(-1.055,1.392),(-1.082,1.350),(-1.165,1.22),(-1.225,1.09),(-1.240,1.02),(-1.220,.945),(-1.125,.842),(-.983,.727),(-.877,.606),(-.823,.475),(-.795,.36),(-.775,.325),(-.735,.311),(-.60,.309),(-.212,.307),(.30,.304),(.815,.301)]
def haste(p,d,L,r0,r1,cor):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross(d,[1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u);T=[];TN=[];a=np.linspace(0,2*np.pi,6)
    q=lambda t,s:np.array(p)+d*L*s+(u*np.cos(t)+w*np.sin(t))*(r0+(r1-r0)*s);n=lambda t:u*np.cos(t)+w*np.sin(t)
    for s,t in zip(a,a[1:]):
        for f in([(s,0),(t,0),(t,1)],[(s,0),(t,1),(s,1)]): T.append([q(*x) for x in f]);TN.append([n(x[0]) for x in f])
    T,TN=np.array(T),np.array(TN);i=(geo(T)[0]*TN.mean(1)).sum(1)<0;T[i]=T[i][:,::-1];TN[i]=TN[i][:,::-1];poe('preto',T,TN,None,cor)
def desenha():
    frestas(PAINEIS,.014,larg=.0045,minimo=.30)
    for f in 'DE':
        risco(COL,f,.0050,passo_=.03);risco(PT,f,.0050,passo_=.03)
        s=1 if f=='D' else -1;risco([(.827,.301),(.841,.42),(.849,.56),(.851,.70),(.846,.82),(.838,.90),(.826,.96),(.816,.998)],f,.0050,passo_=.03)
        risco([(s*x,y) for x,y in((.655,.965),(.659,1.15),(.660,1.35),(.658,1.55),(.654,1.72),(.650,1.86),(.647,1.925))],'C',.0050)
    for M in(LANT,FAR):
        c=soltas(M)
        for z in np.unique(c):
            for l in borda(M[c==z]):
                if np.linalg.norm(np.diff(l,axis=0),axis=1).sum()>.4: fita(por_cima(reparte(l,.018)),.0060,'08090a',.95)
    # portinhola redonda do tanque, do lado direito
    risco([(-1.507+.072*math.cos(t),.895+.074*math.sin(t)) for t in np.linspace(0,2*math.pi,25)[:-1]],'D',.004,fecha=True,suave=False,passo_=.03)
    adesivo('golf',(-.415,-1.75,.880),(0,-1,.2),.098,.034);adesivo('gti',(.420,-1.75,.880),(0,-1,.2),.076,.028)
    per=[(-.007,.004),(-.004,.017),(.004,.017),(.007,.004)]
    friso([(-.55,.875),(-.40,.846),(-.20,.822),(.02,.812)],'C',per,'preto','141517',.07);friso([(.06,.868),(.25,.846),(.42,.840),(.58,.852)],'C',per,'preto','141517',.07)
    c=projeta(0,1.045,'T')
    if c[0] is not None: cupula(c[0]-c[1]*.004,c[1],(0,0,1),.024,.024,.022,'preto',None,12,3,cor='1a1b1d');friso([(0,1.045),(-.14,1.036),(-.28,1.030),(-.40,1.030)],'T',[(-.009,.004),(-.005,.022),(.005,.022),(.009,.004)],'preto','151618',.07)
    c=projeta(0,-1.24,'C')
    if c[0] is not None: cupula(c[0]-c[1]*.003,c[1],(0,1,0),.017,.034,.020,'preto',None,12,3,cor='1a1b1d');haste(c[0]+[0,-.006,.012],(0,-.80,.72),.40,.0036,.0012,'141517')
pneu_folha([('MICHELIN',.25,.47,.27,.28),('PILOT',.48,.47,.22,.13),('205/55 R16  91V',.77,.47,.19,.27)],[(.09,.04),(.27,.04)],True);RODA_NOVA['roda']=roda_golf
