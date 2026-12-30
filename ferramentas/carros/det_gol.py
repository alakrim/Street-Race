# VW Gol G3: dois faróis (simples no 1.6, duplo no Turbo), lanterna de três andares, friso largo, frestas do capô e da tampa
x0,x1,z0,z1=faixa(kz('farol_novo'));folha.poe('farol',farol_gol());PLANOS['farol_novo']=plano('farol',x0,x1,z0,z1)
folha.troca={'gol_turbo':{'farol':farol_gol(True),'placa':placa_img('SP - VILA NOVA','GDR 2001')}}
t_=kz('freio','lente')&(cen_[:,1]<-1.3)&(np.abs(cen_[:,0])>.45)&(cen_[:,2]<1.0);q=P[t_]
PAP[t_]='lant';folha.poe('lanterna',lanterna_gol());y0=q[...,1].min();a=np.abs(q[...,0])+np.abs(q[...,1]-y0);PLANOS['lant']=plano('lanterna',a.min(),a.max(),q[...,2].min(),q[...,2].max(),y0)
pneu_folha([('PIRELLI',.25,.47,.27,.24),('P4000',.47,.47,.22,.11),('185/60 R14  82H',.76,.47,.17,.26)],[(.09,.035),(.27,.035)],True);folha.poe('freio_d',disco_freio());RODA_NOVA.update(calota=roda_gol_calota,liga=roda_gol_liga)
PAP[(np.char.find(OB_,'parachoque_f')>=0)&kz('pintura')]='pintura_p'
PAP[(np.char.find(OB_,'remendo_f')>=0)]='pintura_p';k=(np.char.find(OB_,'parachoque_f')>=0)&kz('fosco');PAP[(np.char.find(OB_,'parachoque_f')>=0)&~kz('pintura_p')]='plast_p';PAP[np.char.find(OB_,'grade_')>=0]='plast_p'
CC_[kz('plast_p')]=hexa('1b1c1e');CC_[(np.char.find(OB_,'grade_fundo')>=0)|k]=hexa('08090a')
VIDROS=P[kz('vidro')&(cen_[:,1]<-.49)].copy();LANT=P[kz('lant')].copy()
k=kz('pintura');cp=np.full(len(P),-1);cp[k]=soltas(P[k])
for c in np.unique(cp[k]):
    q=P[cp==c].reshape(-1,3)
    if q[:,1].min()>1.35 and q[:,2].max()<.80: PAP[cp==c]='pintura_f'
for c in np.unique(cp[k]):
    q=P[cp==c].reshape(-1,3)
    # pontas das barras da grade são pretas, não da cor do carro
    if q[:,1].min()>1.90 and np.abs(q[:,0]).max()<.31 and np.ptp(q[:,2])<.022: PAP[cp==c]='preto';CC_[cp==c]=hexa('17181a')
# o forro do teto recua para não furar a chapa reduzida
k=kz('forro','cor','dentro')&(cen_[:,2]>1.27)&(np.char.find(OB_,'parabrisa.001_2')<0)&(np.char.find(OB_,'antena')<0)&(np.char.find(OB_,'traseira')<0);P[k]-=np.array([0,0,.014])
PAP[kz('cor')&(np.char.find(OB_,'traseira')>=0)]='borr'
# moldura das portas e colunas vista por dentro: preta, sem disputar lugar com o acabamento
k=kz('pintura')&(cen_[:,2]>.93)&(cen_[:,1]<1.15)&(np.abs(cen_[:,0])>.40)&(np.abs(cen_[:,0])<.755)&(((np.stack([.31*np.sign(cen_[:,0]),np.full(len(P),-.30),np.full(len(P),1.13)],1)-cen_)*geo(P)[0]).sum(1)>.02)&(geo(P)[0][:,2]<.30);PAP[k]='dentro';CC_[k]=hexa('1d1e20')
PAINEIS=painel_de([('porta','F_parabrisa.001_0'),('corpo','F_carro_0'),('tras','traseira')])
def desenha():
    frestas(PAINEIS,.014)
    # guarnição lisa por cima da beira dos vidros de trás e contorno das lanternas
    borrachas(VIDROS,.017,'0b0c0d',.8)
    c=soltas(LANT)
    for z in np.unique(c):
        for l in borda(LANT[c==z]):
            if np.linalg.norm(np.diff(l,axis=0),axis=1).sum()>.4: fita(por_cima(reparte(l,.018)),.0065,'08090a',.95)
    a=.38;cupula((0,2.052,.6790),(0,math.cos(a),math.sin(a)),(0,0,1),.0575,.0575,.005,'vw','vw',28,2);q=projeta(0,.850,'T');cupula(q[0]+q[1]*.004,q[1],(0,0,1),.049,.049,.004,'vw','vw',28,2)
    def quina(x,z,s):
        # ponto da quina traseira na altura z e largura x
        m=None
        for f in np.linspace(.35,1.35,60):
            h=raio_((0,-1.10,z),(s*math.cos(f),-math.sin(f),0),2)
            if h[0] is not None and (m is None or abs(abs(h[0][0])-x)<m[0]): m=(abs(abs(h[0][0])-x),h)
        return m[1]
    zq=np.linspace(.951,1.250,9)
    for s in(1,-1):
        q=np.array([quina(np.interp(z,[.951,1.02,1.12,1.22,1.27],[.664,.646,.612,.574,.553]),z,s)[0] for z in zq]);q=np.stack([np.polyval(np.polyfit(zq-1.1,q[:,i],2),zq-1.1) for i in range(3)],1);fita(por_cima(q),.0045)
    per=[(-.029,-.002),(-.027,.009),(-.012,.013),(.012,.013),(.027,.009),(.030,-.002)]
    for f in 'DE':
        s=1 if f=='D' else -1
        for a,b in((.975,.842),(.826,-.452),(-.474,-1.028)): friso([(a,.576),(b,.576)],f,per,'preto','1a1b1d')
        risco([(s*x,y) for x,y in((.640,.945),(.655,1.06),(.652,1.22),(.642,1.40),(.625,1.57),(.600,1.735))],'C',.0055)
        risco([(s*x,z) for x,z in((.664,.951),(.606,.944),(.560,.925),(.524,.888),(.505,.840),(.501,.79),(.501,.70),(.501,.622))],'T',.0055)
        c=projeta(.930,.715,f);cupula(c[0]+c[1]*.001,c[1],(0,0,1),.021,.016,.007,'pisca',None,12,2,cor='d98a3a')
        # saia preta inteira, de uma roda à outra
        nx=np.array([s,0,0.]);friso([(np.array([s*(.757-(y+.45)*.0185),y,.207]),nx) for y in np.linspace(.845,-.905,9)],None,[(-.046,-.055),(-.045,-.006),(-.036,.001),(.030,.003),(.042,-.002),(.046,-.03)],'preto','1b1c1e')
    risco([(-1.215,.705),(-1.235,.685),(-1.345,.685),(-1.365,.705),(-1.365,.812),(-1.345,.832),(-1.235,.832),(-1.215,.812)],'D',.004,fecha=True,suave=False)
