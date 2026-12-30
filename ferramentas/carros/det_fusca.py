# VW Fusca 1300 de 1969: farol inclinado, lanterna âmbar e vermelha, grelha sob o vidro, friso cromado, roda creme com calota
n=lambda v:np.array(v,float)/np.linalg.norm(v)
FAROL=((.519,1.640,.650),n((.03,.925,.38)),.088);LANT=(None,n((.164,-.93,.329)))
def perto_de(c,r): return np.linalg.norm(np.abs(cen_)*[1,0,1]+cen_*[0,1,0]-np.array(c),axis=1)<r
k=perto_de(FAROL[0],.080)&kz('cor','vidro','cromo')&(cen_[:,1]>1.55);tira(k)
t_=kz('freio','pisca')&(cen_[:,1]<-1);q=P[t_&(cen_[:,0]>0)].reshape(-1,3);cl=(q.max(0)+q.min(0))/2;al=(q-cl)@LANT[1];cl=cl+LANT[1]*al.min();alt=np.ptp(al);tira(t_)
t_=kz('freio','pisca')&(cen_[:,1]>1);PAP[t_]='pisca';CC_[t_]=hexa('e58a1e')
# o emblema redondo na tampa do motor não existe neste carro
tira(kz('cromo','cor')&(np.char.find(OB_,'Rear_3')>=0)&(np.abs(cen_[:,0])<.045)&(cen_[:,2]>.80)&(cen_[:,2]<.90))
# frisos finos: prata clara, que lê como cromo mesmo com um pixel de largura
k=kz('cromo','cor')&(np.abs(cen_[:,0])>.50)&(np.abs(cen_[:,2]-.865)<.055)&(cen_[:,1]>-1.25)&(cen_[:,1]<1.25);n_,a_=geo(P[k]);FRISO=P[k&(cen_[:,0]>0)]
k=kz('cromo')&((np.char.find(OB_,'Front_2')>=0)|((np.char.find(OB_,'_2')>=0)&(np.abs(cen_[:,0])>.48)&(cen_[:,2]>.836)&(cen_[:,2]<.922)&(np.ptp(P[...,2],axis=1)<.03)));PAP[k]='prata';CC_[k]=hexa('e6e8ea')
folha.poe('farol',farol_fusca());folha.poe('lanterna',lanterna_fusca())
def grelha_fusca():
    w,h=360,40;U,V=campo(w,h);u=(U*34)%1;j=ret(u,V,.22,.78,.06,.94,.28,.16);a=np.zeros(U.shape+(4,));a[...,:3]=(.025,.025,.028);a[...,3]=passo(-j,.35);return fim(a,w,h)
folha.poe('grelha',grelha_fusca());folha.poe('vw1300',letreiro('VW 1300',150,28,FNT+'liberation/LiberationSerif-BoldItalic.ttf'))
PAINEIS=painel_de([('capo','Front_1'),('tampa','Rear_1'),('corpo','Main_1')])
def desenha():
    frestas(PAINEIS,.02,quem=('capo','tampa'))
    for s in(1,-1):
        c,f,r=FAROL;cupula(np.array(c)*[s,1,1],f*[s,1,1],(0,0,1),r,r,.030,'farol_novo','farol',28,5)
        cupula(cl*[s,1,1],LANT[1]*[s,1,1],(0,0,1),.050,.080,alt*.95,'lant','lanterna',22,4)
        fc='D' if s>0 else 'E'
        risco([(-.345,1.335),(-.350,1.10),(-.352,.88),(-.350,.60),(-.345,.42),(-.335,.335),(0,.328),(.560,.328),(.583,.42),(.585,.70),(.580,.90)],fc,.0045,suave=False)
    adesivo('grelha',(0,-1.505,1.083),(0,-.70,.714),.80,.062,nx=18,nz=2)
    adesivo('vw1300',(-.255,-1.68,.905),(0,-.88,.47),.150,.027)
def roda_fusca():
    pts=[(pneu(.312,.150,.197,48),{'pneu':('pneu','1c1d1e')})]
    pts.append((revolve([(.052,.200),(.055,.196),(.052,.190),(.040,.186),(.030,.180),(.014,.176),(.008,.168),(.012,.158),(.026,.146),(.030,.130),(.024,.118)][::-1],40,['aro']*10),{'aro':('creme','ddd6c0')}))
    pts.append((revolve([(.026,.121),(.034,.121),(.040,.114),(.047,.098),(.052,.078),(.0535,.060),(.057,.052),(.0595,.030),(.060,.0004)][::-1],36,['c']*8),{'c':('cromo','ffffff')}))
    p=[];nr=[];c=[];r=[]
    for (V,F,M,FN),m in pts: p.append(V[F]);nr.append(FN);r.append(np.array([m[x][0] for x in M],object));c.append(np.array([np.tile(hexa(m[x][1]),(3,1)) for x in M]))
    # rasgos de ventilação
    S=[];SN=[]
    for i in range(12):
        a=2*math.pi*(i+.5)/12
        for d0,d1 in((-.085,.085),):
            q=[(.0235+.0012,.150,a+d0),(.0235+.0012,.150,a+d1),(.0165+.0012,.1555,a+d1*.96),(.0165+.0012,.1555,a+d0*.96)];w=[(x,R_*math.cos(t),R_*math.sin(t)) for x,R_,t in q];S+=[[w[0],w[1],w[2]],[w[0],w[2],w[3]]]
    S=np.array(S);g,_=geo(S);f=g[:,0]<0;S[f]=S[f][:,::-1];g,_=geo(S);p.append(S+[.0006,0,0]);nr.append(np.repeat(g[:,None],3,1));r.append(np.array(['preto']*len(S),object));c.append(np.tile(hexa('0c0d0e'),(len(S),3,1)))
    P_=np.concatenate(p);return P_,np.concatenate(nr),np.concatenate(c),np.concatenate(r),np.array(['x']*len(P_),object),np.zeros((len(P_),3,2))
from roda import revolve,pneu
RODA_NOVA['roda']=roda_fusca
