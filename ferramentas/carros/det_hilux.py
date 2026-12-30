# Toyota Hilux SRV 3.0 de 2012, cabine dupla: grade e para-choque traseiro cromados, estribo, tomada de ar no capô, roda de 17 polegadas
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mid.py')).read())
f_=cen_[:,1]>1.9
# lentes: farol e neblina com o miolo fotografado; repetidores e brake light com cor própria
k=kz('farol_novo')&f_&(cen_[:,2]<.80);PAP[k]='neblina_h'
k=kz('farol_novo')&~f_;q=cen_[k];PAP[k]='pisca';CC_[k]=np.where((q[:,1]<-1)[:,None,None],hexa('8d1016'),hexa('d8a060'))
PLANOS['farol_novo']=assado('hilux_farol',(.10,.10,.105),1.12,1.05);PLANOS['neblina_h']=assado('hilux_neblina',(.10,.10,.105),1.2,1.1)
PLANOS['lant']=assado('hilux_lanterna',(.30,.01,.015),1.05,1.05)
parede(.62,.62,1.10,2.12,1);folha.poe('freio_d',disco_freio())
# molduras dos para-lamas inteiras, sem redução, e para-choque com orçamento próprio
k=np.flatnonzero(kz('pintura'));c=soltas(P[k])
for z in np.unique(c):
    j=k[c==z];v=P[j].reshape(-1,3);a,b=v.min(0),v.max(0)
    if a[2]<.45 and b[2]<1.1 and b[1]-a[1]<1.2 and np.abs(v[:,0]).max()>.90: PAP[j]='pintura_p'
    elif a[1]>1.8 and b[0]-a[0]>1.5: PAP[j]='pintura_f'
# sobras de chapa pintada dentro da caixa de roda dianteira
for ey in(EE/2,-EE/2): k=kz('pintura')&(np.hypot(cen_[:,1]-ey,cen_[:,2]-RP)<.455);PAP[k]='cor';CC_[k]=hexa('131416')
def desenha():
    pass
pneu_folha([('BRIDGESTONE',.25,.47,.27,.33),('265/65 R17 112S',.74,.47,.18,.27)],[(.07,.03),(.22,.035)],emblema_toyota());RODA_NOVA['roda']=roda_hilux
