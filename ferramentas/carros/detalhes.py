# o que cada carro tem de próprio: orçamento de malha, faixas dos desenhos, frestas, frisos e emblemas
MAT.update({'cacamba':(0,.72,2),'neblina_h':(.1,.08,2),'tela':(0,.55,2),'refl_i':(.8,.2,2),'farol_novo':(.08,.07,2),'lant':(0,.10,0),'pisca_t':(0,.10,2),'prata':(.35,.34,2),'creme':(0,.30,2),'pintura_f':(0,.16,1),'pintura_p':(0,.16,1),'plast_p':(0,.52,2),'borr':(0,.8,2),'borr_p':(0,.86,2),'barra':(0,.34,2),'capo':(0,.16,1),'grade':(0,.45,2)})
FIXA['cromo']='f1f3f5'
ORC_={'gol':{'pintura':8000,'pintura_f':1800,'pintura_p':99999,'plast_p':99999,'lant':700,'vw':999,'borr':1500,'cor':3800,'dentro':7000,'cromo':1600,'metal':300,'vidro':520,'freio':300,'lente':200,'farol_novo':260,'vidro_farol':260,'forro':700,'reflexo':60,'volante':1100,'fosco':300,'emb_16':260,'emb_turbo':300,'pisca':80},
 'uno':{'pintura':6500,'capo':1500,'pintura_p':99999,'plast_p':99999,'borr_p':1300,'barra':999,'cor':3000,'dentro':1800,'vidro':500,'freio':260,'lant':999,'pisca':160,'pisca_t':999,'farol_novo':999,'forro':500,'cromo':300,'grade':60},
 'fusca':{'pintura':7000,'cor':2600,'dentro':2400,'cromo':4600,'vidro':400,'freio':200,'pisca':160,'lant':200},
 'palio':{'pintura':9200,'pintura_f':3200,'pintura_p':99999,'plast_p':99999,'cor':3200,'dentro':1900,'vidro':700,'farol_novo':420,'lant':420,'forro':1300,'reflexo':80,'cromo':300,'grade':300,'tela':200,'*':700},
 'hilux':{'pintura':9300,'pintura_f':3000,'cacamba':2600,'pintura_p':99999,'plast_p':99999,'cor':5200,'dentro':2600,'vidro':700,'farol_novo':420,'lant':420,'cromo':3600,'neblina_h':120,'pisca':120,'forro':1200,'*':700},
 'golf':{'pintura':13500,'pintura_p':99999,'plast_p':99999,'cor':3400,'dentro':2000,'vidro':700,'farol_novo':420,'lant':420,'cromo':1300,'forro':1300,'*':700},
 'chevette':{'pintura':6500,'cor':2600,'dentro':2200,'cromo':3000,'metal':900,'vidro':500,'*':700},
 'spazio':{'pintura':6500,'cor':3600,'dentro':2200,'cromo':1200,'metal':500,'vidro':500,'fosco':900,'espelhos':300,'*':900},
 'kadett':{'pintura':6500,'cor':2600,'dentro':2200,'cromo':1800,'metal':600,'vidro':500,'freio':500,'farol_novo':300,'pisca':200}}
ORCR_={'pneu':620,'metal':900,'cromo':360,'cor':360,'roda':1000,'tex:roda':1500,'*':500}
PLANOS_R={};RODA_NOVA={}
# rodas novas: já nascem no tamanho certo, sem redução
from rodas3 import *
for r_ in('pneu_l','pneu_b','liga_','liga_p','calota_','creme','aco','vw','freio_d','cromo','preto'): ORCR_[r_]=9999
MAT.update({'pneu_l':(0,.66,2),'pneu_b':(0,.95,2),'liga_':(.55,.30,2),'liga_p':(.45,.42,2),'calota_':(.30,.33,2),'aco':(.35,.42,2),'vw':(.45,.25,2),'freio_d':(.4,.5,2)})
def pneu_folha(textos,sulcos,vw=None,reto=False):
    folha.poe('pneu_l',lateral_pneu(textos));folha.poe('pneu_b',banda_pneu(sulcos,reto=reto))
    if vw is not None: folha.poe('vw',emblema_vw(escuro=vw) if isinstance(vw,bool) else vw)
CIDADE={'gol':('SP - VILA NOVA','GDR 2000',False),'chevette':('SP - VILA NOVA','GDR 1976',True),'spazio':('MG - BETIM','GDR 1983',False),'uno':('MG - BETIM','GDR 1991',False),'palio':('MG - BETIM','GDR 2008',False),'hilux':('MT - SORRISO','GDR 2012',False),'golf':('PR - CURITIBA','GDR 2004',False),'kadett':('SP - S J CAMPOS','GDR 1989',False),'fusca':('SP - S B CAMPO','GDR 1969',True)}
folha.poe('placa',placa_img(*CIDADE[NOME]))
def faixa(k,f=.004): q=P[k];ax=np.abs(q[...,0]);return (*np.quantile(ax,[f,1-f]),*np.quantile(q[...,2],[f,1-f]))
def plano(img,x0,x1,z0,z1,y0=None,dy=1.0):
    """desenho visto de frente; dy soma a parte que dobra para o lado"""
    def f(p,n):
        a=np.abs(p[...,0])+(0 if y0 is None else np.abs(p[...,1]-y0)*dy);return img,np.stack([(a-x0)/(x1-x0),(p[...,2]-z0)/(z1-z0)],2)
    return f
kz=lambda *r:np.isin(PAP.astype(str),r);cen_=P.mean(1);desenha=lambda:None
OB_=np.concatenate([ob_c[papel_c!='nada'],np.array(['x']*(len(P)-(papel_c!='nada').sum()),object)]).astype(str)
def painel_de(chaves,papeis=('pintura',)):
    """chapas do modelo original, por nome do objeto"""
    ob=OB_;r=[]
    for nome,ch in chaves:
        k=np.isin(PAP.astype(str),papeis)&(np.char.find(ob,ch)>=0);r.append((nome,P[k]))
    return r
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'det_{NOME}.py')).read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'det_{NOME}.py')) else None
